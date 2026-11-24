#!/usr/bin/env python3
"""FROZEN FORMAT — negative tests for the library v2.3 fix round
(2026-11-24; the three template escapes E8's cold reviews caught).

  L1  EndCard kicker: layout prices letterSpacing 6*s into the
      kicker's box, but the v2.2 renderer applied a hardcoded
      6 px — at the 960x540 sample scale the rendered "NEXT" ran
      wider than its box and overflow:hidden cut the T to a tick
      (E8_66). The kicker element must CARRY the letterSpacing
      layout priced (the CreditEl precedent, 2026-11-23), at any
      render scale.
      BAD  v2.2: the element carries no letterSpacing -> FAIL
      GOOD v2.3: letterSpacing == 6*s at 540 and 1080 -> PASS

  L2  NumberCard count formatting: the v2.2 renderer formatted
      counts with Math.round + toLocaleString, so a card whose
      declared text is "$64.5M" HELD "$65M" (E8_09); the layout
      anchored-path check used the same rounding, so an anchored
      decimal card could not even be laid out. The formatter
      must be ONE shared function in src/layout.mjs that derives
      its decimals from the declared text, both layout paths
      must round-trip the declared text exactly, and a declared
      text the formatter cannot reproduce (non-canonical
      grouping) must fail closed at layout.
      BAD  v2.2: no shared formatter; anchored decimal throws;
           "$1000000" count passes silently -> FAIL
      GOOD v2.3: all of the above invert -> PASS

  L3  LineChart callouts: the v2.2 placement put a callout box
      exactly valueH + 10 px above its point, while the
      travelling-dot ring drawn on the final point has radius
      10 — zero clearance, so E8_35's "95" sat inside the ring.
      Every callout must clear its point's marker disc (r=5.5;
      the final point's ring r=10) by >= 4 px and stay inside
      the plot.
      BAD  v2.2: "95" clearance is 0 -> FAIL
      GOOD v2.3: every callout clears by >= 4 px -> PASS

Usage: python3 tools/v23_negative_tests.py
Exit 0 when every expectation holds.
"""
import copy
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent
SRC = LIB / "src"
MANIFEST = HERE / "build_manifest.mjs"
GOLDENS = LIB / "goldens" / "golden-props.json"

MEASURE_MJS = """
import { measureText } from %s;
const [text, fontKey, size, ls] = process.argv.slice(2);
console.log(JSON.stringify(measureText(text, fontKey, Number(size), Number(ls))));
"""

FORMAT_MJS = """
import { formatCountValue, countDecimals } from %s;
const out = {
  f_64_5: formatCountValue(64.5, countDecimals('64.5')),
  f_1000000: formatCountValue(1000000, countDecimals('1,000,000')),
  f_32_26: formatCountValue(32.26, countDecimals('64.5')),
  f_0: formatCountValue(0, countDecimals('0')),
};
console.log(JSON.stringify(out));
"""


def run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    goldens = json.loads(GOLDENS.read_text())
    by_template = {s["template"]: s for s in goldens["shots"]}

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        layout_url = json.dumps((SRC / "layout.mjs").as_uri())

        def build_manifest(shots, w=1920, h=1080):
            sl = td / "shotlist.json"
            sl.write_text(json.dumps({"shots": shots}))
            out = td / "manifest.json"
            r = run(["node", str(MANIFEST), str(sl), str(out),
                     str(w), str(h), "30"])
            if r.returncode != 0:
                return None, (r.stderr or r.stdout).strip()
            return json.loads(out.read_text()), ""

        def elements(manifest, shot_id):
            for sh in manifest["shots"]:
                if sh["shot_id"] == shot_id:
                    return sh["elements"]
            return []

        # ---------------- L1: EndCard kicker letterSpacing ------------
        endcard = by_template["EndCard"]
        for (w, h) in ((960, 540), (1920, 1080)):
            s = h / 1080
            man, err = build_manifest([endcard], w, h)
            expect(f"L1 EndCard manifest builds at {w}x{h}", man is not None, err)
            if man is None:
                continue
            kick = [e for e in elements(man, endcard["shot_id"])
                    if e.get("role") == "kicker"]
            expect(f"L1 kicker element exists at {w}x{h}", len(kick) == 1)
            if not kick:
                continue
            k = kick[0]
            ls = k.get("letterSpacing")
            expect(f"L1 kicker carries letterSpacing == 6*s at {w}x{h}",
                   ls is not None and abs(ls - 6 * s) < 0.011,
                   f"letterSpacing={ls!r}, want {6 * s}")
            if ls is not None:
                helper = td / "measure.mjs"
                helper.write_text(MEASURE_MJS % layout_url)
                r = run(["node", str(helper), k["text"], k["fontKey"],
                         str(k["fontSize"]), str(ls)])
                extent = json.loads(r.stdout.strip()) if r.returncode == 0 else None
                expect(f"L1 priced glyph extent fits the kicker box at {w}x{h}",
                       extent is not None and extent <= k["bbox"]["w"] + 0.51,
                       f"extent={extent}, box w={k['bbox']['w']}")

        # ---------------- L2: shared count formatter ------------------
        helper = td / "format.mjs"
        helper.write_text(FORMAT_MJS % layout_url)
        r = run(["node", str(helper)])
        fmt = None
        if r.returncode == 0:
            try:
                fmt = json.loads(r.stdout.strip())
            except json.JSONDecodeError:
                fmt = None
        expect("L2 layout.mjs exports one shared count formatter "
               "(formatCountValue/countDecimals)",
               fmt is not None,
               "no shared formatter — the renderer formats alone (the E8_09 class)")
        if fmt is not None:
            expect("L2 formatter keeps the declared decimal ($64.5M)",
                   fmt["f_64_5"] == "64.5", json.dumps(fmt))
            expect("L2 formatter keeps the declared grouping ($1,000,000)",
                   fmt["f_1000000"] == "1,000,000", json.dumps(fmt))
            expect("L2 formatter rounds intermediates at the declared precision",
                   fmt["f_32_26"] == "32.3", json.dumps(fmt))
            expect("L2 formatter renders zero plainly",
                   fmt["f_0"] == "0", json.dumps(fmt))

        base_card = by_template["NumberCard"]

        def card_with(value):
            shot = copy.deepcopy(base_card)
            shot["props"]["value"] = value
            return shot

        # Case A: free decimal count (the E8_09 shape) must lay out.
        man, err = build_manifest([card_with(
            {"text": "$64.5M", "count": True, "reveal": [0.4, 2.2], "out": 5.8})])
        expect("L2 free decimal count ($64.5M) lays out", man is not None, err)

        # Case B: anchored decimal count must lay out (v2.2 throws:
        # its own check formats the last anchor with Math.round).
        man, err = build_manifest([card_with(
            {"text": "$64.5M",
             "anchors": [{"at": 0.4, "value": 0}, {"at": 2.4, "value": 64.5}],
             "out": 5.8})])
        expect("L2 anchored decimal count ($64.5M) lays out", man is not None, err)

        # Case C: a declared text the formatter cannot reproduce
        # (grouping the counter would rewrite) must fail closed.
        man, err = build_manifest([card_with(
            {"text": "$1000000", "count": True, "reveal": [0.4, 2.2], "out": 5.8})])
        expect("L2 non-canonical grouping ($1000000) fails closed at layout",
               man is None and "1000000" in err or (man is None and err != ""),
               f"manifest built={man is not None}, err={err!r}")

        # Case D: every counting card in the golden props round-trips.
        man, err = build_manifest([base_card])
        expect("L2 golden NumberCard lays out", man is not None, err)

        # ---------------- L3: LineChart callout clearance -------------
        def check_linechart(name, points):
            shot = copy.deepcopy(by_template["LineChart"])
            shot["props"]["chart"]["points"] = points
            man, err = build_manifest([shot])
            expect(f"L3 {name}: manifest builds", man is not None, err)
            if man is None:
                return
            els = elements(man, shot["shot_id"])
            chart = [e for e in els if e.get("kind") == "chart"]
            expect(f"L3 {name}: chart element exists", len(chart) == 1)
            if not chart:
                return
            plot = chart[0]["bbox"]
            geo = chart[0]["geometry"]
            line = geo["line"]
            by_text = {c["text"]: c for c in geo["callouts"]}
            for i, p in enumerate(points):
                vt = p.get("valueText")
                if vt is None:
                    continue
                c = by_text.get(vt)
                expect(f"L3 {name}: callout for {vt} exists", c is not None)
                if c is None:
                    continue
                px, py = line[i]
                radius = 10 if i == len(points) - 1 else 5.5
                dx = max(c["x"] - px, 0, px - (c["x"] + c["w"]))
                dy = max(c["y"] - py, 0, py - (c["y"] + c["h"]))
                clearance = math.hypot(dx, dy) - radius
                expect(f"L3 {name}: callout {vt} clears its marker disc",
                       clearance >= 4 - 0.51,
                       f"clearance={clearance:.2f}px (point {px},{py}; "
                       f"box {c['x']},{c['y']} {c['w']}x{c['h']}; r={radius})")
                inside = (c["x"] >= plot["x"] - 0.51 and c["y"] >= plot["y"] - 0.51
                          and c["x"] + c["w"] <= plot["x"] + plot["w"] + 0.51
                          and c["y"] + c["h"] <= plot["y"] + plot["h"] + 0.51)
                expect(f"L3 {name}: callout {vt} stays inside the plot",
                       inside, f"box {c['x']},{c['y']} {c['w']}x{c['h']}; plot {plot}")

        # The E8_35 series (first / peak / last callouts).
        check_linechart("E8_35 series", [
            {"label": "DEC", "value": 110, "valueText": "110"},
            {"label": "MID-JAN", "value": 125},
            {"label": "MAR 5", "value": 126, "valueText": "126"},
            {"label": "MAR 20", "value": 95, "valueText": "95"},
        ])
        # Extreme ends: first point is the max, last point the min.
        check_linechart("extreme ends", [
            {"label": "JAN", "value": 150, "valueText": "150"},
            {"label": "FEB", "value": 90},
            {"label": "MAR", "value": 40, "valueText": "40"},
        ])

    print()
    if fails:
        print(f"v23_negative_tests: {len(fails)} expectation(s) FAILED")
        return 1
    print("v23_negative_tests: all expectations PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
