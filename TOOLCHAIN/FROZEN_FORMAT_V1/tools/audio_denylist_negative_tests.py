#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 6 — horn-sting hash-ban:
planted-defect proofs (standing rule: every successful
attack becomes a standing test).

The banned two-note "gold motif" sting was banned in
prose (DECISIONS 2026-11-21; FROZEN_FORMAT_V1.md;
channel-taste) and named by SHA-256 in E6's own record —
but nothing hashed an episode's audio against it, so the
file could walk back in under any name. audio_denylist
now denies both recorded forms by content hash, wired
into still_preflight as the audio_denylist layer.

Proofs:
  PROVENANCE: the module's banned set is re-derived from
    the E6 record itself (docs/ledger/task/e6-wildcat/
    scene-sample-record.json, "audio" field) — both
    hashes, the original and the re-leveled copy that
    aired — and must equal it exactly. A denylist that
    drifts from the record fails here.
  PLANTED HIT: a fixture audio file whose hash is placed
    on a (test) denylist is flagged FAIL by the scan —
    the mechanism the production entries ride on. (A file
    cannot be fabricated to a given SHA-256, so the
    planted case plants the fixture's own hash; the
    production hashes are proven by the provenance case.)
  CLEAN PASS: an ordinary audio file scans PASS; an
    empty target set records NO_AUDIO, never a PASS.

Usage: python3 tools/audio_denylist_negative_tests.py
Exit 0 when every expectation holds.
"""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import audio_denylist as ad  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


# --- Provenance: the denylist IS the E6 record ---------------
record = json.loads(
    (ROOT / "docs/ledger/task/e6-wildcat/"
            "scene-sample-record.json").read_text())


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


# The record's "audio" note (inside the pilot iteration
# block) names the sting and both of its hashes.
audio_notes = [s for s in _strings(record)
               if "motif.wav" in s and "SHA-256" in s]
recorded = set()
for note in audio_notes:
    recorded |= set(re.findall(r"\b[0-9a-f]{64}\b", note))
expect("the E6 record names exactly two sting hashes",
       len(recorded) == 2, f"found {len(recorded)}")
expect("the module's banned set equals the record's",
       set(ad.BANNED_AUDIO_SHA256) == recorded,
       f"module={sorted(ad.BANNED_AUDIO_SHA256)} "
       f"record={sorted(recorded)}")

# --- Planted hit + clean pass --------------------------------
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    sting = td / "innocent-name.wav"
    sting.write_bytes(b"fixture sting bytes")
    sting_hash = hashlib.sha256(
        b"fixture sting bytes").hexdigest()
    clean = td / "music-bed.mp3"
    clean.write_bytes(b"ordinary music bytes")

    out = ad.scan_paths([td], banned={sting_hash: "planted"})
    expect("a file whose hash is denied is flagged FAIL",
           out["state"] == "FAIL"
           and out["hits"][0]["sha256"] == sting_hash
           and out["hits"][0]["file"].endswith(
               "innocent-name.wav"), str(out["hits"]))

    out = ad.scan_paths([clean])
    expect("an ordinary audio file scans PASS",
           out["state"] == "PASS"
           and len(out["scanned"]) == 1
           and not out["hits"], str(out))

    out = ad.scan_paths([td / "empty-dir"])
    expect("no audio assets record NO_AUDIO, never a PASS",
           out["state"] == "NO_AUDIO"
           and not out["scanned"], str(out))

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all audio-denylist expectations hold")
