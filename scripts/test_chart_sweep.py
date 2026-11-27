#!/usr/bin/env python3
"""test_chart_sweep — the committed 600-config chart
sweep (v2.11, K2b / item 33).

Batch 0 reconfirmed that the 600-config sweep the v2.10
report cited was never committed; the chart blind spot
(item 33's D4 shape: a callout painted over an axis
label, found by eye in production) had no standing
population behind it. This suite is that population,
deterministic and committed:

- exactly 600 configurations: the 11 chart templates ×
  seeded data shapes (Batch 5's GOOD_PROPS / S14_PROPS
  bases, numerically jittered under per-template
  constraint repairs) × {1920×1080, 960×540};
- every configuration is built through layoutShot with
  registration + the clearance assertion ON (Batch 5's
  scoped registration, Batch 7's default-on H-2
  clearance);
- the invariants are the criterion (adjudication-2
  item M): 0 throws, 0 clearance violations across the
  600. The totals are recorded as evidence in the
  batch ledger (chart-sweep-totals-batch9.json), never
  tuned to a number;
- oracle legs: a planted D4 configuration (a callout
  over an axis label, fed to assertRegistration
  Clearance as a registration pair) is caught as
  exactly one clearance violation; and for a seeded
  sample of built configurations, the tightest party
  pair is rasterized and Batch 5's pixel oracle
  (painted_bounds + clearance) must agree with the
  layout verdict within the oracle's own tolerances;
- a suite that cannot find its inputs records
  INCOMPLETE (exit 3) — never a skip, never a pass.
  Skip classification for release lives in
  classify_skip(): a skip stands ONLY as an
  exceptions-register entry with a named decider and
  an unexpired expiry; anything else BLOCKS.
"""
import copy
import importlib.util
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
TOOLS = REPO / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
ORACLE_PATH = TOOLS / "pixel_oracle.py"
BATCH5_SUITE = REPO / "scripts" / "test_v211_batch5.py"

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_INCOMPLETE = 3

POPULATION_SEED = 21109
CONFIGS_PER_SIZE = 300
SIZES = [(1920, 1080), (960, 540)]
SAMPLE_EVERY = 25  # oracle cross-check sample stride

CLEARANCE_PARTIES = {
    "chart-label", "chart-callout", "chart-marker",
    "chart-bar", "chart-node", "chart-cell",
    "chart-square", "chart-legend-chip",
    "chart-milestone", "text", "credit",
}


def classify_skip(entry, today):
    """Release classification of a recorded skip.

    `entry` is the exceptions-register record for the
    skip (or None); `today` an ISO date string. Returns
    "STANDS" only for an entry carrying a named decider
    and an expiry that has not passed; every other
    shape BLOCKS release."""
    if not entry:
        return "BLOCKS"
    if not (entry.get("decided_by") or "").strip():
        return "BLOCKS"
    expiry = entry.get("expiry") or ""
    if not expiry or expiry < today:
        return "BLOCKS"
    return "STANDS"


def _load_oracle():
    spec = importlib.util.spec_from_file_location(
        "pixel_oracle", ORACLE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_seed_props():
    spec = importlib.util.spec_from_file_location(
        "batch5_seeds", BATCH5_SUITE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    props = dict(mod.GOOD_PROPS)
    props["DualLineChart"] = mod.S14_PROPS
    return props


def _jitter_numbers(node, rng, factor_lo=0.4,
                    factor_hi=2.2):
    """Multiply free numeric leaves by a seeded factor.
    Keys that are geometry of the frame itself (reveal /
    out timings, focal points, window bounds) are left
    alone: the sweep varies DATA shapes, not the shot
    envelope."""
    if isinstance(node, dict):
        return {k: (v if k in ("reveal", "out", "focal",
                               "x", "y", "from", "to")
                    else _jitter_numbers(v, rng,
                                         factor_lo,
                                         factor_hi))
                for k, v in node.items()}
    if isinstance(node, list):
        return [_jitter_numbers(v, rng, factor_lo,
                                 factor_hi) for v in node]
    if isinstance(node, bool):
        return node
    if isinstance(node, float):
        return round(node * rng.uniform(factor_lo,
                                        factor_hi), 2)
    if isinstance(node, int):
        return max(1, int(round(node * rng.uniform(
            factor_lo, factor_hi))))
    return node


def _retext(orig_text, new_value):
    """Rebuild a display text from the base's own format
    around a jittered value: keep the original's
    prefix/suffix ($, k, M, %, signs) and its comma
    style; the number is the new value."""
    import re as _re
    m = _re.match(r"^([^\d]*)([\d][\d,]*(?:\.\d+)?)(.*)$",
                  orig_text or "")
    if not m:
        return orig_text
    prefix, numstr, suffix = m.groups()
    sign = "-" if new_value < 0 and "-" not in prefix \
        else ""
    num = abs(new_value)
    # The value<->text binding (format.mjs formatCount
    # Value) ALWAYS comma-groups and keeps the declared
    # decimal count — reproduce that rendering exactly.
    if "." in numstr:
        dec = len(numstr.split(".")[1])
        body = f"{num:,.{dec}f}"
    else:
        body = f"{num:,}"
    return f"{prefix}{sign}{body}{suffix}"


def _sync_texts(orig, new):
    """Walk the base and the jittered props in parallel;
    wherever the base carries a *Text field whose value
    sibling exists in the jittered tree, regenerate the
    text from the jittered value (the builders REQUIRE
    these texts — they are not optional overrides)."""
    if isinstance(orig, dict) and isinstance(new, dict):
        for k, v in orig.items():
            if k not in new:
                continue
            if k.endswith("Text") and isinstance(v, str):
                base_key = k[:-4]
                if base_key in new and isinstance(
                        new[base_key], (int, float)) \
                        and not isinstance(
                            new[base_key], bool):
                    new[k] = _retext(v, new[base_key])
                    continue
            _sync_texts(v, new[k])
    elif isinstance(orig, list) and isinstance(new, list):
        for o, n in zip(orig, new):
            _sync_texts(o, n)
    return new


def _points_lists(node):
    """Every points list in a chart subtree (LineChart's
    chart.points; DualLineChart's per-series points)."""
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "points" and isinstance(v, list) \
                    and v and isinstance(v[0], dict) \
                    and "value" in v[0]:
                out.append(v)
            else:
                out.extend(_points_lists(v))
    elif isinstance(node, list):
        for v in node:
            out.extend(_points_lists(v))
    return out


def _fill_callouts(orig, new):
    """Fill the placeholder callouts _repair planted:
    wherever a jittered points list carries an empty
    valueText, regenerate it from the base series' own
    format and the point's jittered value."""
    if isinstance(orig, list) and isinstance(new, list) \
            and orig and isinstance(orig[0], dict) \
            and "value" in orig[0]:
        fmt = next((p["valueText"] for p in orig
                    if p.get("valueText")), None)
        if fmt:
            for o, n in zip(orig, new):
                if n.get("valueText") == "":
                    n["valueText"] = _retext(fmt,
                                             n["value"])
        return new
    if isinstance(orig, dict) and isinstance(new, dict):
        for k in orig:
            if k in new:
                _fill_callouts(orig[k], new[k])
    elif isinstance(orig, list) and isinstance(new, list):
        for o, n in zip(orig, new):
            _fill_callouts(o, n)
    return new


def _repair(template, props):
    """Restore each template's data constraint after
    jitter (the population holds only VALID configs;
    an invalid config's refusal would be correct
    behaviour, not a sweep finding)."""
    chart = props.get("chart") or {}
    flow = props.get("flow") or {}
    if template == "MoneyFlow" and flow:
        total = sum(s["value"] for s in flow["sources"])
        flow["target"]["value"] = total
    if template == "WaterfallChart" and chart:
        chart["total"]["value"] = chart["start"]["value"] \
            + sum(s["value"] for s in chart["steps"])
    if template == "ShareDonut" and chart:
        chart["total"]["value"] = sum(
            s["value"] for s in chart["segments"])
    if template == "TimeBreakdown" and chart:
        # The segments are PERCENTS of the whole: the
        # valid shape is segments summing to the base
        # totals (100). The totals are the whole itself,
        # not data — restore them, and normalize each
        # side's segments back to exactly the total
        # (the last segment absorbs the residue).
        chart["beforeTotal"] = 100
        chart["afterTotal"] = 100
        for key, total_key in (("before", "beforeTotal"),
                               ("after", "afterTotal")):
            total = chart[total_key]
            raw = [s[key] for s in chart["segments"]]
            scale = total / max(1, sum(raw))
            vals = [max(1, int(round(v * scale)))
                    for v in raw]
            vals[-1] += total - sum(vals)
            for s, v in zip(chart["segments"], vals):
                s[key] = v
    if template in ("LineChart", "DualLineChart") \
            and chart:
        # The line builders require valueText callouts
        # on the first, peak and last points of every
        # series; jitter moves the peaks. Ensure those
        # three carry a callout in every points list
        # (the placeholder text is filled from the
        # series' own format in build_population).
        for pts in _points_lists(chart):
            peak = max(range(len(pts)),
                       key=lambda i: pts[i]["value"])
            for i in {0, peak, len(pts) - 1}:
                pts[i].setdefault("valueText", "")
    if template == "UnitGrid" and chart:
        squares = (16, 25, 36, 49, 64, 81, 100)
        chart["total"] = min(
            squares, key=lambda s: abs(s - chart["total"]))
        chart["highlighted"] = min(chart["highlighted"],
                                   chart["total"])
        chart["countText"] = (f"{chart['highlighted']} OF "
                              f"{chart['total']}")
    return props


def build_population():
    """The deterministic 300 base configurations."""
    seeds = _load_seed_props()
    rng = random.Random(POPULATION_SEED)
    templates = sorted(seeds)
    configs = []
    for ti, template in enumerate(templates):
        n_variants = 28 if ti < (CONFIGS_PER_SIZE
                                 - 27 * len(templates)) \
            else 27
        for v in range(n_variants):
            props = copy.deepcopy(seeds[template])
            if v > 0:
                props = _jitter_numbers(props, rng)
                props = _repair(template, props)
                props = _sync_texts(
                    copy.deepcopy(seeds[template]), props)
                props = _fill_callouts(
                    copy.deepcopy(seeds[template]), props)
            props = {**props,
                     "source": "SWEEP FIXTURE DATA SOURCE"}
            configs.append({
                "id": f"SW-{template}-{v:02d}",
                "template": template, "props": props,
                # S14's window is authored for its own
                # duration; every other seed uses 6 s.
                "dur": 6.633 if template == "DualLineChart"
                else 6.0})
    assert len(configs) == CONFIGS_PER_SIZE, len(configs)
    return configs


DRIVER = r"""
import { layoutShot, assertRegistrationClearance }
  from %LAYOUT%;
import fs from 'node:fs';
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
if (spec.mode === 'planted') {
  const registration = [
    { space: 'frame', kind: 'chart-label', role: 'axis',
      id: 'PLANT-axis', bbox: { x: 400, y: 900, w: 300, h: 40 } },
    { space: 'frame', kind: 'chart-callout', role: 'callout',
      id: 'PLANT-callout', bbox: { x: 430, y: 880, w: 260, h: 50 } },
  ];
  let violations = 0;
  try {
    assertRegistrationClearance('PLANTED-D4', registration);
  } catch (e) {
    if (String(e.message).includes('registration clearance'))
      violations = 1;
    else throw e;
  }
  console.log(JSON.stringify({ planted_violations: violations }));
} else {
  const out = [];
  for (const cfg of spec.configs) {
    for (const [w, h] of spec.sizes) {
      const shot = { shot_id: cfg.id, template: cfg.template,
        start: 0, end: cfg.dur, duration_s: cfg.dur,
        narration: { cue_id: 'C1' }, props: cfg.props,
        asset_id: 'A1', asset: { file: 'wide.jpg' },
        credit: 'Public domain' };
      const rec = { id: cfg.id, w };
      try {
        const m = layoutShot(shot, { width: w, height: h, fps: 30 });
        rec.ok = true;
        if (spec.sample_ids.includes(cfg.id + '@' + w))
          rec.registration = m.shots
            ? m.shots[0].registration : m.registration;
      } catch (e) {
        rec.ok = false;
        rec.error = String(e.message || e);
        rec.clearance = rec.error.includes('registration clearance');
      }
      out.push(rec);
    }
  }
  console.log(JSON.stringify(out));
}
"""


def _run_driver(spec_obj, td):
    driver = Path(td) / "sweep_driver.mjs"
    layout_url = json.dumps(
        "file://" + str(SRC / "layout.mjs"))
    driver.write_text(DRIVER.replace("%LAYOUT%", layout_url))
    spec_path = Path(td) / "sweep_spec.json"
    spec_path.write_text(json.dumps(spec_obj))
    r = subprocess.run(["node", str(driver), str(spec_path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(
            f"sweep driver failed: {(r.stdout + r.stderr)[-600:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def _shot_registration(rec):
    reg = rec.get("registration") or []
    return [r for r in reg
            if r.get("space") == "frame"
            and r.get("kind") in CLEARANCE_PARTIES
            and r.get("bbox")]


def oracle_cross_check(records, oracle):
    """Rasterize each sampled config's tightest party
    pair and let the pixel oracle judge it: the party's
    painted bounds recovered from pixels must match the
    registered bbox within the oracle tolerance, and the
    oracle clearance of the pair must not be an overlap
    the layout side passed."""
    import numpy as np
    problems = []
    checked = 0
    for rec in records:
        parties = _shot_registration(rec)
        if len(parties) < 2:
            continue
        best = None
        for i in range(len(parties)):
            for j in range(i + 1, len(parties)):
                a, b = parties[i], parties[j]
                if a["kind"] == "chart-marker" \
                        and b["kind"] == "chart-marker":
                    continue
                gap = oracle.clearance(a["bbox"], b["bbox"])
                # Pairs the layout passed while OVERLAP-
                # ping are legal-by-relation (a timeline
                # label sits on its bar by design): they
                # carry no separation claim for the
                # oracle to cross-check.
                if gap < 0:
                    continue
                if best is None or gap < best[0]:
                    best = (gap, a, b)
        if best is None:
            continue
        gap, a, b = best
        checked += 1
        img_with = np.zeros((1080, 1920, 3), dtype=np.uint8)
        img_without = np.zeros((1080, 1920, 3),
                               dtype=np.uint8)
        for img, party, val in ((img_with, a, 200),
                                (img_with, b, 120),
                                (img_without, b, 120)):
            bb = party["bbox"]
            x, y = int(bb["x"]), int(bb["y"])
            w2, h2 = int(bb["w"]), int(bb["h"])
            img[y:y + h2, x:x + w2] = val
        rec_a = oracle.painted_bounds(img_with, img_without)
        if rec_a["status"] != "PASS":
            problems.append(
                f"{rec['id']}@{rec['w']}: oracle could not "
                f"recover the painted party: {rec_a}")
            continue
        pb = rec_a["bounds"]
        if not isinstance(pb, dict):
            pb = {"x": pb[0], "y": pb[1], "w": pb[2],
                  "h": pb[3]}
        rb = a["bbox"]
        edges = (abs(pb["x"] - rb["x"]), abs(pb["y"] - rb["y"]),
                 abs(pb["x"] + pb["w"] - (rb["x"] + rb["w"])),
                 abs(pb["y"] + pb["h"] - (rb["y"] + rb["h"])))
        if max(edges) > oracle.PIXEL_ORACLE_TOLERANCE_PX:
            problems.append(
                f"{rec['id']}@{rec['w']}: painted bounds "
                f"disagree with registration by {edges}")
            continue
        ogap = oracle.clearance(pb, b["bbox"])
        if ogap < -oracle.PIXEL_ORACLE_TOLERANCE_PX:
            problems.append(
                f"{rec['id']}@{rec['w']}: oracle clearance "
                f"{ogap} contradicts the layout pass")
    return checked, problems


def main():
    missing = [str(p) for p in
               (SRC / "layout.mjs", ORACLE_PATH, BATCH5_SUITE)
               if not p.exists()]
    if missing:
        print("INCOMPLETE: sweep inputs missing: "
              + ", ".join(missing))
        return EXIT_INCOMPLETE
    oracle = _load_oracle()
    configs = build_population()
    totals = {"configs": 0, "throws": 0, "clearance": 0}
    failures = []
    with tempfile.TemporaryDirectory() as td:
        planted = _run_driver({"mode": "planted"}, td)
        if planted["planted_violations"] != 1:
            failures.append(
                f"planted D4 caught "
                f"{planted['planted_violations']} clearance "
                f"violations, expected exactly 1")
        sample_ids = [f"{c['id']}@{w}"
                      for i, c in enumerate(configs)
                      if i % SAMPLE_EVERY == 0
                      for w, _ in SIZES]
        records = _run_driver(
            {"mode": "sweep", "configs": configs,
             "sizes": SIZES, "sample_ids": sample_ids}, td)
    totals["configs"] = len(records)
    if totals["configs"] != len(configs) * len(SIZES):
        failures.append(
            f"population drift: {totals['configs']} built, "
            f"expected {len(configs) * len(SIZES)}")
    for rec in records:
        if not rec["ok"]:
            if rec.get("clearance"):
                totals["clearance"] += 1
            else:
                totals["throws"] += 1
            failures.append(
                f"{rec['id']}@{rec['w']}: {rec['error'][:200]}")
    checked, problems = oracle_cross_check(
        [r for r in records if r.get("ok")], oracle)
    failures.extend(problems)
    print(f"chart sweep: {totals['configs']} configs, "
          f"{totals['throws']} throws, "
          f"{totals['clearance']} clearance violations, "
          f"oracle cross-checks {checked}, "
          f"planted D4 violations "
          f"{planted['planted_violations']}")
    print("CHART_SWEEP_TOTALS " + json.dumps(totals))
    if failures:
        for f in failures[:20]:
            print("FAIL:", f)
        return EXIT_FAIL
    if checked == 0:
        print("INCOMPLETE: no oracle cross-checks ran")
        return EXIT_INCOMPLETE
    print("CHART SWEEP: PASS")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
