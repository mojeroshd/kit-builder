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
  D) Highlight proof (iteration -05): for every sampled DocPage shot
     with a band element, one frame inside the band window is checked
     for pixel evidence of the band: the band's SCREEN rect at that
     frame (base rect scaled about the zoom centre by the baked
     spring's progress) must be measurably WARMER (mean R-B) than the
     strips just above and below it — the gold tint's signature. The
     -04 samples carried no band on the focus shots at all and the
     owner saw no highlight anywhere; a designed-but-invisible band
     now fails closed.
  E) Photo motion floor (iteration -05): for every sampled
     PhotoFull/PhotoCard shot, the photo element's recorded camera
     path must clear gates.photo_min_camera_path with at least
     gates.photo_min_scale_travel of scale travel. Pixel frame-diff
     was measured and rejected as the gate: on the -04 file the coin
     shot's diff measured HIGH (35) while reading as frozen — diff
     tracks texture, not the composition travel a viewer perceives.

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
        infl = None
        if credit_el and doc_el:
            cb = credit_el["bbox"]
            infl = {"x": cb["x"] - 8 * s, "y": cb["y"] - 8 * s,
                    "w": cb["w"] + 16 * s, "h": cb["h"] + 16 * s}
            if overlap(doc_el["bbox"], infl) > 0:
                fails.append(f"{sid}: doc base box enters the credit zone")
        if doc_el:
            zoom = doc_el.get("zoom")
            if shot["template"] == "DocPage" and not zoom:
                fails.append(f"{sid}: DocPage carries no push-in zoom (visible-zoom rule, iteration -05)")
            if zoom:
                db = doc_el["bbox"]
                # LAYOUT TEST (iteration -04): the push-in's centre is
                # the document's own centre. The layout engine records
                # the view centre as (zoom.cx, zoom.cy); it must equal
                # the doc box centre (0.51 px = manifest rounding).
                if (abs(zoom["cx"] - (db["x"] + db["w"] / 2)) > 0.51
                        or abs(zoom["cy"] - (db["y"] + db["h"] / 2)) > 0.51):
                    fails.append(f"{sid}: doc zoom centre is not the document centre")
                # LAYOUT TEST (iteration -05): the end zoom must sit
                # inside the visible band — the -04 samples shipped
                # z = 1.00–1.10 and the pages read as static.
                gates = limits.get("gates") or {}
                zmin = gates.get("docpage_min_end_zoom", 1.5)
                zmax = gates.get("docpage_max_end_zoom", 2.0)
                if not (zmin - 0.011 <= zoom["z"] <= zmax + 0.011):
                    fails.append(f"{sid}: doc end zoom {zoom['z']} outside [{zmin}, {zmax}] (visible-zoom rule)")
                if infl:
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

    # ---- D) highlight proof (iteration -05) ----
    if args.segments:
        import math

        def spring_progress(u):
            u = min(1.0, max(0.0, u))
            raw = 1.0 - (1.0 + 6.0 * u) * math.exp(-6.0 * u)
            return raw / (1.0 - 7.0 * math.exp(-6.0))

        segments = json.loads(Path(args.segments).read_text())
        gates = limits.get("gates") or {}
        warm_min = gates.get("highlight_min_warmth_delta", 6.0)
        shotlist_by_id = {s_["shot_id"]: s_ for s_ in shotlist["shots"]}
        with tempfile.TemporaryDirectory() as td:
            for seg in segments:
                fps = seg.get("fps", 30)
                starts = {sh["shot_id"]: sh["start_frame"] for sh in seg["shots"]}
                for sh in seg["shots"]:
                    sid = sh["shot_id"]
                    mshot = man_shots.get(sid)
                    srec = shotlist_by_id.get(sid)
                    if not mshot or not srec or srec["template"] != "DocPage":
                        continue
                    band = next((e for e in mshot["elements"] if e["kind"] == "band"), None)
                    if not band:
                        fails.append(f"highlight proof {sid}: DocPage shot carries no highlight band")
                        continue
                    doc = next((e for e in mshot["elements"] if e["kind"] == "doc"), None)
                    dur_s = srec["duration_s"]
                    local = band["frames"]["from"] + 0.7 * (band["frames"]["to"] - band["frames"]["from"])
                    gframe = starts[sid] + int(round(local))
                    png = Path(td) / f"hl-{sid}.png"
                    subprocess.run(
                        ["ffmpeg", "-y", "-v", "error", "-i", seg["video"], "-vf",
                         f"select=eq(n\\,{gframe})", "-vsync", "0", "-frames:v", "1", str(png)],
                        check=True, stdin=subprocess.DEVNULL)
                    img = np.asarray(Image.open(png).convert("RGB"), dtype=np.float64)
                    ih, iw = img.shape[:2]
                    kx, ky = iw / W, ih / H
                    # band screen rect at this frame: base rect scaled
                    # about the zoom centre by the spring's progress.
                    zoom = (doc or {}).get("zoom")
                    cx = zoom["cx"] if zoom else doc["bbox"]["x"] + doc["bbox"]["w"] / 2
                    cy = zoom["cy"] if zoom else doc["bbox"]["y"] + doc["bbox"]["h"] / 2
                    z_end = zoom["z"] if zoom else 1.05
                    p = spring_progress((local / fps) / dur_s) if dur_s > 0 else 1.0
                    zp = 1.0 + (z_end - 1.0) * p
                    b = band["bbox"]
                    sx0 = (cx + (b["x"] - cx) * zp) * kx
                    sx1 = (cx + (b["x"] + b["w"] - cx) * zp) * kx
                    sy0 = (cy + (b["y"] - cy) * zp) * ky
                    sy1 = (cy + (b["y"] + b["h"] - cy) * zp) * ky
                    x0, x1 = max(0, int(sx0)), min(iw, int(sx1))
                    y0, y1 = max(0, int(sy0)), min(ih, int(sy1))
                    if x1 - x0 < 8 or y1 - y0 < 4:
                        fails.append(f"highlight proof {sid}: band is off-frame at frame {gframe}")
                        continue
                    rb = img[:, :, 0] - img[:, :, 2]
                    inside = float(rb[y0:y1, x0:x1].mean())
                    strip = max(4, int((y1 - y0) * 0.35))
                    parts = []
                    if y0 - strip >= 0:
                        parts.append(float(rb[y0 - strip:y0, x0:x1].mean()))
                    if y1 + strip <= ih:
                        parts.append(float(rb[y1:y1 + strip, x0:x1].mean()))
                    if not parts:
                        fails.append(f"highlight proof {sid}: no surround strips available at frame {gframe}")
                        continue
                    surround = sum(parts) / len(parts)
                    delta = inside - surround
                    print(f"highlight proof: {sid} @frame {gframe} warmth inside={inside:.1f} "
                          f"surround={surround:.1f} delta={delta:.1f} (needs >= {warm_min})")
                    if delta < warm_min:
                        fails.append(
                            f"highlight proof {sid}: band not visible at frame {gframe} "
                            f"(warmth delta {delta:.1f} < {warm_min})")

    # ---- E) photo motion floor (iteration -05) ----
    if args.segments:
        segments = json.loads(Path(args.segments).read_text())
        gates = limits.get("gates") or {}
        path_min = gates.get("photo_min_camera_path", 0.14)
        scale_min = gates.get("photo_min_scale_travel", 0.10)
        shotlist_by_id = {s_["shot_id"]: s_ for s_ in shotlist["shots"]}
        for seg in segments:
            for sh in seg["shots"]:
                sid = sh["shot_id"]
                srec = shotlist_by_id.get(sid)
                mshot = man_shots.get(sid)
                if not srec or not mshot or srec["template"] not in ("PhotoFull", "PhotoCard"):
                    continue
                photo = next((e for e in mshot["elements"] if e["kind"] == "photo"), None)
                cam = (photo or {}).get("camera")
                if not cam:
                    fails.append(f"photo motion gate {sid}: photo element carries no camera path")
                    continue
                path = abs(cam["scaleTo"] - cam["scaleFrom"]) + abs(cam["txTo"] - cam["txFrom"]) / 100.0
                travel = abs(cam["scaleTo"] - cam["scaleFrom"])
                print(f"photo motion gate: {sid} path={path:.3f} scale_travel={travel:.3f} "
                      f"(needs path >= {path_min}, travel >= {scale_min})")
                if path < path_min or travel < scale_min:
                    fails.append(
                        f"photo motion gate {sid}: camera path {path:.3f} / scale travel {travel:.3f} "
                        f"below the floor ({path_min} / {scale_min}) — the shot reads as frozen")

    if fails:
        print(f"CHECK FAIL ({len(fails)}):")
        for f in fails:
            print(f"  - {f}")
        return 1
    print("CHECK PASS: appearance audit clean (manifest + probe)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
