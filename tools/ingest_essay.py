#!/usr/bin/env python3
"""Extract embedded images (graphs, memes, screenshots, photos) from an essay URL, HTML, Markdown, or PDF.

Saves full-resolution images into `films/<film>/assets/` (or `--out`) alongside `manifest.json`,
classifying each image (`graph`, `meme_or_social`, `photo_or_illustration`) and printing ready-to-paste
snippets for 16:9 desk scenes (`P.figure_sheet`, `P.meme_card`) and 9:16 vertical shorts (`"fit": "card"`).

Usage:
    ./film my_essay ingest https://davesquickhits.substack.com/p/my-post
    ./film my_essay ingest ~/Downloads/post.html
    python tools/ingest_essay.py post.md --out films/my_essay/assets
"""
from __future__ import annotations

import argparse
import html.parser
import json
import os
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
import numpy as np
from PIL import Image


UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def unwrap_substack_url(url: str) -> str:
    """Unwrap Substack CDN resize URLs (`.../image/fetch/w_1456,.../https%3A%2F%2F...`) to raw S3 asset URLs when present."""
    m = re.search(r"/image/fetch/[^/]+/(https?%3A%2F%2F.+)$", url)
    if m:
        return urllib.parse.unquote(m.group(1))
    return url


class _ArticleImageParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[dict] = []
        self._in_figcaption = False
        self._cap_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = dict(attrs)
        if tag == "figcaption":
            self._in_figcaption = True
            self._cap_buf = []
        elif tag == "img":
            src = ad.get("data-attrs")
            url = ""
            if src:
                try:
                    j = json.loads(src)
                    url = j.get("src") or ""
                except Exception:
                    url = ""
            url = url or ad.get("src") or ""
            if not url or url.startswith("data:") or "avatar" in url.lower() or "icon" in url.lower():
                return
            w = int(ad["width"]) if (ad.get("width") or "").isdigit() else 0
            h = int(ad["height"]) if (ad.get("height") or "").isdigit() else 0
            if (w and w < 120) or (h and h < 120):
                return
            self.items.append({
                "src": unwrap_substack_url(url),
                "alt": (ad.get("alt") or "").strip(),
                "caption": "",
            })

    def handle_endtag(self, tag: str) -> None:
        if tag == "figcaption" and self._in_figcaption:
            self._in_figcaption = False
            cap = " ".join("".join(self._cap_buf).split())
            if cap and self.items and not self.items[-1]["caption"]:
                self.items[-1]["caption"] = cap

    def handle_data(self, data: str) -> None:
        if self._in_figcaption:
            self._cap_buf.append(data)


def classify_image(im: Image.Image, alt: str = "", caption: str = "") -> str:
    """Heuristic role tag (`graph`, `meme_or_social`, `photo_or_illustration`) for staging defaults."""
    w, h = im.size
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    # Quantize to 4-bit per channel to estimate background dominance (charts & screenshots have flat dominant grounds)
    q = (rgb.astype(np.uint8) // 16).reshape(-1, 3)
    _, counts = np.unique(q, axis=0, return_counts=True)
    top_share = float(counts.max()) / float(len(q))
    sat = float((rgb.max(axis=2) - rgb.min(axis=2)).mean())
    txt_hint = f"{alt} {caption}".lower()

    if any(k in txt_hint for k in ("fig", "chart", "graph", "plot", "rate", "vs", "curve", "table", "%")):
        return "graph"
    if any(k in txt_hint for k in ("meme", "tweet", "post", "screenshot", "reply")):
        return "meme_or_social"
    if top_share > 0.42 and sat < 42.0 and w >= h * 0.9:
        return "graph"
    if top_share > 0.28 or (0.72 <= w / float(h) <= 1.35 and sat < 65.0):
        return "meme_or_social"
    return "photo_or_illustration"


def _fetch_to(src: str, base_dir: str | None, dst_base: str) -> str | None:
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = resp.read()
        tmp = dst_base + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
    else:
        local = src if os.path.isabs(src) else os.path.join(base_dir or ".", src)
        if not os.path.isfile(local):
            return None
        tmp = dst_base + ".tmp"
        shutil.copyfile(local, tmp)

    try:
        im = Image.open(tmp)
        im.load()
    except Exception:
        os.remove(tmp)
        return None
    if im.size[0] < 120 or im.size[1] < 120:
        os.remove(tmp)
        return None
    out_path = dst_base + ".png"
    im.convert("RGBA" if "A" in im.getbands() else "RGB").save(out_path, "PNG")
    os.remove(tmp)
    return out_path


def ingest(source: str, out_dir: str) -> list[dict]:
    os.makedirs(out_dir, exist_ok=True)
    raw_items: list[dict] = []
    base_dir: str | None = None

    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": UA})
        html_text = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="replace")
        p = _ArticleImageParser()
        p.feed(html_text)
        raw_items = p.items
    elif os.path.isdir(source):
        base_dir = source
        for fn in sorted(os.listdir(source)):
            if os.path.splitext(fn)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
                raw_items.append({"src": os.path.join(source, fn), "alt": "", "caption": ""})
    elif source.lower().endswith(".pdf"):
        if shutil.which("pdfimages"):
            with subprocess.Popen(["pdfimages", "-png", source, os.path.join(out_dir, "_pdf_raw")],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
                proc.wait()
            for fn in sorted(os.listdir(out_dir)):
                if fn.startswith("_pdf_raw") and fn.endswith(".png"):
                    raw_items.append({"src": os.path.join(out_dir, fn), "alt": "", "caption": ""})
        else:
            raise SystemExit("Install poppler (`brew install poppler`) for `pdfimages` PDF extraction, or pass HTML/URL.")
    else:
        base_dir = os.path.dirname(os.path.abspath(source))
        with open(source, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if "<img" in text.lower():
            p = _ArticleImageParser()
            p.feed(text)
            raw_items = p.items
        else:
            for alt, link in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", text):
                raw_items.append({"src": unwrap_substack_url(link.strip()), "alt": alt.strip(), "caption": ""})

    seen_srcs: set[str] = set()
    manifest: list[dict] = []
    idx = 0
    for item in raw_items:
        s = item["src"]
        if s in seen_srcs:
            continue
        seen_srcs.add(s)
        idx += 1
        stem = f"fig_{idx:02d}"
        saved = _fetch_to(s, base_dir, os.path.join(out_dir, stem))
        if s.startswith(os.path.join(out_dir, "_pdf_raw")) and os.path.exists(s):
            os.remove(s)
        if not saved:
            idx -= 1
            continue
        im = Image.open(saved)
        role = classify_image(im, item.get("alt", ""), item.get("caption", ""))
        manifest.append({
            "id": stem,
            "file": os.path.basename(saved),
            "width": im.size[0],
            "height": im.size[1],
            "aspect": round(im.size[0] / float(im.size[1]), 3),
            "role": role,
            "alt": item.get("alt", ""),
            "caption": item.get("caption", ""),
            "source": s if s.startswith(("http://", "https://")) else os.path.basename(s),
        })

    # Clean up any leftover small _pdf_raw files
    for fn in os.listdir(out_dir):
        if fn.startswith("_pdf_raw"):
            os.remove(os.path.join(out_dir, fn))

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Extract and classify images from an essay into assets/ + manifest.json.")
    ap.add_argument("source", help="Substack/web URL, local .html/.md/.pdf file, or image folder")
    ap.add_argument("--out", required=True, help="Output assets directory (e.g. films/my_essay/assets)")
    a = ap.parse_args(argv)

    manifest = ingest(a.source, a.out)
    print(f"Extracted {len(manifest)} image(s) -> {a.out}/manifest.json")
    for m in manifest:
        prop_fn = "P.figure_sheet" if m["role"] == "graph" else "P.meme_card"
        print(f"  {m['id']} ({m['width']}x{m['height']}, {m['role']}): {prop_fn}(s.asset('{m['file']}'))  |  short: \"fit\": \"card\"")


if __name__ == "__main__":
    main()
