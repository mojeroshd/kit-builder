#!/usr/bin/env python3
"""HeroObject Living Ledger that grows across the episode (owner
order 2026-12-30) — the real layout (tools/build_manifest.mjs) and
the real validator (validate_shotlist).

  * layout: a staged ledger (chart.ledger_id + chart.stage) builds;
    a carried row (carried: true, no `at`) is a zero-ramp beat at
    0 s — on screen from the first frame — while a new row plays on
    its own beat; refused: a carried row with an `at`, a carried row
    on an unstaged ledger, an appearance where every row is carried,
    ledger_id without stage; an amount no source states is the word
    "unknown" (muted, no value, no claim) and still paints its flow;
  * validator: stages 1, 2, 3 per ledger_id in shot order, the same
    accounts, every earlier entry carried unchanged (a dropped or
    changed amount fails), a row marked carried that no earlier
    stage wrote fails, two ledgers grow independently; the template
    mirror accepts the staged grammar and "unknown";
  * pacing: a HeroObject's new rows are visual-event beats, carried
    rows are not.
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_shotlist as vs  # noqa: E402

fails = []
RAN = [0]


def expect(name, cond, detail=""):
    RAN[0] += 1
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


BASE = next(s for s in json.loads(
    (FF / "goldens" / "golden-props.json").read_text(encoding="utf-8"))["shots"]
    if s["template"] == "HeroObject" and s["props"]["chart"]["kind"] == "ledger")


def stage1(sid="L1", lid="madoff"):
    s = copy.deepcopy(BASE)
    s["shot_id"] = sid
    s["start"], s["end"] = 0.0, float(s["duration_s"])
    ch = s["props"]["chart"]
    ch["ledger_id"], ch["stage"] = lid, 1
    ch["entries"] = ch["entries"][:2]
    return s


def stage2(sid="L2", lid="madoff", prev=None):
    prev = prev or stage1(lid=lid)
    s = copy.deepcopy(prev)
    s["shot_id"] = sid
    ch = s["props"]["chart"]
    ch["stage"] = prev["props"]["chart"]["stage"] + 1
    for e in ch["entries"]:
        e.pop("at", None)
        e["carried"] = True
    ch["entries"].append({"at": 2.0, "from": 2, "to": 0, "label": "LOST SAVINGS",
                          "valueText": "unknown"})
    return s


def manifest(shots):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps({"shots": shots}))
        out = Path(td) / "m.json"
        r = subprocess.run(["node", "tools/build_manifest.mjs", str(p),
                            str(out), "1920", "1080", "30"],
                           cwd=FF, capture_output=True, text=True)
        if r.returncode == 0:
            return True, json.loads(out.read_text())
        return False, (r.stderr + r.stdout).strip()


def geom(m):
    for s in m["shots"]:
        for el in s["elements"]:
            if el.get("kind") == "chart":
                return el["geometry"]
    return {}


# ------------------------------------------------------------ layout
ok, m = manifest([stage2()])
g = geom(m) if ok else {}
expect("layout: a stage-2 ledger with carried rows builds",
       ok and g.get("stage") == 2 and g.get("ledgerId") == "madoff",
       m if not ok else g.get("stage"))
if ok:
    expect("layout: carried rows stand from the first frame (beat 0 s, no ramp)",
           [(b["at"], b["ramp"]) for b in g["beats"][:2]] == [(0, 0), (0, 0)],
           g["beats"])
    expect("layout: the new row plays on its own beat",
           g["beats"][2]["at"] == 2.0 and g["beats"][2]["ramp"] > 0, g["beats"])
    unk = [lab for lab in g["labels"] if lab["text"] == "unknown"]
    expect("layout: an unknown amount paints muted, with its flow",
           len(unk) == 1 and unk[0]["color"] == "#b8b0a0"
           and len(g["flows"]) == 3, unk)
ok1, _ = manifest([stage1()])
expect("layout: a stage-1 ledger builds", ok1)


def refused(name, mutate, needle):
    s = stage2()
    mutate(s["props"]["chart"])
    ok_, out = manifest([s])
    expect(f"layout refuses: {name}", not ok_ and needle in out,
           out if ok_ else out[-300:])


refused("a carried row with an at",
        lambda ch: ch["entries"][0].update(at=0.6), "carries no at")
refused("a carried row on an unstaged ledger",
        lambda ch: (ch.pop("ledger_id"), ch.pop("stage")), "declares no ledger_id")
refused("an appearance where every row is carried",
        lambda ch: ch["entries"].pop(), "every entry is carried")
refused("ledger_id without stage", lambda ch: ch.pop("stage"), "stage must be")
refused("an unknown amount that still carries a value",
        lambda ch: ch["entries"][2].update(value=4), "value + valueText + claim")


# --------------------------------------------------------- validator
def stages(shots):
    v = vs.Violations()
    vs.check_hero_ledger_stages(v, shots)
    return [f["text"] for f in v.findings]


a = stage1()
b = stage2(prev=a)
expect("validator: stage 1 then a growing stage 2 passes",
       not stages([a, b]), stages([a, b]))
c = stage2("L3", prev=b)
c["props"]["chart"]["entries"][-1]["label"] = "PENSIONS LOST"
expect("validator: three cumulative stages pass", not stages([a, b, c]),
       stages([a, b, c]))
b2 = copy.deepcopy(b)
b2["props"]["chart"]["entries"].pop(0)
expect("validator: a later stage dropping an earlier entry fails",
       any("drops or changes entry 'NEW DEPOSITS'" in t for t in stages([a, b2])),
       stages([a, b2]))
b3 = copy.deepcopy(b)
b3["props"]["chart"]["entries"][0].update(value=6, valueText="$6B")
expect("validator: a later stage changing an earlier amount fails",
       any("drops or changes" in t for t in stages([a, b3])))
b4 = copy.deepcopy(b)
b4["props"]["chart"]["stage"] = 3
expect("validator: a skipped stage fails",
       any("this one is stage 2" in t for t in stages([a, b4])))
expect("validator: a ledger opening at stage 2 fails",
       any("this one is stage 1" in t for t in stages([b])))
b5 = copy.deepcopy(b)
b5["props"]["chart"]["accounts"][0]["label"] = "SAVERS"
expect("validator: a later stage changing the accounts fails",
       any("changes the accounts" in t for t in stages([a, b5])))
b6 = copy.deepcopy(b)
b6["props"]["chart"]["entries"][2].pop("at")
b6["props"]["chart"]["entries"][2]["carried"] = True
expect("validator: a row marked carried that no stage wrote fails",
       any("no earlier stage wrote it" in t for t in stages([a, b6])))
x = stage1("X1", lid="feeders")
expect("validator: two ledgers grow independently",
       not stages([a, x, b]), stages([a, x, b]))
b7 = copy.deepcopy(b)
b7["props"]["chart"].pop("stage")
expect("validator: ledger_id without stage fails",
       any("declared together" in t for t in stages([a, b7])))
expect("validator: an unstaged ledger is out of scope",
       not stages([copy.deepcopy(BASE)]))

# The template mirror (template caps) accepts the staged grammar
# and "unknown", and keeps refusing a carried row with a beat.
src = Path(vs.__file__).read_text(encoding="utf-8")
expect("validator mirror: staged keys, carried rows and unknown amounts are "
       "part of the ledger grammar",
       '"ledger_id", "stage"' in src and 'e.get("carried")' in src
       and 'e.get("valueText") == "unknown"' in src)
expect("validator wiring: _main_inner runs check_hero_ledger_stages",
       "check_hero_ledger_stages(v, shots)" in src)

# ------------------------------------------------------------ pacing
expect("pacing: new rows are beats, carried rows are not",
       vs.in_shot_event_beats(b) == [2.0], vs.in_shot_event_beats(b))
expect("pacing: a stage-1 ledger's rows are all beats",
       vs.in_shot_event_beats(a) == [0.8, 2.6], vs.in_shot_event_beats(a))

print(f"\nhero_ledger_stages_tests: "
      f"{'ALL PASS' if not fails else 'FAIL ' + str(fails)} "
      f"({RAN[0]} cases)")
raise SystemExit(1 if fails else 0)
