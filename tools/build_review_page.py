#!/usr/bin/env python3
"""Build a self-contained HTML batch review page with Base / Keep / Maybe / Cut triage,
per-variant "steal favorite part" notes, and custom fullscreen for Chrome and Safari.

Why custom fullscreen:
    Browser-native `<video>` fullscreen captures keyboard arrow keys differently across Chromium and WebKit (Safari).
    This page uses its own modal overlay so `ArrowLeft` / `ArrowRight`, `Space`, `0` or `b` (Base winner),
    `1` (Keep), `2` (Maybe), `3` (Cut), and `Escape` work identically in Chrome and Safari.

Usage:
    python tools/build_review_page.py out/*.mp4 --title "Quick Hits Shorts Batch 1" --out out/REVIEW-v1.html
    python tools/build_review_page.py --manifest variants.json --out out/REVIEW-variants.html

Manifest JSON format (optional):
    [{"group": "High variance", "label": "v07 Ledger", "path": "v07.mp4",
      "variance": 7, "note": "Courtroom ledger", "stealable": "Red-marker running tally", "wide": true}, ...]
"""
from __future__ import annotations

import argparse
import html
import json
import os


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  :root {{ --bg:#0d0d0c; --card:#171716; --ink:#f1f0ea; --muted:#8a8c88; --line:#2c2c29; --base:#2563eb; --keep:#1f9d55; --maybe:#d97706; --cut:#dc2626; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px 32px 64px; background:var(--bg); color:var(--ink); font:15px/1.45 -apple-system,BlinkMacSystemFont,"Inter",sans-serif; }}
  header {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; padding-bottom:16px; border-bottom:1px solid var(--line); position:sticky; top:0; background:rgba(13,13,12,0.94); backdrop-filter:blur(8px); z-index:10; }}
  h1 {{ margin:0; font-size:20px; font-weight:600; }}
  .toolbar {{ display:flex; gap:10px; align-items:center; font-size:13px; color:var(--muted); }}
  button {{ background:#252522; color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:6px 11px; font:inherit; font-size:13px; cursor:pointer; }}
  button:hover {{ border-color:#555; }}
  h2 {{ margin:28px 0 12px; font-size:15px; color:var(--muted); text-transform:uppercase; letter-spacing:0.06em; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:16px; }}
  .card {{ background:var(--card); border:2px solid var(--line); border-radius:10px; overflow:hidden; display:flex; flex-direction:column; }}
  .card[data-state="base"] {{ border-color:var(--base); box-shadow:0 0 0 1px var(--base); }}
  .card[data-state="keep"] {{ border-color:var(--keep); }}
  .card[data-state="maybe"] {{ border-color:var(--maybe); }}
  .card[data-state="cut"] {{ border-color:var(--cut); opacity:0.65; }}
  video {{ width:100%; background:#000; aspect-ratio:9/16; object-fit:contain; display:block; }}
  .card.wide video {{ aspect-ratio:16/9; }}
  .meta {{ padding:10px 12px 12px; display:flex; flex-direction:column; gap:7px; flex:1; }}
  .toprow {{ display:flex; align-items:center; justify-content:space-between; gap:8px; }}
  .label {{ font-weight:600; font-size:14px; word-break:break-word; }}
  .varbadge {{ font:600 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace; padding:3px 6px; border-radius:4px; background:#262622; color:#d6d3c9; white-space:nowrap; }}
  .note {{ font-size:12.5px; color:var(--muted); }}
  .steal-hint {{ font-size:12px; color:#c8c4b8; background:#1f1f1c; border-left:2px solid #6b7280; padding:4px 8px; border-radius:0 4px 4px 0; }}
  .steal-input {{ width:100%; background:#111110; color:var(--ink); border:1px solid var(--line); border-radius:5px; padding:5px 8px; font:inherit; font-size:12px; }}
  .steal-input:focus {{ outline:none; border-color:#5b8def; }}
  .actions {{ display:flex; gap:5px; margin-top:auto; padding-top:2px; }}
  .actions button {{ flex:1; padding:5px 0; font-weight:500; font-size:12px; }}
  .actions button.active-base {{ background:var(--base); border-color:var(--base); color:#fff; }}
  .actions button.active-keep {{ background:var(--keep); border-color:var(--keep); color:#fff; }}
  .actions button.active-maybe {{ background:var(--maybe); border-color:var(--maybe); color:#fff; }}
  .actions button.active-cut {{ background:var(--cut); border-color:var(--cut); color:#fff; }}
  #modal {{ position:fixed; inset:0; background:rgba(0,0,0,0.94); display:none; flex-direction:column; align-items:center; justify-content:center; z-index:100; padding:20px; }}
  #modal.open {{ display:flex; }}
  #modal video {{ max-height:76vh; max-width:92vw; width:auto; height:auto; aspect-ratio:auto; }}
  #modal-bar {{ margin-top:12px; display:flex; gap:8px; align-items:center; flex-wrap:wrap; justify-content:center; }}
  #modal-title {{ font-weight:600; margin-right:8px; }}
</style>
</head>
<body>
<header>
  <h1>{title}</h1>
  <div class="toolbar">
    <span id="counts">0 base / 0 keep / 0 maybe / 0 cut</span>
    <button id="copy-btn" type="button">Copy decisions + favorite parts</button>
  </div>
</header>
<main id="root"></main>

<div id="modal" role="dialog" aria-modal="true">
  <video id="modal-video" controls playsinline></video>
  <div id="modal-bar">
    <span id="modal-title"></span>
    <button type="button" onclick="stepModal(-1)">Prev (&larr;)</button>
    <button type="button" onclick="stepModal(1)">Next (&rarr;)</button>
    <button type="button" onclick="setModalVote('base')">B Base</button>
    <button type="button" onclick="setModalVote('keep')">1 Keep</button>
    <button type="button" onclick="setModalVote('maybe')">2 Maybe</button>
    <button type="button" onclick="setModalVote('cut')">3 Cut</button>
    <button type="button" onclick="closeModal()">Close (Esc)</button>
  </div>
</div>

<script>
const ITEMS = {items_json};
const STORE_KEY = "essay_films_review_" + {store_key};
const NOTES_KEY = "essay_films_steal_" + {store_key};
let votes = JSON.parse(localStorage.getItem(STORE_KEY) || "{{}}");
let steals = JSON.parse(localStorage.getItem(NOTES_KEY) || "{{}}");
let activeIdx = -1;

function saveState() {{
  localStorage.setItem(STORE_KEY, JSON.stringify(votes));
  localStorage.setItem(NOTES_KEY, JSON.stringify(steals));
  renderCounts();
}}

function renderCounts() {{
  let b = 0, k = 0, m = 0, c = 0, s = 0;
  ITEMS.forEach(it => {{
    const v = votes[it.label];
    if (v === "base") b++; else if (v === "keep") k++; else if (v === "maybe") m++; else if (v === "cut") c++;
    if ((steals[it.label] || "").trim()) s++;
  }});
  const extra = s ? `, ${{s}} part note${{s===1?'':'s'}}` : "";
  document.getElementById("counts").textContent = `${{b}} base / ${{k}} keep / ${{m}} maybe / ${{c}} cut (of ${{ITEMS.length}}${{extra}})`;
}}

function setVote(idx, state) {{
  const label = ITEMS[idx].label;
  votes[label] = (votes[label] === state) ? "" : state;
  const card = document.querySelector(`.card[data-idx="${{idx}}"]`);
  card.dataset.state = votes[label] || "";
  ["base", "keep", "maybe", "cut"].forEach(st => {{
    const btn = card.querySelector(`button[data-vote="${{st}}"]`);
    if (btn) btn.className = (votes[label] === st) ? `active-${{st}}` : "";
  }});
  saveState();
}}

function openModal(idx) {{
  document.querySelectorAll("main video").forEach(v => v.pause());
  activeIdx = (idx + ITEMS.length) % ITEMS.length;
  const it = ITEMS[activeIdx];
  const mv = document.getElementById("modal-video");
  mv.src = it.src;
  mv.play().catch(() => {{}});
  document.getElementById("modal-title").textContent = `[${{activeIdx + 1}}/${{ITEMS.length}}] ${{it.label}}` + (votes[it.label] ? ` (${{votes[it.label].toUpperCase()}})` : "");
  document.getElementById("modal").classList.add("open");
}}

function closeModal() {{
  const mv = document.getElementById("modal-video");
  mv.pause();
  mv.removeAttribute("src");
  document.getElementById("modal").classList.remove("open");
  activeIdx = -1;
}}

function stepModal(delta) {{ if (activeIdx >= 0) openModal(activeIdx + delta); }}
function setModalVote(state) {{ if (activeIdx >= 0) {{ setVote(activeIdx, state); openModal(activeIdx); }} }}

document.addEventListener("keydown", e => {{
  if (activeIdx < 0) return;
  if (e.target && e.target.tagName === "INPUT") return;
  if (e.key === "ArrowRight") {{ e.preventDefault(); stepModal(1); }}
  else if (e.key === "ArrowLeft") {{ e.preventDefault(); stepModal(-1); }}
  else if (e.key === "Escape") {{ e.preventDefault(); closeModal(); }}
  else if (e.key === " ") {{ e.preventDefault(); const v = document.getElementById("modal-video"); v.paused ? v.play() : v.pause(); }}
  else if (e.key === "0" || e.key === "b" || e.key === "B") setModalVote("base");
  else if (e.key === "1") setModalVote("keep");
  else if (e.key === "2") setModalVote("maybe");
  else if (e.key === "3") setModalVote("cut");
}});

document.getElementById("copy-btn").addEventListener("click", () => {{
  const lines = ITEMS.map(it => {{
    const st = (votes[it.label] || "unmarked").toUpperCase().padEnd(8);
    const fav = (steals[it.label] || "").trim();
    const tail = fav ? ` | STEAL: ${{fav}}` : (it.stealable && (votes[it.label] === "keep" || votes[it.label] === "maybe") ? ` | CANDIDATE PART: ${{it.stealable}}` : "");
    return `${{st}} ${{it.label}}${{tail}}`;
  }});
  navigator.clipboard.writeText(lines.join("\\n")).then(() => {{
    const b = document.getElementById("copy-btn");
    b.textContent = "Copied!";
    setTimeout(() => b.textContent = "Copy decisions + favorite parts", 1400);
  }});
}});

const groups = new Map();
ITEMS.forEach((it, idx) => {{
  const g = it.group || "Drafts";
  if (!groups.has(g)) groups.set(g, []);
  groups.get(g).push({{ ...it, idx }});
}});

const root = document.getElementById("root");
for (const [gName, list] of groups.entries()) {{
  const h2 = document.createElement("h2");
  h2.textContent = gName;
  root.appendChild(h2);
  const grid = document.createElement("div");
  grid.className = "grid";
  list.forEach(it => {{
    const state = votes[it.label] || "";
    const stealVal = steals[it.label] || "";
    const card = document.createElement("div");
    card.className = "card" + (it.wide ? " wide" : "");
    card.dataset.idx = it.idx;
    card.dataset.state = state;
    card.innerHTML = `
      <video src="${{it.src}}" controls preload="metadata" playsinline></video>
      <div class="meta">
        <div class="toprow">
          <div class="label"></div>
          ${{it.variance ? `<span class="varbadge">VAR ${{String(it.variance).padStart(2,'0')}}/10</span>` : ""}}
        </div>
        ${{it.note ? `<div class="note"></div>` : ""}}
        ${{it.stealable ? `<div class="steal-hint"></div>` : ""}}
        <input class="steal-input" type="text" placeholder="Favorite part to steal from this variant..." />
        <div class="actions">
          <button type="button" data-vote="base" class="${{state==='base'?'active-base':''}}" title="Pick as primary base structure">Base</button>
          <button type="button" data-vote="keep" class="${{state==='keep'?'active-keep':''}}">Keep</button>
          <button type="button" data-vote="maybe" class="${{state==='maybe'?'active-maybe':''}}">Maybe</button>
          <button type="button" data-vote="cut" class="${{state==='cut'?'active-cut':''}}">Cut</button>
          <button type="button" data-expand="1" title="Custom fullscreen (arrow keys work)">Full</button>
        </div>
      </div>`;
    card.querySelector(".label").textContent = it.label;
    if (it.note) card.querySelector(".note").textContent = it.note;
    if (it.stealable) card.querySelector(".steal-hint").textContent = "Stealable part: " + it.stealable;
    const inp = card.querySelector(".steal-input");
    inp.value = stealVal;
    inp.addEventListener("input", () => {{
      steals[it.label] = inp.value;
      saveState();
    }});
    ["base", "keep", "maybe", "cut"].forEach(s => {{
      card.querySelector(`button[data-vote="${{s}}"]`).addEventListener("click", () => setVote(it.idx, s));
    }});
    card.querySelector(`button[data-expand="1"]`).addEventListener("click", () => openModal(it.idx));
    grid.appendChild(card);
  }});
  root.appendChild(grid);
}}
renderCounts();
</script>
</body>
</html>
"""


def build_html(items: list[dict], title: str, out_path: str) -> str:
    out_dir = os.path.dirname(os.path.abspath(out_path))
    normalized = []
    for it in items:
        raw_path = it["path"]
        rel = os.path.relpath(os.path.abspath(raw_path), out_dir) if not raw_path.startswith(("http://", "https://")) else raw_path
        label = it.get("label") or os.path.splitext(os.path.basename(raw_path))[0]
        normalized.append({
            "group": it.get("group") or "Drafts",
            "label": label,
            "src": rel.replace(os.sep, "/"),
            "note": it.get("note", ""),
            "stealable": it.get("stealable", ""),
            "variance": int(it["variance"]) if it.get("variance") is not None else None,
            "wide": bool(it.get("wide", False)),
        })
    return TEMPLATE.format(
        title=html.escape(title),
        items_json=json.dumps(normalized),
        store_key=json.dumps(title),
    )


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Build an HTML review sheet for video drafts and 10-variant tournaments.")
    ap.add_argument("videos", nargs="*", help="MP4 files when not using --manifest")
    ap.add_argument("--manifest", help="JSON list of {group, label, path, note, stealable, variance, wide}")
    ap.add_argument("--title", default="Video Draft Review")
    ap.add_argument("--wide", action="store_true", help="Use 16:9 aspect ratio cards (default is 9:16)")
    ap.add_argument("--out", required=True, help="Output HTML path (give revised batches a new filename)")
    a = ap.parse_args(argv)

    if a.manifest:
        items = json.load(open(a.manifest))
    elif a.videos:
        items = [{"path": p, "wide": a.wide} for p in a.videos]
    else:
        raise SystemExit("Pass video files or --manifest.")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        f.write(build_html(items, a.title, a.out))
    print(f"Wrote {a.out} ({len(items)} videos)")


if __name__ == "__main__":
    main()
