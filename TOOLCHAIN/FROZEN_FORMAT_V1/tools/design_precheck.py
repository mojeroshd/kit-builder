#!/usr/bin/env python3
"""DESIGN-TIME PRE-CHECK + authoring-time small batches
(programme item (f); the E13 design-time cap pre-check idea,
parked 2026-12-03 and adopted by the whole-system synthesis).

THE DEFECT THIS CLOSES: the frozen validator's findings used
to arrive in ONE late batch — E13's first shotlist build
failed with 25 violations in five classes (statement caps,
tail rests, the NumberCard character cap, focal/face audits,
asset binding) AFTER the whole 75-shot design was written, so
the fix was a redesign round; E14's first pass was 70
findings over 33 of 75 shots. Every one of those classes is
computable from the draft cue->shot mapping the moment a
shot is designed — before sourcing, prep or render.

WHAT THIS TOOL IS: a thin driver over the validator's OWN
per-shot check functions (validate_shotlist.check_*), run on
the DRAFT mapping (the builder's assembled shotlist + pool +
cues, in either frozen shape or the pool-src list shape the
design stage holds). No cap, constant or check logic lives
here: the character caps come from src/limits.json through
the same functions the validator calls, the mechanism
constants follow the loaded limits file exactly as the
validator's A15 promotion does, and every violation is
reported in the validator's own words — so a precheck PASS
on a class means the full validator cannot fail that class
later on the same data, and a precheck FAIL names the same
violation the validator would have named at the end.

SCOPE (deliberate): the five design classes + the per-shot
audits that are deterministic from the shot/pool/cue data
alone (rendered-string audit, value<->text binding, text
fidelity of statements and quotes against the locked cues —
the QuoteCard-vs-passage validation runs here, before text
lock consequences land). Whole-shotlist properties (narration
coverage/tiling, EndCard position, asset no-repeat across the
episode, claim/banned scans, mechanism bindings) stay with
the full validator, which remains the build backstop —
unchanged.

HARNESS USE (the E14-era builder pattern): build_shotlist.py
assembles shots in a loop; after each batch is assembled the
builder calls check_design() on the shots so far (or runs
this CLI on the batch's ids with --shots) and stops on a
FAIL — the defect is named when it is written. Before the
builder writes the frozen shotlist/pool, it runs the precheck
over the FULL draft; only then do sourcing/prep/render start.

Usage:
  python3 -B tools/design_precheck.py --shotlist draft.json \
      --pool pool.json --cues cues.json [--shots E15_01,E15_02] \
      [--assets-dir DIR] [--fidelity-adjudications adj.json]

Exit 0 = PASS (the checked shots are clean on the design
classes); exit 1 = FAIL/INCOMPLETE with every violation
listed at once — never one at a time.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_parity_check as spc  # noqa: E402  (item (h): carried-field classification)
import validate_shotlist as vs  # noqa: E402

DESIGN_CLASSES = ("statement caps", "tail rests",
                  "card character caps", "focal/face audits",
                  "asset binding", "text fidelity")


def _load_pool(pool_doc):
    """Normalise the two pool shapes the design stage holds:
    the frozen manifest ({"assets": {id: entry}}) and the
    pool-src list ({"assets": [entry, ...]}). A pool-src
    entry's file is its src basename — the same file the
    frozen manifest will name {asset_id}{ext}."""
    assets = pool_doc.get("assets")
    if isinstance(assets, list):
        out = {}
        for e in assets:
            e = dict(e)
            if "file" not in e and e.get("src"):
                e["file"] = Path(e["src"]).name
            out[e.get("asset_id")] = e
        return out
    return dict(assets or {})


def check_design(shots, pool_doc, cues_doc, limits,
                 assets_dir=None, fidelity_adjudications=None,
                 only=None):
    """Run the design classes over `shots` (a list of shot
    dicts in shotlist shape). Returns a validate_shotlist
    Violations accumulator — items are the validator's own
    messages; `incomplete` names anything that could not be
    measured. `only` restricts the run to the named shot ids
    (the small-batch mode); an unknown id is itself a
    violation, never a silent skip."""
    v = vs.Violations()
    lim_t = limits["templates"]
    # The validator's successor resolution (A15): a successor
    # template reads its limits from its original's entry.
    for _succ, _base in vs.SUCCESSOR_BASE.items():
        if _base in lim_t and _succ not in lim_t:
            lim_t[_succ] = lim_t[_base]
    lim_g = limits["global"]
    cues = {s["id"]: s for s in cues_doc["spans"]}
    assets = _load_pool(pool_doc)
    synthetic = pool_doc.get("synthetic") is True

    if only is not None:
        wanted = set(only)
        known = {s.get("shot_id") for s in shots
                 if isinstance(s, dict)}
        for missing in sorted(wanted - known):
            v.add(f"{missing}: named in --shots but not "
                  f"present in the draft shotlist — the batch "
                  f"check measured nothing for it (design "
                  f"pre-check, programme item (f))")
        shots = [s for s in shots
                 if isinstance(s, dict)
                 and s.get("shot_id") in wanted]
        if not shots:
            v.add_incomplete(
                "design pre-check measured no shots — the "
                "--shots batch is empty (programme item (f))")
            return v

    checked = []
    for s in shots:
        if not isinstance(s, dict):
            v.add("design pre-check: a shot entry is not an "
                  "object — the draft mapping is not "
                  "well-formed")
            continue
        sid = s.get("shot_id") or "shot"
        bad = [k for k in ("start", "end", "duration_s")
               if not isinstance(s.get(k), (int, float))
               or isinstance(s.get(k), bool)]
        if bad:
            # The validator's structural pre-check, same words:
            # the per-shot design checks index these keys.
            v.add(f"{sid}: shot timing field(s) "
                  f"{', '.join(bad)} missing or not a number")
            continue
        tpl = s.get("template")
        if tpl not in lim_t:
            v.add(f"{sid}: unknown template {tpl}")
            continue
        checked.append(sid)
        dur = s["duration_s"]
        props = s.get("props") or {}
        # Spec parity, classification half (programme
        # item (h)): a carried field that is neither a
        # declared display field nor declared non-display
        # data is named HERE, at authoring time — a new
        # field cannot ride along unjudged the way
        # NumberCard's kicker did. The rendering half
        # (carried text vs the built manifest) runs in
        # still_preflight's spec-parity layer, where the
        # manifest exists.
        _leaves, _unclassified = spc.classify_carried(s)
        for _path in _unclassified:
            v.add(f"{sid}: carried field {_path} is "
                  f"neither a declared display field nor "
                  f"declared non-display data — classify "
                  f"it in spec_parity_check before it can "
                  f"ride along unjudged (spec parity, "
                  f"programme item (h))")
        L = lim_t[tpl]
        asset_id = s.get("asset_id")
        entry = None
        if asset_id:
            entry = assets.get(asset_id)
            if entry is None:
                v.add(f"{sid}: asset {asset_id} not in pool "
                      f"manifest")
            else:
                if entry.get("verdict") != "PASS":
                    v.add(f"{sid}: asset {asset_id} verdict "
                          f"is {entry.get('verdict')}, not PASS")
                _nar = s.get("narration") or {}
                _cue_ids = _nar.get("cue_ids") or (
                    [_nar["cue_id"]] if _nar.get("cue_id")
                    else [])
                vs.check_asset_binding(
                    v, sid, tpl, props, entry, _cue_ids, cues,
                    synthetic=synthetic)
                vs.check_focal_face(v, sid, tpl, props, entry,
                                    assets_dir)
                vs.check_face_record(v, sid, asset_id, entry)
        vs.check_rendered_strings(v, sid, props)
        vs.check_value_text_binding(v, sid, props)
        if tpl in vs.NUMBERCARD_TEMPLATES:
            vs.check_numbercard_design(v, sid, props, dur, L,
                                       lim_g, limits)
        elif tpl == "KineticStatement":
            vs.check_statement_design(v, sid, props, dur, L,
                                      lim_g, limits)
        elif tpl == "EndCard":
            vs.check_endcard_design(v, sid, props, dur, L,
                                    lim_g)
        vs.check_complexity(v, s, sid, tpl, props, asset_id,
                            limits)
    # Text fidelity (v2.7 A3) over the checked shots:
    # statements and quotes against the locked cue texts —
    # a planned QuoteCard is validated against its narration
    # passage here, at design time, not after text lock.
    fidelity_shots = [s for s in shots
                      if isinstance(s, dict)
                      and s.get("shot_id") in set(checked)]
    if fidelity_shots:
        vs.check_text_fidelity(v, fidelity_shots, cues,
                               fidelity_adjudications or {})
    return v


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True,
                    help="the DRAFT shotlist (the builder's "
                         "assembled mapping, before sourcing/"
                         "prep/render)")
    ap.add_argument("--pool", required=True,
                    help="the draft pool (frozen manifest "
                         "shape or pool-src list shape)")
    ap.add_argument("--cues", required=True)
    ap.add_argument("--shots",
                    help="comma-separated shot ids — the "
                         "small-batch mode: only these shots "
                         "are checked")
    ap.add_argument("--assets-dir",
                    help="where the pool assets live; the "
                         "focal/face geometry audit needs it "
                         "exactly as the validator does")
    ap.add_argument("--fidelity-adjudications",
                    help="JSON {shot_id: [{index, shown, "
                         "locked, reason}]} of designed "
                         "text-fidelity differences (v2.7 A3)")
    ap.add_argument("--limits",
                    default=str(Path(__file__).resolve().parent.parent
                                / "src" / "limits.json"))
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    pool_doc = json.loads(Path(args.pool).read_text())
    cues_doc = json.loads(Path(args.cues).read_text())
    limits = json.loads(Path(args.limits).read_text())
    # A15 promotion, mirrored from the validator: the
    # mechanism constants follow the limits file actually
    # loaded; a file without the section fails closed.
    _mech = limits.get("mech")
    if not isinstance(_mech, dict):
        print("design_precheck: the loaded limits file "
              "carries no 'mech' section — the A15 mechanism "
              "constants are unpromoted — failing closed")
        return 1
    vs.MECH_EARLY_TOL_S = _mech["early_tol_s"]
    vs.MECH_DRAW_CAP_S = _mech["draw_cap_s"]
    vs.MECH_MIN_REVEAL_S = _mech["min_reveal_s"]
    vs.MECH_TAIL_MAX_S = _mech["tail_max_s"]
    vs.MECH_FREEZE_MAX_S = _mech["freeze_max_s"]
    vs.MECH_SHOT_LATENESS_BUDGET_S = \
        _mech["shot_lateness_budget_s"]
    vs.MECH_ELEMENTS_PER_CUE_CAP = _mech["elements_per_cue_cap"]

    extra_adj = {}
    if args.fidelity_adjudications:
        extra_adj = json.loads(
            Path(args.fidelity_adjudications).read_text())
    only = None
    if args.shots:
        only = [x.strip() for x in args.shots.split(",")
                if x.strip()]
    v = check_design(shotlist.get("shots", []), pool_doc,
                     cues_doc, limits,
                     assets_dir=args.assets_dir,
                     fidelity_adjudications=extra_adj,
                     only=only)
    if v:
        print(f"DESIGN PRECHECK FAIL ({len(v.items)} "
              f"violations):")
        for item in v.items:
            print(f"  - {item}")
        if v.incomplete:
            vs._print_incomplete(v)
        return 1
    if v.incomplete:
        vs._print_incomplete(v)
        return 1
    n = len(only) if only else len(shotlist.get("shots", []))
    print(f"DESIGN PRECHECK PASS: {n} shot(s) clean on the "
          f"design classes ({', '.join(DESIGN_CLASSES)}) — "
          f"the full validator remains the build backstop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
