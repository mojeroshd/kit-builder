#!/usr/bin/env python3
"""visual_spec_negative_tests.py — the visual spec (owner order
2026-12-30; hard from Episode 38, closed and in-production
episodes never re-judged) blocks what it promises and only that.

Planted defects that must FAIL through the real validator
functions (validate_shotlist) and the real thumbnail proof
(thumbnail_contract):
  * pacing: a 6.01 s gap fails, exactly 6.0 s passes, an in-shot
    event beat resets the gap, a 10 s static opening photo fails;
  * photo cap: 41% fails and 40% passes at Episode 38, while the
    55% cap still applies to Episode 37;
  * hero photo quality: a continuous-tone gradient passes, a
    binarized black/white scan (photocopy blob) fails, a 1000 px
    wide image fails;
  * document quote format: a full-frame DocPage fails from
    Episode 38; a QuoteCard scan chip passes and lays out small;
  * packaging: a 56-char title fails the proof.
Every validator finding rides the core check id
validator.template_contracts, so a shotlist run exits 1.
"""
import inspect
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "TOOLCHAIN/SYSTEM/scripts/python"))
import validate_shotlist as vs  # noqa: E402
import thumbnail_contract as tc  # noqa: E402

FAILS = []
RAN = [0]
N = vs.VISUAL_SPEC_FROM_EPISODE
CID = "validator.template_contracts"


def check(name, ok, detail=""):
    RAN[0] += 1
    print(("PASS  " if ok else "FAIL  ") + name
          + ("" if ok else f" — {detail}"))
    if not ok:
        FAILS.append(name)


def seq(spec):
    """[(template, duration, props?)] -> shots on one clock."""
    out, t = [], 0.0
    for i, item in enumerate(spec):
        tpl, dur = item[0], item[1]
        props = item[2] if len(item) > 2 else {}
        out.append({"shot_id": f"E{N}_{i + 1:02d}", "template": tpl,
                    "start": round(t, 3), "end": round(t + dur, 3),
                    "duration_s": dur, "props": props})
        t += dur
    return out


def texts(v):
    return [f["text"] for f in v.findings]


def pacing(shots, ep=N):
    v = vs.Violations()
    vs.check_visual_pacing(v, shots, ep)
    return v


COUNT = {"value": {"text": "$65B", "count": True,
                   "anchors": [{"at": 0.2, "value": 0},
                               {"at": 1.0, "value": 65}]}}
CMP = {"compare": {"items": [{"label": "PAPER", "value": 64.8, "at": 0.5},
                             {"label": "CASH", "value": 20, "at": 3.0}]}}

check("constants: Episode 38, 6.0 s gap, 5.0 s opening, 40% cap",
      N == 38 and vs.PACING_MAX_GAP_S == 6.0
      and vs.OPENING_EVENT_BEFORE_S == 5.0
      and vs.PHOTO_SHARE_CAP_PCT_V2 == 40.0
      and vs.PHOTO_SHARE_CAP_PCT == 55.0)

# --- (a) max gap ---------------------------------------------------
_ok = seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 6.0),
           ("MapShot", 6.0), ("EndCard", 5.0)])
_v = pacing(_ok)
check("pacing: gaps of exactly 6.0 s pass", not _v.findings, texts(_v))

_bad = seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 6.01),
            ("MapShot", 5.0), ("EndCard", 5.0)])
_v = pacing(_bad)
check("pacing: a 6.01 s gap fails",
      len(_v.findings) == 1 and "over the 6.0s cap" in texts(_v)[0]
      and _v.findings[0]["check_id"] == CID, texts(_v))

_last = seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 7.0),
             ("EndCard", 5.0)])
_v = pacing(_last)
check("pacing: the gap to the EndCard start counts (7.0 s fails)",
      any("7.00s with no visual event" in t for t in texts(_v)),
      texts(_v))

_reset = seq([("NumberCard2", 4.0, COUNT), ("QuoteCard", 10.0, CMP),
              ("EndCard", 5.0)])
# compare beats at 0.5 s and 3.0 s: gaps 4.5, 7.0 -> still over;
# move the second beat to 5.0 s: 4.0 -> 5.0 -> 5.0 all pass.
_v = pacing(_reset)
check("pacing: beats too far apart still fail (7.0 s tail)",
      any("7.00s" in t for t in texts(_v)), texts(_v))
_reset[1]["props"]["compare"]["items"][1]["at"] = 5.0
_v = pacing(_reset)
check("pacing: in-shot compare beats reset the gap (10 s shot passes)",
      not _v.findings, texts(_v))
_v = pacing(seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 10.0),
                 ("EndCard", 5.0)]))
check("pacing: the same 10 s shot with no beat fails",
      any("10.00s" in t for t in texts(_v)), texts(_v))

_sync = seq([("NumberCard2", 4.0, COUNT),
             ("TimelineChart2", 10.0, {"chart": {"events": [
                 {"label": "A", "sync": {"cue": "c", "word": "a"},
                  "reveal": [4.0, 5.0]},
                 {"label": "B", "sync": {"cue": "c", "word": "b"},
                  "reveal": [8.0, 9.0]}]}}),
             ("EndCard", 5.0)])
_v = pacing(_sync)
check("pacing: word-synced element reveals are beats", not _v.findings,
      texts(_v))
_unsync = json.loads(json.dumps(_sync))
for ev in _unsync[1]["props"]["chart"]["events"]:
    ev.pop("sync")
check("pacing: reveals without a sync binding are not beats",
      pacing(_unsync).findings, texts(pacing(_unsync)))

_dg = {"diagram": {"layout": "chain", "nodes": [
    {"text": "A"}, {"text": "B"}, {"text": "C"}],
    "steps": [3.0, 6.0, 9.0],
    "edges": [{"from": 0, "to": 1, "at": 6.0},
              {"from": 1, "to": 2, "at": 9.0}]}}
_v = pacing(seq([("NumberCard2", 4.0, COUNT),
                 ("KineticStatement", 12.0, _dg), ("EndCard", 5.0)]))
check("pacing: qualified diagram steps are beats", not _v.findings,
      texts(_v))
_two = {"diagram": {"layout": "chain", "nodes": [{"text": "A"},
                                                 {"text": "B"}],
                    "steps": [3.0, 6.0], "edges": [{"from": 0, "to": 1,
                                                    "at": 6.0}]}}
check("pacing: a fake (2-node) diagram's steps are not beats",
      pacing(seq([("NumberCard2", 4.0, COUNT),
                  ("KineticStatement", 12.0, _two),
                  ("EndCard", 5.0)])).findings)
_cam = {"camera_path": {"keys": [{"at": 0, "scale": 1.0, "x": 0, "y": 0},
                                 {"at": 5.0, "scale": 1.2, "x": 2, "y": 0},
                                 {"at": 11.0, "scale": 1.2, "x": 2, "y": 0}]}}
# Events 0, 4, 9 (pose change), [15 would be the held pose], 16.
_v = pacing(seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 12.0, _cam),
                 ("EndCard", 5.0)]))
check("pacing: a camera_path key counts only when its pose changes",
      len(_v.findings) == 1
      and "between 9.00s and 16.00s" in texts(_v)[0], texts(_v))
_cam["camera_path"]["keys"][2]["x"] = 4
_v = pacing(seq([("NumberCard2", 4.0, COUNT), ("PhotoCard", 12.0, _cam),
                 ("EndCard", 5.0)]))
check("pacing: a pose-changing camera_path key is a beat",
      not _v.findings, texts(_v))

# --- (b) opening ---------------------------------------------------
_static = seq([("PhotoFull", 10.0, {"camera": {"scaleFrom": 1.1,
                                               "scaleTo": 1.0}}),
               ("NumberCard2", 5.0, COUNT), ("EndCard", 5.0)])
_v = pacing(_static)
check("opening: a 10 s static Ken Burns photo fails (shot, 5 s, gap)",
      any("not an animated" in t for t in texts(_v))
      and any("before 5.0s" in t for t in texts(_v))
      and any("10.00s with no visual event" in t for t in texts(_v)),
      texts(_v))
_v = pacing(seq([("PhotoFull", 4.0), ("NumberCard2", 5.0, COUNT),
                 ("EndCard", 5.0)]))
check("opening: a 4 s static photo still fails the animated-shot rule",
      len(_v.findings) == 1 and "not an animated" in texts(_v)[0],
      texts(_v))
_v = pacing(seq([("NumberCard2", 5.0, COUNT), ("MapShot", 5.0),
                 ("EndCard", 5.0)]))
check("opening: next event exactly at 5.0 s fails (must be before)",
      any("before 5.0s" in t for t in texts(_v)), texts(_v))
_v = pacing(seq([("PhotoFull", 9.0, CMP), ("MapShot", 5.0),
                 ("EndCard", 5.0)]))
check("opening: a photo with a qualifying compare event opens",
      any("9.00s" not in t for t in texts(_v)) or not _v.findings,
      texts(_v))
check("opening: no opening finding for the compare photo",
      not any("opening" in t or "first visual event" in t
              for t in texts(_v)), texts(_v))
check("pacing: Episode 37 is never judged",
      not pacing(_static, ep=N - 1).findings)


# --- ratios --------------------------------------------------------
def cap(shots, ep):
    v = vs.Violations()
    vs.check_template_diversity(v, shots, ep, numeric_evidence=None)
    return [t for t in texts(v) if "PhotoCard/PhotoFull" in t]


_coded = ["MapShot", "NumberCard2", "TimelineChart2", "MoneyFlow2",
          "ShareDonut2", "SlopeChart2", "WaterfallChart2", "UnitGrid2",
          "DualLineChart2", "AreaCompare", "TimeBreakdown2",
          "AnimatedLineChart", "LineChart", "QuoteCard", "MapShot",
          "NumberCard2", "TimelineChart2", "MoneyFlow2", "ShareDonut2",
          "SlopeChart2", "WaterfallChart2", "UnitGrid2", "DualLineChart2",
          "AreaCompare", "TimeBreakdown2", "AnimatedLineChart",
          "LineChart", "QuoteCard", "MapShot", "NumberCard2"]
_41 = seq([("PhotoCard", 5.0)] * 41 + [(t, 5.0) for t in _coded * 2][:59]
          + [("EndCard", 5.0)])
_40 = seq([("PhotoCard", 5.0)] * 40 + [(t, 5.0) for t in _coded * 2][:60]
          + [("EndCard", 5.0)])
check("ratio: photo 41% fails at Episode 38",
      len(cap(_41, N)) == 1 and "over the 40% cap" in cap(_41, N)[0],
      cap(_41, N))
check("ratio: photo 40% passes at Episode 38", not cap(_40, N),
      cap(_40, N))
_56 = seq([("PhotoCard", 5.0)] * 56 + [(t, 5.0) for t in _coded * 2][:44]
          + [("EndCard", 5.0)])
check("ratio: the 55% cap still applies to Episode 37 (56% fails)",
      len(cap(_56, N - 1)) == 1 and "over the 55% cap"
      in cap(_56, N - 1)[0], cap(_56, N - 1))
check("ratio: 41% passes at Episode 37 (55% era)", not cap(_41, N - 1))
_src = inspect.getsource(vs.check_direction)
check("ratio: the asset-backed >=55% floor is retired from Episode 38",
      "ep_num < VISUAL_SPEC_FROM_EPISODE" in _src)


def direction(shots, ep):
    v = vs.Violations()
    vs.check_direction(v, shots, ep, director={
        "chapters": [{"title": "a", "question": "q", "hero_shot": "x"},
                     {"title": "b", "question": "q", "hero_shot": "y"}],
        "seam": {"shot_id": shots[0]["shot_id"], "hold_s": 1.5}})
    return [t for t in texts(v) if "asset-backed runtime" in t]


_matte = seq([(t, 5.0) for t in ("MapShot", "NumberCard2",
                                 "TimelineChart2", "MoneyFlow2")]
             + [("EndCard", 5.0)])
check("ratio: asset-backed floor still blocks Episode 37",
      direction(_matte, N - 1), direction(_matte, N - 1))
check("ratio: asset-backed floor does not block Episode 38",
      not direction(_matte, N), direction(_matte, N))


# --- hero photo quality -------------------------------------------
def hero(tmp, name, img):
    p = Path(tmp) / name
    img.save(p)
    return vs.hero_photo_problems(p)


from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402

with tempfile.TemporaryDirectory() as td:
    grad = np.tile(np.linspace(0, 255, 1600, dtype=np.float64),
                   (900, 1)).astype(np.uint8)
    probs = hero(td, "grad.png", Image.fromarray(grad, "L").convert("RGB"))
    check("hero: a 1600 px continuous-tone gradient passes", not probs,
          probs)
    blob = np.where(grad > 128, 255, 0).astype(np.uint8)
    probs = hero(td, "blob.png", Image.fromarray(blob, "L"))
    check("hero: a binarized black/white scan (photocopy blob) fails",
          any("gray levels" in p for p in probs)
          and any("midtone" in p for p in probs), probs)
    small = Image.fromarray(grad[:, :1000], "L")
    probs = hero(td, "small.png", small)
    check("hero: a 1000 px wide image fails on width only",
          len(probs) == 1 and "1000 px wide" in probs[0], probs)
    # Wired through the shotlist check with --assets-dir.
    shots = seq([("PhotoCard", 5.0), ("PhotoFull", 5.0),
                 ("EndCard", 5.0)])
    shots[0]["asset"] = {"file": "blob.png"}
    shots[1]["asset"] = {"file": "grad.png"}
    v = vs.Violations()
    vs.check_hero_photo_quality(v, shots, N, {"assets": {}}, td)
    check("hero: the shotlist check blocks the blob once (all its "
          "problems in one finding), passes the gradient",
          len(v.findings) == 1
          and "gray levels" in texts(v)[0] and "midtone" in texts(v)[0]
          and all("blob.png" in t for t in texts(v))
          and all(f["check_id"] == CID for f in v.findings), texts(v))
    shots[1]["asset"] = {"file": "missing.png"}
    v = vs.Violations()
    vs.check_hero_photo_quality(v, shots, N, {"assets": {}}, td)
    check("hero: a missing asset file blocks",
          any("missing.png" in t and "not found" in t for t in texts(v)),
          texts(v))
    v = vs.Violations()
    vs.check_hero_photo_quality(v, shots, N - 1, {"assets": {}}, td)
    check("hero: Episode 37 is never judged", not v.findings)

    # Dedupe (owner 2026-12-30): the visual allowlist routes photo
    # quality into this single rule — one bad photo, one finding.
    scan800 = np.where(grad[:450, :800] > 128, 255, 0).astype(np.uint8)
    Image.fromarray(scan800, "L").save(Path(td) / "scan800.png")
    shots = seq([("PhotoCard", 5.0), ("NumberCard2", 5.0, COUNT),
                 ("EndCard", 5.0)])
    shots[0]["asset"] = {"file": "scan800.png"}
    v = vs.Violations()
    vs.check_visual_allowlist(v, shots, N, pool_assets={})
    vs.check_hero_photo_quality(v, shots, N, {"assets": {}}, td)
    check("dedupe: one binarized 800 px scan yields exactly one finding",
          len(v.findings) == 1 and "scan800.png" in texts(v)[0]
          and "800 px wide" in texts(v)[0]
          and "gray levels" in texts(v)[0], texts(v))

# Dedupe (owner 2026-12-30): one slow opening, one pacing finding —
# the visual allowlist no longer judges the opening's average shot.
_items = [{"label": f"Y{i}", "value": i, "at": 5.0 * i}
          for i in range(1, 17)]
_slow = seq([("NumberCard2", 5.5, COUNT),
             ("QuoteCard", 84.5, {"compare": {"items": _items}}),
             ("EndCard", 5.0)])
_v = vs.Violations()
vs.check_visual_allowlist(_v, _slow, N, pool_assets={})
vs.check_visual_pacing(_v, _slow, N)
check("dedupe: one slow opening (avg 45 s/shot, first event 5.5 s) "
      "yields exactly one pacing finding",
      len(_v.findings) == 1
      and "lands at 5.50s" in texts(_v)[0], texts(_v))

# --- document quote format ----------------------------------------
POOL = {"assets": {"scan": {"file": "scan.jpg",
                            "content_class": "document"},
                   "pic": {"file": "pic.jpg",
                           "content_class": "photograph"}}}


def docq(shots, ep=N):
    v = vs.Violations()
    vs.check_document_quote_format(v, shots, ep, POOL)
    return v


_doc = seq([("DocPage", 6.0, {"passage": {"lines": [0, 1]}}),
            ("EndCard", 5.0)])
_doc[0]["asset_id"] = "scan"
_doc[0]["asset"] = {"file": "scan.jpg"}
_v = docq(_doc)
check("document: a full-frame DocPage fails from Episode 38",
      len(_v.findings) == 1 and "DocPage" in texts(_v)[0]
      and _v.findings[0]["check_id"] == CID, texts(_v))
check("document: the same DocPage passes at Episode 37",
      not docq(_doc, N - 1).findings)
_chip = seq([("QuoteCard", 6.0, {"scan_chip": True, "quote": {
    "text": "We had no idea.", "reveal": [0.3, 0.8], "out": 6.0}}),
    ("EndCard", 5.0)])
_chip[0]["asset_id"] = "scan"
_chip[0]["asset"] = {"file": "scan.jpg"}
_chip[0]["credit"] = "U.S. House of Representatives"
_v = docq(_chip)
check("document: a QuoteCard scan chip with quote + credit passes",
      not _v.findings, texts(_v))
check("document: the allowlist never judges a scan chip as a photo",
      vs.visual_photo_role(_chip[0], POOL["assets"]) is None
      and vs.visual_photo_role(dict(_chip[0], props={"quote": {}}),
                               POOL["assets"]) == "photo")
_back = json.loads(json.dumps(_chip))
_back[0]["props"].pop("scan_chip")
check("document: the scan as a full-frame QuoteCard backing fails",
      any("never full-frame" in t for t in texts(docq(_back))),
      texts(docq(_back)))
_kin = json.loads(json.dumps(_back))
_kin[0]["template"] = "KineticStatement"
check("document: a document asset on any other template fails",
      docq(_kin).findings)
_pic = json.loads(json.dumps(_chip))
_pic[0]["asset_id"] = "pic"
_pic[0]["asset"] = {"file": "pic.jpg"}
_pic[0]["credit"] = ""
check("document: a scan chip needs a document scan and its citation",
      len(docq(_pic).findings) == 2, texts(docq(_pic)))

# The chip really lays out small, top-right, clear of the text.
_lay = (
    "import { layoutShot } from " + json.dumps(str(ROOT / "src/layout.mjs"))
    + ";\nconst shot = " + json.dumps(dict(_chip[0], duration_s=6.0))
    + ";\nconst r = layoutShot(shot, { width: 1920, height: 1080, fps: 30 });"
    "\nconsole.log(JSON.stringify(r.elements));\n")
with tempfile.TemporaryDirectory() as td:
    mjs = Path(td) / "lay.mjs"
    mjs.write_text(_lay, encoding="utf-8")
    run = subprocess.run(["node", str(mjs)], capture_output=True,
                         text=True)
    els = json.loads(run.stdout) if run.returncode == 0 else []
    kinds = {e["kind"] for e in els}
    bd = next((e for e in els if e["kind"] == "backdrop"), {})
    chip = (bd.get("chip") or {}).get("bbox") or {}
    check("layout: scan chip = banked backdrop + small top-right chip, "
          "no full-frame photo",
          run.returncode == 0 and "photo" not in kinds
          and bd.get("chip", {}).get("file") == "scan.jpg"
          and chip.get("w", 9e9) <= 0.14 * 1920
          and chip.get("x", 0) >= 1920 * 0.8,
          run.stderr[-400:] + str(chip))

# --- packaging (K24) ----------------------------------------------
with tempfile.TemporaryDirectory() as td:
    img = Path(td) / "t.png"
    Image.new("RGB", (1280, 720), (40, 30, 20)).save(img)
    hook = {"anchor": "Madoff", "focal_bbox": [0.05, 0.05, 0.75, 0.9]}
    t56 = "Madoff: The $65 Billion That Never Existed In Any Ledger"
    try:
        tc.build_proof(img, "YouTube Thumbnail, ledger", t56[:56].ljust(56, "x"),
                       **hook)
        refused = False
    except ValueError as exc:
        refused = "55-char" in str(exc)
    check("packaging: a 56-char title fails the proof", refused)
    t55 = "Madoff: The $65 Billion That Never Existed"
    try:
        tc.build_proof(img, "YouTube Thumbnail, ledger", t55, **hook,
                       preview_dir=Path(td) / "p")
        ok = True
    except ValueError as exc:
        ok = str(exc)
    check("packaging: a 42-char anchored title with a number passes",
          ok is True, ok)

# Wiring: the gates run in the validator's main path.
_main = inspect.getsource(vs._main_inner)
check("wiring: _main_inner runs the three visual-spec gates",
      "check_document_quote_format(v, shots, _ep_num, pool)" in _main
      and "check_visual_pacing(v, shots, _ep_num)" in _main
      and "check_hero_photo_quality(v, shots, _ep_num, pool," in _main)

print(f"\nvisual_spec_negative_tests: "
      f"{'ALL PASS' if not FAILS else 'FAIL ' + str(FAILS)} "
      f"({RAN[0]} cases)")
raise SystemExit(1 if FAILS else 0)
