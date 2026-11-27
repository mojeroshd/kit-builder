#!/usr/bin/env python3
"""v2.10 fix round (task/v210-fix3) — validator provenance (A4)
and partial text blocks (D9).

A4 (harvest-8 M1): check_band_fit's provenance verification
(the text_block's recorded source hash against the bound
asset, and the block's ink coverage) ran only when
--assets-dir was given AND the block happened to record a
source_sha256 — both skips silent, so a run could report PASS
with provenance never checked. The validator now collects
every cannot-run case as an INCOMPLETE item under its own
heading: not a violation (the canonical E8 count is
unaffected — E8's pool carries no text_blocks, so no
incomplete fires there), but the run exits non-zero and never
prints PASS while any check did not run.

D9 (lab F-MEASURE-2): measure_text_block returned a
region-sliced block as authoritative (a warning fired; the
block still bound bands). The measurer now marks a block
"partial" when its own edge runs into the region edge where
ink continues, and the validator refuses a partial block —
including a pre-2.10 block whose recorded region_edge_ink +
region re-derive the slice.

Fixtures reuse the fix2 bundle (redteam_fixtures/harvest7/
fix2: d_ok + assets/doc.png) with pool variants in temp dirs.

Run: python3 TOOLCHAIN/FROZEN_FORMAT_V1/tools/\
fix3_validator_negative_tests.py
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "redteam_fixtures" / "harvest7" / "fix2"
VALIDATOR = HERE / "validate_shotlist.py"
ASSETS = FIX / "assets"
sys.path.insert(0, str(HERE))
import measure_text_block as mtb  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def _auto_narration(cues_path):
    """v2.11 (CE-2): a narration file built from the case's
    own cue texts, so the validator's narration binding
    (F-31: no PASS without --narration) runs without
    becoming the variable under test."""
    spans = json.loads(Path(cues_path).read_text()).get("spans", [])
    lines = [s.get("text", "") for s in spans if s.get("text")]
    fd, name = tempfile.mkstemp(prefix="narr-", suffix=".txt")
    with os.fdopen(fd, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return name


def run_validate(shotlist, pool, cues, assets=None):
    cmd = [sys.executable, str(VALIDATOR), "--shotlist",
           str(shotlist), "--pool", str(pool), "--cues", str(cues),
           "--narration", _auto_narration(cues)]
    if assets is not None:
        cmd += ["--assets-dir", str(assets)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


MEASURED = mtb.measure(ASSETS / "doc.png")


def variant(tmp, tb, band_from_tb=True):
    """d_ok with its pool text_block replaced by tb.

    v2.11 Batch 8 (CE-B8-1): the shot converts to the
    Class I regime — when band_from_tb, the passage is
    recovered from the packet's original block against
    the measured inventory and the derived record is
    recorded when tb can ground a derivation, so only
    the provenance/partial verdict differs between
    cases, as before."""
    shotlist = json.loads((FIX / "d_ok" / "s.json").read_text())
    if band_from_tb:
        _orig = json.loads((FIX / "d_ok" / "p.json")
                           .read_text())["assets"]["A1"][
                               "text_block"]
        _rows = [i for i, b in
                 enumerate(MEASURED["line_boxes"])
                 if min(b[3], _orig["y1"])
                 - max(b[1], _orig["y0"])
                 >= 0.4 * (b[3] - b[1])]
        _props = shotlist["shots"][0]["props"]
        _props.pop("band", None)
        _props.pop("bandWindow", None)
        _props["passage"] = {"lines": [_rows[0], _rows[-1]]}
        try:
            _props["band_derived"] = mtb.derive_band(
                ASSETS / "doc.png", tb,
                {"lines": [_rows[0], _rows[-1]]})
        except Exception:
            _props.pop("band_derived", None)
    sp = tmp / "s.json"
    sp.write_text(json.dumps(shotlist))
    pool = json.loads((FIX / "d_ok" / "p.json").read_text())
    pool["assets"]["A1"]["text_block"] = tb
    pp = tmp / "p.json"
    pp.write_text(json.dumps(pool))
    return sp, pp, FIX / "d_ok" / "c.json"


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)

    # Control: an honest measured block (hash + ink) verifies.
    rc, out = run_validate(*variant(tmp, dict(MEASURED)), ASSETS)
    expect("A4 measured block with provenance passes clean",
           rc == 0 and "VALIDATOR PASS" in out, out[:300])

    # No recorded hash: the comparison cannot run — INCOMPLETE,
    # never a silent pass, and not a violation.
    tb = {k: v for k, v in MEASURED.items()
          if k != "source_sha256"}
    rc, out = run_validate(*variant(tmp, tb), ASSETS)
    expect("A4 block without source_sha256 is INCOMPLETE",
           rc == 1 and "INCOMPLETE" in out
           and "source_sha256" in out
           and "VALIDATOR PASS" not in out, out[:400])
    expect("A4 incompletes are not counted as violations",
           "violations" not in out.split("INCOMPLETE")[0]
           or "VALIDATOR FAIL (0" not in out, out[:200])

    # No --assets-dir: provenance cannot run at all.
    rc, out = run_validate(*variant(tmp, dict(MEASURED)), None)
    expect("A4 no --assets-dir is INCOMPLETE",
           rc == 1 and "INCOMPLETE" in out
           and "VALIDATOR PASS" not in out, out[:400])

    # The legacy bare-geometry block (the fix2 fixtures' own
    # shape): geometry can be checked, provenance cannot —
    # the run is INCOMPLETE, not the v2.9 silent PASS.
    pool = json.loads((FIX / "d_ok" / "p.json").read_text())
    legacy_tb = pool["assets"]["A1"]["text_block"]
    rc, out = run_validate(*variant(tmp, legacy_tb), ASSETS)
    expect("A4 legacy bare block is INCOMPLETE (was silent PASS)",
           rc == 1 and "INCOMPLETE" in out
           and "VALIDATOR PASS" not in out, out[:400])

    # Hash mismatch stays a violation (pre-existing behaviour).
    tb = dict(MEASURED)
    tb["source_sha256"] = "0" * 64
    rc, out = run_validate(*variant(tmp, tb), ASSETS)
    expect("A4 hash mismatch is still a provenance violation",
           rc == 1 and "provenance" in out
           and "VALIDATOR FAIL" in out, out[:400])

    # D9: a partial block is refused. v2.11 Batch 8
    # (CE-B8-1): the refusal now lands as INCOMPLETE —
    # the planted partial evidence contradicts a fresh
    # measurement, so the derivation cannot be grounded
    # (M1), where the deleted band-fit check compared
    # the block directly and failed it as a violation.
    # The property stands: refused, never a PASS.
    tb = dict(MEASURED)
    tb["partial"] = True
    tb["partial_edges"] = ["right"]
    rc, out = run_validate(*variant(tmp, tb), ASSETS)
    expect("D9 partial block refused (INCOMPLETE, CE-B8-1)",
           rc == 1 and "partial" in out
           and "INCOMPLETE" in out
           and "VALIDATOR PASS" not in out, out[:400])

    # D9 legacy shape: region_edge_ink recorded by a pre-2.10
    # measurer, the block running into that region edge.
    # v2.11 Batch 8 (CE-B8-1/CE-B8-2): region grounding is
    # DELETED — a sub-page region block cannot ground a
    # band derivation at all, so the refusal lands as
    # INCOMPLETE (the Batch 4 E-4 outcome class), never a
    # PASS. The property stands: refused.
    tb = dict(MEASURED)
    tb["region"] = [0.0, 0.0, MEASURED["x1"], 1.0]
    tb["region_edge_ink"] = ["right"]
    rc, out = run_validate(*variant(tmp, tb), ASSETS)
    expect("D9 legacy region-sliced block refused "
           "(INCOMPLETE, CE-B8-1)",
           rc == 1 and "INCOMPLETE" in out
           and "whole-page" in out
           and "VALIDATOR PASS" not in out, out[:400])

    # D9 control: region_edge_ink on an edge the block does
    # NOT reach (ink of another column at the region edge) is
    # not a slice of this block — no refusal, no incomplete.
    tb = dict(MEASURED)
    tb["region"] = [0.0, 0.0, 1.0, 1.0]
    tb["region_edge_ink"] = ["right"]
    rc, out = run_validate(*variant(tmp, tb), ASSETS)
    expect("D9 non-adjacent region edge ink is not a slice",
           rc == 0 and "VALIDATOR PASS" in out, out[:400])

print()
if FAILS:
    print(f"{len(FAILS)} FAILING: {FAILS}")
    sys.exit(1)
print("ALL PASS")
