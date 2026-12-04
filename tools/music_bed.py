#!/usr/bin/env python3
"""Build stem beds with gated vocals and splice beat-matched endings without abrupt fadeouts.

Subcommands:
  1. `stem-bed`: sum non-vocal stems, open vocal stems only in specified `START-END[:FADE_IN]` windows
     (checking 50 ms silence gaps at window edges), verify `lag == 0` alignment against the mastered mix,
     optionally splice `T:E` onto the song's real ending chord, and write 48 kHz 16-bit WAV.
  2. `splice`: join `START-END` sections of a stereo track on matching beats with equal-power crossfades,
     and emit an updated `.map.json` with shifted beat and bar timestamps.

Examples:
    python tools/music_bed.py stem-bed --stems stems_dir/ --full song.wav --map song.map.json \\
        --vocal-window 45.20-47.66:0.04 --end 47.58:144.71 --out out/bed.wav

    python tools/music_bed.py splice --audio song.wav --map song.map.json \\
        --parts 17.20-37.60 54.10-58.40 --out out/short_cut.wav
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import tempfile
import wave
import numpy as np

SR = 48000


def decode_stereo(path: str, sr: int = SR) -> np.ndarray:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def write_wav16(path: str, audio: np.ndarray, sr: int = SR) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def normalize_lufs(audio: np.ndarray, target_lufs: float = -14.0, tp: float = -1.0, sr: int = SR) -> np.ndarray:
    """Two-pass ffmpeg loudnorm + true-peak limit on a stereo array, returning 48 kHz stereo float64."""
    with tempfile.TemporaryDirectory() as tmp:
        raw_in = os.path.join(tmp, "in.wav")
        raw_out = os.path.join(tmp, "out.wav")
        write_wav16(raw_in, audio, sr=sr)
        p1 = subprocess.run(
            [
                "ffmpeg", "-nostdin", "-hide_banner", "-i", raw_in,
                "-af", f"loudnorm=I={target_lufs}:TP={tp}:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=True,
        )
        m = re.search(r"\{[\s\S]*?\}", p1.stderr[-1500:])
        if not m:
            return audio
        stats = json.loads(m.group(0))
        af = (
            f"loudnorm=I={target_lufs}:TP={tp}:LRA=11:linear=true:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']},alimiter=limit={10 ** (tp / 20.0):.4f}:level=disabled"
        )
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw_in, "-af", af, "-ar", str(sr), "-c:a", "pcm_s16le", raw_out],
            stdin=subprocess.DEVNULL,
            check=True,
        )
        return decode_stereo(raw_out, sr=sr)


def check_stem_alignment(full: np.ndarray, stem_sum: np.ndarray, sr: int = SR) -> tuple[int, float]:
    """Verify lag == 0 via cross-correlation and return (lag_samples, least_squares_gain)."""
    n = min(len(full), len(stem_sum))
    pad = sr // 50  # +/- 20 ms search window
    a0 = min(int(5 * sr), max(pad, n // 4))
    a1 = min(n - pad, a0 + int(10 * sr))
    if a1 - a0 > sr // 2:
        c = np.correlate(full[a0:a1, 0], stem_sum[a0 - pad : a1 + pad, 0], mode="valid")
        lag = int(np.argmax(c)) - pad
    else:
        lag = 0
    denom = float(np.dot(stem_sum[:n, 0], stem_sum[:n, 0])) + 1e-20
    gain = float(np.dot(full[:n, 0], stem_sum[:n, 0]) / denom)
    return lag, gain


def rms_50ms(vox: np.ndarray, t_sec: float, sr: int = SR) -> float:
    half = int(0.025 * sr)
    c = int(t_sec * sr)
    seg = vox[max(0, c - half) : min(len(vox), c + half)]
    return float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0


def parse_window(spec: str) -> tuple[float, float, float]:
    span, _, fi = spec.partition(":")
    a, b = span.split("-")
    return float(a), float(b), float(fi or 0.03)


def build_stem_bed(
    stems_files: list[str],
    windows: list[tuple[float, float, float]],
    full_audio: np.ndarray | None = None,
    end_join: tuple[float, float] | None = None,
    beats: list[float] | None = None,
    sr: int = SR,
) -> tuple[np.ndarray, list[str]]:
    """Core pure-array builder for stem beds, returning (stereo_audio, warnings)."""
    warnings: list[str] = []
    voice_paths = [p for p in stems_files if "vocal" in os.path.basename(p).lower()]
    band_paths = [p for p in stems_files if p not in voice_paths]
    if not band_paths:
        raise ValueError("No non-vocal stems found.")

    band_tracks = [decode_stereo(p, sr=sr) for p in band_paths]
    vox_tracks = [decode_stereo(p, sr=sr) for p in voice_paths]
    all_tracks = band_tracks + vox_tracks
    n = min(len(t) for t in all_tracks)
    mix = sum(t[:n] for t in band_tracks)
    vox = sum(t[:n] for t in vox_tracks) if vox_tracks else np.zeros_like(mix)

    vox_peak = float(np.sqrt(np.mean(vox ** 2))) if len(vox) else 0.0
    gate = np.zeros(n, dtype=np.float64)
    for v0, v1, fade_in in windows:
        for edge_label, edge_t in (("start", v0), ("end", v1)):
            lvl = rms_50ms(vox, edge_t, sr=sr)
            if vox_peak > 1e-5 and lvl > max(0.015, vox_peak * 0.35):
                warnings.append(f"Vocal window {edge_label} at {edge_t:.2f}s has active vocal energy (rms={lvl:.4f}); check for clipped words.")
        a, b = max(0, int(v0 * sr)), min(n, int(v1 * sr))
        fi, fo = min(b - a, int(fade_in * sr)), min(b - a, int(0.12 * sr))
        gate[a:b] = 1.0
        if fi > 0:
            gate[a : a + fi] = np.linspace(0.0, 1.0, fi)
        if fo > 0:
            gate[b - fo : b] = np.linspace(1.0, 0.0, fo)

    gain = 1.0
    if full_audio is not None:
        lag, gain = check_stem_alignment(full_audio, mix + vox, sr=sr)
        if abs(lag) > int(0.005 * sr):
            raise ValueError(f"Stems are misaligned against full mix by {lag} samples ({lag / sr * 1000:.1f} ms).")

    if end_join is not None:
        t_cut, t_end = end_join
        if beats:
            for nm, ts in (("T", t_cut), ("E", t_end)):
                dist = min(abs(ts - b) for b in beats)
                if dist > 0.035:
                    raise ValueError(f"End-splice point {nm}={ts:.2f}s is {dist:.3f}s away from nearest beat (>0.035s).")
        a, e, x = int(t_cut * sr), int(t_end * sr), int(0.015 * sr)
        tail = mix[e:].copy()
        head = mix[: a + x].copy()
        ramp = np.sin(np.linspace(0.0, np.pi / 2.0, x))[:, None]
        head[a:] *= np.cos(np.linspace(0.0, np.pi / 2.0, x))[:, None]
        tail[:x] *= ramp
        out_len = a + len(tail)
        joined = np.zeros((out_len, 2), dtype=np.float64)
        joined[: a + x] += head
        joined[a:] += tail
        mix = joined
        if len(vox) < out_len:
            vox = np.vstack([vox, np.zeros((out_len - len(vox), 2))])
            gate = np.concatenate([gate, np.zeros(out_len - len(gate))])
        else:
            vox, gate = vox[:out_len], gate[:out_len]

    out = (mix + vox * gate[:, None]) * gain
    return out, warnings


def splice_sections(
    audio: np.ndarray,
    parts: list[tuple[float, float]],
    crossfade_sec: float = 0.012,
    song_map: dict | None = None,
    sr: int = SR,
) -> tuple[np.ndarray, dict | None]:
    """Join `parts` [(a0, b0), (a1, b1), ...] with equal-power crossfades and remap beat/bar times."""
    n_xf = int(crossfade_sec * sr)
    dur = len(audio) / float(sr)
    out: np.ndarray | None = None
    beats_out: list[float] = []
    bars_out: list[float] = []
    joins: list[float] = []
    t_acc = 0.0

    for idx, (a, b) in enumerate(parts):
        b = min(b, dur)
        i0 = max(0, int(a * sr) - (n_xf if idx > 0 else 0))
        i1 = min(len(audio), int(b * sr))
        seg = audio[i0:i1].copy()
        if out is None:
            out = seg
        else:
            actual_xf = min(n_xf, len(out), len(seg))
            fade_in = np.sin(np.linspace(0.0, np.pi / 2.0, actual_xf))[:, None]
            fade_out = np.cos(np.linspace(0.0, np.pi / 2.0, actual_xf))[:, None]
            out[-actual_xf:] = out[-actual_xf:] * fade_out + seg[:actual_xf] * fade_in
            out = np.concatenate([out, seg[actual_xf:]], axis=0)
            joins.append(round(t_acc, 3))
        if song_map:
            beats_out += [round(v - a + t_acc, 4) for v in song_map.get("beats", []) if a - 1e-3 <= v < b - 1e-3]
            bars_out += [round(v - a + t_acc, 4) for v in song_map.get("bars", []) if a - 1e-3 <= v < b - 1e-3]
        t_acc += b - a

    assert out is not None
    new_map = None
    if song_map:
        new_map = {
            **song_map,
            "duration": round(len(out) / float(sr), 3),
            "beats": beats_out,
            "bars": bars_out,
            "joins": joins,
            "words": [],
        }
    return out, new_map


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Build stem beds or beat-matched splices.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_bed = sub.add_parser("stem-bed", help="Sum non-vocal stems + gated vocal windows + optional real ending splice")
    p_bed.add_argument("--stems", required=True, help="Directory of stem audio files (.wav/.flac)")
    p_bed.add_argument("--full", help="Full mastered song file for lag=0 alignment & gain matching")
    p_bed.add_argument("--map", help="Song beat map JSON (required if --end is used)")
    p_bed.add_argument("--vocal-window", action="append", default=[], help="START-END[:FADE_IN] in seconds (repeatable)")
    p_bed.add_argument("--end", help="T:E beat-matched splice to the song's real ending chord")
    p_bed.add_argument("--lufs", type=float, default=-14.0, help="Target integrated LUFS (default -14.0)")
    p_bed.add_argument("--no-normalize", action="store_true", help="Skip loudness normalization")
    p_bed.add_argument("--out", required=True, help="Output 48 kHz 16-bit WAV path")

    p_sp = sub.add_parser("splice", help="Join sections of a stereo track with equal-power crossfades")
    p_sp.add_argument("--audio", required=True, help="Source audio file")
    p_sp.add_argument("--map", help="Optional song beat map JSON to shift alongside the audio")
    p_sp.add_argument("--parts", nargs="+", required=True, help="Time spans START-END in seconds")
    p_sp.add_argument("--crossfade", type=float, default=0.012, help="Crossfade duration in seconds (default 0.012)")
    p_sp.add_argument("--lufs", type=float, default=None, help="Optional target LUFS normalization")
    p_sp.add_argument("--out", required=True, help="Output 48 kHz 16-bit WAV path")

    a = ap.parse_args(argv)

    if a.cmd == "stem-bed":
        files = sorted(
            p for p in glob.glob(os.path.join(a.stems, "*"))
            if os.path.splitext(p)[1].lower() in (".wav", ".flac", ".mp3", ".m4a")
        )
        full = decode_stereo(a.full) if a.full else None
        smap = json.load(open(a.map)) if a.map else None
        end_join = tuple(float(x) for x in a.end.split(":")) if a.end else None
        windows = [parse_window(w) for w in a.vocal_window]
        bed, warnings = build_stem_bed(
            files,
            windows,
            full_audio=full,
            end_join=end_join,  # type: ignore[arg-type]
            beats=smap.get("beats") if smap else None,
        )
        for w in warnings:
            print("WARNING:", w)
        if not a.no_normalize:
            bed = normalize_lufs(bed, target_lufs=a.lufs)
        write_wav16(a.out, bed)
        print(f"Wrote {a.out} ({len(bed) / SR:.2f} s)")
    elif a.cmd == "splice":
        audio = decode_stereo(a.audio)
        smap = json.load(open(a.map)) if a.map else None
        parts = [tuple(float(v) for v in p.split("-")) for p in a.parts]
        out, new_map = splice_sections(audio, parts, crossfade_sec=a.crossfade, song_map=smap)  # type: ignore[arg-type]
        if a.lufs is not None:
            out = normalize_lufs(out, target_lufs=a.lufs)
        write_wav16(a.out, out)
        if new_map is not None:
            map_out = os.path.splitext(a.out)[0] + ".map.json"
            json.dump(new_map, open(map_out, "w"), indent=2)
            print(f"Wrote {a.out} ({len(out) / SR:.2f} s) and {map_out} (joins={new_map['joins']})")
        else:
            print(f"Wrote {a.out} ({len(out) / SR:.2f} s)")


if __name__ == "__main__":
    main()
