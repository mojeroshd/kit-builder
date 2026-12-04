#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 4 — catalogue verification:
planted-defect proofs for the pure comparison (standing
rule: every successful attack becomes a standing test).

The EndCard gate trusts docs/series-catalogue.json; until
this batch nothing compared the catalogue to the channel
itself (STAGE_RULES T5 made its maintenance an
attestation). catalogue_check.compare_catalogue judges the
published list against the channel's uploaded video ids:

  EXACT MATCH (ids line up) -> ok, nothing flagged.
  A catalogue entry whose video the channel does not hold
    -> MISSING_FROM_CHANNEL.
  A channel upload no entry claims (the stale catalogue:
    an episode published but never appended) ->
    UNCLAIMED_UPLOAD.
  A published entry with no video_id (the pre-batch
    entries) -> reported ENTRIES_WITHOUT_ID, unverifiable,
    never silently passed — and on its own it does not
    fail `ok`, because the id-less state is the recorded
    legacy condition, not a mismatch.
  THE APPEND: append_published adds the entry WITH its
    video_id and removes the topic from the queue; a
    double publication (same topic, or a video_id already
    claimed) is refused.

Usage: python3 tools/catalogue_check_negative_tests.py
Exit 0 when every expectation holds.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import catalogue_check as cc  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


CAT = {"published": [
           {"n": 1, "topic": "Crash of 1929", "aliases": []},
           {"n": 13, "topic": "The Gold Order (EO 6102, 1933)",
            "aliases": ["The Gold Order"],
            "video_id": "VID13"}],
       "queue": [{"topic": "The Bank Holiday, 1933",
                  "card_title": "THE BANK HOLIDAY"}]}

out = cc.compare_catalogue(CAT, ["VID13"])
expect("exact match on id-carrying entries is ok",
       out["ok"] and not out["missing_from_channel"]
       and not out["unclaimed_uploads"], str(out))
expect("the id-less legacy entry is reported, not passed "
       "silently", out["entries_without_id"] == [1], str(out))

out = cc.compare_catalogue(CAT, [])
expect("a published video missing from the channel is "
       "flagged", not out["ok"]
       and out["missing_from_channel"][0]["video_id"]
       == "VID13", str(out))

out = cc.compare_catalogue(CAT, ["VID13", "VID99"])
expect("an unclaimed upload (stale catalogue) is flagged",
       not out["ok"] and out["unclaimed_uploads"] == ["VID99"],
       str(out))

new = cc.append_published(CAT, "The Bank Holiday, 1933",
                          "VID14")
expect("the append adds the entry with its video_id",
       new["published"][-1] == {
           "n": 14, "topic": "The Bank Holiday, 1933",
           "aliases": [], "video_id": "VID14"},
       str(new["published"][-1]))
expect("the append removes the topic from the queue",
       new["queue"] == [], str(new["queue"]))
expect("the append does not mutate the input",
       len(CAT["published"]) == 2 and len(CAT["queue"]) == 1)

out = cc.compare_catalogue(new, ["VID13", "VID14"])
expect("after the append, the enlarged catalogue matches "
       "the channel", out["ok"], str(out))

try:
    cc.append_published(new, "The Bank Holiday, 1933", "VIDX")
    expect("a double publication is refused", False,
           "append returned")
except ValueError:
    expect("a double publication is refused", True)

try:
    cc.append_published(new, "Another Topic", "VID14")
    expect("a video_id claimed twice is refused", False,
           "append returned")
except ValueError:
    expect("a video_id claimed twice is refused", True)

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all catalogue-check expectations hold")
