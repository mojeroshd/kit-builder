#!/usr/bin/env python3
"""FROZEN FORMAT v1 — per-shot contact sheets for human/multimodal review.

For every shot in the given segments, extracts frames at 10% / 50% / 90%
of the shot from the rendered file and lays them beside the shot's spec
(template, asset, every text) so a reviewer can answer one question per
row: does the rendered frame match the spec?

Usage: python3 tools/contact_sheets.py --shotlist S.json \
    --segments segments.json --out DIR [--per-sheet 4]
segments.json format: see tools/check_render.py.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

FRAME_W = 480
FRAME_H = 270
SPEC_W = 430
ROW_H = FRAME_H + 8


def extract(video: str, frame_no: int, dest: Path):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"select=eq(n\\,{frame_no})",
         "-vsync", "0", "-frames:v", "1", str(dest)],
        check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--segments", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-sheet", type=int, default=4)
    args = ap.parse_args()

    shotlist = {s["shot_id"]: s for s in json.loads(Path(args.shotlist).read_text())["shots"]}
    segments = json.loads(Path(args.segments).read_text())
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []  # (video, start_frame, shot)
    for seg in segments:
        starts = {sh["shot_id"]: sh["start_frame"] for sh in seg["shots"]}
        fps = seg.get("fps", 30)
        for sh in seg["shots"]:
            shot = shotlist[sh["shot_id"]]
            rows.append((seg["video"], starts[sh["shot_id"]], fps, shot))

    with tempfile.TemporaryDirectory() as td:
        sheet_idx = 0
        for base in range(0, len(rows), args.per_sheet):
            chunk = rows[base:base + args.per_sheet]
            sheet = Image.new("RGB", (SPEC_W + 3 * FRAME_W + 16, ROW_H * len(chunk) + 8), (24, 24, 24))
            draw = ImageDraw.Draw(sheet)
            for r, (video, start_frame, fps, shot) in enumerate(chunk):
                y = 4 + r * ROW_H
                dur_frames = round(shot["duration_s"] * fps)
                for c, frac in enumerate((0.1, 0.5, 0.9)):
                    fn = start_frame + min(dur_frames - 1, max(0, int(dur_frames * frac)))
                    png = Path(td) / f"f{base + r}-{c}.png"
                    extract(video, fn, png)
                    im = Image.open(png).convert("RGB").resize((FRAME_W, FRAME_H))
                    sheet.paste(im, (SPEC_W + 8 + c * (FRAME_W + 4), y))
                texts = []
                props = shot.get("props") or {}
                for key in ("caption", "card", "label", "value", "quote", "attribution", "statement"):
                    p = props.get(key)
                    if isinstance(p, dict):
                        if p.get("text"):
                            texts.append(f"{key}: {p['text']}")
                        if p.get("title"):
                            texts.append(f"{key}.title: {p['title']}")
                        if p.get("subline"):
                            texts.append(f"{key}.subline: {p['subline']}")
                spec = [f"{shot['shot_id']}  {shot['template']}  {shot['duration_s']:.1f}s",
                        f"asset: {shot.get('asset_id') or '—'}",
                        f"credit: {shot.get('credit') or '—'}"] + texts
                ty = y + 4
                for line in spec:
                    draw.text((8, ty), line[:64], fill=(230, 225, 210))
                    ty += 15
            dest = out / f"sheet-{sheet_idx:02d}.jpg"
            sheet.save(dest, quality=88)
            print(f"wrote {dest} ({len(chunk)} shots)")
            sheet_idx += 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
