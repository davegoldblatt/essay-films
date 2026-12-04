#!/usr/bin/env python3
"""Map beats, bar lines, and optional word timestamps for a music track (including tempo-drifting takes).

    python tools/song_map.py --audio track.wav --bpm 104 --out track.map.json
    python tools/song_map.py --drums "0 Drums.wav" --vocals "0 Lead Vocals.wav" --bpm 104 --out track.map.json

Why this exists:
    Generated tracks rarely match the BPM in their prompt, and roughly a third drift faster as they play.
    Fixed `60 / bpm` grids drift off the hits within seconds. This tool:
      1. Computes a spectral-flux onset envelope using pure numpy (no librosa or scipy dependency).
      2. Scans around `--bpm` (and checks half/double time) for the dominant pulse.
      3. Walks beat-by-beat, pulling each beat toward nearby drum hits and letting beat period adapt smoothly.
      4. Picks the bar-1 downbeat phase with the strongest low-frequency (< 180 Hz) kick energy.
      5. Optionally transcribes word timestamps via `faster-whisper` using raw 16 kHz float32 samples.

An agent cannot hear audio. Cross-check bar-1 phase against the final hit or vocal entry, and have a person listen.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import numpy as np


def decode_mono(path: str, sr: int = 22050) -> np.ndarray:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def onset_envelope(y: np.ndarray, sr: int = 22050, hop: int = 256, n_fft: int = 1024) -> tuple[np.ndarray, np.ndarray]:
    """Positive log-magnitude spectral flux envelope and its frame times in seconds (pure numpy)."""
    pad = n_fft // 2
    yp = np.pad(np.asarray(y, dtype=np.float32), (pad, pad))
    if len(yp) < n_fft:
        yp = np.pad(yp, (0, n_fft - len(yp)))
    frames = np.lib.stride_tricks.sliding_window_view(yp, n_fft)[::hop]
    win = np.hanning(n_fft).astype(np.float32)
    spec = np.abs(np.fft.rfft(frames * win[None, :], axis=1))
    mag = np.log1p(100.0 * spec)
    flux = np.maximum(0.0, np.diff(mag, axis=0, prepend=mag[:1, :])).mean(axis=1)
    if flux.max() > 0:
        flux = flux / flux.max()
    tt = (np.arange(len(flux), dtype=np.float64) * hop) / float(sr)
    return flux.astype(np.float64), tt


def scan_tempo(oenv: np.ndarray, t: np.ndarray, hint: float) -> tuple[float, float]:
    """Strongest pulse within +/-10% of `hint` via harmonic Fourier correlation on the opening window."""
    mask = t <= min(float(t[-1]), 14.0)
    ew = oenv[mask] - oenv[mask].mean()
    tw = t[mask]
    bpms = np.arange(max(30.0, hint * 0.90), min(300.0, hint * 1.10), 0.02)
    best_bpm, best_score = float(hint), -1.0
    for i in range(0, len(bpms), 200):
        chunk = bpms[i : i + 200]
        f = chunk[:, None] / 60.0
        score = sum(
            np.abs((ew[None, :] * np.exp(-2j * np.pi * f * h * tw[None, :])).sum(axis=1)) / h
            for h in (1.0, 2.0, 3.0)
        )
        j = int(np.argmax(score))
        if float(score[j]) > best_score:
            best_bpm, best_score = float(chunk[j]), float(score[j])
    return best_bpm, best_score


def choose_tempo(oenv: np.ndarray, t: np.ndarray, hint: float) -> float:
    """Compare `hint` against half-time and double-time only when the hint band is much weaker."""
    bpm0, s0 = scan_tempo(oenv, t, hint)
    best_bpm, best_score = bpm0, s0
    for mult in (0.5, 2.0):
        cand_hint = hint * mult
        if 55.0 <= cand_hint <= 220.0:
            bpm_c, s_c = scan_tempo(oenv, t, cand_hint)
            if s_c > best_score * 1.6:
                best_bpm, best_score = bpm_c, s_c
    return best_bpm


def track_beats(oenv: np.ndarray, t: np.ndarray, bpm: float) -> np.ndarray:
    """Walk from beat to beat, nudging phase and period onto local onset peaks."""
    if len(t) < 4:
        return np.array([0.0])
    dt = float(t[1] - t[0])
    p = 60.0 / bpm
    strong = float(np.percentile(oenv, 80))

    def env(x: np.ndarray | float) -> np.ndarray | float:
        return np.interp(x, t, oenv, left=0.0, right=0.0)

    active = t[oenv > strong]
    t0 = float(active[0]) if len(active) else 0.0
    offs = np.arange(0.0, p, max(dt, 1e-3))
    n = np.arange(0, max(1, int(min(12.0, t[-1] - t0) / p)))
    phase = float(offs[int(np.argmax([np.mean(env(t0 + o + n * p)) for o in offs]))])

    b = t0 + phase
    beats: list[float] = []
    win = np.arange(-0.12, 0.1201, 0.01)
    gauss = np.exp(-0.5 * (win / 0.06) ** 2)
    while b <= t[-1] - 0.02:
        cand = b + win * p
        weighted = np.asarray(env(cand), dtype=np.float64) * gauss
        k = int(np.argmax(weighted))
        if float(np.asarray(env(cand[k]))) > strong:
            err = float(cand[k] - b)
            b += 0.5 * err
            p += 0.06 * err
        beats.append(float(b))
        b += p

    if not beats:
        return np.arange(0.0, float(t[-1]), 60.0 / bpm)

    arr = np.array(beats, dtype=np.float64)
    p0 = float(np.median(np.diff(arr[: min(8, len(arr))]))) if len(arr) > 1 else (60.0 / bpm)
    pre: list[float] = []
    x = float(arr[0] - p0)
    while x >= 0.0:
        pre.append(x)
        x -= p0
    return np.concatenate([np.array(pre[::-1], dtype=np.float64), arr])


def find_downbeats(y: np.ndarray, sr: int, beats: np.ndarray, beats_per_bar: int = 4) -> np.ndarray:
    """Pick bar-1 offset (0..beats_per_bar-1) with highest median <180 Hz kick energy (pure numpy FFT filter)."""
    if len(beats) < beats_per_bar:
        return beats[:1]
    Y = np.fft.rfft(np.asarray(y, dtype=np.float64))
    freqs = np.fft.rfftfreq(len(y), 1.0 / sr)
    taper = np.clip((220.0 - freqs) / 60.0, 0.0, 1.0)  # smooth rolloff 160..220 Hz
    low = np.abs(np.fft.irfft(Y * taper, n=len(y)))
    energies = []
    for b in beats:
        i0 = max(0, int((b - 0.015) * sr))
        i1 = min(len(low), int((b + 0.040) * sr))
        energies.append(float(np.sqrt(np.mean(low[i0:i1] ** 2))) if i1 > i0 else 0.0)
    en = np.array(energies)
    best_off = int(np.argmax([float(np.median(en[k::beats_per_bar])) for k in range(beats_per_bar)]))
    return beats[best_off::beats_per_bar]


def transcribe_words(path: str, model_size: str = "small.en") -> list[dict]:
    """Decode to 16 kHz float32 PCM and pass array to faster-whisper (avoids container metadata bugs)."""
    from faster_whisper import WhisperModel

    y16 = decode_mono(path, sr=16000)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(y16, word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words or []:
            out.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return out


def build_song_map(
    *,
    name: str,
    bpm_hint: float,
    drums_or_audio: str,
    vocals_path: str | None = None,
    beats_per_bar: int = 4,
    with_words: bool = False,
) -> dict:
    sr = 22050
    y = decode_mono(drums_or_audio, sr=sr)
    dur = len(y) / float(sr)
    oenv, t = onset_envelope(y, sr=sr)
    tempo = choose_tempo(oenv, t, bpm_hint)
    beats = track_beats(oenv, t, tempo)
    bars = find_downbeats(y, sr, beats, beats_per_bar=beats_per_bar)
    words = transcribe_words(vocals_path or drums_or_audio) if (vocals_path or with_words) else []
    eff_tempo = float(60.0 / np.median(np.diff(beats))) if len(beats) > 1 else tempo
    return {
        "name": name,
        "duration": round(dur, 3),
        "prompt_bpm": bpm_hint,
        "tempo": round(eff_tempo, 2),
        "beats_per_bar": beats_per_bar,
        "beats": [round(float(x), 4) for x in beats],
        "bars": [round(float(x), 4) for x in bars],
        "words": words,
    }


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Map beats, bars, and optional words of a song.")
    ap.add_argument("--audio", help="Full mix audio file (used when --drums is omitted)")
    ap.add_argument("--drums", help="Drums stem audio file (preferred for beat tracking)")
    ap.add_argument("--vocals", help="Vocals stem audio file (for word timestamps via faster-whisper)")
    ap.add_argument("--bpm", type=float, required=True, help="Approximate BPM from prompt or ear")
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--words", action="store_true", help="Transcribe words even when only --audio is given")
    ap.add_argument("--name", help="Track name for JSON output (defaults to filename stem)")
    ap.add_argument("--out", required=True, help="Output .json path")
    a = ap.parse_args(argv)

    src = a.drums or a.audio
    if not src:
        raise SystemExit("Pass --drums or --audio.")
    name = a.name or os.path.splitext(os.path.basename(src))[0]
    res = build_song_map(
        name=name,
        bpm_hint=a.bpm,
        drums_or_audio=src,
        vocals_path=a.vocals,
        beats_per_bar=a.beats_per_bar,
        with_words=a.words,
    )
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(res, f, indent=2)
    print(f"{name}: {res['duration']} s, {res['tempo']} BPM, {len(res['beats'])} beats, {len(res['bars'])} bars -> {a.out}")


if __name__ == "__main__":
    main()
