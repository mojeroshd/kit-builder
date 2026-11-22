#!/usr/bin/env python3
"""FROZEN FORMAT — DocPage readability audit (iteration -06).

The owner's -05 verdict: documents start zooming from a very tiny
size, and before they reach full-screen and the viewer can read, the
shot cuts to the next. This tool is the tight red/green loop for that
symptom. For every DocPage shot it tabulates, from the SAME manifest
the render is built from (the layout engine feeds both, so the
manifest cannot disagree with the file):

  * start size — the document's on-screen size at the shot's first
    frame (doc box as % of frame width / height);
  * landing time — when the push-in reaches its final state: the
    layout-recorded zoom.land_s when present (format >= v1.6); for
    legacy manifests the zoom ran the baked spring over the WHOLE
    shot, so landing = the time the spring reaches 98% of travel
    (u98 of the normalized step response, solved numerically);
  * hold — shot duration minus landing, vs the required hold: the
    D6 reading time of the shot's own text (its caption), floored at
    global.min_hold_s — the -05 NumberCard final-value-hold formula
    applied to the DocPage's landed state. The narration cue's own
    reading time is printed for reference: a cue is spoken at
    ~2.5 words/s, so its reading time ~= the shot's whole duration,
    which is why the binding need is the D6 formula, not the cue's;
  * end size — the push-in end-state footprint (% of frame);
  * band draw — the highlight must DRAW ON over a recorded window
    (band element's draw span); a band with no draw window appears
    all at once as a full rectangle (the owner's second -05 verdict)
    and fails.

Floors come from limits.json gates (docpage_min_start_width_frac /
_height_frac, docpage_min_end_width_frac / _height_frac — a shot
passes a size floor on EITHER dimension, so a portrait page qualifies
by height); the defaults below are the v1.6 contract, so the tool
goes red on pre-v1.6 artifacts whose limits predate the gates.

Usage:
  python3 tools/docpage_readability.py --shotlist S.json \
      --manifest M.json --cues cue-timings.json \
      [--segments segments.json] [--limits src/limits.json]
Exit 1 (RED) when any in-scope DocPage shot violates; with
--segments, the verdict scope is the sampled shots (all rows print).
"""
import argparse
import json
import math
import sys
from pathlib import Path

DEFAULTS = {
    "docpage_min_start_width_frac": 0.55,
    "docpage_min_start_height_frac": 0.70,
    "docpage_min_end_width_frac": 0.85,
    "docpage_min_end_height_frac": 0.85,
    "docpage_band_min_draw_s": 0.6,
}


def words(text):
    return sum(1 for t in (text or "").split() if any(c.isalnum() for c in t))


def spring_progress(u):
    u = min(1.0, max(0.0, u))
    raw = 1.0 - (1.0 + 6.0 * u) * math.exp(-6.0 * u)
    return raw / (1.0 - 7.0 * math.exp(-6.0))


def u_for_progress(p):
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if spring_progress(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


U98 = u_for_progress(0.98)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--segments")
    ap.add_argument("--limits", default=str(Path(__file__).resolve().parent.parent / "src" / "limits.json"))
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    manifest = json.loads(Path(args.manifest).read_text())
    cues_doc = json.loads(Path(args.cues).read_text())
    cues = {s["id"]: s for s in cues_doc["spans"]}
    limits = json.loads(Path(args.limits).read_text())
    gates = {**DEFAULTS, **(limits.get("gates") or {})}
    glob = limits.get("global") or {}
    min_hold = glob.get("min_hold_s", 1.2)
    wps = glob.get("hold_words_per_second", 2.5)
    env = manifest["env"]
    W, H = env["width"], env["height"]
    man = {sh["shot_id"]: sh for sh in manifest["shots"]}

    sampled = None
    if args.segments:
        segs = json.loads(Path(args.segments).read_text())
        sampled = {sh["shot_id"] for seg in segs for sh in seg["shots"]}

    rows = []
    violations = []
    for shot in shotlist["shots"]:
        if shot["template"] != "DocPage":
            continue
        sid = shot["shot_id"]
        mshot = man.get(sid)
        if not mshot:
            violations.append(f"{sid}: missing from manifest")
            continue
        doc = next((e for e in mshot["elements"] if e["kind"] == "doc"), None)
        band = next((e for e in mshot["elements"] if e["kind"] == "band"), None)
        if not doc:
            violations.append(f"{sid}: no doc element in manifest")
            continue
        dur = shot["duration_s"]
        start_w = doc["bbox"]["w"] / W * 100
        start_h = doc["bbox"]["h"] / H * 100
        zoom = doc.get("zoom")
        z = zoom["z"] if zoom else 1.05  # legacy no-target drift
        end_w = start_w * z
        end_h = start_h * z
        if zoom and "land_s" in zoom:
            landing = zoom["land_s"]
            land_how = f"recorded land_s"
        elif zoom:
            landing = U98 * dur
            land_how = f"legacy full-shot spring (98% at {landing:.2f}s)"
        else:
            landing = dur
            land_how = "no zoom (drift only)"
        hold = dur - landing
        cap_text = (shot.get("props") or {}).get("caption", {}).get("text", "")
        need = max(min_hold, words(cap_text) / wps)
        nar = shot.get("narration") or {}
        cue_ids = nar.get("cue_ids") or ([nar["cue_id"]] if nar.get("cue_id") else [])
        cue_words = sum(words(cues[c]["text"]) for c in cue_ids if c in cues and cues[c].get("text"))
        cue_read = cue_words / wps
        if band is not None:
            draw = band.get("draw")
            if draw:
                draw_txt = f"draw {draw['from']:.2f}-{draw['to']:.2f}s (span {draw['to'] - draw['from']:.2f}s)"
                draw_bad = (draw["to"] - draw["from"]) < gates["docpage_band_min_draw_s"] - 1e-9
            else:
                draw_txt = "INSTANT full rectangle (no draw window)"
                draw_bad = True
            # Band end margins (format v2.0, flaw F1): where the
            # band's end rect sits against the safe frame, in px —
            # the owner's E6 complaint ("the highlight leaves the
            # frame") as a reported number per shot. Negative =
            # outside the safe frame = violation.
            if zoom:
                bb = band["bbox"]
                fx = doc["bbox"]["x"] + doc["bbox"]["w"] / 2
                fy = doc["bbox"]["y"] + doc["bbox"]["h"] / 2
                ex0 = zoom["cx"] + z * (bb["x"] - fx)
                ex1 = zoom["cx"] + z * (bb["x"] + bb["w"] - fx)
                ey0 = zoom["cy"] + z * (bb["y"] - fy)
                ey1 = zoom["cy"] + z * (bb["y"] + bb["h"] - fy)
                mx = glob.get("safe_margin_x_frac", 0.033) * W
                mt = glob.get("safe_margin_top_frac", 0.044) * H
                mb = glob.get("safe_margin_bottom_frac", 0.052) * H
                margins = (ex0 - mx, (W - mx) - ex1, ey0 - mt, (H - mb) - ey1)
                draw_txt += (f"; band end margins L{margins[0]:.0f} R{margins[1]:.0f} "
                             f"T{margins[2]:.0f} B{margins[3]:.0f}px")
                if min(margins) < -2:
                    draw_bad = True
                    draw_txt += " — BAND LEAVES THE SAFE FRAME"
        else:
            draw_txt = "no band (focus only)"
            draw_bad = False
        bad = []
        if start_w < gates["docpage_min_start_width_frac"] * 100 and start_h < gates["docpage_min_start_height_frac"] * 100:
            bad.append(f"START {start_w:.1f}%W/{start_h:.1f}%H below floor "
                       f"({gates['docpage_min_start_width_frac'] * 100:.0f}%W or {gates['docpage_min_start_height_frac'] * 100:.0f}%H)")
        if end_w < gates["docpage_min_end_width_frac"] * 100 and end_h < gates["docpage_min_end_height_frac"] * 100:
            bad.append(f"END {end_w:.1f}%W/{end_h:.1f}%H below floor "
                       f"({gates['docpage_min_end_width_frac'] * 100:.0f}%W or {gates['docpage_min_end_height_frac'] * 100:.0f}%H)")
        if hold < need - 1e-6:
            bad.append(f"HOLD {hold:.2f}s < required {need:.2f}s")
        if draw_bad:
            bad.append(f"BAND {draw_txt}")
        in_scope = sampled is None or sid in sampled
        rows.append((sid, "SAMPLED" if in_scope and sampled is not None else ("all" if sampled is None else "  full "),
                     dur, start_w, start_h, z, landing, hold, need, cue_read, end_w, end_h, draw_txt, bad))
        if in_scope:
            violations.extend(f"{sid}: {b}" for b in bad)

    print(f"{'shot':8s} {'scope':7s} {'dur':>5s} {'startW%':>7s} {'startH%':>7s} {'z':>4s} "
          f"{'land':>5s} {'hold':>5s} {'need':>5s} {'cueRead':>7s} {'endW%':>6s} {'endH%':>6s}  band")
    for (sid, scope, dur, sw, sh_, z, land, hold, need, cue_read, ew, eh, draw_txt, bad) in rows:
        print(f"{sid:8s} {scope:7s} {dur:5.2f} {sw:7.1f} {sh_:7.1f} {z:4.2f} "
              f"{land:5.2f} {hold:5.2f} {need:5.2f} {cue_read:7.2f} {ew:6.1f} {eh:6.1f}  {draw_txt}"
              + ("  <-- " + "; ".join(bad) if bad else ""))
    if violations:
        print(f"\nDOCPAGE READABILITY FAIL ({len(violations)}) — the owner's -05 symptom, measured:")
        for v in violations:
            print(f"  - {v}")
        return 1
    print("\nDOCPAGE READABILITY PASS: every in-scope DocPage shot starts readable, "
          "lands early, holds for its reading time, and its band draws on")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
