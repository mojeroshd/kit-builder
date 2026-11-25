#!/usr/bin/env python3
"""v2.10 fix round (task/v210-fix3) — measurer cross-check (D8)
and partial blocks (D9).

D8 (lab F-MEASURE-1): measure_text_block's dominant-column
selection truncated single-column typewriter text. On the
SEC report p.5 footnote it returned x1=0.5799 where a per-line
ink scan proves ink to 0.7941; on p.118 item 2 it returned
x1=0.6697 against ink to 0.7648 (both reproduced against the
lab's real pages during the fix round; the shapes are pinned
here synthetically). Cause: an aligned word-space channel
splits the column into two segments and the continuation
segment loses the mass contest. The measurer now merges a
neighbouring segment back when the gap is narrower than any
plausible gutter (<= 0.025 of width) AND at least half the
block's own lines continue into it — and records the merge
as "extent_corrected". A genuine two-column page (wide
gutter) keeps the documented dominant-column behaviour.

D9 (lab F-MEASURE-2): a block measured with a region that
slices its text came back authoritative (region_edge_ink
warned; the block still bound bands). The measurer now marks
such a block "partial" with the sliced edges, when the
block's own edge runs into the region edge where ink
continues. (The validator's refusal of partial blocks is
pinned in fix3_validator_negative_tests.py.)

Fixtures are synthetic PIL pages of word-bars (the measurer
sees only ink), drawn deterministically — no runtime paths.

Run: python3 TOOLCHAIN/FROZEN_FORMAT_V1/tools/\
fix3_measurer_negative_tests.py
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_text_block as mtb  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


W, H = 2000, 2600


def page(draw_fn):
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    draw_fn(d)
    return im


def words(d, x, y, widths, gap=24, hgt=28):
    """A line of word-bars starting at x; returns the end x."""
    for wd in widths:
        d.rectangle([x, y, x + wd, y + hgt], fill=0)
        x += wd + gap
    return x - gap


# --- D8 fixture A: one column split by an aligned channel ---
# Five lines starting at x=350 (0.175). Left words end at
# 1130-1150 on every line; right words start at 1190 — a
# 40-60 px aligned blank stripe (0.02-0.03 of width) that
# column segmentation splits on (gap join is 0.015) while the
# right segment carries less mass and loses. Four of five
# lines continue past the stripe to ~0.79.
def draw_a(d):
    lines = [
        [190, 180, 178, 180],       # ends 1150
        [170, 190, 168, 180],       # ends 1130
        [200, 160, 188, 160],       # ends 1130
        [180, 170, 178, 190],       # ends 1140
        [190, 180],                 # the short last line
    ]
    rights = [
        [140, 120, 80],             # 1190 -> 1578
        [160, 110, 70],             # 1190 -> 1578
        [140, 150, 60],             # 1190 -> 1588
        [150, 120, 80],             # 1190 -> 1588
        [],
    ]
    y = 400
    for left, right in zip(lines, rights):
        words(d, 350, y, left)
        if right:
            words(d, 1190, y, right)
        y += 64


im_a = page(draw_a)
with tempfile.TemporaryDirectory() as td:
    pa = Path(td) / "a.png"
    im_a.save(pa)
    b = mtb.measure(pa)
    expect("D8 channel-split column measures to the true "
           "line end (x1 >= 0.78)",
           b["x1"] >= 0.78, str(b))
    expect("D8 the correction is recorded as extent_corrected",
           "extent_corrected" in b, str(b.get("tool")))
    expect("D8 corrected block still starts at the text "
           "(x0 ~ 0.175)", abs(b["x0"] - 0.175) < 0.01, str(b))

# --- D8 control: a genuine two-column page ------------------
# Left column denser; gutter 0.10 of width — far wider than a
# word-space channel. The dominant-column behaviour stands.
def draw_b(d):
    y = 400
    for _ in range(6):
        words(d, 200, y, [170, 190, 160, 180])
        words(d, 1100, y, [150, 170, 140])
        y += 64


im_b = page(draw_b)
with tempfile.TemporaryDirectory() as td:
    pb = Path(td) / "b.png"
    im_b.save(pb)
    b = mtb.measure(pb)
    expect("D8 two-column page keeps the dominant column "
           "(x1 ~ 0.45, no merge across a 0.10 gutter)",
           b["x1"] < 0.50 and "extent_corrected" not in b,
           str(b))

# --- D9: a region slicing the block's text ------------------
# The region's BOTTOM edge cuts through the third line: the
# block's last line is sliced, so the block runs into the
# region edge where ink continues -> partial (the lab's
# shape: a region ending mid-item). A whole-text region
# stays whole.
def draw_c(d):
    y = 400
    for _ in range(4):
        words(d, 350, y, [180, 150, 200, 170, 160], gap=16)
        y += 64


im_c = page(draw_c)
with tempfile.TemporaryDirectory() as td:
    pc = Path(td) / "c.png"
    im_c.save(pc)
    whole = mtb.measure(pc, region=(0.15, 0.12, 0.85, 0.26))
    expect("D9 a region containing the text is not partial",
           not whole.get("partial"), str(whole))
    # Lines at y 400/464/528/592, height 28: the region
    # bottom 0.2085 * 2600 = 542 cuts line 3 (528-556).
    sliced = mtb.measure(pc, region=(0.15, 0.12, 0.85, 0.2085))
    expect("D9 a region slicing a line marks the block "
           "partial", sliced.get("partial") is True,
           str(sliced))
    expect("D9 the sliced edge is named",
           sliced.get("partial_edges") == ["bottom"],
           str(sliced.get("partial_edges")))
    expect("D9 region_edge_ink is still reported (v2.9 pin)",
           "bottom" in (sliced.get("region_edge_ink") or []),
           str(sliced.get("region_edge_ink")))

print()
if FAILS:
    print(f"{len(FAILS)} FAILING: {FAILS}")
    sys.exit(1)
print("ALL PASS")
