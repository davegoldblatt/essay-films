#!/usr/bin/env python3
"""Post-render QA checks for blind agents: cut jump-backs, stutter & hidden cuts, speech/fade tails, and 9:16 safe zones.

Contact sheets only show isolated stills. Run these checks on rendered MP4s and source clips before batching:

    python tools/check_video.py cuts out/piece.mp4 --shots out/piece.json
    python tools/check_video.py cuts out/piece.mp4 --frames 56 120 184
    python tools/check_video.py motion out/piece.mp4
    python tools/check_video.py audio out/piece.mp4 --voice-ends 4.78 --speech
    python tools/check_video.py safezone still.png --out still_safezone.jpg
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw


def probe_video(path: str) -> tuple[int, int, float, float]:
    """Return (width, height, fps, duration_sec)."""
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json", path,
    ]
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
    info = json.loads(r.stdout)
    st = info["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    fps = num / float(den or 1)
    dur = float(info.get("format", {}).get("duration", 0.0))
    return int(st["width"]), int(st["height"]), fps, dur


def decode_gray_frames(path: str, scale_w: int, scale_h: int) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-i", path,
        "-vf", f"scale={scale_w}:{scale_h},format=gray",
        "-f", "rawvideo", "-",
    ]
    raw = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, scale_h, scale_w).astype(np.float32)


def detect_cut_jumps(frames_gray: np.ndarray, cut_frames: list[tuple[int, str]], band: slice | None = None) -> list[dict]:
    """Compare frame `c - 1` and `c` across each cut in the caption-free picture band.

    Flags a jump-back when two frames depict the same scene (`corr > 0.70`) yet shift abruptly
    (`change > 1.2` and `change > 3 * max(neighbor_median, 0.15)`).
    """
    fr = frames_gray[:, band, :] if band is not None else frames_gray
    out = []
    for c, label in cut_frames:
        if c < 4 or c >= len(fr) - 4 or str(label).startswith("card:"):
            continue
        a, b = fr[c - 1], fr[c]
        corr = float(np.corrcoef(a.ravel(), b.ravel())[0, 1]) if (a.std() > 1.0 and b.std() > 1.0) else 0.0
        change = float(np.abs(b - a).mean())
        near = float(np.median([np.abs(fr[i + 1] - fr[i]).mean() for i in (c - 4, c - 3, c + 1, c + 2)]))
        is_jump = bool(corr > 0.70 and change > 1.2 and change > 3.0 * max(near, 0.15))
        out.append({
            "frame": int(c),
            "label": label,
            "corr": round(corr, 3),
            "change": round(change, 2),
            "near": round(near, 2),
            "jump": is_jump,
        })
    return out


def analyze_motion(frames_gray: np.ndarray, fps: float) -> dict:
    """Detect duplicate-frame stutter (e.g., 24 fps clip rendered at 30 fps) and unannounced internal cuts."""
    if len(frames_gray) < 6:
        return {"duplicates": [], "internal_cuts": [], "stutter": False}
    diffs = np.abs(frames_gray[1:] - frames_gray[:-1]).mean(axis=(1, 2))
    duplicates: list[int] = []
    internal_cuts: list[dict] = []
    win = 8
    for i, d in enumerate(diffs):
        lo, hi = max(0, i - win), min(len(diffs), i + win + 1)
        neighbors = np.delete(diffs[lo:hi], i - lo)
        med = float(np.median(neighbors)) if len(neighbors) else 0.0
        # True pulldown duplicate frame inside active motion: isolated near-zero delta flanked by moving frames
        prev_d = float(diffs[i - 1]) if i > 0 else 0.0
        next_d = float(diffs[i + 1]) if i + 1 < len(diffs) else 0.0
        if d < 0.15 and med > 0.55 and prev_d > 0.45 and next_d > 0.45:
            duplicates.append(i + 1)
        # Sudden internal camera cut or 1-frame jump inside a clip
        if d > 8.0 and d > 6.0 * max(med, 0.4):
            internal_cuts.append({"frame": i + 1, "time": round((i + 1) / fps, 3), "delta": round(float(d), 2), "local_median": round(med, 2)})
    # Stutter = repeated duplicate frames spaced across a moving stretch (unlike a deliberate static card)
    stutter = len(duplicates) >= 3
    return {"duplicates": duplicates, "internal_cuts": internal_cuts, "stutter": stutter}


def check_speech_boundaries(mono_16k: np.ndarray, cut_times: list[float], sr: int = 16000) -> list[dict]:
    """Step 20 ms RMS windows around `cut_times` to verify voice shots end in >= 150 ms of silence."""
    step = int(0.02 * sr)
    n_steps = len(mono_16k) // step
    if n_steps == 0:
        return []
    rms = np.sqrt(np.mean(mono_16k[: n_steps * step].reshape(n_steps, step) ** 2, axis=1))
    floor = float(np.percentile(rms, 15))
    peak = float(np.percentile(rms, 95))
    thresh = max(0.008, floor * 2.5, peak * 0.12)
    out = []
    for t in cut_times:
        idx = min(n_steps, int(round(t / 0.02)))
        tail_idx = max(0, idx - 7)  # last 140-150 ms before cut
        tail_max = float(rms[tail_idx:idx].max()) if idx > tail_idx else 0.0
        out.append({
            "time": round(t, 3),
            "tail_rms": round(tail_max, 4),
            "threshold": round(thresh, 4),
            "ends_in_speech": bool(tail_max > thresh),
        })
    return out


def cmd_cuts(args: argparse.Namespace) -> int:
    w, h, fps, _ = probe_video(args.video)
    sw, sh = (135, 240) if h >= w else (240, 135)
    band = slice(40, 115) if h >= w else slice(20, 95)
    fr = decode_gray_frames(args.video, sw, sh)

    cuts: list[tuple[int, str]] = []
    if args.frames:
        cuts = [(int(f), f"frame:{f}") for f in args.frames]
    else:
        shots_path = args.shots or (os.path.splitext(args.video)[0] + ".json")
        if not os.path.exists(shots_path):
            raise SystemExit(f"Pass --shots JSON or --frames (no {shots_path} found).")
        info = json.load(open(shots_path))
        shots = info.get("shots", [])
        cuts = [(int(np.ceil(s["start"] * fps - 1e-6)), s.get("src", f"shot:{i}")) for i, s in enumerate(shots)][1:]

    res = detect_cut_jumps(fr, cuts, band=band)
    jumps = [r for r in res if r["jump"]]
    same = sum(1 for r in res if r["corr"] > 0.70)
    print(f"{os.path.basename(args.video)}: {len(res)} cuts checked, {same} same-scene transitions, {len(jumps)} jump-back(s)")
    for j in jumps:
        print(f"  JUMP at frame {j['frame']} ({j['label']}): corr={j['corr']}, change={j['change']} vs neighbor={j['near']}")
    return 1 if jumps else 0


def cmd_motion(args: argparse.Namespace) -> int:
    w, h, fps, dur = probe_video(args.video)
    sw, sh = (135, 240) if h >= w else (240, 135)
    fr = decode_gray_frames(args.video, sw, sh)
    res = analyze_motion(fr, fps)
    print(
        f"{os.path.basename(args.video)}: {len(fr)} frames ({dur:.2f}s @ {fps:.2f} fps) | "
        f"duplicate drops={len(res['duplicates'])}{' [STUTTER]' if res['stutter'] else ''} | "
        f"sudden cuts/jumps={len(res['internal_cuts'])}"
    )
    if res["duplicates"]:
        preview = ", ".join(str(x) for x in res["duplicates"][:15])
        print(f"  duplicate frames inside motion: {preview}{' ...' if len(res['duplicates']) > 15 else ''}")
    for c in res["internal_cuts"]:
        print(f"  cut/reframe at frame {c['frame']} ({c['time']}s): delta={c['delta']} vs local median={c['local_median']}")
    return 1 if res["stutter"] else 0


def cmd_audio(args: argparse.Namespace) -> int:
    eb = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", args.video, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    ).stderr[-800:]
    get_m = lambda k: (re.findall(rf"^\s+{k}:\s+(-?[\d.]+)", eb, re.M) or ["?"])[-1]

    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", args.video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=True,
    ).stdout
    a16 = np.frombuffer(raw, dtype=np.float32)
    dur = len(a16) / 16000.0
    last50_db = 20.0 * np.log10(float(np.sqrt(np.mean(a16[-800:] ** 2))) + 1e-9) if len(a16) >= 800 else -90.0

    print(
        f"{os.path.basename(args.video)}: {dur:.2f}s | {get_m('I')} LUFS integrated, "
        f"LRA {get_m('LRA')} LU, peak {get_m('Peak')} dBFS | last 50ms {last50_db:.1f} dBFS"
    )

    # Print last 3 seconds envelope in 0.2s steps so blind agents can spot abrupt fades vs natural ring-out
    tail_sec = min(3.0, dur)
    steps = []
    for k in range(int(tail_sec / 0.2)):
        t0 = dur - tail_sec + k * 0.2
        seg = a16[int(t0 * 16000) : int((t0 + 0.2) * 16000)]
        db = 20.0 * np.log10(float(np.sqrt(np.mean(seg ** 2))) + 1e-9) if len(seg) else -90.0
        steps.append(f"{t0:.1f}s:{db:.0f}dB")
    if steps:
        print("  tail decay:", "  ".join(steps))

    bad = 0
    if args.voice_ends:
        checks = check_speech_boundaries(a16, args.voice_ends)
        for c in checks:
            status = "ENDS IN SPEECH" if c["ends_in_speech"] else "clean silence"
            print(f"  voice cut @ {c['time']}s: {status} (tail_rms={c['tail_rms']} vs thresh={c['threshold']})")
            bad += int(c["ends_in_speech"])

    if args.speech:
        from faster_whisper import WhisperModel

        model = WhisperModel("small.en", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(a16, word_timestamps=True, vad_filter=args.vad, beam_size=5, condition_on_previous_text=False)
        words = [w for s in segs for w in (s.words or [])]
        if words:
            print(f"  first word: '{words[0].word.strip()}' @ {words[0].start:.2f}s | last word: '{words[-1].word.strip()}' ends {words[-1].end:.2f}s")
            print("  transcript:", " ".join(w.word.strip() for w in words))
        else:
            print("  transcript: (no words detected)")
    return 1 if bad else 0


def cmd_safezone(args: argparse.Namespace) -> int:
    ext = os.path.splitext(args.input)[1].lower()
    if ext in (".mp4", ".mov", ".mkv", ".webm"):
        raw = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(args.time), "-i", args.input, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
        ).stdout
        import io
        im = Image.open(io.BytesIO(raw)).convert("RGB")
    else:
        im = Image.open(args.input).convert("RGB")

    if im.size != (1080, 1920):
        im = im.resize((1080, 1920), Image.Resampling.LANCZOS)
    arr = np.asarray(im.convert("L"), dtype=np.float32)
    gx = np.abs(np.diff(arr, axis=1, prepend=arr[:, :1]))
    gy = np.abs(np.diff(arr, axis=0, prepend=arr[:1, :]))
    edges = (gx + gy) > 45.0

    zones = {
        "top_240px": float(edges[:240, :].mean() * 100.0),
        "bottom_440px": float(edges[1480:, :].mean() * 100.0),
        "right_140px": float(edges[240:1480, 940:].mean() * 100.0),
        "safe_center": float(edges[262:1450, 64:924].mean() * 100.0),
    }
    print(
        f"{os.path.basename(args.input)} (1080x1920 safezone edge density): "
        f"safe={zones['safe_center']:.1f}% | top={zones['top_240px']:.1f}% | "
        f"bottom={zones['bottom_440px']:.1f}% | right={zones['right_140px']:.1f}%"
    )
    if args.out:
        vis = im.convert("RGBA")
        ov = Image.new("RGBA", vis.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, 1080, 240], fill=(255, 60, 0, 70))
        d.rectangle([0, 1480, 1080, 1920], fill=(255, 60, 0, 70))
        d.rectangle([940, 240, 1080, 1480], fill=(255, 60, 0, 70))
        d.rectangle([64, 262, 924, 1450], outline=(0, 230, 120, 230), width=4)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        Image.alpha_composite(vis, ov).convert("RGB").save(args.out, quality=88)
        print(f"  wrote guide overlay -> {args.out}")
    return 0


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Video, motion, speech-boundary, and 9:16 safe-zone QA checks.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_c = sub.add_parser("cuts", help="Check cut boundaries for same-scene jump-backs")
    p_c.add_argument("video")
    p_c.add_argument("--shots", help="Shot timing JSON with `shots: [{start, src}, ...]`")
    p_c.add_argument("--frames", nargs="+", type=int, help="Explicit cut frame numbers to inspect")
    p_c.set_defaults(func=cmd_cuts)

    p_m = sub.add_parser("motion", help="Detect 30-on-24 fps duplicate-frame stutter and hidden internal cuts")
    p_m.add_argument("video")
    p_m.set_defaults(func=cmd_motion)

    p_a = sub.add_parser("audio", help="Measure loudness, ending decay, voice cutoffs, and optional ASR words")
    p_a.add_argument("video")
    p_a.add_argument("--voice-ends", nargs="+", type=float, help="Timestamps (seconds) where spoken shots end")
    p_a.add_argument("--speech", action="store_true", help="Transcribe words via faster-whisper on 16kHz float32 PCM")
    p_a.add_argument("--vad", action="store_true", help="Enable vad_filter=True (use to verify zero vocals on beds)")
    p_a.set_defaults(func=cmd_audio)

    p_s = sub.add_parser("safezone", help="Check 9:16 (1080x1920) frame margins and optionally draw guide overlay")
    p_s.add_argument("input", help="Image or video path")
    p_s.add_argument("--time", type=float, default=0.5, help="Timestamp in seconds when input is a video")
    p_s.add_argument("--out", help="Optional output JPG with safe-zone overlay")
    p_s.set_defaults(func=cmd_safezone)

    args = ap.parse_args(argv)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
