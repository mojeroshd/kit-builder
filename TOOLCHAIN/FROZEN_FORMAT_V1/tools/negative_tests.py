#!/usr/bin/env python3
"""FROZEN FORMAT v1.4 — negative tests for the chart templates.

Proves the two enforcement layers reject an out-of-limits prop for
EVERY new template: the pre-render validator (exit 1 with the rule
named) and the layout engine itself (build_manifest.mjs fails — the
render would fail). A matching GOOD shot list must pass the validator
clean. Fixtures are generated in a temp dir; nothing here touches an
episode.

Usage: python3 tools/negative_tests.py
Exit 0 when every expectation holds.
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent

TITLE = {"text": "A CHART TITLE", "reveal": [0.3, 0.9], "out": 5.8}
WIN = {"reveal": [0.4, 2.2], "out": 5.8}

GOOD_PROPS = {
    "MoneyFlow": {
        "title": TITLE,
        "flow": {**WIN, "sources": [
            {"label": "LOCAL DEPOSITS", "value": 412, "valueText": "$412k"},
            {"label": "FARMERS' NOTES", "value": 268, "valueText": "$268k"},
            {"label": "BORROWED COIN", "value": 96, "valueText": "$96k"}],
            "target": {"label": "JACKSON COUNTY BANK", "value": 776, "valueText": "$776k"}},
    },
    "BarChart": {
        "title": TITLE,
        "chart": {**WIN, "bars": [
            {"label": "1834", "value": 9, "valueText": "9"},
            {"label": "1835", "value": 14, "valueText": "14"},
            {"label": "1836", "value": 23, "valueText": "23"},
            {"label": "1837", "value": 40, "valueText": "40"}], "highlight": "1837"},
    },
    "LineChart": {
        "title": TITLE,
        "chart": {**WIN, "points": [
            {"label": "1834", "value": 95, "valueText": "$95M"},
            {"label": "1835", "value": 121},
            {"label": "1836", "value": 140},
            {"label": "1837", "value": 149, "valueText": "$149M"},
            {"label": "1838", "value": 116},
            {"label": "1839", "value": 135, "valueText": "$135M"}]},
    },
    "WaterfallChart": {
        "title": TITLE,
        "chart": {**WIN,
                  "start": {"label": "SPECIE ON HAND", "value": 100, "valueText": "$100k"},
                  "steps": [
                      {"label": "INSIDER LOANS", "value": -38, "valueText": "-$38k"},
                      {"label": "NOTES REDEEMED", "value": -27, "valueText": "-$27k"},
                      {"label": "NEW DEPOSITS", "value": 19, "valueText": "+$19k"},
                      {"label": "COIN BORROWED", "value": 12, "valueText": "+$12k"}],
                  "total": {"label": "SPECIE LEFT", "value": 66, "valueText": "$66k"}},
    },
    "SlopeChart": {
        "title": TITLE,
        "chart": {**WIN, "beforeLabel": "OPEN · 1837", "afterLabel": "OPEN · 1839",
                  "highlight": "MICHIGAN", "lines": [
                      {"label": "MICHIGAN", "before": 40, "after": 9, "beforeText": "40", "afterText": "9"},
                      {"label": "OHIO", "before": 96, "after": 88, "beforeText": "96", "afterText": "88"},
                      {"label": "INDIANA", "before": 25, "after": 31, "beforeText": "25", "afterText": "31"},
                      {"label": "ILLINOIS", "before": 12, "after": 19, "beforeText": "12", "afterText": "19"}]},
    },
    "AreaCompare": {
        "title": TITLE,
        "caption": {"text": "WHAT THE LAW ALLOWED VS WHAT THE VAULTS HELD", "reveal": [1.2, 1.8], "out": 5.8},
        "chart": {**WIN,
                  "before": {"label": "AUTHORIZED CAPITAL", "value": 4000000, "valueText": "$4,000,000"},
                  "after": {"label": "SPECIE IN VAULT", "value": 350000, "valueText": "$350,000"}},
    },
    "ShareDonut": {
        "title": TITLE,
        "chart": {**WIN, "highlight": "LEAD AND NAILS", "segments": [
            {"label": "REAL COIN", "value": 8, "valueText": "8%"},
            {"label": "BANKS' NOTES", "value": 21, "valueText": "21%"},
            {"label": "LEAD AND NAILS", "value": 71, "valueText": "71%"}],
            "total": {"label": "THE NINE BOXES", "value": 100, "valueText": "100%"}},
    },
    "TimeBreakdown": {
        "title": TITLE,
        "chart": {**WIN, "beforeLabel": "1837", "afterLabel": "1839",
                  "beforeTotal": 100, "afterTotal": 100, "segments": [
                      {"label": "SPECIE", "before": 34, "after": 6, "beforeText": "34%", "afterText": "6%"},
                      {"label": "GOOD NOTES", "before": 41, "after": 22, "beforeText": "41%", "afterText": "22%"},
                      {"label": "LEAD & NAILS", "before": 25, "after": 72, "beforeText": "25%", "afterText": "72%"}]},
    },
    "UnitGrid": {
        "title": TITLE,
        "caption": {"text": "SEVENTEEN WERE COIN — THE REST WAS PAPER AND LEAD", "reveal": [1.4, 2.0], "out": 5.8},
        "chart": {**WIN, "total": 100, "highlighted": 17, "countText": "17 OF 100"},
    },
    "TimelineChart": {
        "title": TITLE,
        "chart": {**WIN, "axis": {"from": "1837-01", "to": "1839-12"}, "events": [
            {"label": "FREE BANKING ACT", "from": "1837-03", "to": "1837-09"},
            {"label": "FIRST EXAMINATIONS", "from": "1837-10", "to": "1838-04"},
            {"label": "SUSPENSIONS SPREAD", "from": "1838-05", "to": "1838-12"},
            {"label": "THE FAILURES", "from": "1839-01", "to": "1839-10"}],
            "milestones": [
                {"label": "ACT PASSES", "at": "1837-03"},
                {"label": "FIRST FAILURES", "at": "1839-01"}]},
    },
}

# template -> (mutation, expected fragment in the rejection output)
BAD = {
    "MoneyFlow": (lambda p: p["flow"]["target"].__setitem__("value", 700), "totals invariant"),
    "BarChart": (lambda p: p["chart"].__setitem__("bars", p["chart"]["bars"] * 3), "needs 2..8 bars"),
    "LineChart": (lambda p: [pt.__setitem__("value", 100) for pt in p["chart"]["points"]], "flat series"),
    "WaterfallChart": (lambda p: p["chart"]["total"].__setitem__("value", 60), "bridge does not close"),
    "SlopeChart": (lambda p: p["chart"].__setitem__("highlight", "TEXAS"), "not a line label"),
    "AreaCompare": (lambda p: p["chart"]["after"].__setitem__("value", 3000), "ratio"),
    "ShareDonut": (lambda p: p["chart"]["segments"][2].__setitem__("value", 60), "totals invariant"),
    "TimeBreakdown": (lambda p: p["chart"].__setitem__("afterTotal", 90), "totals invariant"),
    "UnitGrid": (lambda p: p["chart"].__setitem__("highlighted", 117), "highlighted"),
    "TimelineChart": (lambda p: p["chart"]["events"][0].__setitem__("to", "1841-06"), "outside the axis"),
}


def build_shotlist(props_by_template):
    shots = []
    templates = list(GOOD_PROPS)
    for i, tpl in enumerate(templates):
        shots.append({
            "shot_id": f"N-{tpl}",
            "template": tpl,
            "start": i * 6.0, "end": i * 6.0 + 6.0, "duration_s": 6.0,
            "narration": {"cue_id": f"C{i + 1:02d}"},
            "asset_id": f"A{i + 1}",
            "asset": {"file": f"a{i + 1}.jpg"},
            "credit": "Public domain",
            "props": copy.deepcopy(props_by_template[tpl]),
        })
    return {"shots": shots}


def main() -> int:
    fails = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        assets = td / "assets"
        assets.mkdir()
        pool = {"assets": {}}
        for i in range(len(GOOD_PROPS)):
            (assets / f"a{i + 1}.jpg").write_bytes(b"\xff\xd8\xff\xd9")
            pool["assets"][f"A{i + 1}"] = {"file": f"a{i + 1}.jpg", "verdict": "PASS",
                                           "license": "Public domain", "narration_line": "fixture"}
        (td / "pool.json").write_text(json.dumps(pool))
        cues = {"spans": [{"id": f"C{i + 1:02d}", "span_start": i * 6.0, "span_end": i * 6.0 + 6.0}
                          for i in range(len(GOOD_PROPS))]}
        (td / "cues.json").write_text(json.dumps(cues))

        def run_validator(shotlist):
            p = td / "shotlist.json"
            p.write_text(json.dumps(shotlist))
            r = subprocess.run(
                [sys.executable, str(HERE / "validate_shotlist.py"),
                 "--shotlist", str(p), "--pool", str(td / "pool.json"),
                 "--cues", str(td / "cues.json"), "--assets-dir", str(assets)],
                capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

        def run_manifest(shotlist):
            p = td / "shotlist.json"
            p.write_text(json.dumps(shotlist))
            r = subprocess.run(
                ["node", str(HERE / "build_manifest.mjs"), str(p), str(td / "manifest.json")],
                capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

        good = build_shotlist(GOOD_PROPS)
        rc, out = run_validator(good)
        print(f"GOOD shot list (10 chart templates): validator exit {rc} (want 0)")
        if rc != 0:
            fails.append(f"GOOD list rejected:\n{out}")
        rc, out = run_manifest(good)
        print(f"GOOD shot list: layout/manifest exit {rc} (want 0)")
        if rc != 0:
            fails.append(f"GOOD list failed layout:\n{out}")

        for tpl, (mutate, fragment) in BAD.items():
            props = copy.deepcopy(GOOD_PROPS)
            mutate(props[tpl])
            bad = build_shotlist(props)
            rc, out = run_validator(bad)
            ok = rc == 1 and fragment in out
            print(f"BAD {tpl}: validator exit {rc}, rule named: {fragment in out} (want exit 1 + rule)")
            if not ok:
                fails.append(f"{tpl}: validator did not reject as expected:\n{out}")
            rc, out = run_manifest(bad)
            ok = rc == 1
            print(f"BAD {tpl}: layout/manifest exit {rc} (want 1 — render fails closed)")
            if not ok:
                fails.append(f"{tpl}: layout engine did not throw:\n{out}")

    if fails:
        print(f"\nNEGATIVE TESTS FAIL ({len(fails)}):")
        for f in fails:
            print(f"  - {f}")
        return 1
    print("\nNEGATIVE TESTS PASS: every new template is rejected by both layers on its signature violation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
