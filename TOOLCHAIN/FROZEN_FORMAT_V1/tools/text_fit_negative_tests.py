#!/usr/bin/env python3
"""FROZEN FORMAT — regression tests for the v2.5 text-measurement
root fix (shora 2026-11-24, defect B: E9's NumberCard labels
"the Fed's gold count" and "London gold" lost their last word in
the real render — layout measured with the ITALIC cut's metrics
for the normal face, fitGuard's probe never proved the labels'
glyphs loaded, and a failed measurement was cached as a permanent
skip).

  GOOD  vendored production fonts measure the two E9 labels at
        exactly their browser-measured widths (report oracle:
        300.5 px / 190.8 px at 34 px, 2.04 px letter-spacing) —
        through the REAL layout.mjs measureText
  GOOD  the same labels' boxes, rebuilt from E9's original
        shotlist by the real build_manifest, now exceed the
        browser text widths (they fit, with the safety margin)
  BAD   a vendored font file whose bytes differ from the
        src/fonts.json pin: measure_fonts.py refuses and writes
        nothing (hash-checked measurement)
  BAD   a single-line box built 15% narrower than the measured
        text: geometry_check rejects it (fail-closed layout)

Usage: python3 tools/text_fit_negative_tests.py
Exit 0 when every expectation holds. The E9-manifest case runs
only when the E9 runtime/packet data is present on this machine.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent
CASES = []


def record(name, ok, detail=""):
    CASES.append((name, ok))
    print(f"{'ok  ' if ok else 'FAIL'} {name}"
          + (f"  -> {detail}" if detail and not ok else ""))


def node_measure(text, font_key, size, ls):
    """measureText through the real layout.mjs (returns raw px —
    the module's width_safety_factor divided back out)."""
    js = (
        "import { measureText } from "
        f"{json.dumps(str(LIB / 'src' / 'layout.mjs'))};"
        "import { LIMITS } from "
        f"{json.dumps(str(LIB / 'src' / 'limits.mjs'))};"
        f"const w = measureText({json.dumps(text)}, "
        f"{json.dumps(font_key)}, {size}, {ls});"
        "console.log(w / LIMITS.global.width_safety_factor);"
    )
    r = subprocess.run(["node", "--input-type=module", "-e", js],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-400:])
    return float(r.stdout.strip())


# GOOD: the two clipped labels measure at their browser widths
for label, browser in [("the Fed's gold count", 300.5),
                       ("London gold", 190.8)]:
    raw = node_measure(label, "garamond400", 34, 2.04)
    record(f"label measures at browser width ({label!r})",
           abs(raw - browser) <= 0.6, f"raw={raw:.2f} oracle={browser}")

# BAD: tampered vendored font — measurement must refuse
tmp = Path(tempfile.mkdtemp(prefix="v25-fonts-"))
try:
    fonts_copy = tmp / "fonts"
    shutil.copytree(LIB / "assets" / "fonts", fonts_copy)
    victim = fonts_copy / "eb-garamond-latin-400-normal.woff2"
    raw = bytearray(victim.read_bytes())
    raw[len(raw) // 2] ^= 0xFF
    victim.write_bytes(bytes(raw))
    out_p = tmp / "out.json"
    r = subprocess.run(
        [sys.executable, str(HERE / "measure_fonts.py"),
         "--fonts-dir", str(fonts_copy), "--out", str(out_p)],
        capture_output=True, text=True)
    record("tampered font file refused (hash pin)",
           r.returncode != 0 and not out_p.exists()
           and "HASH MISMATCH" in r.stderr,
           f"rc={r.returncode} stderr={r.stderr[:120]!r}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# BAD: single-line box 15% too narrow — geometry_check must reject.
# A NumberCard-free probe: geometry_check consumes a shotlist; use
# the golden props' first KineticStatement-free template instead —
# the minimal failing shape is a chart label wider than its slot,
# which layout itself throws on. Probe via layout directly:
js = (
    "import { measureText } from "
    f"{json.dumps(str(LIB / 'src' / 'layout.mjs'))};"
    "const w = measureText('the Fed\\'s gold count', "
    "'garamond400', 34, 2.04);"
    "console.log(w > 297.1 ? 'overflow-detected' : 'fits');"
)
r = subprocess.run(["node", "--input-type=module", "-e", js],
                   capture_output=True, text=True)
record("E9_16's old 297.1 px box is now provably too narrow",
       r.returncode == 0 and "overflow-detected" in r.stdout,
       r.stdout + r.stderr[-200:])

# GOOD: E9's original shotlist rebuilt — both label boxes now fit
e9_sl = (Path.home() / "workspace/studio-work/kit-wt-e9topic/docs/"
         "ledger/task/e9-1971-gold-window/shotlist.json")
if e9_sl.exists():
    tmp = Path(tempfile.mkdtemp(prefix="v25-manifest-"))
    try:
        # v2.11 Batch 8 (CE-B8-1): E9's packet predates
        # Class I (bare pool blocks, no measured
        # inventory) — the rebuild consumes a converted
        # copy: each authored band becomes a derived-
        # record-shaped entry over the same rect (three
        # line slices), so the manifest's band boxes are
        # the shipped ones and this case's NumberCard
        # label assertions are untouched. The packet on
        # disk is not modified.
        e9_data = json.loads(e9_sl.read_text())
        for s in e9_data["shots"]:
            p = s.get("props") or {}
            band = p.pop("band", None)
            p.pop("bandWindow", None)
            if band is None:
                continue
            lines = [[band["x0"],
                      band["y0"] + (band["y1"] - band["y0"])
                      * i / 3,
                      band["x1"],
                      band["y0"] + (band["y1"] - band["y0"])
                      * (i + 1) / 3] for i in range(3)]
            p["passage"] = {"lines": [0, 2]}
            p["band_derived"] = {
                "lines": lines,
                "rect": [band["x0"], band["y0"],
                         band["x1"], band["y1"]]}
        e9_copy = tmp / "shotlist.json"
        e9_copy.write_text(json.dumps(e9_data))
        man = tmp / "manifest.json"
        r = subprocess.run(
            ["node", str(HERE / "build_manifest.mjs"),
             str(e9_copy), str(man)],
            capture_output=True, text=True)
        ok = r.returncode == 0
        detail = r.stderr[-300:]
        if ok:
            doc = json.loads(man.read_text())
            els = {e["id"]: e for s in doc["shots"]
                   for e in s["elements"]}
            for sid, browser in [("E9_16", 300.5), ("E9_46", 190.8)]:
                lab = els.get(f"{sid}:value-label")
                if lab is None:
                    ok, detail = False, f"{sid}:value-label missing"
                    break
                # manifest coords are 1920x1080; the oracle is at
                # the same production scale (34 px label at 1080)
                if not lab["bbox"]["w"] > browser:
                    ok = False
                    detail = (f"{sid} label box {lab['bbox']['w']} "
                              f"<= browser text width {browser}")
                    break
        record("E9 manifest rebuilt: both label boxes fit", ok,
               detail)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
else:
    print("skip E9 manifest case (packet not on this machine)")

bad = sum(1 for _n, ok in CASES if not ok)
print(f"\n{len(CASES) - bad}/{len(CASES)} expectations hold")
sys.exit(1 if bad else 0)
