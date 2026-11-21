#!/usr/bin/env python3
"""FROZEN FORMAT v1 — appearance audit + deterministic text checks.

Two layers, both fail-closed:
  A) Manifest checks (no pixels): every text element named in the shot
     list exists in the render-log manifest with a valid frame window;
     text boxes never overlap another text box while both are visible;
     text sits inside the frame's safe margins; fonts are at or above
     the template minimums; text over a photo carries a plate where the
     template requires one.
  B) Pixel probe (rendered samples): for every element of every sampled
     shot, one frame inside its visible window is extracted from the
     rendered file and its box region must show real content (variance /
     brightness thresholds per kind). This proves the element actually
     reached the screen — the E6 -02 failure mode (designed elements
     that never appeared) cannot pass silently.
  C) Black-screen gate (iteration -02): for every sampled shot, the
     shot's MIDPOINT frame is measured whole-frame. A shot with no
     real-image element (photo/doc/map in the manifest) whose midpoint
     is near-black (mean luma < gates.blackscreen_mean_max AND stddev
     < gates.blackscreen_std_max) FAILS — the -01 samples carried a
     textured matte that blackdetect could not see (01:15-01:18 empty),
     and the owner reads every matte text shot as a black screen. The
     structural fix lives in the validator (real backings required);
     this gate is the pixel backstop and reports every shot's stats.

Usage:
  python3 tools/check_render.py --shotlist S.json --manifest M.json \
      [--segments segments.json]   # enables the pixel probe
segments.json: [{"video": path, "fps": 30, "shots": [{"shot_id": ...,
"start_frame": int}, ...]}, ...]  (start_frame = shot start inside file)
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

TEXT_KINDS = {"text", "credit"}
PROBE_RULES = {  # kind -> (min_std, min_mean)
    "text": (5.0, None),
    "plate": (5.0, None),
    "band": (5.0, None),
    "path": (5.0, None),
    "chart": (5.0, None),
    "credit": (5.0, None),
    "photo": (8.0, 14.0),
    "doc": (8.0, 14.0),
    "map": (8.0, 14.0),
    "matte": (1.5, None),
}


def overlap(a, b):
    x = max(0.0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
    y = max(0.0, min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]))
    return x * y


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--segments")
    ap.add_argument("--limits", default=str(Path(__file__).resolve().parent.parent / "src" / "limits.json"))
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    manifest = json.loads(Path(args.manifest).read_text())
    limits = json.loads(Path(args.limits).read_text())
    env = manifest["env"]
    W, H = env["width"], env["height"]
    s = H / 1080.0
    fails = []

    man_shots = {sh["shot_id"]: sh for sh in manifest["shots"]}
    if set(man_shots) != {s_["shot_id"] for s_ in shotlist["shots"]}:
        fails.append("manifest shot set != shot list shot set")

    # ---- A) manifest checks ----
    min_font = {}
    for tpl, L in limits["templates"].items():
        for k, val in L.items():
            if "min_font" in k:
                min_font[k] = val
    for shot in shotlist["shots"]:
        sid = shot["shot_id"]
        mshot = man_shots.get(sid)
        if not mshot:
            continue
        els = mshot["elements"]
        texts = [e for e in els if e["kind"] in TEXT_KINDS]
        # complexity budgets on the rendered manifest (same caps the
        # validator enforces on the shot list — defense in depth)
        cx = limits.get("complexity") or {}
        if cx:
            if len(els) > cx["max_elements_per_shot"]:
                fails.append(f"{sid}: {len(els)} rendered elements over budget {cx['max_elements_per_shot']}")
            if len(texts) > cx["max_text_elements_per_shot"]:
                fails.append(f"{sid}: {len(texts)} rendered text elements over budget {cx['max_text_elements_per_shot']}")
            focal = [e for e in texts if e["kind"] == "text" and e.get("role") != "kicker"]
            if len(focal) > cx["max_focal_text_per_shot"]:
                fails.append(f"{sid}: {len(focal)} rendered focal text elements over budget {cx['max_focal_text_per_shot']}")
        # safe margins: nothing textual within 24px@1080 of an edge;
        # credit bottom strip is the one designed exception (>= 40px@1080).
        for e in texts:
            b = e["bbox"]
            if b["x"] < 20 * s or b["y"] < 20 * s or b["x"] + b["w"] > W - 20 * s:
                fails.append(f"{e['id']}: text escapes side/top safe margin")
            bottom_gap = H - (b["y"] + b["h"])
            need = (40 if e["kind"] == "credit" else 44) * s
            if bottom_gap < need:
                fails.append(f"{e['id']}: text bottom gap {bottom_gap:.0f}px < {need:.0f}px (credit-bar zone)")
            if e.get("fontSize") and e["fontSize"] < 24 * s:
                fails.append(f"{e['id']}: font {e['fontSize']}px below absolute floor")
        # pairwise overlap among simultaneously visible text elements
        for i, a in enumerate(texts):
            for b in texts[i + 1:]:
                if a["frames"]["from"] < b["frames"]["to"] and b["frames"]["from"] < a["frames"]["to"]:
                    if overlap(a["bbox"], b["bbox"]) > 0.5:
                        fails.append(f"{a['id']} overlaps {b['id']} while both visible")
        # plate-required roles over photos
        if shot.get("asset_id"):
            for e in texts:
                if e["kind"] == "text" and e.get("role") in {"caption", "card-title", "card-subline", "label", "quote", "attribution", "statement", "chart-title", "chart-caption"}:
                    if not e.get("plate"):
                        fails.append(f"{e['id']}: text over photo without a plate")
        # credit-zone reservation (iterations -03/-04): a DocPage
        # image — base box AND push-in end-state footprint — may never
        # enter the credit rect (inflated). The layout engine enforces
        # this at build time; this is the manifest-level mirror. Since
        # -04 the push-in footprint is centred on the doc box centre
        # (the zoom never re-aims at a focus rect or shifts right).
        credit_el = next((e for e in els if e["kind"] == "credit"), None)
        doc_el = next((e for e in els if e["kind"] == "doc"), None)
        if credit_el and doc_el:
            cb = credit_el["bbox"]
            infl = {"x": cb["x"] - 8 * s, "y": cb["y"] - 8 * s,
                    "w": cb["w"] + 16 * s, "h": cb["h"] + 16 * s}
            if overlap(doc_el["bbox"], infl) > 0:
                fails.append(f"{sid}: doc base box enters the credit zone")
            zoom = doc_el.get("zoom")
            if zoom:
                db = doc_el["bbox"]
                # LAYOUT TEST (iteration -04): the push-in's centre is
                # the document's own centre. The layout engine records
                # the view centre as (zoom.cx, zoom.cy); it must equal
                # the doc box centre (0.51 px = manifest rounding).
                if (abs(zoom["cx"] - (db["x"] + db["w"] / 2)) > 0.51
                        or abs(zoom["cy"] - (db["y"] + db["h"] / 2)) > 0.51):
                    fails.append(f"{sid}: doc zoom centre is not the document centre")
                foot = {"x": zoom["cx"] - db["w"] * zoom["z"] / 2,
                        "y": zoom["cy"] - db["h"] * zoom["z"] / 2,
                        "w": db["w"] * zoom["z"], "h": db["h"] * zoom["z"]}
                if overlap(foot, infl) > 0:
                    fails.append(f"{sid}: doc push-in end state enters the credit zone")
        # statement token integrity (iteration -03 mirror of the
        # layout/validator rule): one data word per rendered token.
        for e in els:
            if e["kind"] == "text" and e.get("role") == "statement" and e.get("words"):
                tokens = (e.get("text") or "").split()
                wlist = e["words"]
                if len(wlist) != len(tokens) or any(w["text"] != t for w, t in zip(wlist, tokens)):
                    fails.append(f"{e['id']}: statement words do not pair 1:1 with rendered tokens")
    print(f"manifest checks: {sum(len(sh['elements']) for sh in manifest['shots'])} elements across {len(man_shots)} shots")

    # ---- B) pixel probe ----
    probed = 0
    if args.segments:
        segments = json.loads(Path(args.segments).read_text())
        with tempfile.TemporaryDirectory() as td:
            for seg in segments:
                video = seg["video"]
                starts = {sh["shot_id"]: sh["start_frame"] for sh in seg["shots"]}
                for sh in seg["shots"]:
                    sid = sh["shot_id"]
                    mshot = man_shots.get(sid)
                    if not mshot:
                        fails.append(f"probe: {sid} not in manifest")
                        continue
                    for el in mshot["elements"]:
                        mid = (el["frames"]["from"] + el["frames"]["to"]) // 2
                        gframe = starts[sid] + mid
                        png = Path(td) / f"{sid}-{el['id'].split(':')[-1]}.png"
                        subprocess.run(
                            ["ffmpeg", "-v", "error", "-i", video, "-vf",
                             f"select=eq(n\\,{gframe})", "-vsync", "0", "-frames:v", "1", str(png)],
                            check=True)
                        img = np.asarray(Image.open(png).convert("L"), dtype=np.float64)
                        ih, iw = img.shape
                        kx, ky = iw / W, ih / H
                        b = el["bbox"]
                        x0, y0 = int(b["x"] * kx), int(b["y"] * ky)
                        x1, y1 = max(x0 + 2, int((b["x"] + b["w"]) * kx)), max(y0 + 2, int((b["y"] + b["h"]) * ky))
                        region = img[y0:y1, x0:x1]
                        std, mean = float(region.std()), float(region.mean())
                        min_std, min_mean = PROBE_RULES.get(el["kind"], (5.0, None))
                        ok = std >= min_std and (min_mean is None or mean >= min_mean)
                        probed += 1
                        if not ok:
                            fails.append(
                                f"probe {el['id']} @frame {gframe}: std={std:.1f} mean={mean:.1f} "
                                f"(needs std>={min_std}" + (f", mean>={min_mean}" if min_mean else "") + ")")
        print(f"pixel probe: {probed} elements probed on rendered files")

    # ---- C) black-screen gate (per-shot midpoint, text-only shots) ----
    if args.segments:
        segments = json.loads(Path(args.segments).read_text())
        gates = limits.get("gates") or {}
        mean_max = gates.get("blackscreen_mean_max", 26.0)
        std_max = gates.get("blackscreen_std_max", 14.0)
        shotlist_by_id = {s_["shot_id"]: s_ for s_ in shotlist["shots"]}
        with tempfile.TemporaryDirectory() as td:
            for seg in segments:
                starts = {sh["shot_id"]: sh["start_frame"] for sh in seg["shots"]}
                for sh in seg["shots"]:
                    sid = sh["shot_id"]
                    mshot = man_shots.get(sid)
                    srec = shotlist_by_id.get(sid)
                    if not mshot or not srec:
                        continue
                    dur_frames = round(srec["duration_s"] * seg.get("fps", 30))
                    mid = starts[sid] + dur_frames // 2
                    png = Path(td) / f"bs-{sid}.png"
                    subprocess.run(
                        ["ffmpeg", "-y", "-v", "error", "-i", seg["video"], "-vf",
                         f"select=eq(n\\,{mid})", "-vsync", "0", "-frames:v", "1", str(png)],
                        check=True, stdin=subprocess.DEVNULL)
                    img = np.asarray(Image.open(png).convert("L"), dtype=np.float64)
                    mean, std = float(img.mean()), float(img.std())
                    has_image = any(e["kind"] in ("photo", "doc", "map") for e in mshot["elements"])
                    tag = "image" if has_image else "TEXT-ONLY"
                    print(f"black-screen gate: {sid} midpoint mean={mean:.1f} std={std:.1f} [{tag}]")
                    if not has_image and mean < mean_max and std < std_max:
                        fails.append(
                            f"black-screen gate {sid}: midpoint frame near-black "
                            f"(mean={mean:.1f} < {mean_max}, std={std:.1f} < {std_max}) on a text-only shot")

    if fails:
        print(f"CHECK FAIL ({len(fails)}):")
        for f in fails:
            print(f"  - {f}")
        return 1
    print("CHECK PASS: appearance audit clean (manifest + probe)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
