#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 5 — license allowlist + titled
card: planted-defect proofs (standing rule: every
successful attack becomes a standing test).

(a) D4 LICENSE ALLOWLIST. D4 (PD, CC0, CC BY, CC BY-SA)
was an attestation: the pool recorded a license string
per asset and nothing compared it to the allowlist, so a
non-commercial 'CC BY-NC' asset passed every gate. The
validator now checks EVERY pool asset
(check_license_allowlist). Proofs: CC BY-NC -> FAIL in
any era (a recorded disallowed license is a positive
defect); a missing license -> FAIL from episode 14 on
(the completeness era — E14's pool is 74/74) and NOT
retro-failed for sealed earlier episodes (E8's pool
carries licenses on 4 of 61 assets); PD / CC0 /
CC BY 2.0 / CC BY-SA 4.0 / the generated in-house
special case -> PASS; E12's real pool (Public domain
x76, CC BY 2.0 x1) -> PASS.

(b) TITLED CARD. The EndCard gate recorded an untitled
card as NO_CARD — a pass shape — so a real episode could
ship a closing card the gate never judged. In a shotlist
declaring its episode identity, an EndCard shot with an
empty title now FAILs the preflight layer; lab/fixture
shotlists keep NO_CARD. Proofs both ways, plus the real
catalogue's correct card still PASSes in an episode
shotlist.

Usage: python3 tools/license_endcard_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import validate_shotlist as vs  # noqa: E402
import still_preflight as sp  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


class V:
    def __init__(self):
        self.items = []
        self.incomplete = []

    def add(self, msg):
        self.items.append(msg)

    def add_incomplete(self, msg):
        self.incomplete.append(msg)


def pool_with(lic, aid="A1"):
    return {"assets": {aid: {"file": "a.jpg", "license": lic}}}


# --- (a) license allowlist -----------------------------------
v = V()
vs.check_license_allowlist(v, pool_with("CC BY-NC 4.0"))
expect("planted 'CC BY-NC 4.0' asset FAILs",
       len(v.items) == 1 and "item 5" in v.items[0],
       "; ".join(v.items))

v = V()
gap_pool = {"assets": {
    "A1": {"file": "a.jpg", "license": "Public domain"},
    "A2": {"file": "b.jpg"}}}
vs.check_license_allowlist(v, gap_pool,
                           {"episode": "e14-panic-1893"})
expect("a missing license FAILs from episode 14 on "
       "(the completeness era)",
       len(v.items) == 1 and "A2" in v.items[0],
       "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, gap_pool,
                           {"episode": "e8-panic-1792"})
expect("the same gap in a sealed earlier episode is "
       "not retro-failed (era discipline)",
       not v.items, "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, pool_with("CC BY-NC 4.0"),
                           {"episode": "e8-panic-1792"})
expect("a recorded 'CC BY-NC' FAILs in any era",
       len(v.items) == 1, "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, pool_with(None))
expect("a fixture pool with no episode identity and no "
       "license is outside the completeness half",
       not v.items, "; ".join(v.items))

v = V()
good = {"assets": {
    "A1": {"license": "Public domain"},
    "A2": {"license": "CC0"},
    "A3": {"license": "CC BY 2.0"},
    "A4": {"license": "CC BY-SA 4.0"},
    "A5": {"license": "generated in-house"}}}
vs.check_license_allowlist(v, good)
expect("PD / CC0 / CC BY 2.0 / CC BY-SA 4.0 / in-house "
       "all PASS", not v.items, "; ".join(v.items))

e12_pool = json.loads(
    (ROOT / "docs/ledger/task/e12-jekyll-island/pool.json")
    .read_text())
v = V()
vs.check_license_allowlist(v, e12_pool)
expect("E12's real pool PASSes the allowlist",
       not v.items, "; ".join(v.items[:3]))

e8_pool = json.loads(
    (ROOT / "docs/ledger/task/e8-panic-1792/pool.json")
    .read_text())
e8_shotlist = json.loads(
    (ROOT / "docs/ledger/task/e8-panic-1792/shotlist.json")
    .read_text())
v = V()
vs.check_license_allowlist(v, e8_pool, e8_shotlist)
expect("E8's sealed pool (licenses on 4 of 61 assets) "
       "is not retro-failed by the completeness era",
       not v.items, "; ".join(v.items[:3]))

# --- (b) titled card -----------------------------------------
CAT = ROOT / "docs" / "series-catalogue.json"


def endcard_shot(title):
    return {"shot_id": "S99", "template": "EndCard",
            "props": {"card": {"title": title}}}


layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [endcard_shot("")]}, CAT)
expect("real episode + untitled EndCard -> layer FAIL",
       layer["status"] == "FAIL"
       and "item 5" in (layer.get("reason") or ""),
       layer.get("reason") or "")

layer = sp.run_endcard_layer(
    {"shots": [endcard_shot("")]}, CAT)
expect("fixture shotlist (no episode field) + untitled "
       "card -> NO_CARD, not a failure",
       layer["state"] == "NO_CARD"
       and layer["status"] == "PASS", layer["state"])

layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [endcard_shot("THE BANK HOLIDAY")]}, CAT)
expect("real episode + the queue head's title -> PASS",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS",
       json.dumps(layer["cards"]))

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all license/endcard expectations hold")
