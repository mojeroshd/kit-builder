#!/usr/bin/env python3
"""FROZEN FORMAT — chart label ↔ plate-edge margin check
(lib-2.16).

Owner-found on E14_35 (DualLineChart2, "THE RESERVE, MONTH
BY MONTH"): the first-point value labels sat essentially ON
the chart plate's left edge and the first axis label crossed
it. The scaffold insets every chart plot by a fixed 36 px
per side while DualLineChart2 CENTRES its first/last-point
callouts and axis labels on their points — the label's own
half-width was never reserved inside the plate. The layout
now reserves it (layout.mjs dualLineReservedPlot, margin
from limits.json mech.chart_label_plate_margin_px_at_1080);
this module is the standing measurement: every label and
callout box a chart's manifest geometry carries is measured
against its own shot's chart-plate box, and any box coming
within the margin of the plate's left or right edge is an
error.

Scope: the check FAILS only for chart kinds whose layout
carries the reserve (ENFORCED_KINDS — today DualLineChart2,
whose dispatch narrows the plot by the widest start/end
label). Other kinds are measured and counted but not
failed: their label placement follows their own geometry
rules, and a kind joins ENFORCED_KINDS only together with
a matching layout reserve (kind-level pinning — a check
wider than the guarantee behind it false-fails by design).

The manifest boxes are the layout's measured text boxes
(the same measureText extents the renderer paints), so the
margin is judged on the label's full box; the delivered
film's ink sits a few px inside the box (E14_35: box gap
36 px, ink gap ~30 px), which is why the margin is a real
40 px and not a hairline.

Used by still_preflight (chart-plate-margin layer) and by
tools/chart_plate_margin_negative_tests.py. Pure stdlib.
"""
import sys

# Chart kinds whose layout guarantees the reserve. Extend
# ONLY together with the matching layout change.
ENFORCED_KINDS = ("DualLineChart2",)

_BOX_KEYS = ("labels", "callouts", "legendRows")


def check(manifest_doc, margin_px_at_1080, kinds=ENFORCED_KINDS):
    """(errors, items_checked) over a built manifest doc.

    margin_px_at_1080 is the at-1080 reserve (limits.json
    mech.chart_label_plate_margin_px_at_1080), scaled by the
    manifest's own height. items_checked counts every label
    box measured on an enforced kind (boxes on other kinds
    are counted separately in the returned stats only via
    errors==[] — see check_with_stats)."""
    errors, checked, _other = _run(manifest_doc, margin_px_at_1080,
                                   kinds)
    return errors, checked


def check_with_stats(manifest_doc, margin_px_at_1080,
                     kinds=ENFORCED_KINDS):
    return _run(manifest_doc, margin_px_at_1080, kinds)


def _run(manifest_doc, margin_px_at_1080, kinds):
    errors = []
    checked = 0
    other = 0
    height = float(manifest_doc.get("height") or 1080)
    margin = float(margin_px_at_1080) * (height / 1080.0)
    for shot in manifest_doc.get("shots", []):
        sid = shot.get("shot_id")
        plate = None
        charts = []
        for el in shot.get("elements", []):
            if (el.get("kind") == "plate"
                    and str(el.get("id", "")).endswith(":chart-plate")):
                plate = el.get("bbox")
            elif el.get("kind") == "chart" and el.get("geometry"):
                charts.append(el)
        if not charts:
            continue
        enforced = [el for el in charts
                    if el.get("chartKind") in kinds]
        if enforced and plate is None:
            errors.append(
                f"{sid}: chart element present but no chart "
                f"plate element — label margins cannot be "
                f"measured")
            continue
        if plate is None:
            continue
        pl = float(plate["x"])
        pr = pl + float(plate["w"])
        for el in charts:
            is_enforced = el.get("chartKind") in kinds
            geo = el["geometry"]
            for key in _BOX_KEYS:
                for b in geo.get(key) or []:
                    if not (isinstance(b, dict) and "x" in b
                            and "w" in b):
                        continue
                    if is_enforced:
                        checked += 1
                    else:
                        other += 1
                    if not is_enforced:
                        continue
                    gap_l = float(b["x"]) - pl
                    gap_r = pr - (float(b["x"]) + float(b["w"]))
                    text = b.get("text", "?")
                    if gap_l < margin - 0.01:
                        errors.append(
                            f"{sid}: chart label {text!r} starts "
                            f"{gap_l:.2f}px from the plate's left "
                            f"edge — inside the {margin:.0f}px "
                            f"label reserve (lib-2.16)")
                    if gap_r < margin - 0.01:
                        errors.append(
                            f"{sid}: chart label {text!r} ends "
                            f"{gap_r:.2f}px from the plate's "
                            f"right edge — inside the "
                            f"{margin:.0f}px label reserve "
                            f"(lib-2.16)")
    return errors, checked, other


def main(argv):
    import json
    from pathlib import Path
    if len(argv) != 2:
        print("usage: chart_plate_margin.py <manifest.json>")
        return 2
    doc = json.loads(Path(argv[1]).read_text())
    limits = json.loads((Path(__file__).resolve().parent.parent
                         / "src" / "limits.json").read_text())
    margin = limits["mech"]["chart_label_plate_margin_px_at_1080"]
    errors, checked, other = check_with_stats(doc, margin)
    for e in errors:
        print(f"FAIL {e}")
    print(f"chart-plate-margin: {checked} enforced label(s) "
          f"measured, {other} on unenforced kinds, "
          f"{len(errors)} violation(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
