#!/usr/bin/env python3
"""template_motion_tests.py — ready templates cannot be silently
sidelined, and slideshow cannot pass as motion (owner orders
2026-12-13, RULES S23/S24).

Inventory half: contracts.json, templates.tsx TEMPLATES and the
docs/SCENE-AS-EVENT.md inventory table name exactly the same
30 templates; classification is 21 kept (12 originals + 9
successors), 1 banned (BarChart, E13+), 8 superseded (E14+);
every kept template lays out a real golden sample through
src/layout.mjs (successors under their own name on their
original's golden props — the edge-grid contract), producing
elements. Removing a template, its golden or its selection row
fails here.

Motion half: asset_mix.template_motion counts
KineticStatement/QuoteCard without a qualifying event as
slideshow; a two-box diagram, a dials diagram and an
under-connected diagram are slideshow, not motion; floating
icons NEVER qualify (deleted class, owner 2026-12-14); a
connected diagram / compare / parallax / camera_path exempt
the shot; and validate_shotlist.check_motion_mix BLOCKS an
Episode-21 (unpublished) shotlist over the 40% slideshow
cap while leaving closed episodes (<=E20) untouched. The
same suite carries the deliberate-violation proofs for the
painted-text law (64px margin, phone floors), the counter
law (no fake intermediates) and the empty-opening law.

Phase 2 half (2026-12-26, hard from Episode 29; closed
episodes never re-judged): check_template_diversity blocks
a photo share over 70%, zero animated templates, any single
animated template over 8 uses or 25% of non-photo shots,
back-to-back KineticStatement, and a numeric episode with
fewer than 4 distinct animated templates; the animated set
equals the registry's kept templates minus photo/EndCard;
check_silent_endcard blocks a missing closing EndCard, cue_ids
on an EndCard, and an EndCard starting less than 0.8 s after
the last spoken word (unmeasurable = INCOMPLETE). Every
finding rides a CORE check id, so the run exits 1.
"""
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(HERE))
import asset_mix as am  # noqa: E402
import validate_shotlist as vs  # noqa: E402

FAILS = []
RAN = [0]


def check(name, ok, detail=""):
    RAN[0] += 1
    print(("PASS  " if ok else "FAIL  ") + name
          + ("" if ok else f" — {detail}"))
    if not ok:
        FAILS.append(name)


# ---------------------------------------------------------- inventory
contracts = json.loads(
    (ROOT / "src" / "contracts.json").read_text(encoding="utf-8"))
contract_names = set(contracts["templates"])
tsx = (ROOT / "src" / "templates.tsx").read_text(encoding="utf-8")
m = re.search(r"export const TEMPLATES[^=]*=\s*\{(.*?)\};", tsx, re.S)
tsx_names = set(re.findall(r"[A-Za-z][A-Za-z0-9]*", m.group(1)))
doc = (REPO / "docs" / "SCENE-AS-EVENT.md").read_text(encoding="utf-8")
rows = re.findall(
    r"^\| ([A-Za-z][A-Za-z0-9]*) \| (kept-used|kept-unused|"
    r"successor-used|successor-unused|banned|superseded) \|",
    doc, re.M)
doc_names = [r[0] for r in rows]
classes = dict(rows)

check("inventory: contracts == templates.tsx == selection table",
      contract_names == tsx_names == set(doc_names)
      and len(doc_names) == len(set(doc_names)),
      f"contracts-only={sorted(contract_names - tsx_names)} "
      f"tsx-only={sorted(tsx_names - contract_names)} "
      f"doc-missing={sorted(contract_names - set(doc_names))} "
      f"doc-extra={sorted(set(doc_names) - contract_names)}")
kept = {n for n, c in classes.items()
        if c.startswith(("kept-", "successor-"))}
check("inventory: 30 total = 21 kept + 1 banned + 8 superseded",
      len(classes) == 30 and len(kept) == 21
      and classes.get("BarChart") == "banned"
      and sum(c == "superseded" for c in classes.values()) == 8
      and {n for n, c in classes.items() if c == "superseded"}
      == set(vs.SUPERSEDED_TEMPLATES),
      str(classes))
check("inventory: successors in table == validator successors",
      {n for n, c in classes.items() if c.startswith("successor-")}
      == vs.SUCCESSOR_TEMPLATES)

# ------------------------------------------- golden sample per kept
goldens = json.loads(
    (ROOT / "goldens" / "golden-props.json").read_text(encoding="utf-8"))
base = {}
for s in goldens["shots"]:
    base.setdefault(s["template"], s)
samples = []
for name in sorted(kept):
    src = base.get(name) or base.get(vs.SUCCESSOR_BASE.get(name, ""))
    check(f"sample exists: {name}", src is not None,
          "no golden props for kept template or its base")
    if src is not None:
        shot = copy.deepcopy(src)
        shot["template"] = name
        shot["shot_id"] = f"T-{name}"
        samples.append(shot)

NODE = r"""
const [src, file] = process.argv.slice(1);
const { layoutShot } = await import(src + '/layout.mjs');
const fs = await import('node:fs');
const shots = JSON.parse(fs.readFileSync(file, 'utf8'));
const env = { width: 1920, height: 1080, fps: 30 };
const out = shots.map((shot) => {
  try {
    const l = layoutShot(shot, env);
    return { template: shot.template, ok: true,
             elements: (l.elements || []).length };
  } catch (e) {
    return { template: shot.template, ok: false,
             error: String(e && e.message || e) };
  }
});
process.stdout.write(JSON.stringify(out));
"""
with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False) as fh:
    json.dump(samples, fh)
    tmp = fh.name
try:
    r = subprocess.run(
        ["node", "--input-type=module", "-e", NODE,
         str(ROOT / "src"), tmp],
        capture_output=True, text=True)
finally:
    os.unlink(tmp)
if r.returncode:
    check("golden layout bridge runs", False, r.stderr[-400:])
    laid = []
else:
    laid = json.loads(r.stdout)
for res in laid:
    check(f"sample lays out: {res['template']}",
          res["ok"] and res["elements"] > 0, str(res))
check("samples: every kept template laid out (21 of 21)",
      len(laid) == 21 and all(x["ok"] for x in laid),
      f"{sum(x['ok'] for x in laid)} of {len(laid)}")

# ------------------------------------------------------------- motion
def shot(tpl, props=None, sid="S"):
    return {"shot_id": sid, "template": tpl, "duration_s": 6.0,
            "props": props or {}}


def diagram(n, e):
    return {"diagram": {
        "nodes": [{"text": f"N{i}"} for i in range(n)],
        "edges": [[i, i + 1] for i in range(e)],
        "steps": [0.5 * (i + 1) for i in range(n)]}}


def _validator_refuses_icons_dials_2node():
    cases = [
        {"icons": [{"name": "bank", "at": 0.5}]},
        {"diagram": {"layout": "dials",
                     "nodes": [{"text": "A"}, {"text": "B"},
                               {"text": "C"}],
                     "edges": [], "steps": [0.5, 1.0, 1.5]}},
        {"diagram": {"layout": "chain",
                     "nodes": [{"text": "A"}, {"text": "B"}],
                     "edges": [[0, 1]], "steps": [0.5, 1.0]}},
    ]
    for props in cases:
        v = vs.Violations()
        vs.check_contract_fields(
            v, shot("KineticStatement", props), "S",
            "KineticStatement", props,
            {"templates": {"KineticStatement": {}}})
        if not v.findings:
            return False
    return True


check("motion: bare Kinetic is slideshow",
      am.is_slideshow(shot("KineticStatement")))
check("motion: bare QuoteCard is slideshow",
      am.is_slideshow(shot("QuoteCard")))
check("motion: two-box diagram is slideshow, not motion",
      am.is_slideshow(shot("KineticStatement", diagram(2, 1)))
      and am.diagram_quality(shot("KineticStatement", diagram(2, 1)))
      == "fake")
check("motion: 3 nodes / 1 edge is under-connected fake",
      am.is_slideshow(shot("KineticStatement", diagram(3, 1))))
check("motion: 3 nodes / 2 edges / 3 steps qualifies",
      not am.is_slideshow(shot("KineticStatement", diagram(3, 2))))
check("motion: floating icons never qualify (deleted class)",
      am.is_slideshow(shot(
          "KineticStatement",
          {"icons": [{"name": "bank", "at": 0.5, "label": "FED"},
                     {"name": "dollar", "at": 1.5, "label": "$"}]}))
      and not am.has_qualifying_event(shot(
          "KineticStatement",
          {"icons": [{"name": "bank", "at": 0.5},
                     {"name": "dollar", "at": 1.5}]})))
check("motion: static NumberCard is slideshow, counting is not",
      am.is_slideshow(shot("NumberCard2",
                           {"value": {"text": "$35"}}))
      and not am.is_slideshow(shot(
          "NumberCard2",
          {"value": {"text": "$35", "count": True,
                     "anchors": [{"at": 1, "value": 100},
                                 {"at": 2, "value": 35}]}})))
check("motion: identical camera keys are not a move",
      am.is_slideshow(shot(
          "KineticStatement",
          {"camera_path": {"keys": [
              {"at": 0, "scale": 1.0, "x": 0, "y": 0},
              {"at": 3, "scale": 1.0, "x": 0, "y": 0}]}})))
check("motion: empty icons do not qualify",
      am.is_slideshow(shot("KineticStatement", {"icons": []})))
check("motion: dials diagram is fake, never motion",
      am.diagram_quality(shot("KineticStatement", {
          "diagram": {"layout": "dials",
                      "nodes": [{"text": "A"}, {"text": "B"},
                                {"text": "C"}],
                      "edges": [], "steps": [0.5, 1.0, 1.5]}}))
      == "fake"
      and am.is_slideshow(shot("KineticStatement", {
          "diagram": {"layout": "dials",
                      "nodes": [{"text": "A"}, {"text": "B"},
                                {"text": "C"}],
                      "edges": [], "steps": [0.5, 1.0, 1.5]}})))
check("motion: edges clustered on a subset strand a node = fake",
      am.diagram_quality(shot("KineticStatement", {
          "diagram": {"layout": "web",
                      "nodes": [{"text": n} for n in "ABCD"],
                      "edges": [[0, 1], [1, 2], [0, 2]],
                      "steps": [0.5, 1.0, 1.5, 2.0]}})) == "fake")
check("motion: validator refuses props.icons / dials / 2-node",
      _validator_refuses_icons_dials_2node())
check("motion: compare qualifies",
      not am.is_slideshow(shot(
          "QuoteCard",
          {"compare": {"items": [{"label": "A", "value": 1},
                                 {"label": "B", "value": 2}]}})))
check("motion: faces alone do not qualify",
      am.is_slideshow(shot(
          "KineticStatement", {"faces": [{"x0": 0, "y0": 0,
                                           "x1": 1, "y1": 1}]})))
check("motion: chart/map/doc templates are not slideshow",
      not any(am.is_slideshow(shot(t)) for t in
              ("MapShot", "AreaCompare", "MoneyFlow2", "DocPage",
               "PhotoFull")))

# Deliberate violation: an E21 shotlist that is mostly slideshow
# (the E19-E21 shape) must BLOCK (E21 is unpublished); the same
# list at E20 (closed) must not be re-judged; a compliant list
# must pass.
bad = [shot("KineticStatement", sid=f"K{i}") for i in range(6)] \
    + [shot("QuoteCard", diagram(2, 1), sid="Q0")] \
    + [shot("MapShot", sid="M0"), shot("AreaCompare", sid="A0"),
       shot("EndCard", sid="E0")]
mix = am.template_motion(bad)
check("motion: mix counts slideshow 7 of 9, fake diagram 1",
      mix["slideshow_shots"] == 7 and mix["shots"] == 9
      and mix["diagram_fake_shots"] == 1, str(mix))
for ep, want in ((20, 0), (21, 1), (22, 1)):
    v = vs.Violations()
    vs.check_motion_mix(v, bad, ep)
    check(f"motion: E{ep} slideshow-heavy list "
          f"{'blocks' if want else 'closed, not re-judged'}",
          (len(v.findings) >= want if want else not v.findings)
          and all(f["check_id"] == "validator.template_contracts"
                  for f in v.findings),
          str(v.findings))
good = [shot("KineticStatement", diagram(3, 2), sid="K0"),
        shot("KineticStatement", sid="K1"),
        shot("MapShot", sid="M0"), shot("MoneyFlow2", sid="F0"),
        shot("ShareDonut2", sid="D0"), shot("EndCard", sid="E0")]
v = vs.Violations()
vs.check_motion_mix(v, good, 21)
check("motion: compliant E21 list passes", not v.findings,
      str(v.findings))

# Owner viewing 2026-12-15 deliberate violations: transcript
# statement, centred quote over photo, diagram sync offset.
_ov = [
    shot("KineticStatement",
         {"statement": {"text": " ".join(["word"] * 20)}},
         sid="OV1"),
    shot("QuoteCard", {"quote": {"text": "q"}}, sid="OV2"),
    shot("PhotoFull",
         {"diagram": {"layout": "chain", "steps": [0.1, 1.1],
                      "step_anchors": [None,
                                       {"word": "household",
                                        "onset_s": 8.0}],
                      "nodes": [{"text": "A"}, {"text": "B"}]}},
         sid="OV3"),
]
_ov[1]["asset"] = {"file": "x.jpg"}
_vov = vs.Violations()
vs.check_owner_viewing(_vov, _ov, 21)
check("owner-viewing: transcript/centred-quote/sync-offset block",
      len(_vov.findings) >= 3, str(_vov.findings))
_vov2 = vs.Violations()
vs.check_owner_viewing(_vov2, _ov, 20)
check("owner-viewing: closed episode not re-judged",
      not _vov2.findings, str(_vov2.findings))

# --- QuoteCard zone (owner 2026-12-27): 'lower' seats the quote
# low only over a photo asset; an asset-less card (banked
# QUOTE_BACKDROPS, glowing horizon at ~0.68 H) always centres at
# 0.47 H, above the horizon line.
NODE_QZ = r"""
const [src, file] = process.argv.slice(1);
const { layoutShot } = await import(src + '/layout.mjs');
const fs = await import('node:fs');
const env = { width: 1920, height: 1080, fps: 30 };
const out = {};
for (const s of JSON.parse(fs.readFileSync(file, 'utf8'))) {
  const q = layoutShot(s, env).elements.find(
    (e) => e.kind === 'text' && e.role === 'quote');
  out[s.shot_id] = q ? q.bbox.y + q.bbox.h / 2 : null;
}
process.stdout.write(JSON.stringify(out));
"""
_qz = []
if base.get("QuoteCard") is not None:
    for _sid, _asset in (("QZ-bare", None), ("QZ-photo", {"file": "x.jpg"})):
        _s = copy.deepcopy(base["QuoteCard"])
        _s["shot_id"] = _sid
        _s["props"]["quote"]["zone"] = "lower"
        _s.pop("asset", None)
        if _asset:
            _s["asset"] = _asset
        _qz.append(_s)
with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False) as fh:
    json.dump(_qz, fh)
    _qz_tmp = fh.name
try:
    r = subprocess.run(["node", "--input-type=module", "-e", NODE_QZ,
                        str(ROOT / "src"), _qz_tmp],
                       capture_output=True, text=True)
finally:
    os.unlink(_qz_tmp)
_qy = json.loads(r.stdout) if r.returncode == 0 else {}
check("quote zone: lower with no asset centres above the 0.68 horizon",
      isinstance(_qy.get("QZ-bare"), (int, float))
      and _qy["QZ-bare"] < 1080 * 0.55, str(_qy) + r.stderr[-300:])
check("quote zone: lower with a photo asset still seats low (~0.68)",
      isinstance(_qy.get("QZ-photo"), (int, float))
      and 1080 * 0.58 < _qy["QZ-photo"] < 1080 * 0.75,
      str(_qy) + r.stderr[-300:])

# --- painted-text / counter / opening deliberate violations ---
NODE2 = r"""
const [src] = process.argv.slice(1);
const { layoutShot, assertPaintedText } = await import(src + '/layout.mjs');
const { anchoredCountValue } = await import(src + '/format.mjs');
const env = { width: 1920, height: 1080, fps: 30 };
const out = {};
const attempt = (name, fn) => {
  try { fn(); out[name] = 'laid-out'; }
  catch (e) { out[name] = String(e && e.message || e); }
};
// Margin: text flush to the frame edge must throw.
attempt('margin', () => assertPaintedText('T', [
  { id: 'T:x', kind: 'text', role: 'caption', text: 'X',
    fontSize: 40, bbox: { x: 10, y: 100, w: 200, h: 48 } }],
  { W: 1920, H: 1080, s: 1 }));
attempt('margin_ok', () => assertPaintedText('T', [
  { id: 'T:x', kind: 'text', role: 'caption', text: 'X',
    fontSize: 40, bbox: { x: 64, y: 64, w: 200, h: 48 } }],
  { W: 1920, H: 1080, s: 1 }));
// Phone floors: essential 28px and credit 26px must throw;
// attribution at 30px passes.
attempt('floor_essential', () => assertPaintedText('T', [
  { id: 'T:x', kind: 'text', role: 'caption', text: 'X',
    fontSize: 28, bbox: { x: 100, y: 100, w: 200, h: 34 } }],
  { W: 1920, H: 1080, s: 1 }));
attempt('floor_credit', () => assertPaintedText('T', [
  { id: 'T:c', kind: 'credit', text: 'X', fontSize: 26,
    bbox: { x: 64, y: 960, w: 300, h: 40 } }],
  { W: 1920, H: 1080, s: 1 }));
attempt('floor_attribution_ok', () => assertPaintedText('T', [
  { id: 'T:a', kind: 'text', role: 'attribution', text: 'X',
    fontSize: 30, bbox: { x: 100, y: 900, w: 200, h: 36 } }],
  { W: 1920, H: 1080, s: 1 }));
// Chart axis label (BEFORE) flush to the edge must throw.
attempt('margin_chart_label', () => assertPaintedText('T', [
  { id: 'T:chart', kind: 'chart', geometry: { labels: [
    { text: 'BEFORE', role: 'axis-label', size: 36,
      x: 20, y: 100, w: 140, h: 43 }] } }],
  { W: 1920, H: 1080, s: 1 }));
// Counter: anchored value steps only through real anchors.
const anchors = [{ value: 2.90, at: 0.5 }, { value: 11.65, at: 2.5 }];
out.counter_mid = anchoredCountValue(anchors, 1.5);
out.counter_at = anchoredCountValue(anchors, 2.5);
// Empty opening: diagram first node at 1.5s (no title) throws;
// compare first item at 1.5s throws; settled chart throws.
attempt('opening_diagram', () => layoutShot({
  shot_id: 'T-O', template: 'KineticStatement', duration_s: 8,
  asset: { file: 'x.jpg' },
  props: { statement: { text: 'A claim', reveal: [0.1, 0.6], out: 8 },
           diagram: { layout: 'chain',
             nodes: [{ text: 'A' }, { text: 'B' }, { text: 'C' }],
             edges: [{ from: 0, to: 1 }, { from: 1, to: 2 }],
             steps: [1.5, 2.5, 3.5], out: 8 } } }, env));
attempt('opening_compare', () => layoutShot({
  shot_id: 'T-C', template: 'NumberCard2', duration_s: 8,
  asset: { file: 'x.jpg' },
  props: { compare: { items: [
    { label: 'A', value: 1, text: '$1', at: 1.5 },
    { label: 'B', value: 2, text: '$2', at: 2.5 }] } } }, env));
process.stdout.write(JSON.stringify(out));
"""
r = subprocess.run(["node", "--input-type=module", "-e", NODE2,
                    str(ROOT / "src")],
                   capture_output=True, text=True)
res = json.loads(r.stdout) if r.returncode == 0 else {}
check("painted: text within 64px of edge blocks",
      "safe margin" in res.get("margin", ""), str(res))
check("painted: text at exactly 64px passes",
      res.get("margin_ok") == "laid-out", str(res))
check("painted: essential text under 36px blocks",
      "phone floor" in res.get("floor_essential", ""), str(res))
check("painted: credit under 30px blocks",
      "phone floor" in res.get("floor_credit", ""), str(res))
check("painted: attribution at 30px passes",
      res.get("floor_attribution_ok") == "laid-out", str(res))
check("painted: chart axis label flush to edge blocks",
      "safe margin" in res.get("margin_chart_label", ""), str(res))
check("counter: counts smoothly between anchors, lands exact",
      2.90 < res.get("counter_mid", 0) < 11.65
      and res.get("counter_at") == 11.65, str(res))
check("opening: diagram first node after 0.6s blocks",
      "empty opening" in res.get("opening_diagram", ""), str(res))
check("opening: compare first item after 0.6s blocks",
      "empty opening" in res.get("opening_compare", ""), str(res))

# --- addendum deliberate violations ---
# limits.json <-> limits.mjs parity: a silent merge breaking
# one twin (and the goldens) must redden here.
_limits_json = json.loads((ROOT / "src/limits.json").read_text())
_mjs = (ROOT / "src/limits.mjs").read_text()
_limits_mjs = json.loads(
    _mjs.split("export const LIMITS = ", 1)[1].rstrip().rstrip(";"))
check("limits: limits.json and limits.mjs are identical twins",
      _limits_json == _limits_mjs)
check("limits: phone floors never lowered",
      _limits_json["global"]["essential_text_min_px_at_1080"] >= 36
      and _limits_json["global"]["credit_text_min_px_at_1080"] >= 30
      and _limits_json["global"]["safe_margin_px_at_1080"] >= 64)
# First connector <=1.2s (validator half; layout in NODE2 kin).
_v = vs.Violations()
vs.check_motion_mix(_v, [
    shot("KineticStatement", {"diagram": {
        "layout": "chain",
        "nodes": [{"text": n} for n in "ABC"],
        "edges": [[0, 1], [1, 2]],
        "steps": [0.3, 0.9, 1.5]}}),
    shot("KineticStatement", {"diagram": {
        "layout": "chain",
        "nodes": [{"text": n} for n in "ABC"],
        "edges": [[0, 1], [1, 2]],
        "steps": [0.3, 0.9, 1.5]}}),
], 21)
check("motion: near-duplicate consecutive diagrams block",
      any("near-duplicates" in f["text"]
          for f in _v.findings),
      str(_v.findings))
_v2 = vs.Violations()
vs.check_motion_mix(_v2, [
    {"shot_id": f"S{i}", "template": "KineticStatement",
     "duration_s": 5, "props": {"diagram": {
         "layout": "chain",
         "nodes": [{"text": f"N{i}{j}"} for j in range(3)],
         "edges": [[0, 1], [1, 2]],
         "steps": [0.3, 0.9, 1.5]}}}
    for i in range(4)], 21)
check("motion: text-on-matte over cap blocks",
      any("text-on-matte" in f["text"]
          for f in _v2.findings),
      str(_v2.findings))
# Director gate deliberate violations.
_dir_shots = [
    {"shot_id": f"E21_{i:02d}", "template": tpl,
     "duration_s": 6, "asset": {"file": "x.jpg"}, "props": {}}
    for i, tpl in enumerate(
        ["PhotoFull", "MapShot", "PhotoCard",
         "MoneyFlow2", "DocPage", "AreaCompare",
         "PhotoFull", "TimelineChart2", "PhotoCard",
         "UnitGrid2", "LineChart"])]
_vd = vs.Violations()
vs.check_direction(_vd, _dir_shots, 21, None)
check("director: no director pass refuses",
      any("no chapter map" in f["text"] for f in _vd.findings),
      str(_vd.findings))
_vd2 = vs.Violations()
vs.check_direction(_vd2, _dir_shots, 21, {
    "chapters": [{"title": "A"}, {"title": "B"}],
    "seam": {"shot_id": "E21_02", "hold_s": 0.5}})
check("director: seam without chapter beat refuses",
      any("seam has no chapter beat" in f["text"]
          for f in _vd2.findings), str(_vd2.findings))
_vd3 = vs.Violations()
vs.check_direction(_vd3, [
    {"shot_id": f"S{i}", "template": "KineticStatement",
     "duration_s": 6, "props": {}} for i in range(4)], 21, {
    "chapters": [{"title": "A"}, {"title": "B"}],
    "seam": {"shot_id": "S2", "hold_s": 1.5}})
check("director: matte >40% and asset-backed <55% refuse",
      any("text-on-matte" in f["text"] for f in _vd3.findings)
      and any("asset-backed" in f["text"]
              for f in _vd3.findings), str(_vd3.findings))
_vd4 = vs.Violations()
vs.check_direction(_vd4, _dir_shots, 21, {
    "chapters": [{"title": "A"}, {"title": "B"}],
    "seam": {"shot_id": "E21_02", "hold_s": 1.5}})
check("director: compliant pass seals", not _vd4.findings,
      str(_vd4.findings))
# D1-D11 style sequence gates.
def _dir_case(shots, director):
    v = vs.Violations()
    vs.check_direction(v, shots, 21, director)
    return [f["text"] for f in v.findings]
_good_dir = {"chapters": [{"title": "A"}, {"title": "B"}],
             "seam": {"shot_id": "E21_02", "hold_s": 1.6}}
check("D5 seam 5s dead air refuses",
      any("seam" in x for x in _dir_case(
          _dir_shots, {**_good_dir, "seam": {
              "shot_id": "E21_02", "hold_s": 5.0}})))
check("D6 diagrams over 12 refuse",
      any("diagram shots > 12" in x for x in _dir_case(
          [{"shot_id": f"S{i}", "template": "PhotoFull",
            "duration_s": 5, "asset": {"file": "x.jpg"},
            "props": {"diagram": {"layout": "chain",
                                  "purpose": "flow"}}}
           for i in range(13)], _good_dir)))
check("D7 diagram without purpose refuses",
      any("purpose" in x for x in _dir_case(
          [{**_dir_shots[0], "props": {"diagram": {
              "layout": "chain"}}}], _good_dir)))
check("D8 decorative transition refuses",
      any("transition" in x for x in _dir_case(
          [{**_dir_shots[0],
            "transition_in": {"kind": "spin"}}], _good_dir)))
check("D9 same-template run over 3 refuses",
      any("same-template" in x for x in _dir_case(
          [{"shot_id": f"S{i}", "template": "PhotoFull",
            "duration_s": 5, "asset": {"file": "x.jpg"},
            "props": {}} for i in range(4)], _good_dir)))
check("D10 floating-icon shot is bare matte, not backed",
      am.director_metrics([
          {"shot_id": "S", "template": "KineticStatement",
           "duration_s": 5, "asset": {"file": "x.jpg"},
           "props": {"icons": [{"name": "bank"}]}}])
      ["asset_backed_runtime_pct"] == 0.0)
# R0-R8 style: seam derived from voice record, pull list.
_seam_shots = [
    {"shot_id": "E21_01", "template": "PhotoFull",
     "start": 0, "end": 100, "duration_s": 100,
     "asset": {"file": "a.jpg"}, "props": {}},
    {"shot_id": "E21_02", "template": "PhotoCard",
     "start": 100, "end": 101.6, "duration_s": 1.6,
     "asset": {"file": "b.jpg"}, "props": {}},
    {"shot_id": "E21_03", "template": "DocPage",
     "start": 101.6, "end": 200, "duration_s": 98.4,
     "asset": {"file": "c.jpg"}, "props": {}}]
_voice = [{"part": 1, "status": "OK", "duration_s": 100.0},
          {"part": 2, "status": "OK", "duration_s": 90.0}]
check("R-seam derived split+breath from voice record",
      am.derive_seam(_voice, _seam_shots) == {
          "split_s": 100.0, "shot_id": "E21_02",
          "breath_s": 1.6, "asset_backed": True})
_vr = vs.Violations()
vs.check_direction(_vr, _seam_shots, 21, _good_dir,
                       voice_rows=_voice,
                       pool={"assets": {}})
check("R-seam derived chapter beat passes",
      not any("seam" in f["text"] for f in _vr.findings),
      str(_vr.findings))
_vr2 = vs.Violations()
vs.check_direction(
    _vr2, _seam_shots, 21,
    {**_good_dir, "images": ["missing.jpg"]},
    voice_rows=_voice, pool={"assets": {}})
check("R-pull-list image absent from pool refuses",
      any("pull-list" in f["text"] for f in _vr2.findings),
      str(_vr2.findings))
_vr3 = vs.Violations()
vs.check_direction(_vr3, _seam_shots, 21, _good_dir,
                       voice_rows=[], pool={"assets": {}})
check("R-no voice record fails closed",
      any("derived narration seam" in f["text"]
          for f in _vr3.findings), str(_vr3.findings))
check("D11 closed episode not re-judged",
      _dir_case(_dir_shots, None) != []
      and vs.check_direction(
          vs.Violations(), _dir_shots, 20, None) is None)
check("identity: packet path declares the episode",
      vs._packet_episode(
          "docs/ledger/task/e21-petrodollar/shotlist.json") == 21
      and vs._packet_episode("/tmp/lab/shotlist.json") is None)

# --- Phase 2 section 2: template-diversity HARD gate (from E29) ---
# Deliberate violations, one rule each; the compliant list
# passes; closed episodes (<=E28) are never re-judged; every
# finding rides a CORE check id, so the run exits 1 (hard).
import inspect  # noqa: E402
import lean_contract as _lc  # noqa: E402

_DIV_EP = vs.TEMPLATE_DIVERSITY_FROM_EPISODE


def _dseq(tpls, start=0.0, dur=5.0):
    out, t = [], start
    for i, tpl in enumerate(tpls):
        out.append({"shot_id": f"E29_{i + 1:02d}", "template": tpl,
                    "start": round(t, 3), "end": round(t + dur, 3),
                    "duration_s": dur, "props": {},
                    "narration": ({"cue_ids": []} if tpl == "EndCard"
                                  else {"cue_id": f"E29_C{i + 1}"})})
        t += dur
    return out


def _div(shots, ep=_DIV_EP, numeric=None):
    v = vs.Violations()
    vs.check_template_diversity(v, shots, ep,
                                numeric_evidence=numeric)
    return v


def _texts(v):
    return [f["text"] for f in v.findings]


_P, _K = "PhotoCard", "KineticStatement"
_div_good = _dseq([_P, _K, "PhotoFull", "NumberCard2", _P, "MapShot",
                   _P, "TimelineChart2", _P, "DocPage", _K,
                   "MoneyFlow2", _P, "QuoteCard", "ShareDonut2", _P,
                   "EndCard"])
_ev_good = vs.numeric_claim_evidence(_div_good)
check("diversity: compliant E29 list passes (numeric episode)",
      bool(_ev_good) and not _div(_div_good, numeric=_ev_good).findings,
      str(_div(_div_good, numeric=_ev_good).findings))
check("diversity: era constant is episode 29 (E1-E28 sealed)",
      _DIV_EP == 29 and vs.SILENT_ENDCARD_FROM_EPISODE == 29)

# 1. photo share > 70% (non-photo kept at 4 distinct x 25%).
_v = _div(_dseq([_P] * 11 + [_K, "NumberCard2", "MapShot",
                              "TimelineChart2", "EndCard"]),
          numeric=["x"])
check("diversity: PhotoCard/PhotoFull over 70% blocks",
      len(_v.findings) == 1 and "over the 70% cap" in _texts(_v)[0]
      and "11 of 15" in _texts(_v)[0], str(_texts(_v)))
_v = _div(_dseq([_P] * 7 + [_K, "NumberCard2", "MapShot",
                             "TimelineChart2"]), numeric=["x"])
check("diversity: photo share 7 of 11 (63.6%) passes",
      not _v.findings, str(_texts(_v)))

# 2. zero animated templates.
_zero = _dseq([_P, "BarChart", _P, "TimelineChart", "MoneyFlow",
               "EndCard"])
_v = _div(_zero)
check("diversity: 0 animated templates blocks",
      any("0 animated templates" in x for x in _texts(_v)),
      str(_texts(_v)))

# 3. single template over 8 uses (at exactly 25% of non-photo).
_cap = (["TimelineChart2", "MapShot", "DocPage", "MoneyFlow2"] * 8
        + ["TimelineChart2", "ShareDonut2", "ShareDonut2",
           "ShareDonut2"])
_v = _div(_dseq(_cap), numeric=["x"])
check("diversity: one template used 9 times blocks (8-use cap)",
      _texts(_v) and all("TimelineChart2 is used 9 times" in x
                         for x in _texts(_v)), str(_texts(_v)))
_v = _div(_dseq(["TimelineChart2", "MapShot", "DocPage",
                 "MoneyFlow2"] * 8), numeric=["x"])
check("diversity: 8 uses at exactly 25% passes", not _v.findings,
      str(_texts(_v)))

# 3b. lowered cap from Episode 30: KineticStatement and
# TimelineChart2 at most 3 uses each (E29 sealed keeps 8).
check("diversity: lowered-cap constants (3 uses from E30)",
      vs.CAPPED_TEMPLATE_MAX_USES == 3
      and vs.CAPPED_TEMPLATE_FROM_EPISODE == 30
      and tuple(vs.CAPPED_TEMPLATES) == (_K, "TimelineChart2"))
_four30 = ["MapShot", "DocPage", "MoneyFlow2", "ShareDonut2"]
for _tpl in (_K, "TimelineChart2"):
    _seq = []
    for i in range(4):
        _seq += [_tpl] + _four30 + [_P]
    _v = _div(_dseq(_seq), ep=30, numeric=["x"])
    check(f"diversity E30: {_tpl} used 4 times blocks (3-use cap)",
          any(f"{_tpl} is used 4 times, over the 3-use cap" in x
              for x in _texts(_v)), str(_texts(_v)))
    _v = _div(_dseq(_seq[:-6]), ep=30, numeric=["x"])
    check(f"diversity E30: {_tpl} used 3 times passes",
          not _v.findings, str(_texts(_v)))
    _v = _div(_dseq(_seq), ep=29, numeric=["x"])
    check(f"diversity E29 (sealed): {_tpl} used 4 times keeps 8-use cap",
          not any("-use cap" in x for x in _texts(_v)),
          str(_texts(_v)))
_v = _div(_dseq((["MapShot", "DocPage", "MoneyFlow2", "ShareDonut2"]
                 * 4)), ep=30, numeric=["x"])
check("diversity E30: other animated templates keep the 8-use cap",
      not _v.findings, str(_texts(_v)))

# 4. single template over 25% of non-photo shots.
_v = _div(_dseq(["TimelineChart2", "MapShot", "TimelineChart2",
                 "DocPage", "TimelineChart2", "MoneyFlow2", _P, _P]),
          numeric=["x"])
check("diversity: one template over 25% of non-photo blocks",
      _texts(_v) and all("TimelineChart2 is 3 of 6 non-photo" in x
                         for x in _texts(_v)), str(_texts(_v)))

# 5. back-to-back KineticStatement.
_v = _div(_dseq([_K, _K, "MapShot", "DocPage", "TimelineChart2",
                 "MoneyFlow2", "ShareDonut2", "NumberCard2"]),
          numeric=["x"])
check("diversity: back-to-back KineticStatement blocks",
      len(_v.findings) == 1
      and "back-to-back KineticStatement shots E29_01 -> E29_02"
      in _texts(_v)[0], str(_texts(_v)))
_v = _div(_dseq([_K, "MapShot", _K, "DocPage", "TimelineChart2",
                 "MoneyFlow2", "ShareDonut2", "NumberCard2"]),
          numeric=["x"])
check("diversity: separated KineticStatements pass",
      not _v.findings, str(_texts(_v)))

# 6. numeric episode with fewer than 4 distinct animated.
_three = _dseq([_P, "NumberCard2", _P, "MapShot", _P, "DocPage",
                "EndCard"])
_v_num = _div(_three, numeric=vs.numeric_claim_evidence(_three))
_v_non = _div(_three, numeric=[])
check("diversity: numeric episode with 3 distinct animated blocks",
      any("numeric/financial/statistical claims" in x
          and "uses 3 distinct" in x for x in _texts(_v_num))
      and not any("numeric/financial" in x for x in _texts(_v_non)),
      str(_texts(_v_num)))
check("numeric evidence: narration money/percent/scale detected",
      vs.numeric_claim_evidence(
          [], {"C1": {"text": "The reserve fell to sixty-three "
                              "million."}})
      and vs.numeric_claim_evidence(
          [], {"C1": {"text": "a tax of one percent"}})
      and vs.numeric_claim_evidence(
          [], {"C1": {"text": "It cost forty dollars."}})
      and vs.numeric_claim_evidence(
          [], {"C1": {"text": "It cost $40 then."}}))
check("numeric evidence: ledger designation and displayed figure",
      vs.numeric_claim_evidence([], None, {"C3": {65000000.0}})
      and vs.numeric_claim_evidence(
          [{"shot_id": "S", "template": "PhotoCard",
            "props": {"card": {"title": "$65,000,000 IN GOLD"}}}]))
check("numeric evidence: dates and plain narration are not claims",
      vs.numeric_claim_evidence(
          [{"shot_id": "S", "template": "PhotoCard", "props": {}}],
          {"C1": {"text": "In 1913 the Senate voted, and the "
                          "dollar changed."}},
          {"C2": None}) == [])

# 7. closed episodes never re-judged; every finding is core.
_bad_all = _dseq([_P] * 12 + [_K, _K] + ["NumberCard2"] * 3)
check("diversity: closed E28 / no identity not re-judged",
      not _div(_bad_all, ep=28, numeric=["x"]).findings
      and not _div(_bad_all, ep=None, numeric=["x"]).findings)
_v = _div(_bad_all, numeric=["x"])
check("diversity: violations ride a CORE check id (hard fail)",
      _v.findings and all(
          f["check_id"] == "validator.template_contracts"
          and f["check_id"] in _lc.CORE_IDS for f in _v.findings),
      str(_v.findings))

# 8. the animated set is the real registry (templates.tsx).
_kept_doc = {n for n, c in classes.items()
             if c.startswith(("kept-", "successor-"))}
check("diversity: animated set is registered in templates.tsx",
      vs.ANIMATED_TEMPLATES <= tsx_names,
      str(sorted(vs.ANIMATED_TEMPLATES - tsx_names)))
check("diversity: animated set = kept templates minus photo/EndCard",
      vs.ANIMATED_TEMPLATES
      == _kept_doc - vs.PHOTO_TEMPLATES - {"EndCard"}
      and not vs.ANIMATED_TEMPLATES & set(vs.SUPERSEDED_TEMPLATES)
      and "BarChart" not in vs.ANIMATED_TEMPLATES,
      str(sorted(vs.ANIMATED_TEMPLATES
                 ^ (_kept_doc - vs.PHOTO_TEMPLATES - {"EndCard"}))))

# --- Cinematic floor (owner 2026-12-29, hard from E34) ---
# Photo cap 55%, >=4 transition_in (dissolve/push/wipe), >=2
# parallax/camera_path motion shots, >=1 banded DocPage when any
# DocPage exists. Closed episodes (<E34) keep the old rules.
_CF = vs.CINEMATIC_FLOOR_FROM_EPISODE
_PAR = {"layers": [{"file": "bg.png", "depth": 0.2},
                   {"file": "fg.png", "depth": 1.0}]}
_CAM = {"keys": [{"t": 0, "scale": 1.0, "x": 0.5, "y": 0.5},
                 {"t": 1, "scale": 1.3, "x": 0.4, "y": 0.45}]}


def _cine():
    s = _dseq([_P, _K, "NumberCard2", _P, "MapShot", "DocPage",
               "TimelineChart2", _P, "QuoteCard", "MoneyFlow2", _P,
               "ShareDonut2", "EndCard"])
    for i, kind in ((1, "dissolve"), (4, "push"), (6, "wipe"),
                    (9, "dissolve")):
        s[i]["transition_in"] = {"kind": kind, "dur_s": 0.6}
    s[0]["props"] = {"parallax": copy.deepcopy(_PAR)}
    s[3]["props"] = {"camera_path": copy.deepcopy(_CAM)}
    s[5]["props"] = {"passage": {"lines": [2, 3]}}
    return s


def _cf(shots, ep=_CF):
    v = vs.Violations()
    vs.check_template_diversity(v, shots, ep, numeric_evidence=["x"])
    vs.check_cinematic_floor(v, shots, ep)
    return v


import copy  # noqa: E402
check("cinematic floor: constants (E34, 55%, 4 transitions, 2 motion)",
      _CF == 34 and vs.PHOTO_SHARE_CAP_PCT == 55.0
      and vs.PHOTO_SHARE_CAP_PCT_LEGACY == 70.0
      and vs.CINEMATIC_MIN_TRANSITIONS == 4
      and vs.CINEMATIC_MIN_MOTION_SHOTS == 2
      and vs.CINEMATIC_TRANSITION_KINDS
      == {"dissolve", "push", "wipe"})
check("cinematic floor: compliant E34 list passes",
      not _cf(_cine()).findings, str(_texts(_cf(_cine()))))

# 1. photo share 55% from E34 (70% before).
_ph = _dseq([_P] * 7 + [_K, "NumberCard2", "MapShot",
                         "TimelineChart2"])  # 7/11 = 63.6%
_v = vs.Violations()
vs.check_template_diversity(_v, _ph, _CF, numeric_evidence=["x"])
check("cinematic floor: photo 63.6% blocks at E34 (55% cap)",
      len(_v.findings) == 1 and "over the 55% cap" in _texts(_v)[0],
      str(_texts(_v)))
_v = vs.Violations()
vs.check_template_diversity(_v, _ph, _CF - 1, numeric_evidence=["x"])
check("cinematic floor: same 63.6% passes at E33 (legacy 70% cap)",
      not _v.findings, str(_texts(_v)))
_ph55 = _dseq([_P] * 6 + [_K, "NumberCard2", "MapShot",
                          "TimelineChart2", "QuoteCard"])  # 54.5%
_v = vs.Violations()
vs.check_template_diversity(_v, _ph55, _CF, numeric_evidence=["x"])
check("cinematic floor: photo 6 of 11 (54.5%) passes at E34",
      not _v.findings, str(_texts(_v)))

# 2. transitions: 3 blocks; cut / unknown kinds never count.
_s = _cine()
_s[9].pop("transition_in")
_v = _cf(_s)
check("cinematic floor: 3 transitions block (needs 4)",
      len(_v.findings) == 1 and "3 shot(s) carry a transition_in"
      in _texts(_v)[0], str(_texts(_v)))
_s[9]["transition_in"] = {"kind": "cut", "dur_s": 0.0}
check("cinematic floor: a 'cut' transition does not count",
      any("transition_in" in x for x in _texts(_cf(_s))))
_s = _cine()
for x in _s:
    x.pop("transition_in", None)
_v = _cf(_s)
check("cinematic floor: 0 transitions block",
      any("0 shot(s) carry a transition_in" in x for x in _texts(_v)),
      str(_texts(_v)))

# 3. motion: one motion shot blocks; stubs never count.
_s = _cine()
_s[3]["props"] = {}
_v = _cf(_s)
check("cinematic floor: 1 parallax/camera_path shot blocks (needs 2)",
      len(_v.findings) == 1 and "1 cinematic motion shot(s)"
      in _texts(_v)[0], str(_texts(_v)))
_s[3]["props"] = {"camera_path": {"keys": [
    {"scale": 1.0, "x": 0.5, "y": 0.5}]}}
check("cinematic floor: a one-key camera_path does not count",
      any("cinematic motion" in x for x in _texts(_cf(_s))))
_s[3]["props"] = {"parallax": {"layers": [{"file": "a.png",
                                           "depth": 1}]}}
check("cinematic floor: a one-layer parallax does not count",
      any("cinematic motion" in x for x in _texts(_cf(_s))))
_s = _cine()
_s[3]["props"] = {"parallax": copy.deepcopy(_PAR)}
check("cinematic floor: two parallax shots (no camera_path) pass",
      not _cf(_s).findings, str(_texts(_cf(_s))))

# 4. DocPage band: all band_none blocks; no DocPage needs none.
_s = _cine()
_s[5]["props"] = {"band_none": "page carries no quoted line",
                  "focus": {"x0": 0.1, "x1": 0.9, "y0": 0.1,
                            "y1": 0.5}}
_v = _cf(_s)
check("cinematic floor: every DocPage band_none blocks",
      len(_v.findings) == 1 and "band_none" in _texts(_v)[0]
      and "props.passage" in _texts(_v)[0], str(_texts(_v)))
_s[5]["props"] = {"band_derived": {"passage": [2, 3]}}
check("cinematic floor: a DocPage with band_derived passes",
      not _cf(_s).findings, str(_texts(_cf(_s))))
_s[5]["template"] = "UnitGrid2"
_s[5]["props"] = {}
check("cinematic floor: no DocPage in the episode -> no band rule",
      not _cf(_s).findings, str(_texts(_cf(_s))))

# Closed episodes are never re-judged: a flat E30-E33 list passes.
_flat = _dseq([_P, _K, "NumberCard2", _P, "MapShot", "DocPage",
               "TimelineChart2", _P, "QuoteCard", "MoneyFlow2", _P,
               "ShareDonut2", "EndCard"])
_flat[5]["props"] = {"band_none": "x"}
for _ep in (29, 30, 33):
    _v = vs.Violations()
    vs.check_cinematic_floor(_v, _flat, _ep)
    check(f"cinematic floor: E{_ep} (closed era) is never judged",
          not _v.findings, str(_texts(_v)))
_v = vs.Violations()
vs.check_cinematic_floor(_v, _flat, _CF)
check("cinematic floor: the same flat list at E34 trips all three "
      "floors", len(_v.findings) == 3, str(_texts(_v)))
_src_cf = inspect.getsource(vs)
check("cinematic floor: wired into the template_contracts core check",
      "check_cinematic_floor(v, shots, _ep_num)" in _src_cf
      and _src_cf.index("check_cinematic_floor(v, shots, _ep_num)")
      > _src_cf.index("with v.check('validator.template_contracts'):"))

# --- Phase 2 section 5: silent EndCard HARD gate (from E29) ---
def _ec(shots, ep=_DIV_EP, alignment=None):
    v = vs.Violations()
    vs.check_silent_endcard(v, shots, ep, alignment)
    return v


def _align(last_end, tail_untimed=False):
    toks = [{"token": "the", "onset": last_end - 1.0,
             "end": last_end - 0.6},
            {"token": "camp", "onset": last_end - 0.5,
             "end": last_end}]
    if tail_untimed:
        toks.append({"token": "owed", "onset": None, "end": None})
    return {"tokens": toks,
            "atoms": [{"start": last_end - 0.5, "end": last_end}]}


_ec_shots = _dseq([_P, "MapShot", "EndCard"])  # EndCard at 10.0
check("endcard: silent EndCard 0.8 s after the last word passes",
      not _ec(_ec_shots, alignment=_align(9.2)).findings
      and not _ec(_ec_shots, alignment=_align(9.2)
                  ).incomplete_findings)
_v = _ec(_ec_shots, alignment=_align(9.6))
check("endcard: EndCard starting < last word end + 0.8 s blocks",
      len(_v.findings) == 1 and "starts at 10.0 s" in _texts(_v)[0]
      and "9.600" in _texts(_v)[0], str(_texts(_v)))
_v = _ec(_ec_shots, alignment=_align(10.38))
check("endcard: EndCard over the last word (E28 shape) blocks",
      len(_v.findings) == 1, str(_texts(_v)))
_cued = copy.deepcopy(_ec_shots)
_cued[-1]["narration"] = {"cue_ids": ["E29_C3"]}
_v = _ec(_cued, alignment=_align(9.0))
check("endcard: cue_ids on the EndCard block",
      len(_v.findings) == 1 and "carries cue_ids" in _texts(_v)[0],
      str(_texts(_v)))
_v = _ec(_dseq([_P, "MapShot"]), alignment=_align(5.0))
check("endcard: no closing EndCard blocks (silent EndCard mandatory)",
      len(_v.findings) == 1 and "not a silent EndCard"
      in _texts(_v)[0], str(_texts(_v)))
_mid = _dseq([_P, "EndCard", "MapShot"])
_mid[1]["narration"] = {"cue_id": "E29_C2"}
_v = _ec(_mid, alignment=_align(5.0))
check("endcard: a cued EndCard anywhere blocks, and so does no "
      "closing card",
      len(_v.findings) == 2, str(_texts(_v)))
_v = _ec(_ec_shots, alignment=_align(9.0, tail_untimed=True))
check("endcard: untimed final token is INCOMPLETE, never a pass",
      not _v.findings and _v.incomplete_findings
      and "untimed" in _v.incomplete_findings[0]["text"],
      str(_v.incomplete_findings))
_v = _ec(_ec_shots, alignment=None)
check("endcard: no alignment is INCOMPLETE, never a pass",
      not _v.findings and len(_v.incomplete_findings) == 1)
_v = _ec(_cued, alignment=_align(10.38))
check("endcard: violations ride a CORE check id (hard fail)",
      _v.findings and all(
          f["check_id"] == "validator.narration_coverage_tiling"
          and f["check_id"] in _lc.CORE_IDS for f in _v.findings),
      str(_v.findings))
check("endcard: closed E28 / no identity not re-judged",
      not _ec(_cued, ep=28, alignment=_align(10.38)).findings
      and not _ec(_cued, ep=None, alignment=None
                  ).incomplete_findings)

# Wiring: both gates run inside the validator's main path.
_src = inspect.getsource(vs._main_inner)
check("wiring: _main_inner runs the diversity and EndCard gates",
      "check_template_diversity(" in _src
      and "numeric_claim_evidence(" in _src
      and "check_silent_endcard(v, shots, _ep_num, "
          "alignment=_alignment)" in _src)

# ---- Positive visual allowlist (owner 2026-12-30) ----
from PIL import Image as _Img  # noqa: E402
_VA = vs.VISUAL_ALLOWLIST_FROM_EPISODE
_va_dir = Path(tempfile.mkdtemp(prefix="visual-allowlist-"))


def _grad(name, w=1200, h=675, mode="L"):
    im = _Img.new("L", (w, h))
    im.putdata([(x * 255) // (w - 1) for _y in range(h)
                for x in range(w)])
    if mode == "RGB":
        im = _Img.merge("RGB", (im, im.transpose(
            _Img.FLIP_LEFT_RIGHT), im))
    im.save(_va_dir / name)
    return name


def _scan(name, w=1200, h=675):
    im = _Img.new("1", (w, h), 1)
    im.putdata([0 if ((x // 7) + (y // 5)) % 3 == 0 else 1
                for y in range(h) for x in range(w)])
    im.convert("L").save(_va_dir / name)
    return name


_grad("grey.png")
_grad("color.jpg", mode="RGB")
_grad("small.png", 800, 450)
_scan("scan.png")
(_va_dir / "diagram.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>')


def _vshot(tpl, sid, start, end, asset=None, **kw):
    s = {"shot_id": sid, "template": tpl, "start": start, "end": end,
         "props": {}}
    if asset:
        s["asset_id"] = sid
        s["asset"] = {"file": asset}
    s.update(kw)
    return s


def _va(shots, ep=None, pool=None, assets=_va_dir):
    v = vs.Violations()
    vs.check_visual_allowlist(v, shots, _VA if ep is None else ep,
                              pool_assets=pool or {},
                              assets_dir=assets)
    return v


def _paced(first_tpl="PhotoCard", first_asset="grey.png", n=15,
           dur=6.0, extra=None):
    out = [_vshot(first_tpl, "A1", 0.0, dur, first_asset)]
    for i in range(1, n):
        tpl = "NumberCard2" if i == 3 else "PhotoCard"
        out.append(_vshot(tpl, f"A{i + 1}", i * dur, (i + 1) * dur,
                          "grey.png" if tpl == "PhotoCard" else None))
    return out + (extra or [])


check("visual allowlist: constants (1000x540, 32 levels, 15% "
      "midtones 30-225, 7.0s over 90s)",
      vs.VISUAL_PHOTO_MIN_W == 1000 and vs.VISUAL_PHOTO_MIN_H == 540
      and vs.VISUAL_MIN_GREY_LEVELS == 32
      and vs.VISUAL_MIN_MIDTONE_SHARE == 0.15
      and (vs.VISUAL_MIDTONE_LO, vs.VISUAL_MIDTONE_HI) == (30, 225)
      and vs.VISUAL_OPENING_MAX_AVG_S == 7.0
      and vs.VISUAL_OPENING_WINDOW_S == 90.0)
check("visual allowlist: continuous-tone grayscale photo >=1000x540 "
      "passes", vs.photo_clarity_problem(_va_dir / "grey.png") is None)
check("visual allowlist: continuous-tone color photo passes",
      vs.photo_clarity_problem(_va_dir / "color.jpg") is None)
_why = vs.photo_clarity_problem(_va_dir / "scan.png") or ""
check("visual allowlist: 1-bit binarized scan fails with the "
      "continuous-tone message",
      "not continuous-tone" in _why
      and "continuous-tone requirement" in _why, _why)
_why = vs.photo_clarity_problem(_va_dir / "small.png") or ""
check("visual allowlist: 800x450 photo fails on resolution",
      "below the 1000x540 minimum" in _why, _why)
check("visual allowlist: compliant paced list passes",
      not _va(_paced()).findings and not _va(_paced()).incomplete,
      str(_texts(_va(_paced()))))
_v = _va(_paced(first_tpl="PhotoFull", first_asset="scan.png"))
check("visual allowlist: PhotoFull bound to a 1-bit scan blocks",
      len(_v.findings) == 1 and "A1" in _texts(_v)[0]
      and "continuous-tone requirement" in _texts(_v)[0],
      str(_texts(_v)))
_v = _va(_paced(first_tpl="QuoteCard", first_asset="scan.png"))
check("visual allowlist: a scan as a QuoteCard photo background "
      "blocks", len(_v.findings) == 1, str(_texts(_v)))
for _tpl, _asset in (("DocPage", "scan.png"), ("MapShot", "scan.png"),
                     ("KineticStatement", "diagram.svg"),
                     ("TimelineChart2", None), ("QuoteCard", None),
                     ("NumberCard2", None)):
    _v = _va(_paced(first_tpl=_tpl, first_asset=_asset))
    check(f"visual allowlist: explicit non-photo {_tpl}"
          f"{' + ' + _asset if _asset else ''} passes",
          not _v.findings and not _v.incomplete, str(_texts(_v)))
_s = _paced(first_tpl="NumberCard2", first_asset="scan.png")
_v = _va(_s, pool={"A1": {"file": "scan.png",
                          "visual_type": "diagram"}})
check("visual allowlist: pool visual_type diagram exempts a "
      "non-photo template's raster", not _v.findings, str(_texts(_v)))
_s = _paced(first_tpl="PhotoCard", first_asset="scan.png")
_v = _va(_s, pool={"A1": {"file": "scan.png",
                          "visual_type": "diagram"}})
check("visual allowlist: visual_type never exempts a PhotoCard",
      len(_v.findings) == 1, str(_texts(_v)))
_v = _va(_paced(extra=[_vshot("Mystery", "Z", 200.0, 205.0)]))
check("visual allowlist: an untyped template blocks",
      any("'Mystery' is not typed" in x for x in _texts(_v)),
      str(_texts(_v)))
_v = _va(_paced(), assets=None)
check("visual allowlist: no --assets-dir is INCOMPLETE, never a pass",
      not _v.findings and len(_v.incomplete) == 14, str(_v.incomplete))
# Opening 90 s pacing.
_v = _va(_paced(n=9, dur=10.0))
check("visual allowlist: opening averaging 10.00s blocks (cap 7.0s)",
      any("averages 10.00s per shot" in x for x in _texts(_v)),
      str(_texts(_v)))
_s = [_vshot("PhotoCard", f"P{i}", i * 7.5, (i + 1) * 7.5, "grey.png")
      for i in range(12)]
_s[2] = _vshot("AreaCompare", "P2", 15.0, 22.5)
check("visual allowlist: opening averaging exactly 7.0-ish (7.50) "
      "blocks", any("averages 7.50s" in x for x in _texts(_va(_s))))
_s = [_vshot("PhotoCard", f"P{i}", i * 6.0, (i + 1) * 6.0, "grey.png")
      for i in range(16)]
_v = _va(_s)
check("visual allowlist: an all-photo opening blocks (needs 1 "
      "non-photo)", len(_v.findings) == 1
      and "no non-photo visual" in _texts(_v)[0], str(_texts(_v)))
_s[10] = _vshot("DocPage", "P10", 60.0, 66.0, "scan.png")
check("visual allowlist: one DocPage in the opening satisfies it",
      not _va(_s).findings, str(_texts(_va(_s))))
_s = _paced() + [_vshot("PhotoCard", "LATE", 95.0, 140.0, "grey.png")]
check("visual allowlist: a long shot after 1:30 is not in the window",
      not _va(_s).findings, str(_texts(_va(_s))))
_s = _paced(n=9, dur=10.0, first_asset="scan.png")
_v = _va(_s, ep=_VA - 1)
check(f"visual allowlist: E{_VA - 1} (closed/in-flight era) is never "
      f"judged", not _v.findings and not _v.incomplete)
_src_va = (HERE / "validate_shotlist.py").read_text()
check("visual allowlist: wired into the validator main",
      "check_visual_allowlist(v, shots, _ep_num," in _src_va
      and "assets_dir=args.assets_dir)" in _src_va)


print(f"\ntemplate_motion_tests: "
      f"{'ALL PASS' if not FAILS else 'FAIL ' + str(FAILS)} "
      f"({RAN[0]} cases)")
raise SystemExit(1 if FAILS else 0)
