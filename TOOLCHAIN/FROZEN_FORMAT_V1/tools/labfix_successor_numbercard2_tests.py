#!/usr/bin/env python3
"""Lab template-fix (R8-F4 root fix, DECISIONS 2026-12-04) —
NumberCard2 successor tests.

The successor's contract:
  * a counting card (value.count or value.anchors) is fitted
    to the count's WIDEST ENUMERATED string — the same
    enumeration the R8-F4 gate runs — so every string the
    count can ever draw fits the value element's box, and
    with it the plate, BY CONSTRUCTION;
  * the four E14 figures whose counts the frozen NumberCard
    refused (design amendment 15: $62,315,400 / $41,340,181 /
    $155,931,002 / $107,571,230) animate under NumberCard2,
    as free counts and as anchored counts;
  * the same cards under the original NumberCard keep the
    original's behaviour exactly: the ones whose widest
    intermediate outgrows the final-string plate are refused
    by the R8-F4 gate (the original is untouched);
  * a count whose widest enumerated string cannot fit the
    max width even at the minimum font fails closed at
    design time — no manifest, no static fallback;
  * a static (non-counting) NumberCard2 card lays out
    identically to the same card under NumberCard.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = Path(__file__).resolve().parent.parent

fails = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


def manifest(doc):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps(doc))
        out = Path(td) / "m.json"
        r = subprocess.run(
            ["node", "tools/build_manifest.mjs", str(p), str(out),
             "1920", "1080", "30"],
            cwd=FF, capture_output=True, text=True)
        if r.returncode == 0:
            return True, json.loads(out.read_text())
        return False, (r.stderr + r.stdout).strip()


def card(template, value, label_text="IN NOTES THE PUBLIC "
         "COULD NOT CASH", duration=9.0):
    return {"shots": [{
        "shot_id": "T-Card", "template": template,
        "start": 0.0, "end": duration, "duration_s": duration,
        "asset": {"file": "ps-b10c15-counted-coin.jpg"},
        "credit": "Wikimedia Commons · Public domain",
        "props": {
            "focal": {"x": 0.5, "y": 0.4},
            "value": value,
            "label": {"text": label_text,
                      "reveal": [2.3, 2.7], "out": duration - 0.2},
        }}]}


# Node probe: for a built manifest, enumerate every counting
# shot's frame strings through the shared formatter and check
# each one against the manifest's value-element box width.
PROBE = r"""
import { readFileSync } from 'node:fs';
import { measureText } from 'FFSRC/layout.mjs';
import { formatDeclaredCount, parseDeclaredText, cubicBezierEase, FREE_COUNT_EASE, anchoredCountValue } from 'FFSRC/format.mjs';
const [shotlistPath, manifestPath] = process.argv.slice(2);
const shotlist = JSON.parse(readFileSync(shotlistPath, 'utf8'));
const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
let bad = 0;
for (const laid of manifest.shots) {
  const shot = shotlist.shots.find((s) => s.shot_id === laid.shot_id);
  const v = shot.props.value;
  if (!(v.anchors || v.count)) continue;
  const el = laid.elements.find((e) => e.kind === 'text' && e.role === 'value');
  const parsed = parseDeclaredText(v.text);
  const strs = [];
  if (v.anchors) {
    const f0 = Math.floor(v.anchors[0].at * 30);
    const f1 = Math.ceil(v.anchors[v.anchors.length - 1].at * 30);
    for (let f = f0; f <= f1; f++) strs.push(formatDeclaredCount(parsed.prefix, anchoredCountValue(v.anchors, f / 30), parsed.suffix, parsed.numericText));
  } else {
    const target = parseFloat(parsed.numericText.replace(/,/g, ''));
    const spanF = Math.round((v.reveal[1] - v.reveal[0]) * 30);
    for (let f = 0; f <= spanF; f++) strs.push(formatDeclaredCount(parsed.prefix, target * cubicBezierEase(spanF <= 0 ? 1 : f / spanF, ...FREE_COUNT_EASE), parsed.suffix, parsed.numericText));
  }
  for (const str of strs) {
    const w = measureText(str, 'playfair900', el.fontSize);
    // The manifest rounds bbox widths to 2dp (round2), which
    // can shave up to 0.005px off the exact fit width the
    // layout gate compares unrounded; 0.01 is that rounding
    // bound, not slack in the construction.
    if (w > el.bbox.w + 0.01) { console.log(`OVERFLOW ${shot.shot_id} ${JSON.stringify(str)} ${w.toFixed(2)} > box ${el.bbox.w}`); bad++; }
  }
}
process.exit(bad ? 1 : 0);
"""


def frames_fit(doc, man):
    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "s.json"
        sp.write_text(json.dumps(doc))
        mp = Path(td) / "m.json"
        mp.write_text(json.dumps(man))
        pp = Path(td) / "probe.mjs"
        pp.write_text(PROBE.replace("FFSRC", str(FF / "src")))
        r = subprocess.run(["node", str(pp), str(sp), str(mp)],
                           cwd=FF, capture_output=True, text=True)
        return r.returncode == 0, (r.stdout + r.stderr).strip()


E14_FIGURES = ["$62,315,400", "$41,340,181",
               "$155,931,002", "$107,571,230"]
E14_REFUSED = {"$41,340,181", "$155,931,002", "$107,571,230"}


def free_count(text, duration=9.0):
    return {"text": text, "count": True,
            "reveal": [0.5, 1.7], "out": duration}


def anchored_count(text, final, duration=9.0):
    return {"text": text, "count": True,
            "anchors": [{"at": 0.0, "value": 0},
                        {"at": 3.75, "value": final}],
            "reveal": [0.5, 1.7], "out": duration}


FINALS = {"$62,315,400": 62315400, "$41,340,181": 41340181,
          "$155,931,002": 155931002, "$107,571,230": 107571230}

for text in E14_FIGURES:
    for kind, value in (("free", free_count(text)),
                        ("anchored", anchored_count(text,
                                                    FINALS[text]))):
        doc = card("NumberCard2", value)
        ok, man = manifest(doc)
        expect(f"E14 {text} {kind} count lays out under "
               f"NumberCard2", ok, str(man)[:200])
        if ok:
            fit_ok, detail = frames_fit(doc, man)
            expect(f"E14 {text} {kind} count: every enumerated "
                   f"frame string fits the value box", fit_ok,
                   detail[:200])
            vel = next(e for e in man["shots"][0]["elements"]
                       if e.get("role") == "value")
            plate = next(e for e in man["shots"][0]["elements"]
                         if e.get("id", "").endswith(":value-plate"))
            expect(f"E14 {text} {kind} count: plate = value box "
                   f"+ its padding",
                   abs(plate["bbox"]["w"] - vel["bbox"]["w"] - 48)
                   < 0.02,
                   f"plate {plate['bbox']['w']} vs box "
                   f"{vel['bbox']['w']}")
        doc1 = card("NumberCard", value)
        ok1, man1 = manifest(doc1)
        if text in E14_REFUSED:
            expect(f"E14 {text} {kind} count still refused "
                   f"under the original NumberCard (R8-F4)",
                   not ok1 and "worst-case fit" in str(man1),
                   str(man1)[:200])
        else:
            expect(f"E14 {text} {kind} count still admitted "
                   f"under the original NumberCard (its widest "
                   f"fits its plate)", ok1, str(man1)[:200])

# Fail-closed boundary: an anchored sweep through 1e24 — the
# widest enumerated string cannot fit at the minimum font.
doc = card("NumberCard2",
           {"text": "$1,000,000", "count": True,
            "anchors": [{"at": 0.4, "value": 0},
                        {"at": 1.4, "value": 1e24},
                        {"at": 2.4, "value": 1000000}],
            "reveal": [0.4, 2.4], "out": 5.8}, duration=6.0)
ok, man = manifest(doc)
expect("unfittable widest string fails closed at design time "
       "(no manifest, no static fallback)",
       not ok and "cannot fit the value plate" in str(man),
       str(man)[:240])

# Registration order: every name the TEMPLATES map references
# is declared BEFORE the map in templates.tsx. The first
# NumberCard2 placement sat after the map and threw "Cannot
# access 'NumberCard2' before initialization" at render time
# (E14 adoption stills, 2026-12-04) — a defect no layout-level
# suite can see; this source-order check is the standing
# proof for the whole map.
_src = (FF / "src/templates.tsx").read_text()
_map_at = _src.index("export const TEMPLATES")
_body = _src[_src.index("= {", _map_at) + 3:_src.index("};", _map_at)]
_names = {tok.strip() for tok in _body.split(",") if tok.strip()}
expect("TEMPLATES map carries NumberCard2",
       "NumberCard2" in _names)
for _name in sorted(_names):
    _decl = _src.find(f"export const {_name}")
    expect(f"TEMPLATES entry {_name} declared before the map",
           _decl != -1 and _decl < _map_at)

# Static parity: a non-counting card is identical under both
# names, element for element.
static_value = {"text": "$62,315,400",
                "reveal": [0.5, 1.7], "out": 8.8}
ok2, man2 = manifest(card("NumberCard2", static_value))
ok1, man1 = manifest(card("NumberCard", static_value))
expect("static NumberCard2 lays out", ok2, str(man2)[:200])
expect("static NumberCard lays out", ok1, str(man1)[:200])
if ok1 and ok2:
    expect("static card: NumberCard2 manifest identical to "
           "NumberCard",
           man1["shots"][0]["elements"]
           == man2["shots"][0]["elements"])

print()
if fails:
    print(f"NUMBERCARD2 SUCCESSOR TESTS: {len(fails)} FAILURES")
    sys.exit(1)
print("NUMBERCARD2 SUCCESSOR TESTS: ALL PASS")
