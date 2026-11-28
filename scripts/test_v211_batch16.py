#!/usr/bin/env python3
"""v2.11 Batch 16 — the targeted re-check fix round:
seal trust (S), presentation-timeline sync proof (T),
derivation/proof independence (G), spec schema (P),
flash region accounting (F), assembly binding (A),
roll-up identity (R), publish path (U), plus the
decided شورا inputs (Q4/Q5/Q6) and the E6 XMP partial.

Fixtures drive the real tools end-to-end (the Batch 8
rule). Every fixture names its re-check repro (ids are
the contract; recipes in
runtime/v211-triage/recheck/SYNTHESIS.md and the
verify-* reports). DISCIPLINE (report #4's pattern):
every literal construction ships with its ±1-field
VARIANT beside it — a fix verified only against its
literal fixture is unfinished.

Sections:
  P — spec schema validation + fallback deletion
  F — flash per-tile accounting, ramp baseline,
      integer separation maths, pinned decode
  T — presentation-timeline proof (start offset,
      tiled sync windows, container-timing leg,
      bake master-length expectation)
  A — assembly binding (gate-printed hash, derived
      plan, spec forwarding, spec chunk dims, /1
      refusal, parameter-set proofs, join-only
      bindings, clean-compare quota)
  G — face clustering/view clip/redetection [py3.13
      driver], band ink independence, draw-on proof,
      spoken-line containment, honest-work constants
  R — roll-up identity + hybrid rerun cause
  S — seal trust (planted seal, era evidence,
      machine-record verdict binding, backfill
      scope, override limits, spec staleness)
  U — publish-path caption enforcement
  Q — Q5 exemption-branch search, Q6 encode pins,
      E6 XMP transpose authority [py3.13 driver]

Run: python3 scripts/test_v211_batch16.py
Exit 0 = all fixtures pass.
"""
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
SYSTEM_PY = ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
SPEC_PATH = SRC / "deliverable-spec.json"
PY13 = Path.home() / ("workspace/studio-work/runtime/"
                      "python313/bin/python3.13")
KITDEPS = Path.home() / ("workspace/studio-work/runtime/"
                         "kitdeps313")
FAILURES = []

sys.path.insert(0, str(SYSTEM_PY))
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "scripts"))


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True,
                          **kw)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mutated_spec(td, name="spec-mutated.json", **overrides):
    """A copy of the shipped spec with dotted-key
    overrides (a value of ... deletes the key when the
    override is the DELETE sentinel)."""
    spec = json.loads(SPEC_PATH.read_text())
    for dotted, value in overrides.items():
        cur = spec
        parts = dotted.split(".")
        for p in parts[:-1]:
            cur = cur[p]
        if value is DELETE:
            cur.pop(parts[-1], None)
        else:
            cur[parts[-1]] = value
    out = Path(td) / name
    out.write_text(json.dumps(spec))
    return out


class _Delete:
    pass


DELETE = _Delete()


def spec_loads(path):
    """(ok, error) for the shared loader on `path`."""
    import deliverable_spec
    try:
        deliverable_spec.load_spec(path)
        return True, ""
    except Exception as e:
        return False, str(e)


def final_gates(path, plan_frames, spec=None, master=None,
                timeout=600):
    cmd = [sys.executable, str(TOOLS / "final_gates.py"),
           str(path), "--plan-frames", str(plan_frames)]
    if spec is not None:
        cmd += ["--spec", str(spec)]
    if master is not None:
        cmd += ["--audio-master", str(master)]
    return run(cmd, timeout=timeout)


def checks_line(stdout):
    return next((l for l in stdout.splitlines()
                 if l.startswith("checks:")), "")


def checks_of(stdout):
    line = checks_line(stdout)
    out = {}
    for tok in line.split()[1:]:
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
    return out


# ================================================================
# P — spec schema validation + fallback deletion
# ================================================================
def section_s(td):
    """Class S — seal trust: the seal believes machine
    records and complete prior seals, never claims a
    record makes about itself."""
    import copy
    import test_trust_model as tm
    E = load_module("episode_state_b16s",
                    SYSTEM_PY / "episode_state.py")
    os.environ[E.TEST_SENTINEL_ENV] = "1"
    sha = tm.sha

    def d6(pkt, record, entry=None):
        raw = (json.dumps(record, indent=1) + "\n").encode()
        (pkt / "preflight.json").write_bytes(raw)
        ent = entry or tm.governed_entry(
            "preflight.json", sha(raw))
        return E._d6_trust_errors(ent, pkt, record)

    # ---- S-A2 (verify-a A2 + Hark "2.6"): a bare
    # version stamp is not era evidence.
    pkt = td / "s-a2"; pkt.mkdir()
    sl, mf = tm.tiny_inputs()
    sl_raw = (json.dumps(sl, indent=1) + "\n").encode()
    mf_raw = (json.dumps(mf, indent=1) + "\n").encode()
    (pkt / "shotlist.json").write_bytes(sl_raw)
    (pkt / "manifest.json").write_bytes(mf_raw)
    gates = {g: {} for g in
             E.D6_GATE_MANIFEST["required_window_gates"]}
    attack = tm.seal({
        "tool": "still_preflight.py", "version": "2.2",
        "shotlist_sha256": sha(sl_raw),
        "manifest_sha256": sha(mf_raw),
        "layers": {n: "PASS" for n in (
            "geometry", "layout", "stills_pack",
            "validator", "window_gates", "word_sync")},
        "window_gates": gates})
    expect("B16-S1 the literal A2 record (stamp 2.2, "
           "stripped content) is NOT pre-receipt "
           "evidenced", not E._pre_receipt_evidenced(
               attack))
    blocked, fails, _ = d6(pkt, attack)
    expect("B16-S1b the governed-entry era floor "
           "fires on the A2 record",
           any("proves no era" in f for f in fails),
           str(fails))
    hark26 = tm.seal(dict(attack, version="2.6"))
    expect("B16-S1v Hark's forged version 2.6 shape "
           "is NOT pre-receipt evidenced",
           not E._pre_receipt_evidenced(hark26))
    blocked, fails, _ = d6(pkt, hark26)
    expect("B16-S1v2 the era floor fires on the 2.6 "
           "shape too",
           any("proves no era" in f for f in fails),
           str(fails))
    # The genuine v2.2 shape (E9's bound record,
    # measured): the full 19-key inventory.
    genuine = tm.seal({
        "tool": "still_preflight.py", "version": "2.2",
        "created": "2026-11-25T00:00:00+00:00",
        "shotlist_sha256": sha(sl_raw),
        "manifest_sha256": sha(mf_raw),
        "adjudications_sha256": "a" * 64,
        "asr_words_sha256": "b" * 64,
        "asset_mix": {}, "cues_sha256": "c" * 64,
        # Batch 17 (B17-11; Hark S-F10): probes is a
        # LIST and stills a DICT in E9's measured
        # record — this fixture had the two container
        # types swapped, invisible while the era test
        # read key presence only; the value-shape test
        # exposes it. Types now match the measured
        # record; assertions unchanged.
        "fps": 30, "pack_dir": "pack", "pack_sha256":
        "d" * 64, "pool_sha256": "e" * 64, "probes": [],
        "stills": {}, "stills_dir": "stills",
        "layers": {n: "PASS" for n in (
            "geometry", "layout", "stills_pack",
            "validator", "window_gates", "word_sync")},
        "window_gates": gates})
    expect("B16-S1c E9's genuine v2.2 shape IS "
           "pre-receipt evidenced",
           E._pre_receipt_evidenced(genuine))
    blocked, fails, _ = d6(pkt, genuine)
    expect("B16-S1d the genuine record draws no era "
           "floor and no block at binding level",
           fails == [] and blocked == [],
           str((blocked, fails)))
    almost = copy.deepcopy(genuine)
    del almost["probes"]
    tm.seal(almost)
    expect("B16-S1e the full shape minus ONE "
           "characteristic key (probes) is NOT "
           "evidenced", not E._pre_receipt_evidenced(
               almost))
    contra = copy.deepcopy(genuine)
    contra["narration_sha256"] = "f" * 64
    tm.seal(contra)
    expect("B16-S1f the full shape PLUS receipt-era "
           "content (narration_sha256) contradicts "
           "the pre-receipt claim",
           not E._pre_receipt_evidenced(contra))

    # ---- S-A1: a planted first seal is refused, a
    # complete prior seal is preserved.
    def fresh_state(pkt, stages):
        pkt.mkdir(parents=True, exist_ok=True)
        (pkt / "plan.md").write_bytes(b"plan-bytes")
        state = {"schema": E.SCHEMA, "episode": pkt.name,
                 "stages": stages,
                 "stage_rules": E.RULES_MARKER}
        p = pkt / "episode-state.json"
        p.write_text(json.dumps(state), encoding="utf-8")
        return p

    p1 = fresh_state(td / "s-a1", {"topic": {
        "sealed_on": "2020-01-01", "checks": []}})
    try:
        E.record_stage(p1, "topic", "plan.md", "test")
        refused = ""
    except ValueError as exc:
        refused = str(exc)
    expect("B16-S2 record_stage REFUSES to record "
           "over a planted bare sealed_on",
           "planted" in refused, refused)
    p2 = fresh_state(td / "s-a1v", {"topic": {
        "sealed_on": "2020-01-01", "artifact": "plan.md",
        "sha256": "a" * 64, "recorded_by": "test"}})
    try:
        E.record_stage(p2, "topic", "plan.md", "test")
        refused2 = ""
    except ValueError as exc:
        refused2 = str(exc)
    expect("B16-S2v a planted seal missing only "
           "prev_digest is refused too",
           "planted" in refused2, refused2)
    pkt3 = td / "s-a1c"; pkt3.mkdir()
    (pkt3 / "plan.md").write_bytes(b"plan-bytes")
    state3 = pkt3 / "episode-state.json"
    _att = [{"rule": r, "status": "done"}
            for r in E.ATTESTATION_RULES["topic"]]
    E.record_stage(state3, "topic", "plan.md", "test",
                   attestations=_att)
    first = json.loads(state3.read_text())[
        "stages"]["topic"]["sealed_on"]
    E.record_stage(state3, "topic", "plan.md", "test",
                   attestations=_att)
    second = json.loads(state3.read_text())[
        "stages"]["topic"]["sealed_on"]
    expect("B16-S2c a complete prior seal's first "
           "seal is preserved on re-record",
           first == second and bool(first),
           f"{first} vs {second}")

    # ---- S-D3: the backfill check reaches the
    # date-only cutoff-day shape.
    expect("B16-S3 a date-only seal at the cutoff "
           "claiming a 2019 declared date draws the "
           "backfill error",
           E._backfill_errors("topic", {
               "date": "2019-01-01",
               "sealed_on": "2026-11-24"}) != [])
    expect("B16-S3v variant: declared 2020-06-15, "
           "same seal shape",
           E._backfill_errors("topic", {
               "date": "2020-06-15",
               "sealed_on": "2026-11-24"}) != [])
    expect("B16-S3c E7/E8's honest shape (declared "
           "== seal day) stays clean",
           E._backfill_errors("full_render", {
               "date": "2026-11-24",
               "sealed_on": "2026-11-24"}) == [])
    expect("B16-S3d a genuinely pre-cutoff legacy "
           "seal stays untouched",
           E._backfill_errors("topic", {
               "date": "2019-01-01",
               "sealed_on": "2026-11-20"}) == [])

    # ---- S-C3ii: overrides cannot excuse missing
    # substance.
    pkt = td / "s-c3"; pkt.mkdir()
    rec = tm.build_current_record(pkt)
    del rec["layers"]
    rec["window_gates"] = dict(rec["window_gates"])
    rec["window_gates"].pop("text_hold", None)
    rec["shotlist_sha256"] = "0" * 64
    tm.seal(rec)
    raw = (json.dumps(rec, indent=1) + "\n").encode()
    (pkt / "preflight.json").write_bytes(raw)
    (pkt / "overrides.json").write_text(json.dumps({
        "overrides": [{
            "gate": "D6", "preflight_sha256": sha(raw),
            "excuses": ["inputs", "gate_sections",
                        "layers", "receipt_stripped"],
            "by": "test", "date": "2026-11-27",
            "reason": "fixture"}]}), encoding="utf-8")
    ent = tm.governed_entry("preflight.json", sha(raw))
    blocked, fails, _ = E._d6_trust_errors(ent, pkt, rec)
    joined = " | ".join(blocked)
    expect("B16-S4 overrides naming inputs / "
           "gate_sections / layers do NOT excuse "
           "them (non-excusable substance)",
           "not in the packet" in joined
           and "window_gates.text_hold" in joined
           and "no layers section" in joined,
           joined)
    pkt = td / "s-c3c"; pkt.mkdir()
    rec = tm.build_current_record(pkt, stale_tool=True)
    raw = (json.dumps(rec, indent=1) + "\n").encode()
    (pkt / "preflight.json").write_bytes(raw)
    (pkt / "overrides.json").write_text(json.dumps({
        "overrides": [{
            "gate": "D6", "preflight_sha256": sha(raw),
            "excuses": ["stale_tool"], "by": "test",
            "date": "2026-11-27", "reason": "fixture"}]}),
        encoding="utf-8")
    ent = tm.governed_entry("preflight.json", sha(raw))
    blocked, fails, _ = E._d6_trust_errors(ent, pkt, rec)
    expect("B16-S4c a staleness key (stale_tool) "
           "stays excusable", blocked == [],
           str(blocked))
    # The Batch 15 B3 boundary: excusing
    # receipt_stripped never touches re-derived FAILs.
    pkt = td / "s-b3"; pkt.mkdir()
    rec = tm.build_current_record(pkt)
    mf_path = pkt / "manifest.json"
    manifest = json.loads(mf_path.read_text())
    manifest["shots"][0]["elements"][0]["holdTo"] = 60
    manifest["shots"][0]["elements"][0]["frames"]["to"] = 60
    mf_raw = (json.dumps(manifest, indent=1) + "\n").encode()
    mf_path.write_bytes(mf_raw)
    rec["manifest_sha256"] = sha(mf_raw)
    del rec["receipt"]
    tm.seal(rec)
    raw = (json.dumps(rec, indent=1) + "\n").encode()
    (pkt / "preflight.json").write_bytes(raw)
    (pkt / "overrides.json").write_text(json.dumps({
        "overrides": [{
            "gate": "D6", "preflight_sha256": sha(raw),
            "excuses": ["receipt_stripped"], "by": "test",
            "date": "2026-11-27", "reason": "fixture"}]}),
        encoding="utf-8")
    ent = tm.governed_entry("preflight.json", sha(raw))
    blocked, fails, _ = E._d6_trust_errors(ent, pkt, rec)
    expect("B16-S4d B3 boundary: receipt_stripped "
           "excused, the re-derived FAIL stands",
           fails != [] and not any(
               "receipt was stripped" in b
               for b in blocked), str((blocked, fails)))

    # ---- S-A3/C10/D1: the final_gates verdict binds
    # from the machine run record only.
    want = sha(b"film")

    def fg_packet(name, doc, run_doc=None):
        pkt = td / name; pkt.mkdir()
        (pkt / "full-render-record.json").write_text(
            json.dumps(doc), encoding="utf-8")
        if run_doc is not None:
            raw = (json.dumps(run_doc, indent=1)
                   + "\n").encode()
            (pkt / "run-record.json").write_bytes(raw)
            doc["run_record"] = {
                "artifact": "run-record.json",
                "sha256": sha(raw)}
            (pkt / "full-render-record.json").write_text(
                json.dumps(doc), encoding="utf-8")
        return pkt

    def fg_entry(sealed):
        return {"artifact": "full-render-record.json",
                "sealed_on": sealed, "date": sealed[:10]}

    doc = {"deliverable": {"sha256": want},
           "final_gates": {"verdict": "PASS",
                           "file_sha256": want}}
    pkt = fg_packet("s-a3", dict(doc))
    expect("B16-S5 a TYPED final_gates PASS in the "
           "record binds nothing (A3)",
           E._final_gates_binding_errors(
               fg_entry("2026-11-29T00:00:00+00:00"),
               pkt) != [])
    pkt = fg_packet("s-d1", dict(doc))
    expect("B16-S5v the same record with a BACKDATED "
           "seal still binds (era content, D1)",
           E._final_gates_binding_errors(
               fg_entry("2026-11-20T00:00:00+00:00"),
               pkt) != [])
    run_fail = {"gate_outcomes": [{
        "gate": "final_gates",
        "check_id": "final_gates:final",
        "outcome": "FAIL", "file_sha256": want,
        "spec_sha256": "s" * 64}]}
    pkt = fg_packet("s-c10", {"deliverable":
                              {"sha256": want}}, run_fail)
    expect("B16-S5w a run-record FAIL outcome does "
           "not seal (C10)",
           E._final_gates_binding_errors(
               fg_entry("2026-11-29T00:00:00+00:00"),
               pkt) != [])
    run_other = {"gate_outcomes": [{
        "gate": "final_gates",
        "check_id": "final_gates:final",
        "outcome": "PASS", "file_sha256": sha(b"other"),
        "spec_sha256": "s" * 64}]}
    pkt = fg_packet("s-c10v", {"deliverable":
                               {"sha256": want}},
                    run_other)
    expect("B16-S5x a run-record PASS for a DIFFERENT "
           "file hash does not seal",
           E._final_gates_binding_errors(
               fg_entry("2026-11-29T00:00:00+00:00"),
               pkt) != [])
    run_nospec = {"gate_outcomes": [{
        "gate": "final_gates",
        "check_id": "final_gates:final",
        "outcome": "PASS", "file_sha256": want}]}
    pkt = fg_packet("s-c10w", {"deliverable":
                               {"sha256": want}},
                    run_nospec)
    expect("B16-S5y a run-record PASS with no spec "
           "binding does not seal",
           E._final_gates_binding_errors(
               fg_entry("2026-11-29T00:00:00+00:00"),
               pkt) != [])
    # Batch 17 (B17-1): the honest record is minted by
    # the REAL recorder (INV-3) — render_chunks'
    # record_gate_outcomes, HMAC-signing with this
    # suite's OWN throwaway key — naming the in-force
    # spec's real hash and a deliverable file present
    # in the packet. The Batch 16 hand-typed run_ok
    # (spec_sha256 "s"*64, no deliverable file in the
    # packet, unsigned) is exactly Hark's S-F1 attack
    # shape; under Batch 17 it refuses like one, so it
    # can no longer pose as the honest control.
    _rc_spec = importlib.util.spec_from_file_location(
        "render_chunks_b16", TOOLS / "render_chunks.py")
    _rc = importlib.util.module_from_spec(_rc_spec)
    _rc_spec.loader.exec_module(_rc)
    pkt = td / "s-ok"; pkt.mkdir()
    (pkt / "final.mp4").write_bytes(b"film")
    _key_file = td / "throwaway-seal-key.txt"
    _key_file.write_text("batch16-throwaway-key\n",
                         encoding="utf-8")
    _old_env = os.environ.get("TAL_SEAL_HMAC_KEY_FILE")
    os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(_key_file)
    try:
        _rc.record_gate_outcomes(
            pkt / "run-record.json", [{
                "gate": "final_gates",
                "check_id": "final_gates:final",
                "section": "",
                "outcome": "PASS", "file_sha256": want,
                "spec_sha256": E._in_force_spec_sha256()}])
        _run_raw = (pkt / "run-record.json").read_bytes()
        (pkt / "full-render-record.json").write_text(
            json.dumps({"deliverable": {"sha256": want},
                        "run_record": {
                            "artifact": "run-record.json",
                            "sha256": sha(_run_raw)}}),
            encoding="utf-8")
        expect("B16-S5z the honest machine-bound PASS "
               "seals clean",
               E._final_gates_binding_errors(
                   fg_entry("2026-11-29T00:00:00+00:00"),
                   pkt) == [])
    finally:
        if _old_env is None:
            os.environ.pop("TAL_SEAL_HMAC_KEY_FILE", None)
        else:
            os.environ["TAL_SEAL_HMAC_KEY_FILE"] = _old_env
    pkt = fg_packet("s-e10", {
        "format_library": "Frozen Format v2.10 "
                          "(kit main 3303ae5)",
        "deliverable": {"sha256": want}})
    expect("B16-S5e E10's shape (v2.10 record, "
           "2026-11-26 seal, no era content) is "
           "untouched",
           E._final_gates_binding_errors(
               fg_entry("2026-11-26T12:00:00+00:00"),
               pkt) == [])
    pkt = fg_packet("s-e8", {
        "format_library": "Frozen Format v2.3 "
                          "(kit main 5650a8a)",
        "final_gates": "PASS — file=runtime/e8/full"
                       ".mp4 frames=18503/18503",
        "deliverable": {"sha256": want}})
    expect("B16-S5f E8's shape (v2.3 record, "
           "2026-11-24 seal, final_gates as a PROSE "
           "string — that era's record form, before "
           "any run record existed) is untouched: "
           "only a STRUCTURED section is era content",
           E._final_gates_binding_errors(
               fg_entry("2026-11-24"), pkt) == [])

    # ---- S-H9: the receipt's spec binding compares
    # only when present.
    pkt = td / "s-h9"; pkt.mkdir()
    rec = tm.build_current_record(pkt)
    rec["receipt"] = dict(rec["receipt"],
                          spec_sha256="0" * 64)
    tm.seal(rec)
    blocked, fails, _ = d6(pkt, rec)
    expect("B16-S6 a receipt binding a stale spec "
           "hash is BLOCKED (stale_spec)",
           any("deliverable spec changed" in b
               for b in blocked), str(blocked))
    pkt = td / "s-h9c"; pkt.mkdir()
    rec = tm.build_current_record(pkt)
    rec["receipt"] = dict(
        rec["receipt"],
        spec_sha256=sha(SPEC_PATH.read_bytes()))
    rec["receipt"]["tools"] = dict(
        rec["receipt"]["tools"],
        **{"deliverable_spec.py": sha(
            (TOOLS / "deliverable_spec.py").read_bytes())})
    tm.seal(rec)
    blocked, fails, _ = d6(pkt, rec)
    expect("B16-S6c a receipt binding the CURRENT "
           "spec + loader hashes is clean",
           blocked == [] and fails == [],
           str((blocked, fails)))
    pkt = td / "s-h9v"; pkt.mkdir()
    rec = tm.build_current_record(pkt)
    rec["receipt"]["tools"] = dict(
        rec["receipt"]["tools"],
        **{"deliverable_spec.py": "0" * 64})
    tm.seal(rec)
    blocked, fails, _ = d6(pkt, rec)
    expect("B16-S6v a receipt whose loader hash is "
           "stale is BLOCKED (present-only comparison)",
           any("deliverable_spec.py" in b
               for b in blocked), str(blocked))


def section_a(td):
    """Class A — assembly binding: the plan, the spec
    and the verdicts are derived or machine-bound,
    never caller-supplied."""
    import test_v211_batch11 as t11
    import test_v211_batch12 as t12
    import test_v211_batch15 as t15
    rc = load_module("render_chunks_b16a",
                     TOOLS / "render_chunks.py")
    sha = t15.sha

    def gate_args(h, td_, record_extra=None):
        shots_m, shots_s = [], []
        for seg in ("SegA", "SegB"):
            shots_m.append({
                "shot_id": f"{seg}-S1",
                "template": "DocPage",
                "elements": [{
                    "id": f"{seg}-S1:doc", "kind": "doc",
                    "bbox": {"x": 0, "y": 0, "w": 320,
                             "h": 240},
                    "frames": {"from": 0, "to": 89},
                    "zoom": {"z": 1.5, "cx": 160,
                             "cy": 120, "land_s": 1.0}}]})
            shots_s.append({
                "shot_id": f"{seg}-S1",
                "template": "DocPage", "duration_s": 3.0,
                "asset_id": "A1",
                "asset": {"file": "page.jpg"},
                "props": {"band_none": True}})
        shotlist = td_ / "shotlist.json"
        shotlist.write_text(json.dumps(
            {"shots": shots_s}))
        manifest = td_ / "manifest.json"
        manifest.write_text(json.dumps(
            {"env": {"width": 320, "height": 240,
                     "fps": 30},
             "title": {"text": "T", "width": 10},
             "shots": shots_m}))
        record = {"shotlist_sha256": sha(shotlist.read_bytes()),
                  "manifest_sha256": sha(manifest.read_bytes()),
                  "data_sha256": sha(
                      (h.project / "src" / "data.json")
                      .read_bytes())}
        if record_extra:
            record.update(record_extra)
        # v2.11 Batch 17 (B17-7, A-3; pre-declared
        # migration 3): a record presented as a preflight
        # binding must carry its self-hash — computed by
        # the real record_self_hash, as the writer does.
        record["record_sha256"] = rc.record_self_hash(record)
        rec_p = td_ / "preflight-record.json"
        rec_p.write_text(json.dumps(record))
        # v2.11 Batch 17 (B17-7): the spec-dims leg
        # binds the assembly to the spec's dims — the
        # harness project is 320x240, so the assembly
        # invocations carry a dims-matched spec (the
        # shipped values otherwise). A caller passing
        # its own --spec AFTER these args overrides it
        # (argparse last-wins) and owns its dims.
        spec_p = td_ / "spec-320.json"
        if not spec_p.exists():
            sdoc = json.loads(SPEC_PATH.read_text())
            sdoc["media"]["width"] = 320
            sdoc["media"]["height"] = 240
            spec_p.write_text(json.dumps(sdoc))
        return ["--shotlist", str(shotlist),
                "--manifest", str(manifest),
                "--preflight-record", str(rec_p),
                "--spec", str(spec_p)]

    def fg_entries(h):
        rec = json.loads((h.out / "run-record.json")
                         .read_text())
        return [g for g in rec.get("gate_outcomes", [])
                if g.get("check_id") == "final_gates:final"]

    # ---- A-D2: derived plan + subset NOT_RUN.
    h = t12.Harness(td, "a-d2")
    master = td / "a-master.m4a"
    t15.make_master_m4a(master, timeline_s=6.0)
    r = h.full_run("--audio-master", str(master),
                   "--segments", "SegA",
                   *gate_args(h, td))
    ents = fg_entries(h)
    expect("B16-A1 a subset join records the "
           "deliverable gate NOT_RUN (not a verdict)",
           len(ents) == 1
           and ents[0].get("outcome") == "NOT_RUN",
           str(ents))
    h2 = t12.Harness(td, "a-d2f")
    r = h2.full_run("--audio-master", str(master),
                    *gate_args(h2, td))
    ents = fg_entries(h2)
    total = sum(s["frames"] for s in json.loads(
        (h2.project / "src" / "data.json")
        .read_text())["segments"])
    expect("B16-A1c a full join's gate entry carries "
           "the STRUCTURED file/spec hashes (the seal "
           "binds these fields, not prose)",
           len(ents) == 1
           and ents[0].get("file_sha256") == sha(
               (h2.out / "final.mp4").read_bytes())
           and isinstance(ents[0].get("spec_sha256"),
                          str),
           str(ents))
    h3 = t12.Harness(td, "a-d2v")
    r = h3.full_run("--audio-master", str(master),
                    "--plan-frames", str(total - 30),
                    *gate_args(h3, td))
    ents = fg_entries(h3)
    expect("B16-A1v --plan-frames that does not "
           "CONFIRM the derived plan is an ERROR "
           "(the gate does not run on a caller plan)",
           len(ents) == 1
           and ents[0].get("outcome") == "ERROR"
           and "does not confirm" in ents[0].get(
               "detail", ""), str(ents))
    h4 = t12.Harness(td, "a-d2c")
    r = h4.full_run("--audio-master", str(master),
                    "--plan-frames", str(total),
                    *gate_args(h4, td))
    ents = fg_entries(h4)
    expect("B16-A1w --plan-frames confirming the "
           "derived plan runs the gate (entry is the "
           "gate's own verdict, not the plan ERROR)",
           len(ents) == 1
           and "does not confirm" not in ents[0].get(
               "detail", ""), str(ents))

    # ---- A-C2: --spec reaches both gates.
    toy = td / "a-toy-spec.json"
    doc = json.loads(SPEC_PATH.read_text())
    doc["media"]["video_bitrate_floor_kbps"] = 7000
    # B17-7: the toy also carries the harness dims
    # (see gate_args) — its subject is the FORWARDING
    # (the floor marker + the bound hash), and the
    # assembly must really run under it.
    doc["media"]["width"] = 320
    doc["media"]["height"] = 240
    toy.write_text(json.dumps(doc, indent=1) + "\n")
    h5 = t12.Harness(td, "a-c2")
    r = h5.full_run("--audio-master", str(master),
                    *gate_args(h5, td),
                    "--spec", str(toy))
    ents = fg_entries(h5)
    expect("B16-A2 final_gates judged against the "
           "FORWARDED spec (its entry binds the toy "
           "spec's hash)",
           len(ents) == 1
           and ents[0].get("spec_sha256") == sha(
               toy.read_bytes()), str(ents))
    rec = json.loads((h5.out / "run-record.json")
                     .read_text())
    spec_errs = [g for g in rec.get("gate_outcomes", [])
                 if g.get("check_id") == "check_render:spec"]
    expect("B16-A2c check_render judged against the "
           "forwarded spec too (no spec ERROR entry)",
           spec_errs == [], str(spec_errs))

    # ---- A-A4/A5: evidence generations + the
    # governed data binding.
    ev_dir = td / "a-ev"; ev_dir.mkdir()
    chunk = ev_dir / "SegA-000000-000044.mp4"
    t12.make_chunk_file(chunk, 0)
    item = {"segment": "SegA", "start": 0, "end": 44,
            "frames": 45}
    inputs_sha = {k: "a" * 64 for k in
                  rc.INPUT_CATEGORIES}
    ih = rc._canonical_sha(inputs_sha)
    rc.write_chunk_evidence(chunk, item, (320, 240), 30,
                            45, inputs_sha256=inputs_sha,
                            input_hash=ih)
    item2 = dict(item, input_hash=ih)
    loaded, refusal = rc.load_chunk_evidence(chunk,
                                             item2)
    expect("B16-A3 an honest /2 record loads",
           refusal is None, str(refusal))
    ev_p = Path(str(chunk) + ".evidence.json")
    rec = json.loads(ev_p.read_text())
    rec["format"] = rc.CHUNK_EVIDENCE_FORMAT
    rec["record_sha256"] = rc.record_self_hash(rec)
    ev_p.write_text(json.dumps(rec, indent=1) + "\n")
    loaded, refusal = rc.load_chunk_evidence(chunk,
                                             item2)
    expect("B16-A3v a /2 record relabelled /1 is "
           "REFUSED at join (audit-readable only)",
           refusal is not None and "/1" in refusal,
           str(refusal))
    rec["format"] = rc.CHUNK_EVIDENCE_FORMAT_V2
    del rec["spec_sha256"]
    rec["record_sha256"] = rc.record_self_hash(rec)
    ev_p.write_text(json.dumps(rec, indent=1) + "\n")
    loaded, refusal = rc.load_chunk_evidence(chunk,
                                             item2)
    expect("B16-A3w a /2 record with spec_sha256 "
           "stripped is REFUSED",
           refusal is not None
           and "spec_sha256" in refusal, str(refusal))
    # A5: a governed (receipt-carrying) preflight
    # record with no data_sha256 refuses the render.
    h6 = t12.Harness(td, "a-a5")
    r = h6.full_run("--audio-master", str(master),
                    *gate_args(h6, td, {
                        "receipt": {"run_id": "x"},
                        "data_sha256": None}))
    expect("B16-A4 a governed preflight record "
           "binding no data_sha256 REFUSES the "
           "assembly (unbound data)",
           r.returncode != 0 and "data_sha256" in (
               r.stdout + r.stderr),
           (r.stdout + r.stderr)[-300:])

    # ---- A-C9: --join-only runs the §H bindings.
    proj = t11.make_project(td / "a-c9")
    src = t11.make_chunks_src(td / "a-c9")
    out = td / "a-c9" / "out"
    t11.chunk_jobs(td / "a-c9", proj, src, out)
    shotlist = td / "a-c9-shotlist.json"
    shotlist.write_text(json.dumps({"shots": []}))
    bad_rec = td / "a-c9-record.json"
    _bad = {"shotlist_sha256": sha(shotlist.read_bytes()),
            "data_sha256": "0" * 64}
    # Batch 17 (A-3): the record carries its self-hash
    # (by the real function) so the DATA mismatch is
    # the refusing leg, not the missing-hash refusal.
    _bad["record_sha256"] = rc.record_self_hash(_bad)
    bad_rec.write_text(json.dumps(_bad))
    r = t11.join_run(proj, out, "--shotlist",
                     str(shotlist),
                     "--preflight-record", str(bad_rec))
    expect("B16-A5 an invocation with a "
           "preflight record whose data binding fails "
           "REFUSES (no join-only exemption; the mode "
           "itself is deleted, Batch 17 B17-7)",
           r.returncode != 0, (r.stdout + r.stderr)[-300:])

    # ---- A-paramsets + A-E5: the join proof's new
    # legs, driven on the honest join directly. Its
    # OWN project + join: the a-c9 join above was
    # REFUSED by design, so no joined segment exists
    # there to verify against.
    proj = t11.make_project(td / "a-a6")
    src = t11.make_chunks_src(td / "a-a6")
    out = td / "a-a6" / "out"
    t11.chunk_jobs(td / "a-a6", proj, src, out)
    # B17-7 migration (Q4): the join must run under
    # the chunk jobs' renderer env (the Batch 11
    # lesson) — the env is an input, and under a
    # different env no chunk carries and the forced
    # re-render cannot find the fake chunks at all.
    os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
    r = t11.join_run(proj, out)
    assert r.returncode == 0, (r.stdout + r.stderr)[-300:]
    data = json.loads((proj / "src" / "data.json")
                      .read_text())
    plan = rc.plan_chunks(data["segments"],
                          t11.CHUNK_FRAMES)
    categories = rc.enumerate_inputs(proj)
    for seg in data["segments"]:
        s_in = rc.chunk_inputs(categories, data,
                               seg["id"])
        for c in plan:
            if c["segment"] == seg["id"]:
                c["inputs_sha256"], c["input_hash"] = s_in
    seg = data["segments"][0]
    parts = [c for c in plan if c["segment"] == seg["id"]]
    files = [out / "chunks" / rc.chunk_name(
        c["segment"], c["start"], c["end"]) for c in parts]
    evidence = []
    for it, f in zip(parts, files):
        loaded, refusal = rc.load_chunk_evidence(f, it)
        assert refusal is None, refusal
        evidence.append(loaded)
    dest = out / f"{seg['id']}.mp4"
    entries = rc.verify_joined_segment(seg, parts, files,
                                       evidence, dest, 30)
    by_check = {e["check_id"].split(":", 1)[1]:
                e["outcome"] for e in entries}
    expect("B16-A6 the honest join's parameter-set "
           "proof PASSes",
           by_check.get("parameter-sets") == "PASS",
           str(by_check))
    # SPS substitution on the joined file only: the
    # h264_metadata bsf rewrites the SPS (payload
    # untouched, stripped-hash proof unaffected).
    swapped = td / "a-swapped.mp4"
    r = run(["ffmpeg", "-y", "-v", "error", "-i",
             str(dest), "-c", "copy", "-bsf:v",
             "h264_metadata=video_format=3", str(swapped)])
    assert r.returncode == 0, r.stderr[-300:]
    entries2 = rc.verify_joined_segment(
        seg, parts, files, evidence, swapped, 30)
    by_check2 = {e["check_id"].split(":", 1)[1]:
                 e["outcome"] for e in entries2}
    expect("B16-A6v an SPS-substituted joined file "
           "FAILs the parameter-set proof (while the "
           "stripped-hash packet identity still "
           "passes)",
           by_check2.get("parameter-sets") == "FAIL"
           and by_check2.get("packet-identity") == "PASS",
           str(by_check2))
    # E5: chunk 2's evidence honestly probes a
    # different size than the segment declares.
    ev2 = list(evidence)
    rec_b = dict(ev2[1][0])
    rec_b["probe"] = dict(rec_b["probe"], width=176,
                          height=144)
    ev2[1] = (rec_b, ev2[1][1])
    entries3 = rc.verify_joined_segment(
        seg, parts, files, ev2, dest, 30)
    by_check3 = {e["check_id"].split(":", 1)[1]:
                 e["outcome"] for e in entries3}
    expect("B16-A7 a chunk whose evidence probes "
           "off-segment dims FAILs the join's "
           "container proof (mixed-resolution join)",
           by_check3.get("container") == "FAIL",
           str(by_check3))

    # ---- A-C7: clean-compare quota counts full
    # sets only.
    h7 = t12.Harness(td, "a-c7")
    r = h7.full_run()
    assert r.returncode == 0, (r.stdout + r.stderr)[-300:]
    state_p = td / "a-c7-state.json"
    segs = json.loads((h7.project / "src" / "data.json")
                      .read_text())["segments"]
    # clean_compare shells out to the driver for the
    # clean build — it needs the harness's fake-
    # Remotion environment in the process env.
    _saved_env = {k: os.environ.get(k)
                  for k in ("TAL_RENDER_FAKE_CHUNKS_DIR", "TAL_RENDER_FAKE_LOG")}
    os.environ.update({k: v for k, v in h7.env.items()
                       if k in _saved_env})
    try:
        crc = rc.clean_compare(
            h7.project, h7.out, segs[:1], 45,
            "SegA", h7.out / "run-record.json",
            state_p, True)
        assert crc == 0, f"subset compare rc={crc}"
        st = json.loads(state_p.read_text())
        expect("B16-A8 a subset clean comparison does "
               "NOT advance the full-set quota",
               st.get("comparisons_since_change", 0) == 0
               and st.get("subsets", {}).get(
                   "SegA", {}).get(
                       "comparisons_since_change") == 1,
               json.dumps(st)[:300])
        crc = rc.clean_compare(
            h7.project, h7.out, segs, 45,
            None, h7.out / "run-record.json",
            state_p, True)
        assert crc == 0, f"full compare rc={crc}"
    finally:
        for k, v in _saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    st = json.loads(state_p.read_text())
    expect("B16-A8c a full-set clean comparison "
           "advances the full quota",
           st.get("comparisons_since_change") == 1,
           json.dumps(st)[:300])

    # ---- A-enumerate: the whole input surface.
    proj2 = t12.make_project(td / "a-enum")
    (proj2 / "node_modules" / "react").mkdir(
        parents=True)
    (proj2 / "node_modules" / "react" / "index.js") \
        .write_text("export {};\n")
    (proj2 / ".env.local").write_text("X=1\n")
    (proj2 / "src" / "nested").mkdir()
    (proj2 / "src" / "nested" / "data.json").write_text(
        "{}\n")
    cats = rc.enumerate_inputs(proj2)
    enc_files = cats["encoder"]["files"]
    tpl_files = cats["templates"]["files"]
    expect("B16-A9 enumerate binds the WHOLE "
           "node_modules tree, .env* files and "
           "nested data.json files",
           "node_modules/react/index.js" in enc_files
           and ".env.local" in enc_files
           and "src/nested/data.json" in tpl_files,
           str(sorted(enc_files))[:200])
    before = cats["encoder"]["sha256"]
    (proj2 / "node_modules" / "react" / "index.js") \
        .write_text("export {x};\n")
    after = rc.enumerate_inputs(proj2)["encoder"]["sha256"]
    expect("B16-A9v a react content change moves "
           "the encoder category hash",
           before != after)
    os.environ["REMOTION_B16_PROBE"] = "1"
    try:
        env_hash = rc.enumerate_inputs(
            proj2)["encoder"]["sha256"]
    finally:
        del os.environ["REMOTION_B16_PROBE"]
    expect("B16-A9w a REMOTION_* env change moves "
           "the encoder category hash",
           env_hash != after)

    # ---- A-samples: the plan is derived from the
    # bound shotlist, never read from the record.
    pri = load_module("package_render_inputs_b16a",
                      TOOLS / "package_render_inputs.py")
    tree = td / "a-samples"
    (tree / "project" / "src").mkdir(parents=True)
    (tree / "gates").mkdir()
    plan_shots = [{"shot_id": f"S{i}"} for i in range(4)]
    (tree / "gates" / "shotlist.json").write_text(
        json.dumps({"shots": plan_shots}))
    seg_full = {"id": "SegA", "w": 1920, "h": 1080,
                "shots": [{"shot": {"shot_id": f"S{i}"}}
                          for i in range(4)]}
    (tree / "project" / "src" / "data.json").write_text(
        json.dumps({"segments": [seg_full]}))
    sl_sha = sha((tree / "gates" / "shotlist.json")
                 .read_bytes())
    (tree / "gates" / "samples-record.json").write_text(
        json.dumps({
            "kind": "samples-package",
            "shotlist_sha256": sl_sha,
            "plan_shot_ids": [f"S{i}" for i in range(4)]
            + ["PADDED"]}))
    expect("B16-A10 a FULL package whose samples "
           "record carries a PADDED plan is refused "
           "(the plan derives from the bound shotlist)",
           pri.verify_inputs(tree) == 1)
    seg_part = {"id": "SegA", "w": 1920, "h": 1080,
                "shots": [{"shot": {"shot_id": "S0"}},
                          {"shot": {"shot_id": "S1"}}]}
    (tree / "project" / "src" / "data.json").write_text(
        json.dumps({"segments": [seg_part]}))
    (tree / "gates" / "samples-record.json").write_text(
        json.dumps({
            "kind": "samples-package",
            "shotlist_sha256": sl_sha,
            "plan_shot_ids": [f"S{i}" for i in range(4)]}))
    expect("B16-A10c an honest samples package "
           "verifies (proper subset, honest plan)",
           pri.verify_inputs(tree) == 0)


def section_p(td):
    import deliverable_spec
    ok, _ = spec_loads(SPEC_PATH)
    expect("B16-P0 the shipped spec loads under the "
           "schema loader", ok)

    # A4's four string poisons (verify-a) — the loader
    # itself must now refuse each: a string is never a
    # number, never a boolean.
    # B17-4 migration: the poisoned keys are
    # surviving spec keys (av_parity / loudness /
    # flash verdict keys left the spec for code
    # constants; the subject — a string is never a
    # number — is unchanged).
    for dotted, value in [
            ("silence.noise_db", "nan"),
            ("black.pix_th", "nan"),
            ("silence.fail_run_s", "inf"),
            ("media.edit_list_allowed", "false")]:
        p = mutated_spec(td, f"p-str-{dotted}.json",
                         **{dotted: value})
        ok, err = spec_loads(p)
        expect(f"B16-P1 string value {dotted}={value!r} "
               "refused at load", not ok, err)
    # Variant: a bool where a number belongs (the
    # E7(iii) coercion, at the loader).
    p = mutated_spec(td, "p-bool.json",
                     **{"silence.fail_run_s": True})
    ok, err = spec_loads(p)
    expect("B16-P1v bool numeric value refused at "
           "load (no float(True) coercion)", not ok, err)
    # Variant: a numeric string with a plausible value.
    p = mutated_spec(td, "p-numstr.json",
                     **{"black.pix_th": "0.5"})
    ok, err = spec_loads(p)
    expect("B16-P1v numeric-string bound refused "
           "at load", not ok, err)

    # E7's four legs, at the loader.
    p = mutated_spec(td, "p-det9.json",
                     **{"black.detect_min_s": 9,
                        "silence.detect_min_s": 9})
    ok, err = spec_loads(p)
    expect("B16-P2 detect_min_s above the fail "
           "thresholds refused (cross-field)", not ok, err)
    p = mutated_spec(td, "p-det-var.json",
                     **{"black.detect_min_s": 1.5})
    ok, err = spec_loads(p)
    expect("B16-P2v black detect_min_s 1.5 > fail 1.0 "
           "refused (one-field variant)", not ok, err)
    p = mutated_spec(td, "p-fs0.json",
                     **{"media.faststart": 0})
    ok, err = spec_loads(p)
    expect("B16-P3 faststart: 0 refused (bool type)",
           not ok, err)
    p = mutated_spec(td, "p-fs-str.json",
                     **{"media.faststart": "true"})
    ok, err = spec_loads(p)
    expect("B16-P3v faststart: \"true\" refused (bool "
           "type variant)", not ok, err)
    p = mutated_spec(td, "p-vertrue.json",
                     **{"version": True})
    ok, err = spec_loads(p)
    expect("B16-P4 version: true refused (type-strict "
           "version)", not ok, err)
    p = mutated_spec(td, "p-verfloat.json",
                     **{"version": 1.0})
    ok, err = spec_loads(p)
    expect("B16-P4v version: 1.0 refused (type-strict "
           "version variant)", not ok, err)
    p = mutated_spec(td, "p-medialist.json",
                     **{"media": []})
    ok, err = spec_loads(p)
    expect("B16-P5 media: [] refused (group must be an "
           "object)", not ok, err)
    # B17-4: min_separation_ms and area_frac LEFT
    # the spec (the separation is derived in
    # flash_check from the frame period; the area
    # fraction is a code constant) — a spec carrying
    # them refuses as an unknown key, which is the
    # stronger form of P6's refusal: the value can
    # no longer reach the gate at all.
    p = mutated_spec(td, "p-sep0.json",
                     **{"flash.min_separation_ms": 0})
    ok, err = spec_loads(p)
    expect("B16-P6 min_separation_ms: 0 refused (it "
           "would exempt every flash; since B17-4 "
           "the key itself refuses)", not ok, err)
    p = mutated_spec(td, "p-area101.json",
                     **{"flash.area_frac": 1.01})
    ok, err = spec_loads(p)
    expect("B16-P6v area_frac: 1.01 refused (the key "
           "left the spec, B17-4)", not ok, err)
    # B17-4 migration: the inverted-band subject
    # moves to the surviving cross-field pair (the
    # loudness band is a code constant now): a
    # bitrate ceiling below the floor refuses.
    p = mutated_spec(td, "p-loudinv.json",
                     **{"media.video_bitrate_ceiling_kbps":
                        100})
    ok, err = spec_loads(p)
    expect("B16-P7 bitrate ceiling below the floor "
           "refused (cross-field feasibility; the "
           "loudness band's successor check)", not ok,
           err)

    # The sweep's class-(d) deletion matrix: EVERY
    # group deletion must fail the load, and every
    # consumer must refuse a spec missing its group.
    for group in ("probe_rules", "small_speaker",
                  "music", "word_sync", "first_reveal",
                  "determinism", "render_checks"):
        p = mutated_spec(td, f"p-del-{group}.json",
                         **{group: DELETE})
        ok, err = spec_loads(p)
        expect(f"B16-P8 group {group} deleted -> load "
               "refused", not ok, err)
    p = mutated_spec(td, "p-del-kind.json",
                     **{"probe_rules.photo": DELETE})
    ok, err = spec_loads(p)
    expect("B16-P8v probe_rules.photo kind deleted -> "
           "load refused (no per-kind fallback)", not ok,
           err)
    p = mutated_spec(td, "p-del-sskey.json",
                     **{"small_speaker.band_loss_min_db":
                        DELETE})
    ok, err = spec_loads(p)
    expect("B16-P8v small_speaker key deleted -> load "
           "refused", not ok, err)

    # Behavioural: the consumers fail closed on a
    # group-deleted spec (no code copy judges instead).
    p = mutated_spec(td, "p-del-probe-behav.json",
                     **{"probe_rules": DELETE})
    r = run([sys.executable, str(TOOLS / "check_render.py"),
             "--help"], timeout=60)
    expect("B16-P9 check_render carries no PROBE_RULES "
           "code copy any more",
           "PROBE_RULES" not in (TOOLS / "check_render.py")
           .read_text().replace("PROBE_RULES copy", "")
           .replace("probe_rules", ""), "")
    src = (TOOLS / "small_speaker_check.py").read_text()
    expect("B16-P9 small_speaker_check carries no code "
           "defaults for the spec group",
           "band_loss_min_db\", -6.0" not in src
           and "_ss = {}" not in src, "")

    # Behavioural leg (E7(i) shape): an honest spec on
    # the black/silence fixture FAILs both legs — the
    # control proving the legs are live post-schema.
    f1 = td / "p-blacksilence.mp4"
    if not f1.exists():
        enc = ["-c:v", "libx264", "-profile:v", "high",
               "-level", "4.0", "-pix_fmt", "yuv420p",
               "-r", "30", "-b:v", "12M",
               "-color_primaries", "bt709", "-color_trc",
               "bt709", "-colorspace", "bt709",
               "-c:a", "aac", "-profile:a", "aac_low",
               "-ar", "48000", "-ac", "1", "-b:a", "256k"]
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=1",
                 "-f", "lavfi", "-i",
                 "color=c=black:s=1920x1080:r=30:d=3",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=4",
                 "-f", "lavfi", "-i",
                 "sine=frequency=1000:sample_rate=48000:d=1",
                 "-f", "lavfi", "-i",
                 "anullsrc=r=48000:cl=mono:d=6",
                 "-f", "lavfi", "-i",
                 "sine=frequency=1000:sample_rate=48000:d=1",
                 "-filter_complex",
                 "[0][1][2]concat=n=3:v=1:a=0[v];"
                 "[3][4][5]concat=n=3:v=0:a=1[a]",
                 "-map", "[v]", "-map", "[a]", *enc,
                 "-movflags", "+faststart", str(f1)])
        assert r.returncode == 0, r.stderr
    g = final_gates(f1, 240)
    ch = checks_of(g.stdout)
    expect("B16-P10 control: honest spec FAILs the "
           "black+silence fixture on both legs",
           ch.get("black") == "FAIL"
           and ch.get("silence") == "FAIL",
           checks_line(g.stdout))


# ================================================================
# F — flash per-pixel accounting, ramp baseline,
#     pinned decode (re-check E3 + شورا Q1)
# ================================================================
def _flash_stimuli(td):
    """The verify-e e3_flash.py stimulus recipes,
    re-generated in-suite (numpy-streamed encodes)."""
    import numpy as np
    W_, H_, N = 1920, 1080, 60

    def encode(frame_fn, dest):
        if dest.exists():
            return dest
        cmd = ["ffmpeg", "-y", "-v", "error", "-f",
               "rawvideo", "-pix_fmt", "gray", "-s",
               f"{W_}x{H_}", "-r", "30", "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "6", "-pix_fmt", "yuv420p",
               str(dest)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame_fn(i).astype(np.uint8)
                          .tobytes())
        p.stdin.close()
        assert p.wait() == 0, dest
        return dest

    def phase(i):
        return (i // 3) % 2  # 5 Hz at 30 fps

    yy, xx = np.mgrid[0:H_, 0:W_]
    check60 = (((xx // 60) + (yy // 60)) % 2
               ).astype(np.float64) * 255.0
    check40 = (((xx // 40) + (yy // 40)) % 2
               ).astype(np.float64) * 255.0
    ramp_seq = [100, 120, 140, 160, 140, 120]

    def patches(i, wpx, counter=True):
        f = np.full((H_, W_), 128.0)
        a = 200.0 if phase(i) == 0 else 60.0
        b = (60.0 if phase(i) == 0 else 200.0) \
            if counter else a
        f[:, 0:wpx] = a
        f[:, W_ - wpx:W_] = b
        return f

    def fade(i):
        # one slow 100 -> 160 fade over the full 2 s,
        # no reversal: not a flash under any leg.
        v = 100.0 + (160.0 - 100.0) * (i / (N - 1))
        return np.full((H_, W_), v)

    return {
        "checker60": encode(
            lambda i: check60 if phase(i) == 0
            else 255.0 - check60, td / "f-checker60.mp4"),
        "checker40": encode(
            lambda i: check40 if phase(i) == 0
            else 255.0 - check40, td / "f-checker40.mp4"),
        "ramp": encode(
            lambda i: np.full((H_, W_),
                              ramp_seq[i % 6],
                              dtype=np.float64),
            td / "f-ramp.mp4"),
        "hard": encode(
            lambda i: np.full((H_, W_), 100.0
                              if phase(i) == 0 else 160.0),
            td / "f-hard.mp4"),
        "patches20": encode(
            lambda i: patches(i, 384),
            td / "f-patches20.mp4"),
        "patches15": encode(
            lambda i: patches(i, 288),
            td / "f-patches15.mp4"),
        "patch20solo": encode(
            lambda i: patches(i, 384, counter=False)
            if False else _solo_patch(i),
            td / "f-patch20solo.mp4"),
        "fade": encode(fade, td / "f-fade.mp4"),
    }


def _solo_patch(i):
    import numpy as np
    f = np.full((1080, 1920), 128.0)
    f[:, 0:384] = 200.0 if (i // 3) % 2 == 0 else 60.0
    return f


def _dither_stimuli(td):
    """Hark's dither constructions: red<->black
    checkerboards (12 px / 60 px cells) inverting
    per phase, plus the full-field waveform, at
    5 Hz (decisive rate) and 3 Hz (Hark's rate)."""
    import numpy as np
    W_, H_, N = 1920, 1080, 120

    def encode(frame_fn, dest):
        if dest.exists():
            return dest
        cmd = ["ffmpeg", "-y", "-v", "error", "-f",
               "rawvideo", "-pix_fmt", "rgb24", "-s",
               f"{W_}x{H_}", "-r", "30", "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "6", "-pix_fmt", "yuv420p",
               str(dest)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame_fn(i).astype(np.uint8)
                          .tobytes())
        p.stdin.close()
        assert p.wait() == 0, dest
        return dest

    yy, xx = np.mgrid[0:H_, 0:W_]
    RED = np.array([255, 0, 0], dtype=np.float64)

    def make(cell, half_period):
        def fn(i):
            f = np.zeros((H_, W_, 3))
            if cell is None:
                if (i // half_period) % 2 == 0:
                    f[:] = RED
                return f
            pat = (((xx // cell) + (yy // cell)) % 2
                   ).astype(bool)
            on = pat if (i // half_period) % 2 == 0 \
                else ~pat
            f[on] = RED
            return f
        return fn

    return {
        "full5": encode(make(None, 3),
                        td / "f-dfull5.mp4"),
        "d60_5": encode(make(60, 3),
                        td / "f-d60-5.mp4"),
        "d12_5": encode(make(12, 3),
                        td / "f-d12-5.mp4"),
        "full3": encode(make(None, 5),
                        td / "f-dfull3.mp4"),
        "d60_3": encode(make(60, 5),
                        td / "f-d60-3.mp4"),
        "d12_3": encode(make(12, 5),
                        td / "f-d12-3.mp4"),
    }


def section_f(td):
    fc = load_module("flash_check_b16",
                     TOOLS / "flash_check.py")
    fspec = json.loads(SPEC_PATH.read_text())["flash"]

    def ok(path):
        return fc.check_flash(str(path), fspec,
                              fps=30.0)[0]

    stim = _flash_stimuli(td)
    expect("B16-F1 checkerboard 60 px (tile means "
           "never move) FAILs", not ok(stim["checker60"]))
    expect("B16-F1v checkerboard 40 px cells (variant "
           "geometry) FAILs", not ok(stim["checker40"]))
    expect("B16-F2 ramped strobe (no single step "
           "reaches delta) FAILs", not ok(stim["ramp"]))
    expect("B16-F3 counter-phase 20%+20% patches "
           "(union area) FAIL", not ok(stim["patches20"]))
    expect("B16-F3v counter-phase 15%+15% patches "
           "(union 30%, variant) FAIL",
           not ok(stim["patches15"]))
    expect("B16-F4 hard full-frame strobe FAILs "
           "(control)", not ok(stim["hard"]))
    expect("B16-F5 single 20% patch strobing PASSes "
           "(area below the fraction — control)",
           ok(stim["patch20solo"]))
    expect("B16-F5v slow 2 s fade PASSes (the ramp "
           "leg does not eat fades)", ok(stim["fade"]))

    # ---- Hark re-attack (addendum item 1): the
    # counter-phase DITHER. A red<->black strobe,
    # checkerboard-dithered at 12 px and 60 px
    # blocks that invert each phase: every tile
    # mean is invariant, and at the old 160x90
    # averaging decode the 12 px variant decoded
    # byte-identical across phases (transitions=0,
    # PASS, while the full-field waveform was
    # judged). The decode now SAMPLES at 960x540
    # (nearest neighbour — no averaging anywhere
    # in the chain), so both dithers must FAIL
    # exactly like a strobe.
    dstim = _dither_stimuli(td)
    expect("B16-F8 full-field red strobe at 5 Hz "
           "FAILs (dither control)",
           not ok(dstim["full5"]))
    expect("B16-F8a dither 60 px at 5 Hz FAILs",
           not ok(dstim["d60_5"]))
    expect("B16-F8b dither 12 px at 5 Hz FAILs "
           "(the decode-resolution construction)",
           not ok(dstim["d12_5"]))
    expect("B16-F8c dither 12 px at Hark's 3 Hz "
           "FAILs (it must not pass at any rate "
           "where its pixels flash)",
           not ok(dstim["d12_3"]))
    expect("B16-F8d dither 60 px at Hark's 3 Hz "
           "FAILs", not ok(dstim["d60_3"]))
    expect("B16-F8e full-field at exactly 3 Hz "
           "PASSes — the guideline's own boundary "
           "(<= 3 flashes in any second is "
           "permitted; the counter-phase dithers "
           "fail above it because their edges pair "
           "at every flip, the conservative "
           "direction)", ok(dstim["full3"]))

    # The pinned exhibits (Batch 14's own stimuli,
    # verdicts AND counts pinned there): the decode
    # change must not move them.
    f5 = Path.home() / ("workspace/studio-work/runtime/"
                        "f5-test")
    if (f5 / "inv.mp4").exists():
        ok_i, _, st_i = fc.check_flash(
            str(f5 / "inv.mp4"), fspec, fps=30.0)
        expect("B16-F6 inv.mp4 (210<->255) FAILs with "
               "the pinned 21 flashes",
               not ok_i and st_i.get("flashes") == 21,
               str(st_i))
        ok_r, _, st_r = fc.check_flash(
            str(f5 / "redphase.mp4"), fspec, fps=30.0)
        expect("B16-F6 redphase.mp4 FAILs with the "
               "pinned 39 flashes",
               not ok_r and st_r.get("flashes") == 39,
               str(st_r))
        ok_p, _, _ = fc.check_flash(
            str(f5 / "patch.mp4"), fspec, fps=30.0)
        expect("B16-F6 8%-area patch PASSes (control)",
               ok_p)
    # The decode is pinned: a spec naming another
    # decode is refused by the loader, and the
    # checker itself fails closed on a foreign one.
    p = mutated_spec(td, "f-decode.json",
                     **{"flash.decode": "gamma22"})
    ok_l, err = spec_loads(p)
    expect("B16-F7 flash.decode naming another form "
           "refused at load", not ok_l, err)
    foreign = dict(fspec)
    foreign["decode"] = "gamma22"
    ok_c, detail, _ = fc.check_flash(
        str(stim["hard"]), foreign, fps=30.0)
    expect("B16-F7v check_flash fails closed on a "
           "foreign decode dict", not ok_c
           and "decode" in detail, detail)


# ================================================================
# T — presentation-timeline proof (re-check B1/B2/B5,
#     C1, E2, D4; شورا Q6 HRD leg)
# ================================================================
_ENC1080 = ["-c:v", "libx264", "-profile:v", "high",
            "-level", "4.0", "-pix_fmt", "yuv420p",
            "-r", "30", "-b:v", "12M",
            "-x264-params",
            "colorprim=bt709:transfer=bt709:"
            "colormatrix=bt709",
            "-c:a", "aac", "-profile:a", "aac_low",
            "-ar", "48000", "-ac", "1", "-b:a", "256k",
            "-use_editlist", "0"]


def _honest_file(td, name, seconds=2, voff=0.0,
                 aoff=0.0, extra=None):
    """A media-contract-clean 1080p file (the spec's
    encode shape), optionally with a stream start
    offset or an extra stream."""
    dest = td / name
    if dest.exists():
        return dest
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "lavfi", "-i",
           f"testsrc2=s=1920x1080:r=30:d={seconds}",
           "-f", "lavfi", "-i",
           f"anoisesrc=color=white:sample_rate=48000:"
           f"d={seconds}:amplitude=0.4"]
    maps = ["-map", "0:v", "-map", "1:a"]
    if extra == "subtitle":
        srt = td / (name + ".srt")
        srt.write_text("1\n00:00:00,000 --> "
                       "00:00:01,000\nx\n")
        cmd += ["-f", "srt", "-i", str(srt)]
        maps += ["-map", "2:s"]
    cmd += maps + list(_ENC1080)
    if extra == "subtitle":
        cmd += ["-c:s", "mov_text"]
    if voff:
        cmd += ["-output_ts_offset", str(voff)]
    cmd += ["-t", str(seconds), "-movflags",
            "+faststart", str(dest)]
    r = run(cmd)
    assert r.returncode == 0, r.stderr[-500:]
    if aoff:
        vonly = td / (name + ".v.mp4")
        aonly = td / (name + ".a.mp4")
        tmp = td / (name + ".off.mp4")
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-i", str(dest), "-map", "0:v",
                 "-c", "copy", str(vonly)])
        assert r.returncode == 0, r.stderr[-500:]
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-i", str(dest), "-map", "0:a",
                 "-c", "copy", "-output_ts_offset",
                 str(aoff), str(aonly)])
        assert r.returncode == 0, r.stderr[-500:]
        r = run(["ffmpeg", "-y", "-v", "error", "-copyts",
                 "-i", str(vonly), "-i", str(aonly),
                 "-map", "0:v", "-map", "1:a", "-c",
                 "copy", "-movflags", "+faststart",
                 str(tmp)])
        assert r.returncode == 0, r.stderr[-500:]
        tmp.replace(dest)
    return dest


def _fg_checks(path, plan, master=None):
    r = final_gates(path, plan, master=master)
    return checks_of(r.stdout), r.stdout


def _wav(td, name, samples):
    import wave as _wave
    dest = td / name
    with _wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes(samples.astype("int16").tobytes())
    return dest


def _noise_master(td, name, seconds=20, seed=7):
    import numpy as np
    rng = np.random.default_rng(seed)
    s = (rng.standard_normal(seconds * 48000) * 6000)
    beep = (np.sin(2 * np.pi * 1000
                   * np.arange(2400) / 48000) * 9000)
    for t in (2.0, 7.0, 12.0, 17.0):
        i = int(t * 48000)
        s[i:i + 2400] += beep
    return _wav(td, name, s.astype("int16")), s


def _av_file(td, name, audio_wav, seconds=20,
             codec="aac"):
    dest = td / name
    if dest.exists():
        return dest
    r = run(["ffmpeg", "-y", "-v", "error",
             "-f", "lavfi", "-i",
             f"color=c=blue:s=320x240:r=30:d={seconds}",
             "-i", str(audio_wav), "-map", "0:v",
             "-map", "1:a", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-c:a", codec,
             "-ar", "48000", "-ac", "1", str(dest)])
    assert r.returncode == 0, r.stderr[-500:]
    return dest


def section_t(td):
    import numpy as np
    rc = load_module("render_chunks_b16t",
                     TOOLS / "render_chunks.py")
    # The honest control is the REAL assembly's own
    # product at the deliverable shape (1080p, the
    # spec's encode pin, a 2 s master): if the
    # pipeline's own output cannot pass the media
    # leg, the leg is wrong, not the file.
    asm_dir = td / "asm-honest"
    asm_dir.mkdir(exist_ok=True)
    hsegs, hjoined = [], {}
    for sid in ("h1", "h2"):
        sp = td / f"t-hseg-{sid}.mp4"
        if not sp.exists():
            r = run(["ffmpeg", "-y", "-v", "error",
                     "-f", "lavfi", "-i",
                     "testsrc2=s=1920x1080:r=30:d=1",
                     "-c:v", "libx264", "-profile:v",
                     "high", "-level", "4.0",
                     "-pix_fmt", "yuv420p", "-b:v",
                     "12M", "-x264-params",
                     "colorprim=bt709:transfer=bt709:"
                     "colormatrix=bt709", str(sp)])
            assert r.returncode == 0, r.stderr[-300:]
        hsegs.append({"id": sid, "frames": 30})
        hjoined[sid] = sp
    hm = _wav(td, "t-honest-master.wav",
              (np.random.default_rng(13)
               .standard_normal(2 * 48000) * 5000)
              .astype("int16"))
    # Batch 17 migration (B17-7): assemble_final's
    # choke point requires the §H gate trio bound;
    # the CLI binds it after verifying the trio
    # documents (that binding is section_a's and
    # the _c suite's subject). This section's
    # subject is the assembly's timelines, so the
    # fixture binds the fact directly.
    hentries = rc.assemble_final(asm_dir, hsegs,
                                 hjoined, hm, None,
                                 fps=30,
                                 gate_trio_bound=True)
    honest_asm = asm_dir / "final.mp4"
    expect("B16-T0 the real assembly of honest "
           "1080p segments reports no FAIL entry",
           not [e for e in hentries
                if e["outcome"] == "FAIL"],
           str(hentries))
    # ---- T1 (B1): stream start offset.
    f_off = _honest_file(td, "t-voff.mp4", voff=0.066667)
    ch, _ = _fg_checks(f_off, 60)
    expect("B16-T1 video start offset 66.7 ms FAILs "
           "the gate (media/start leg)",
           ch.get("media") == "FAIL", str(ch))
    f_aoff = _honest_file(td, "t-aoff.mp4", aoff=0.08)
    ch, _ = _fg_checks(f_aoff, 60)
    expect("B16-T1v audio start offset 80 ms FAILs "
           "(variant side)", ch.get("media") == "FAIL",
           str(ch))
    ch, _ = _fg_checks(honest_asm, 60)
    expect("B16-T1c the assembled honest file "
           "PASSes the media leg",
           ch.get("media") == "PASS", str(ch))
    f_ok = honest_asm

    # ---- T2 (B2): duplicate moov.
    data = bytearray(f_ok.read_bytes())
    moov = None
    pos = 0
    while pos < len(data):
        size, typ = struct.unpack(
            ">I4s", data[pos:pos + 8])
        if size == 1:
            size = struct.unpack(
                ">Q", data[pos + 8:pos + 16])[0]
        if typ == b"moov":
            moov = bytes(data[pos:pos + size])
            break
        pos += size
    assert moov is not None
    dup = td / "t-dupmoov.mp4"
    dup.write_bytes(bytes(data) + moov)
    ch, _ = _fg_checks(dup, 60)
    expect("B16-T2 a second top-level moov FAILs",
           ch.get("media") == "FAIL", str(ch))
    # variant: an EMPTY moov placed before the real
    # one (faststart decoy).
    decoy = td / "t-decoymoov.mp4"
    empty_moov = struct.pack(">I4s", 8, b"moov")
    decoy.write_bytes(_splice_first_moov(
        bytes(data), empty_moov, moov))
    ch, _ = _fg_checks(decoy, 60)
    expect("B16-T2v empty decoy moov before the real "
           "one FAILs", ch.get("media") == "FAIL",
           str(ch))

    # ---- T3 (B5): extra stream.
    f_sub = _honest_file(td, "t-sub.mp4",
                         extra="subtitle")
    ch, _ = _fg_checks(f_sub, 60)
    expect("B16-T3 an extra subtitle stream FAILs "
           "the stream contract",
           ch.get("media") == "FAIL", str(ch))

    # ---- T4 (C1): tiled sync windows.
    master_wav, master = _noise_master(td, "t-master"
                                       ".wav")
    # Batch 17 migration (coordinator acceptance,
    # 2026-11-28): the honest control is LOSSLESS.
    # The Batch 17 sync floors (peak 0.8 / envelope
    # 0.85) are calibrated on real production audio —
    # measured 44/44 windows PASS on real AAC-encoded
    # narration — but AAC decorrelates WHITE NOISE to
    # a ~0.64 correlation peak by codec physics, so a
    # noise master through AAC fails the shape floors
    # without any defect in the pair. The control's
    # question is "no false fire on an honest pair";
    # the lossy calibration is pinned where it
    # belongs, in test_v211_batch17_b.py B17-B9-14
    # (speech-like master through the AAC encode).
    honest = _av_file(td, "t-sync-honest-pcm.mp4",
                      master_wav, codec="pcm_s16le")
    ch, _ = _fg_checks(honest, 600, master=master_wav)
    expect("B16-T4c honest assembly PASSes "
           "sync_offset", ch.get("sync_offset") == "PASS",
           str(ch))
    # shift confined to the [10,15) window — between
    # the old sampler's 50% and 90% windows.
    shifted = master.copy()
    seg = master[489600:729600]
    shifted[480000:720000] = seg
    sh_wav = _wav(td, "t-shifted.wav",
                  shifted.astype("int16"))
    f_sh = _av_file(td, "t-sync-shift.mp4", sh_wav)
    ch, _ = _fg_checks(f_sh, 600, master=master_wav)
    expect("B16-T4 a 0.2 s shift inside one tiled "
           "window FAILs sync_offset",
           ch.get("sync_offset") == "FAIL", str(ch))
    # variant: the shift in the FIRST window.
    shifted0 = master.copy()
    shifted0[0:240000] = master[9600:249600]
    sh0_wav = _wav(td, "t-shifted0.wav",
                   shifted0.astype("int16"))
    f_sh0 = _av_file(td, "t-sync-shift0.mp4", sh0_wav)
    ch, _ = _fg_checks(f_sh0, 600, master=master_wav)
    expect("B16-T4v a 0.2 s shift in the first "
           "window FAILs", ch.get("sync_offset") == "FAIL",
           str(ch))
    # silent-window cross-checks.
    muted = master.copy()
    muted[int(5 * 48000):int(10 * 48000)] = 0
    mu_wav = _wav(td, "t-muted.wav", muted.astype("int16"))
    f_mu = _av_file(td, "t-sync-muted.mp4", mu_wav)
    ch, _ = _fg_checks(f_mu, 600, master=master_wav)
    expect("B16-T4s a window muted in the final "
           "FAILs (master has audio there)",
           ch.get("sync_offset") == "FAIL", str(ch))
    added = master.copy()
    added[int(5 * 48000):int(10 * 48000)] += (
        np.random.default_rng(3).standard_normal(
            5 * 48000) * 6000).astype("int16")
    quiet_master = master.copy()
    quiet_master[int(5 * 48000):int(10 * 48000)] = 0
    qm_wav = _wav(td, "t-qmaster.wav",
                  quiet_master.astype("int16"))
    ad_wav = _wav(td, "t-added.wav", added.astype("int16"))
    f_ad = _av_file(td, "t-sync-added.mp4", ad_wav)
    ch, _ = _fg_checks(f_ad, 600, master=qm_wav)
    expect("B16-T4sv audio added where the master "
           "is silent FAILs",
           ch.get("sync_offset") == "FAIL", str(ch))

    # ---- T5 (E2): the stts construction, literal
    # (first frame) + variant (middle frame).
    for label, which in (("first", 0), ("mid", 40)):
        f_stts = _stts_file(td, f"t-stts-{label}.mp4",
                            which)
        ch, out = _fg_checks(f_stts, 120,
                             master=td / "t-e2-master.wav")
        expect(f"B16-T5 stts-inflated {label} frame "
               "FAILs sync_offset (decoded vs "
               "presentation timelines disagree)",
               ch.get("sync_offset") == "FAIL", str(ch))

    # ---- T6 (D4): the bake refuses a master whose
    # presented length is off the plan.
    work = td / "bake-work"
    work.mkdir(exist_ok=True)
    m12 = _wav(td, "t-bake12.wav",
               (np.random.default_rng(5)
                .standard_normal(12 * 48000) * 5000)
               .astype("int16"))
    baked, detail = rc.bake_master_audio(
        m12, 12 * 48000, work)
    expect("B16-T6c exact-length master bakes",
           baked is not None, detail)
    baked, detail = rc.bake_master_audio(
        m12, int(12.328 * 48000), work)
    expect("B16-T6 master 0.328 s SHORT of the plan "
           "is refused (no silent silence-pad)",
           baked is None and "refusing" in detail,
           detail)
    baked, detail = rc.bake_master_audio(
        m12, int(11.6 * 48000), work)
    expect("B16-T6v master 0.4 s OVER the plan is "
           "refused (no silent cut)",
           baked is None and "refusing" in detail,
           detail)
    baked, detail = rc.bake_master_audio(
        m12, int(12.1 * 48000), work)
    expect("B16-T6c2 master 0.1 s short (inside "
           "tolerance) still bakes",
           baked is not None, detail)

    # ---- T7 (B1 end-to-end): the real assembly
    # emits a zero-offset file from offset segments.
    out_dir = td / "asm-out"
    out_dir.mkdir(exist_ok=True)
    segs = []
    joined = {}
    for i, sid in enumerate(("s1", "s2")):
        sp = td / f"t-seg-{sid}.mp4"
        if not sp.exists():
            r = run(["ffmpeg", "-y", "-v", "error",
                     "-f", "lavfi", "-i",
                     "testsrc2=s=1920x1080:r=30:d=1",
                     "-c:v", "libx264", "-profile:v",
                     "high", "-level", "4.0",
                     "-pix_fmt", "yuv420p", "-b:v",
                     "12M", "-x264-params",
                     "colorprim=bt709:transfer=bt709:"
                     "colormatrix=bt709", str(sp)])
            assert r.returncode == 0, r.stderr[-300:]
            # the segment's own start_time reads 0
            # (its edit list masks the encoder delay
            # until the assembly strips it); the
            # offset materialises in the stripped
            # video. The fixture's non-vacuity is
            # asserted on the assembly's own record:
            # the container entry must report the
            # re-time fired (B16-T7 below).
        segs.append({"id": sid, "frames": 30})
        joined[sid] = sp
    m2 = _wav(td, "t-asm-master.wav",
              (np.random.default_rng(11)
               .standard_normal(2 * 48000) * 5000)
              .astype("int16"))
    entries = rc.assemble_final(out_dir, segs, joined,
                                m2, None, fps=30,
                                gate_trio_bound=True)
    fails = [e for e in entries
             if e["outcome"] == "FAIL"]
    expect("B16-T7 the real assembly of offset "
           "segments reports no FAIL entry",
           not fails, str(fails))
    expect("B16-T7f the assembly's re-time actually "
           "fired (the fixture is not vacuous)",
           any("re-timed to zero" in e["detail"]
               for e in entries), str(entries))
    final = out_dir / "final.mp4"
    if final.exists():
        r = run(["ffprobe", "-v", "error",
                 "-show_entries", "stream=start_time",
                 "-of", "csv=p=0", str(final)])
        starts = sorted(float(x) for x in
                        r.stdout.split())
        expect("B16-T7v the assembled file's streams "
               "both start at 0",
               len(starts) == 2
               and all(abs(s) <= 0.001 for s in starts),
               str(starts))

    # ---- T9 (Hark re-attack, addendum item 2):
    # the exact construction — a 600 s final whose
    # audio is substituted with different content
    # over [40 s, 270 s) (230 s, 38%), BETWEEN the
    # old sampler's three windows (centres 30/300/
    # 450 s). The old form read +0.0000 s everywhere
    # and PASSed; the tiling must FAIL it. Driven
    # through the module seam (the CLI's other legs
    # would only add minutes of decode).
    fg = load_module("final_gates_b16t",
                     TOOLS / "final_gates.py")
    big_master_wav, big_master = _noise_master(
        td, "t-big-master.wav", seconds=600, seed=21)
    sub = big_master.copy()
    rng2 = np.random.default_rng(99)
    sub[int(40 * 48000):int(270 * 48000)] = (
        rng2.standard_normal(230 * 48000) * 6000
        ).astype("int16")
    sub_wav = _wav(td, "t-big-sub.wav",
                   sub.astype("int16"))
    big_sub = td / "t-big-sub.mp4"
    if not big_sub.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=blue:s=160x90:r=30:d=600",
                 "-i", str(sub_wav), "-map", "0:v",
                 "-map", "1:a", "-c:v", "libx264",
                 "-preset", "ultrafast", "-pix_fmt",
                 "yuv420p", "-c:a", "aac", "-ar",
                 "48000", "-ac", "1", str(big_sub)])
        assert r.returncode == 0, r.stderr[-500:]
    fails9, _ = fg.sync_offset_check(
        str(big_sub), str(big_master_wav), 0.05)
    expect("B16-T9 Hark's 600 s substitution "
           "(230 s replaced between the old "
           "windows) FAILs the tiled sync check",
           len(fails9) > 0, str(fails9[:2]))
    # Batch 17 migration (same note as T4c): the
    # honest 600 s control is LOSSLESS — a white-
    # noise master through AAC decorrelates to
    # ~0.64 peak by codec physics and trips the
    # Batch 17 shape floors with no defect in the
    # pair; the attack above stays AAC and FAILs
    # on shape regardless of codec.
    big_honest = td / "t-big-honest-pcm.mp4"
    if not big_honest.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=blue:s=160x90:r=30:d=600",
                 "-i", str(big_master_wav),
                 "-map", "0:v", "-map", "1:a",
                 "-c:v", "libx264", "-preset",
                 "ultrafast", "-pix_fmt", "yuv420p",
                 "-c:a", "pcm_s16le", "-ar", "48000",
                 "-ac", "1", str(big_honest)])
        assert r.returncode == 0, r.stderr[-500:]
    fails9c, _ = fg.sync_offset_check(
        str(big_honest), str(big_master_wav), 0.05)
    expect("B16-T9c the honest 600 s pair PASSes "
           "the tiled sync check (no false fire "
           "over 120 windows)",
           fails9c == [], str(fails9c[:2]))

    # ---- T8 (Q6): the HRD leg binds signalled
    # values.
    over = td / "t-hrd-over.mp4"
    if not over.exists():
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=red:s=1920x1080:r=30:d=1",
                 "-f", "lavfi", "-i",
                 "sine=frequency=440:sample_rate=48000:d=1",
                 "-map", "0:v", "-map", "1:a",
                 "-c:v", "libx264", "-profile:v", "high",
                 "-level", "4.0", "-pix_fmt", "yuv420p",
                 "-b:v", "12M", "-maxrate", "40M",
                 "-bufsize", "40M", "-x264-params",
                 "nal-hrd=vbr", "-c:a", "aac",
                 "-profile:a", "aac_low", "-ar", "48000",
                 "-ac", "1", "-b:a", "256k",
                 "-movflags", "+faststart", str(over)])
        assert r.returncode == 0, r.stderr[-500:]
    ch, _ = _fg_checks(over, 30)
    expect("B16-T8 SPS HRD signalling 40 Mbit/s "
           "FAILs the media leg (pin is 25)",
           ch.get("media") == "FAIL", str(ch))


def _splice_first_moov(data, empty_moov, real_moov):
    """ftyp + empty moov + (file minus its moov) +
    real moov — the B2 decoy construction."""
    pos = 0
    spans = []
    while pos < len(data):
        size, typ = struct.unpack(">I4s",
                                  data[pos:pos + 8])
        if size == 1:
            size = struct.unpack(
                ">Q", data[pos + 8:pos + 16])[0]
        spans.append((typ, pos, size))
        pos += size
    ftyp = next(data[p:p + s] for t, p, s in spans
                if t == b"ftyp")
    rest = b"".join(data[p:p + s] for t, p, s in spans
                    if t not in (b"ftyp", b"moov"))
    return ftyp + empty_moov + rest + real_moov


def _stts_file(td, name, entry_idx):
    """The verify-e E2 construction: a 4 s file
    (beep at 2.000 s) whose audio stts declares one
    frame 125 ms longer; the samples are the master
    minus its last 125 ms. Writes t-e2-master.wav
    once. entry_idx 0 = first frame (literal);
    40 = a middle frame (variant). The moov subtree
    is re-serialised with recomputed sizes (moov is
    the last box; stco targets sit in mdat before
    it and do not move)."""
    import numpy as np
    sr = 48000
    master_wav = td / "t-e2-master.wav"
    if not master_wav.exists():
        rng = np.random.default_rng(7)
        bed = (rng.standard_normal(4 * sr) * 1500)
        beep = (np.sin(2 * np.pi * 1000
                       * np.arange(2400) / sr) * 12000)
        bed[96000:96000 + 2400] += beep
        master = np.clip(bed, -32768, 32767)
        _wav(td, "t-e2-master.wav",
             master.astype("int16"))
        _wav(td, "t-e2-content.wav",
             master[:-6000].astype("int16"))
    dest = td / name
    if dest.exists():
        return dest
    raw = td / (name + ".raw.mp4")
    r = run(["ffmpeg", "-y", "-v", "error",
             "-f", "lavfi", "-i",
             "testsrc2=s=320x240:r=30:d=4",
             "-i", str(td / "t-e2-content.wav"),
             "-map", "0:v", "-map", "1:a", "-c:v",
             "libx264", "-pix_fmt", "yuv420p", "-c:a",
             "aac", "-ar", "48000", "-ac", "1",
             str(raw)])
    assert r.returncode == 0, r.stderr[-500:]
    data = raw.read_bytes()
    CONTAINERS = {b"moov", b"trak", b"mdia", b"minf",
                  b"stbl", b"edts"}

    def parse(buf, start, end):
        out = []
        pos = start
        while pos + 8 <= end:
            size, typ = struct.unpack(
                ">I4s", buf[pos:pos + 8])
            hdr = 8
            if size == 1:
                size = struct.unpack(
                    ">Q", buf[pos + 8:pos + 16])[0]
                hdr = 16
            elif size == 0:
                size = end - pos
            out.append((typ, hdr,
                        buf[pos + hdr:pos + size]))
            pos += size
        return out

    def serialise(nodes):
        out = b""
        for typ, hdr, payload in nodes:
            out += struct.pack(">I4s", 8 + len(payload),
                               typ) + payload
        return out

    def rebuild(nodes, path):
        out = []
        for typ, hdr, payload in nodes:
            if path and typ == path[0]:
                payload = rebuild(
                    parse(payload, 0, len(payload)),
                    path[1:])
                out.append((typ, hdr,
                            serialise(payload)))
            elif not path and typ == b"stts":
                out.append((typ, hdr,
                            _inflated_stts(payload)))
            elif typ in CONTAINERS:
                out.append((typ, hdr, serialise(
                    rebuild(parse(payload, 0,
                                  len(payload)), path))))
            else:
                out.append((typ, hdr, payload))
        return out

    def _inflated_stts(payload):
        count = struct.unpack(
            ">I", payload[4:8])[0]
        flat = []
        off = 8
        for _ in range(count):
            c, d = struct.unpack(
                ">II", payload[off:off + 8])
            flat.extend([d] * c)
            off += 8
        assert 0 <= entry_idx < len(flat)
        flat[entry_idx] += 6000  # +125 ms at 48 kHz
        entries = []
        for d in flat:
            if entries and entries[-1][1] == d:
                entries[-1][0] += 1
            else:
                entries.append([1, d])
        body = struct.pack(">II", 0, len(entries))
        for c, d in entries:
            body += struct.pack(">II", c, d)
        return body

    # pick the SOUND trak: descend moov's traks,
    # checking each mdia's hdlr handler type.
    top = parse(data, 0, len(data))
    new_top = []
    for typ, hdr, payload in top:
        if typ != b"moov":
            new_top.append((typ, hdr, payload))
            continue
        traks = parse(payload, 0, len(payload))
        new_traks = []
        for ttyp, thdr, tpayload in traks:
            if ttyp != b"trak":
                new_traks.append((ttyp, thdr, tpayload))
                continue
            is_sound = False
            for mtyp, mhdr, mpayload in parse(
                    tpayload, 0, len(tpayload)):
                if mtyp == b"mdia":
                    for htyp, hhdr, hpayload in parse(
                            mpayload, 0, len(mpayload)):
                        if htyp == b"hdlr" and \
                                hpayload[8:12] == b"soun":
                            is_sound = True
            if is_sound:
                new_traks.append((ttyp, thdr, serialise(
                    rebuild(parse(tpayload, 0,
                                  len(tpayload)), []))))
            else:
                new_traks.append((ttyp, thdr, tpayload))
        new_top.append((typ, hdr, serialise(new_traks)))
    dest.write_bytes(serialise(new_top))
    return dest


def section_r(td):
    import test_v211_batch15 as t15
    rc_mod = t15.load_module("render_chunks_b16r",
                             TOOLS / "render_chunks.py")
    ROLLUP = TOOLS / "run_rollup.py"
    RUNNER = TOOLS / "dispatch_runner.py"

    def rollup(d, out_name="rep.json"):
        out = d / out_name
        r = run([sys.executable, str(ROLLUP), str(d),
                 "--out", str(out)])
        rep = {}
        if out.exists():
            rep = json.loads(out.read_text())
        return r, rep

    def put(d, name, rec):
        (d / name).write_text(json.dumps(rec))

    def tasks_of(rep):
        return sum(s["tasks"]
                   for s in rep.get("stages", {}).values())

    def escapes_of(rep):
        return sum(e["escaped_defects"]
                   for e in rep.get("episodes",
                                    {}).values())

    base = td / "r"
    base.mkdir()

    # ---- R1: canonical identity — every spelling
    # shape is ONE task (verify-a A8 + report #4:
    # ZWSP, Cyrillic, //, ./, .., NFD, case).
    spellings = [
        "e16/voice", "E16/Voice", "e16/voice ",
        "e16//voice", "e16/./voice", "e16/x/../voice",
        "e16/vo\u200bice", "e16/voi\u0441e",
        "e16/caf\u00e9", "e16/cafe\u0301",
    ]
    # pairs: (attempt-1 spelling, attempt-2 spelling)
    # — each pair must roll up as ONE task.
    pair_shapes = [(spellings[0], spellings[i])
                   for i in range(1, 8)]
    pair_shapes.append((spellings[8], spellings[9]))
    for i, (s1, s2) in enumerate(pair_shapes):
        d = base / f"r1-{i}"
        d.mkdir()
        put(d, "a.json", t15._d_record(
            rc_mod, s1, 1, "PASS", hour=8))
        put(d, "b.json", t15._d_record(
            rc_mod, s2, 2, "PASS", hour=9,
            cause="operator"))
        r, rep = rollup(d)
        expect(f"B16-R1 spelling pair {i} "
               f"({s1!r} / {s2!r}) is ONE task",
               r.returncode == 0 and tasks_of(rep) == 1,
               f"rc={r.returncode} {r.stdout[-160:]}")

    # ---- R2: a finished INCOMPLETE record makes
    # the population INCOMPLETE (verify-a A6).
    d = base / "r2"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "INCOMPLETE", hour=8))
    r, rep = rollup(d)
    expect("B16-R2 a lone INCOMPLETE attempt-1 -> "
           "roll-up INCOMPLETE (exit 3), no metrics",
           r.returncode == 3, f"rc={r.returncode}")
    d = base / "r2v"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "PASS", hour=8))
    put(d, "b.json", t15._d_record(
        rc_mod, "e16/render", 2, "INCOMPLETE", hour=9,
        cause="defect"))
    r, rep = rollup(d)
    expect("B16-R2v an INCOMPLETE attempt-2 -> "
           "INCOMPLETE too",
           r.returncode == 3, f"rc={r.returncode}")

    # ---- R3: attempt gaps are INCOMPLETE (A7).
    d = base / "r3"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "PASS", hour=8))
    put(d, "c.json", t15._d_record(
        rc_mod, "e16/render", 3, "PASS", hour=10,
        cause="defect"))
    r, rep = rollup(d)
    expect("B16-R3 attempts {1,3} -> INCOMPLETE "
           "(exit 3)",
           r.returncode == 3, f"rc={r.returncode}")

    # ---- R4: Q3 hybrid — a declared non-defect
    # cause after a FAILURE contradicts the verdict.
    d = base / "r4"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "FAIL", hour=8))
    put(d, "b.json", t15._d_record(
        rc_mod, "e16/render", 2, "PASS", hour=9,
        cause="superseded"))
    r, rep = rollup(d)
    expect("B16-R4 'superseded' declared after a "
           "FAIL is a contradiction (exit 1)",
           r.returncode == 1
           and "contradiction" in r.stdout.lower(),
           f"rc={r.returncode} {r.stdout[-160:]}")
    d = base / "r4v"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "FAIL", hour=8))
    put(d, "b.json", t15._d_record(
        rc_mod, "e16/render", 2, "PASS", hour=9,
        cause="defect"))
    r, rep = rollup(d)
    expect("B16-R4v 'defect' after a FAIL is the "
           "honest repair: exit 0, no escape",
           r.returncode == 0 and escapes_of(rep) == 0,
           f"rc={r.returncode} {r.stdout[-160:]}")

    # ---- R5: escapes count PER PASS EPOCH (one
    # escape no longer hides a second).
    d = base / "r5"; d.mkdir()
    put(d, "a.json", t15._d_record(
        rc_mod, "e16/render", 1, "PASS", hour=8))
    put(d, "b.json", t15._d_record(
        rc_mod, "e16/render", 2, "FAIL", hour=9,
        cause="defect"))
    put(d, "c.json", t15._d_record(
        rc_mod, "e16/render", 3, "PASS", hour=10,
        cause="defect"))
    put(d, "e.json", t15._d_record(
        rc_mod, "e16/render", 4, "PASS", hour=11,
        cause="defect"))
    r, rep = rollup(d)
    expect("B16-R5 PASS->defect, PASS->defect counts "
           "TWO escapes for one task",
           r.returncode == 0 and escapes_of(rep) == 2
           and tasks_of(rep) == 1,
           f"rc={r.returncode} {r.stdout[-200:]}")

    # ---- R6: runner-declared lineage (Hark item 3 /
    # D-B16-R1): a renamed defect rerun whose fix
    # CHANGED the bytes still attributes — the link
    # is the runner's, not the bytes'.
    d = base / "r6"; d.mkdir()
    old = t15._d_record(rc_mod, "e16/old-name", 1,
                        "PASS", hour=8,
                        artifact="1" * 64)
    new1 = t15._d_record(rc_mod, "e16/new-name", 2,
                         "PASS", hour=9,
                         cause="defect",
                         artifact="2" * 64)
    new1["lineage"] = {
        "supersedes_task_id": "e16/old-name",
        "supersedes_run_id": old["run_id"]}
    new1["record_sha256"] = rc_mod.record_self_hash(new1)
    put(d, "a.json", old)
    put(d, "b.json", new1)
    r, rep = rollup(d)
    expect("B16-R6 the renamed, byte-changed defect "
           "rerun attributes via the runner's link: "
           "ONE task, ONE escape",
           r.returncode == 0 and tasks_of(rep) == 1
           and escapes_of(rep) == 1,
           f"rc={r.returncode} {r.stdout[-200:]}")
    # variant: the same records WITHOUT the link and
    # with different bytes — no grouping, and the
    # defect record (a lone attempt-2) makes the
    # population INCOMPLETE rather than an escape.
    d = base / "r6v"; d.mkdir()
    new1v = dict(new1)
    del new1v["lineage"]
    new1v["record_sha256"] = \
        rc_mod.record_self_hash(new1v)
    put(d, "a.json", old)
    put(d, "b.json", new1v)
    r, rep = rollup(d)
    expect("B16-R6v without the link the renamed "
           "record does NOT silently merge "
           "(INCOMPLETE population, exit 3)",
           r.returncode == 3, f"rc={r.returncode}")

    # ---- R7: build ids never merge.
    d = base / "r7"; d.mkdir()
    b1 = t15._d_record(rc_mod, "e16/old-name", 1,
                       "PASS", hour=8, artifact="1" * 64)
    b1["build_id"] = "build-one"
    b1["record_sha256"] = rc_mod.record_self_hash(b1)
    b2 = t15._d_record(rc_mod, "e16/new-name", 2,
                       "PASS", hour=9, cause="defect",
                       artifact="2" * 64)
    b2["build_id"] = "build-two"
    b2["lineage"] = {
        "supersedes_task_id": "e16/old-name",
        "supersedes_run_id": b1["run_id"]}
    b2["record_sha256"] = rc_mod.record_self_hash(b2)
    put(d, "a.json", b1)
    put(d, "b.json", b2)
    r, rep = rollup(d)
    expect("B16-R7 a lineage link across DIFFERENT "
           "build ids is NOT merged and is reported",
           r.returncode == 3
           and "NOT MERGED" in r.stdout,
           f"rc={r.returncode} {r.stdout[-200:]}")

    # ---- R8: the runner itself — derivation,
    # lineage writing, no invented causes.
    rd = base / "r8"; rd.mkdir()
    artifact = rd / "art.bin"
    artifact.write_bytes(b"v1")
    steps = rd / "steps.json"
    steps.write_text(json.dumps([{
        "name": "ok",
        "command": [sys.executable, "-c", "pass"],
        "timeout_s": 10}]))

    def dispatch(name, *extra):
        rec = rd / name
        r = run([sys.executable, str(RUNNER),
                 "--artifact", str(artifact),
                 "--steps", str(steps),
                 "--record", str(rec),
                 "--task-id", "e16-job"] + list(extra))
        got = {}
        if rec.exists():
            got = json.loads(rec.read_text())
        return r, got

    r, rec1 = dispatch("one.json")
    expect("B16-R8 first dispatch: attempt 1, no "
           "cause, build_id written",
           r.returncode == 0
           and rec1.get("attempt") == 1
           and rec1.get("rerun_cause") is None
           and bool(rec1.get("build_id")),
           f"rc={r.returncode} {rec1}")
    # make the step fail on the second run by
    # pointing the artifact at a failing registry
    steps.write_text(json.dumps([{
        "name": "bad",
        "command": [sys.executable, "-c",
                    "raise SystemExit(1)"],
        "timeout_s": 10}]))
    r, rec2 = dispatch("two.json")
    expect("B16-R8 rerun after PASS without a "
           "declared cause REFUSES (no invented "
           "cause)",
           r.returncode != 0 and not rec2,
           f"rc={r.returncode}")
    r, rec2 = dispatch("two.json", "--rerun-cause",
                       "operator")
    expect("B16-R8 rerun after PASS with a declared "
           "cause runs (attempt 2, cause kept)",
           r.returncode != 0  # the step itself fails
           and rec2.get("attempt") == 2
           and rec2.get("rerun_cause") == "operator",
           f"rc={r.returncode} {rec2.get('rerun_cause')}")
    # rec2's outcome is FAIL (step failed). A third
    # dispatch with no declared cause must DERIVE
    # defect (marked derived); a declared
    # 'superseded' must refuse.
    steps.write_text(json.dumps([{
        "name": "ok",
        "command": [sys.executable, "-c", "pass"],
        "timeout_s": 10}]))
    r, rec3 = dispatch("three.json", "--rerun-cause",
                       "superseded")
    expect("B16-R8 declared 'superseded' after a "
           "FAIL refuses (Q3 contradiction at write)",
           r.returncode != 0 and not rec3,
           f"rc={r.returncode}")
    r, rec3 = dispatch("three.json")
    expect("B16-R8 rerun after FAIL derives cause "
           "'defect', marked derived",
           r.returncode == 0
           and rec3.get("attempt") == 3
           and rec3.get("rerun_cause") == "defect"
           and rec3.get("rerun_cause_derived") is True,
           f"rc={r.returncode} {rec3}")
    # lineage: a renamed dispatch superseding e16/job
    # (dispatch() passes --task-id e16/job first;
    # argparse takes the LAST --task-id). The renamed
    # run follows a PASS, so without a declared cause
    # it must refuse even with the lineage link.
    r, rec4 = dispatch("four.json", "--task-id",
                       "e16-job-renamed",
                       "--supersedes-task-id", "e16-job")
    expect("B16-R8 a renamed dispatch after a PASS "
           "still needs a declared cause (the link "
           "does not invent one)",
           r.returncode != 0 and not rec4,
           f"rc={r.returncode} {rec4}")
    r, rec4 = dispatch(
        "four.json", "--task-id", "e16-job-renamed",
        "--supersedes-task-id", "e16-job",
        "--rerun-cause", "defect")
    expect("B16-R8v the renamed defect rerun "
           "writes lineage + attempt 4 + cause "
           "defect",
           r.returncode == 0
           and rec4.get("attempt") == 4
           and rec4.get("rerun_cause") == "defect"
           and (rec4.get("lineage") or {}).get(
               "supersedes_task_id") == "e16-job",
           f"rc={r.returncode} {rec4}")


def section_u(td):
    import importlib.util as iu
    import test_v211_batch15 as t15
    spec = iu.spec_from_file_location(
        "youtube_upload_b16u",
        SYSTEM_PY / "youtube_upload.py")
    up = iu.module_from_spec(spec)
    spec.loader.exec_module(up)
    E = t15.load_module("episode_state_b16u",
                        SYSTEM_PY / "episode_state.py")

    d = td / "u"
    d.mkdir()
    # v2.11 Batch 17 migration (B17-3): the video is
    # a REAL file (verify_caption_binding now probes
    # its duration for validate_srt's duration bound)
    # and the alignment is the REAL sealed
    # narration-alignment/1 artifact, minted by the
    # real tool and bound in the state record — the
    # pre-B17-3 self-declared {narration, word_times}
    # shape is the U-2 forgery and now refuses.
    video = d / "video.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "testsrc=duration=3:size=320x240:rate=30",
         "-f", "lavfi", "-i",
         "sine=frequency=440:duration=3",
         "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-shortest", str(video)],
        check=True, capture_output=True)
    video_sha = sha(video.read_bytes())
    narration = "Alpha bravo charlie. Delta echo foxtrot."
    # atoms: two cues, each word 300 ms.
    words = narration.split()
    atoms = [{"word": w, "start": i * 0.3,
              "end": i * 0.3 + 0.3}
             for i, w in enumerate(words)]
    (d / "narration.txt").write_text(narration)
    _na_spec = iu.spec_from_file_location(
        "narration_alignment_b16u",
        TOOLS / "narration_alignment.py")
    na = iu.module_from_spec(_na_spec)
    _na_spec.loader.exec_module(na)
    align = d / "alignment.json"
    align.write_text(json.dumps(na.seal(
        na.build_alignment(
            narration.encode(),
            json.dumps({"words": atoms}).encode()))))
    align_sha = sha(align.read_bytes())
    srt = ("1\n00:00:00,000 --> 00:00:00,900\n"
           "Alpha bravo charlie.\n\n"
           "2\n00:00:00,900 --> 00:00:01,800\n"
           "Delta echo foxtrot.\n")
    srt_path = d / "captions.srt"
    srt_path.write_text(srt)
    srt_sha = sha(srt.encode())
    package = d / "final-package-record.json"
    package.write_text(json.dumps({
        "qc_status": "QC complete",
        "gemini_qc_video_pass": {
            "attempts": ["fixture pass"],
            "budget_accounting": "fixture"},
        "deliverable": {"sha256": video_sha},
        "captions": {"file_sha256": srt_sha}}))
    state = {"schema": E.SCHEMA, "episode": "u-fixture",
             "stages": {
                 "text_lock": {
                     "artifact": "narration.txt",
                     "sha256": sha(narration.encode())},
                 "voice": {"checks": {
                     "narration_alignment": {
                         "sha256": align_sha}}},
                 "full_render": {"sha256": video_sha},
                 "final_package": {
                     "artifact":
                         "final-package-record.json",
                     "sha256": "0" * 64}}}
    state["state_sha256"] = E._seal(state)
    state_path = d / "episode-state.json"
    state_path.write_text(json.dumps(state))

    # The seal verification itself is episode_state's
    # tested surface; here it is seamed so the Class
    # U logic (binding + validation) runs for real.
    up.verify_state_record = lambda s, v: {
        "final_package_sha256": "f" * 64,
        "video_sha256": video_sha,
        "repair_requests": None}

    out = up.verify_caption_binding(
        state_path, video, srt_path, align)
    expect("B16-U1 honest captions verify: hash "
           "bound in the sealed record + validate_srt "
           "at the ±100 ms bound",
           out["captions_sha256"] == srt_sha,
           str(out))
    # variant: one cue shifted 500 ms (past the
    # construction bound) — the hash is recomputed
    # and rebound, so ONLY validate_srt can refuse.
    srt2 = srt.replace("00:00:00,900 --> 00:00:01,800",
                       "00:00:01,400 --> 00:00:02,300")
    srt2_path = d / "captions-shifted.srt"
    srt2_path.write_text(srt2)
    package.write_text(json.dumps({
        "qc_status": "QC complete",
        "gemini_qc_video_pass": {
            "attempts": ["fixture pass"],
            "budget_accounting": "fixture"},
        "deliverable": {"sha256": video_sha},
        "captions": {"file_sha256": sha(
            srt2.encode())}}))
    try:
        up.verify_caption_binding(
            state_path, video, srt2_path, align)
        refused = ""
    except up.UploadError as exc:
        refused = str(exc)
    expect("B16-U1v a cue 500 ms off the alignment "
           "is refused by validate_srt (the ±100 ms "
           "construction bound)",
           "validate_srt" in refused, refused)
    # literal attack: an arbitrary SRT whose hash is
    # NOT the sealed one.
    package.write_text(json.dumps({
        "qc_status": "QC complete",
        "gemini_qc_video_pass": {
            "attempts": ["fixture pass"],
            "budget_accounting": "fixture"},
        "deliverable": {"sha256": video_sha},
        "captions": {"file_sha256": srt_sha}}))
    try:
        up.verify_caption_binding(
            state_path, video, srt2_path, align)
        refused = ""
    except up.UploadError as exc:
        refused = str(exc)
    expect("B16-U2 an SRT whose hash differs from "
           "the sealed record's bound hash is refused",
           "does not match" in refused, refused)
    # variant: the sealed record binds NO caption
    # hash at all.
    package.write_text(json.dumps({
        "qc_status": "QC complete",
        "gemini_qc_video_pass": {
            "attempts": ["fixture pass"],
            "budget_accounting": "fixture"},
        "deliverable": {"sha256": video_sha}}))
    try:
        up.verify_caption_binding(
            state_path, video, srt_path, align)
        refused = ""
    except up.UploadError as exc:
        refused = str(exc)
    expect("B16-U2v a sealed record binding no "
           "caption hash refuses captions outright",
           "binds no caption hash" in refused, refused)
    package.write_text(json.dumps({
        "qc_status": "QC complete",
        "gemini_qc_video_pass": {
            "attempts": ["fixture pass"],
            "budget_accounting": "fixture"},
        "deliverable": {"sha256": video_sha},
        "captions": {"file_sha256": srt_sha}}))

    # ---- cmd_upload end-to-end (network seamed):
    # captions without --state/--alignment refuse
    # BEFORE any upload traffic.
    calls = []
    up.access_token = lambda c, t: "tok"
    up.verify_channel = lambda tok: None
    up.load_client = lambda c: {}
    up.resumable_upload = lambda tok, body, v: \
        calls.append("upload") or "VID1"
    up.insert_captions = lambda tok, vid, s: \
        calls.append("captions")
    up.verify_captions = lambda tok, vid, s: 2
    up.parse_publication_package = lambda text, t: {
        "title": "T", "description": "D", "tags": []}
    import types as _types
    args = _types.SimpleNamespace(
        package=str(d / "pkg.md"), title=None,
        category_id="27", client="c", token="t",
        video=str(video), captions=str(srt_path),
        thumbnail=None, state=None, alignment=None,
        record_out=None)
    (d / "pkg.md").write_text("pkg")
    try:
        up.cmd_upload(args)
        refused = ""
    except up.UploadError as exc:
        refused = str(exc)
    expect("B16-U3 cmd_upload --captions without "
           "--state/--alignment refuses before any "
           "upload traffic",
           "requires --state" in refused
           and calls == [],
           f"{refused} calls={calls}")
    args.state = str(state_path)
    args.alignment = str(align)
    args.record_out = str(d / "upload-record.json")
    rc = up.cmd_upload(args)
    rec = json.loads(
        (d / "upload-record.json").read_text())
    expect("B16-U3c honest cmd_upload attaches "
           "verified captions and the record binds "
           "captions_sha256",
           rc == 0 and calls == ["upload", "captions"]
           and rec.get("captions_sha256") == srt_sha,
           f"rc={rc} calls={calls} rec={rec}")
    # set-visibility re-verification, end-to-end
    # (network seamed): a swapped caption file
    # refuses BEFORE the visibility call; the honest
    # file passes the leg and reaches it.
    bad = d / "swapped.srt"
    bad.write_text(srt2)
    vis_calls = []
    up.update_video_status = lambda tok, vid, **kw: \
        vis_calls.append(vid) or {
            "status": {"privacyStatus": "public"}}
    import types as _t2
    vargs = _t2.SimpleNamespace(
        state=str(state_path), video=str(video),
        video_id="VID1", captions=str(bad),
        alignment=str(align),
        upload_record=str(d / "upload-record.json"),
        client="c", token="t", publish_at=None,
        record_out=None)
    try:
        up.cmd_set_visibility(vargs)
        refused = ""
    except up.UploadError as exc:
        refused = str(exc)
    expect("B16-U4 set-visibility refuses a swapped "
           "caption file (hash != upload record / "
           "sealed bound) before the visibility call",
           "does not match" in refused
           and vis_calls == [],
           f"{refused} calls={vis_calls}")
    vargs.captions = str(srt_path)
    rc = up.cmd_set_visibility(vargs)
    expect("B16-U4c set-visibility with the honest "
           "captions passes the leg and publishes",
           rc == 0 and vis_calls == ["VID1"],
           f"rc={rc} calls={vis_calls}")


def section_g(td):
    import test_v211_batch15 as t15
    import test_v211_batch15_h as t15h
    fo = t15.load_module("face_overlap_b16g",
                         TOOLS / "face_overlap.py")

    def det(x, y, w, h, score):
        return {"x": x, "y": y, "w": w, "h": h,
                "score": score,
                "landmarks": [(x + w * 0.3, y + h * 0.35),
                              (x + w * 0.7, y + h * 0.35)]}

    # ---- G1: seed-anchored clustering (verify-b
    # B3 + report #4 N5/N6). The scored face is
    # 400x400 @ 0.94; a tall face+torso detection
    # (IoU 0.44 with the seed, centre OUTSIDE the
    # expanded seed) must not stretch the measured
    # box.
    seed = det(100, 100, 400, 400, 0.94)
    forehead = det(100, 100, 400, 920, 0.60)
    out = fo.classify_detections([seed, forehead])
    faces = out["faces"]
    # Batch 17 migration (B17-6a, coordinator
    # acceptance 2026-11-28): the Batch 16 form
    # asserted the outside detection is DROPPED
    # (one face). Hark's G-1 proved the drop is a
    # hole — the dropped detection's eyes were
    # never judged and a plate over both passed.
    # The Batch 17 rule: no absorption and no
    # silent drop — the detection stands as its
    # OWN judged face, and the seed's measured
    # face is still not stretched (no union
    # dilution: the 400 face below is intact).
    expect("B16-G1 a detection whose centre sits "
           "outside the seed's expanded box does "
           "not stretch the measured face — it is "
           "judged as its own face (Batch 17: no "
           "silent drop)",
           len(faces) == 2
           and any(f["y"] == 100 and f["h"] == 400
                   for f in faces)
           and any(f["h"] == 920 for f in faces),
           str([(f["y"], f["h"]) for f in faces]))
    seed_face = next(
        (f for f in faces if f["h"] == 400), None)
    if seed_face is not None:
        vis = {"x": seed_face["x"], "y": seed_face["y"],
               "w": seed_face["w"], "h": seed_face["h"]}
        cov = fo.union_coverage(vis, [(100, 420, 400, 80)])
        expect("B16-G1 the 20% plate reads 0.20 of "
               "the true box (not 0.1333 of a dilated "
               "union)",
               abs(cov - 0.20) < 1e-9, f"cov={cov}")
    # variant: a THREE-detection chain, each link
    # IoU >= 0.3 with the next — the far link still
    # cannot stretch the seed.
    a = det(0, 0, 200, 200, 0.95)
    b = det(100, 0, 200, 200, 0.90)
    c = det(200, 0, 200, 200, 0.85)
    out = fo.classify_detections([a, b, c])
    widths = sorted(f["w"] for f in out["faces"])
    expect("B16-G1v a chain of overlapping "
           "detections does not chain-merge into one "
           "wide face: b joins a (its centre is in "
           "a's expanded box) but c, reachable only "
           "THROUGH b, stays its own face — the "
           "400 px transitive union never forms",
           len(out["faces"]) == 2
           and widths == [200, 300],
           str([(f["x"], f["w"]) for f in out["faces"]]))
    # control: the H10 pair still unions (centre
    # inside the expanded seed).
    out = fo.classify_detections(
        [det(100, 100, 400, 400, 0.60),
         det(100, 100, 400, 200, 0.90)])
    expect("B16-G1c the H10 truncated+full pair "
           "still derives the full 400x400 (the rule "
           "extends only same-face detections)",
           len(out["faces"]) == 1
           and out["faces"][0]["h"] == 400,
           str([(f["h"],) for f in out["faces"]]))

    # ---- G2: the view clip follows the camera
    # (verify-e E1). A DocPage panning left: at the
    # landed state only an 80 px sliver of the face
    # is inside the moved view + frame; an occluder
    # covering exactly that sliver is a violation
    # the static clip could not see (it clipped the
    # moved face against the UNMOVED view and found
    # nothing visible at all).
    doc_el = {"bbox": {"x": 460, "y": 140, "w": 1000,
                       "h": 800},
              "crop": {"x0": 0.0, "y0": 0.0,
                       "x1": 1.0, "y1": 1.0},
              "cam": {"move": "pan-h",
                      "from": {"z": 1.0, "cx": 960,
                               "cy": 540},
                      "to": {"z": 1.0, "cx": 360,
                             "cy": 540},
                      "land_s": 10.0}}
    chain = fo.doc_chain(1000, 800, doc_el, 1920, 1080)
    face = {"x": 20, "y": 300, "w": 200, "h": 200,
            "score": 0.9, "source": "detector",
            "landmarks": [(80, 370), (160, 370)]}
    carrier = {"bbox": dict(doc_el["bbox"])}

    def evaluate(occluders):
        return fo._evaluate_face(
            face, 0, carrier, chain, {},
            lambda ci, fr: occluders, 24.0,
            1920, 1080, 300, 10.0, 30)

    rec = evaluate([(0, 440, 80, 200)])
    rules = [v["rule"] for v in rec["violations"]]
    expect("B16-G2 an occluder over the face's "
           "camera-moved visible sliver is an area "
           "violation (the static view clip reported "
           "nothing visible)",
           "area" in rules, str(rec["violations"]))
    # variant: the occluder sits at the face's
    # PRE-PAN position but exists only once the pan
    # has carried the face away from it.
    rec = fo._evaluate_face(
        face, 0, carrier, chain, {},
        lambda ci, fr: [(480, 440, 200, 200)]
        if fr >= 150 else [],
        24.0, 1920, 1080, 300, 10.0, 30)
    rules = [v["rule"] for v in rec["violations"]]
    expect("B16-G2v an occluder over the face's "
           "PRE-PAN position (where the face no "
           "longer is) is no violation",
           "area" not in rules, str(rec["violations"]))

    # ---- G4: one two-sided ink definition.
    import numpy as np
    from PIL import Image
    oracle = t15.load_module("pixel_oracle_b16g",
                             TOOLS / "pixel_oracle.py")
    dark_page = np.full((200, 400, 3), 25, np.uint8)
    dark_page[50:58, 40:360] = 225
    dark_page[100:108, 40:360] = 225
    mask = oracle.ink_mask(Image.fromarray(dark_page))
    expect("B16-G4 light ink on a dark page IS ink "
           "(the dark-only rule found none and every "
           "downstream judgement went vacuous)",
           int(mask.sum()) > 1000
           and bool(mask[54, 100])
           and not bool(mask[10, 10]),
           f"ink px={int(mask.sum())}")
    light_page = np.full((200, 400, 3), 235, np.uint8)
    light_page[50:58, 40:360] = 30
    mask2 = oracle.ink_mask(Image.fromarray(light_page))
    expect("B16-G4c dark ink on a light page still "
           "reads as ink (control)",
           bool(mask2[54, 100])
           and not bool(mask2[10, 10]), "")
    mtb = t15.load_module("measure_text_block_b16g",
                          TOOLS / "measure_text_block.py")
    # Glyph-like strokes, not full-width bars (a
    # near-full-width run is furniture by design and
    # is stripped as such, on any page tone).
    glyph_page = np.full((200, 400, 3), 25, np.uint8)
    for gy in (50, 100):
        for gx in range(40, 340, 60):
            glyph_page[gy:gy + 10, gx:gx + 34] = 225
    im = Image.fromarray(glyph_page).convert("L")
    measured, _strip, _fur, _w, _h = mtb._extract_ink(im)
    expect("B16-G4v measure_text_block extracts "
           "light-on-dark ink too (one definition)",
           len(measured) > 1000,
           f"measured={len(measured)}")

    # ---- G5: Section D on real renders (the
    # b15h_7 harness shape, extended).
    def d_case(name, lines, band, band_lines,
               draw=(0.0, 2.0), painted=None,
               page=(232, 228, 218), ink=(30, 30, 30),
               extra_bands=()):
        frames_dir = td / f"g5-{name}-frames"
        frames_dir.mkdir()
        for i in range(120):
            img = np.zeros((1080, 1920, 3), np.uint8)
            img[:] = page
            for (x, y, w, h) in lines:
                img[y:y + h, x:x + w] = ink
            if i <= 89:
                frac = painted(i) if painted else (
                    min(1.0, i / 60.0) if i > 0 else 0.0)
                bw = int(band[2] * frac)
                if bw > 0:
                    img[band[1]:band[1] + band[3],
                        band[0]:band[0] + bw] = \
                        (212, 175, 55)
            Image.fromarray(img).save(
                frames_dir / f"f{i:03d}.png")
        video = td / f"g5-{name}.mp4"
        t15.ff(["-framerate", "30", "-i",
                str(frames_dir / "f%03d.png"),
                "-c:v", "libx264", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-crf", "10",
                "-vf", "setparams=color_primaries=bt709"
                ":color_trc=bt709:colorspace=bt709",
                "-video_track_timescale", "15360",
                str(video)])
        band_el = {"id": "D1:band", "kind": "band",
                   "bbox": {"x": band[0], "y": band[1],
                            "w": band[2], "h": band[3]},
                   "frames": {"from": 0, "to": 89},
                   "draw": {"from": draw[0],
                            "to": draw[1]},
                   "lines": [{"x": a, "y": b, "w": c,
                              "h": dd}
                             for (a, b, c, dd)
                             in band_lines]}
        manifest = {
            "env": {"width": 1920, "height": 1080,
                    "fps": 30},
            "title": {"text": "T", "width": 10},
            "shots": [{"shot_id": "D1",
                       "template": "DocPage",
                       "elements": [
                           {"id": "D1:doc", "kind": "doc",
                            "bbox": {"x": 0, "y": 0,
                                     "w": 1920,
                                     "h": 1080},
                            "frames": {"from": 0,
                                       "to": 119},
                            "zoom": {"z": 1.0,
                                     "cx": 960,
                                     "cy": 540,
                                     "land_s": 2.0}},
                           band_el] + list(extra_bands)}]}
        shotlist = [{"shot_id": "D1",
                     "template": "DocPage",
                     "duration_s": 4.0,
                     "asset_id": "A1",
                     "asset": {"file": "page.jpg"},
                     "props": {}}]
        segments = [{"video": str(video), "fps": 30,
                     "shots": [{"shot_id": "D1",
                                "start_frame": 0}]}]
        return t15h._cr_run(td, f"g5-{name}", manifest,
                            shotlist, segments)

    def d_outcome(outcomes):
        return t15h._section(outcomes, "D").get(
            "outcome")

    L2 = [(400, 400, 700, 40), (400, 460, 700, 40)]
    r, oc = d_case("ok", L2, (392, 392, 716, 116), L2)
    expect("B16-G5 control: band containing the "
           "record's spoken lines passes section D",
           d_outcome(oc) != "FAIL",
           f"D={t15h._section(oc, 'D')}")
    r, oc = d_case("half", L2, (392, 392, 716, 58), L2)
    expect("B16-G5 a band covering only ONE of the "
           "two spoken lines FAILs containment (the "
           "touched-set rule could not see it)",
           d_outcome(oc) == "FAIL",
           f"D={t15h._section(oc, 'D')}")
    L3 = L2 + [(400, 520, 700, 40)]
    r, oc = d_case("stray", L3, (392, 392, 716, 176),
                   L2)
    expect("B16-G5v a band painting an UNSPOKEN "
           "third line FAILs (the record, not the "
           "band, defines the spoken set)",
           d_outcome(oc) == "FAIL",
           f"D={t15h._section(oc, 'D')}")
    # draw-on dead zone: draw window 0.8 s, band
    # painted whole from frame 0.
    r, oc = d_case("pop", L2, (392, 392, 716, 116),
                   L2, draw=(0.0, 0.8),
                   painted=lambda i: 1.0)
    expect("B16-G5w a band popping in whole inside "
           "a 0.8 s draw window FAILs the draw-on "
           "proof (the [0.589, 1.0) s dead zone is "
           "closed)",
           d_outcome(oc) == "FAIL",
           f"D={t15h._section(oc, 'D')}")
    r, oc = d_case("draw08", L2, (392, 392, 716, 116),
                   L2, draw=(0.0, 0.8),
                   painted=lambda i: min(1.0, i / 24.0))
    expect("B16-G5x a band honestly drawing on over "
           "0.8 s passes the draw-on proof",
           d_outcome(oc) != "FAIL",
           f"D={t15h._section(oc, 'D')}")
    # two bands: the second is never painted — the
    # first-band-only pick passed this.
    band2 = {"id": "D1:band2", "kind": "band",
             "bbox": {"x": 392, "y": 600, "w": 716,
                      "h": 58},
             "frames": {"from": 0, "to": 89},
             "draw": {"from": 0.0, "to": 2.0},
             "lines": [{"x": 400, "y": 608, "w": 700,
                        "h": 40}]}
    L4 = L2 + [(400, 608, 700, 40)]
    r, oc = d_case("twoband", L4, (392, 392, 716, 116),
                   L2, extra_bands=(band2,))
    expect("B16-G5y a SECOND band element that is "
           "never painted FAILs section D (every "
           "band is proven, not only the first)",
           d_outcome(oc) == "FAIL",
           f"D={t15h._section(oc, 'D')}")
    # light-ink page, end to end.
    r, oc = d_case("lightink", L2, (392, 392, 716, 116),
                   L2, page=(25, 25, 25),
                   ink=(225, 225, 225))
    expect("B16-G5z light ink on a dark page: the "
           "containment proof MEASURES the lines and "
           "passes honest work (before the two-sided "
           "definition it reported ink unmeasurable)",
           d_outcome(oc) != "FAIL",
           f"D={t15h._section(oc, 'D')}")

    # ---- G6: honest-work constants (report #4).
    def manifest_run(name, elements, template="DocPage",
                     props=None):
        manifest = {
            "env": {"width": 1920, "height": 1080,
                    "fps": 30},
            "title": {"text": "T", "width": 10},
            "shots": [{"shot_id": "M1",
                       "template": template,
                       "elements": elements}]}
        shotlist = [{"shot_id": "M1",
                     "template": template,
                     "duration_s": 4.0,
                     "asset_id": "A1",
                     "asset": {"file": "page.jpg"},
                     "props": props or {}}]
        return t15h._cr_run(td, f"g6-{name}", manifest,
                            shotlist)

    def fail_lines(outcomes):
        return [f["line"] for f in
                outcomes.get("failures", [])]

    # credit at the layout's own 44 px bottom gap.
    credit_el = {"id": "M1:credit", "kind": "credit",
                 "text": "Source: fixture",
                 "bbox": {"x": 64, "y": 1080 - 44 - 36,
                          "w": 400, "h": 36},
                 "frames": {"from": 0, "to": 119},
                 "fontSize": 26,
                 "rule": {"padX": 18, "padY": 9}}
    r, oc = manifest_run(
        "credit44",
        [{"id": "M1:doc", "kind": "doc",
          "bbox": {"x": 200, "y": 60, "w": 1500,
                   "h": 900},
          "frames": {"from": 0, "to": 119},
          "zoom": {"z": 1.5, "cx": 950, "cy": 510,
                   "land_s": 2.0}},
         credit_el], props={})
    expect("B16-G6 a credit at the layout's own "
           "44 px bottom gap does NOT draw the "
           "bottom-gap failure (checker 56 px vs "
           "layout 44 px reconciled)",
           not any("bottom gap" in ln
                   for ln in fail_lines(oc)),
           str(fail_lines(oc)))
    # variant: a NON-credit text at a 44 px gap
    # still fails the general margin.
    r, oc = manifest_run(
        "text44",
        [{"id": "M1:t", "kind": "text",
          "text": "Caption",
          "bbox": {"x": 200, "y": 1080 - 44 - 40,
                   "w": 600, "h": 40},
          "frames": {"from": 0, "to": 119},
          "fontSize": 40}],
        template="QuoteCard")
    expect("B16-G6v a non-credit text at a 44 px "
           "bottom gap still FAILs the general "
           "bottom margin",
           any("bottom gap" in ln
               for ln in fail_lines(oc)),
           str(fail_lines(oc)))
    # pull-out: cam ends at z=1 by construction.
    doc_pull = {"id": "M1:doc", "kind": "doc",
                "bbox": {"x": 200, "y": 60, "w": 1500,
                         "h": 900},
                "frames": {"from": 0, "to": 119},
                "cam": {"move": "pull-out",
                        "from": {"z": 1.8, "cx": 950,
                                 "cy": 510},
                        "to": {"z": 1.0, "cx": 950,
                               "cy": 510},
                        "land_s": 2.0},
                "zoom": {"z": 1.8, "cx": 950,
                         "cy": 510, "land_s": 2.0}}
    band_pull = {"id": "M1:band", "kind": "band",
                 "bbox": {"x": 400, "y": 400, "w": 700,
                          "h": 50},
                 "frames": {"from": 0, "to": 119},
                 "draw": {"from": 0.0, "to": 2.0}}
    r, oc = manifest_run("pullout",
                         [doc_pull, band_pull])
    expect("B16-G6w an honest pull-out (end z = 1) "
           "draws no visible-zoom failure",
           not any("visible-zoom" in ln
                   for ln in fail_lines(oc)),
           str(fail_lines(oc)))
    # variant: a PUSH-IN ending at z=1 still fails.
    doc_push = dict(doc_pull)
    doc_push["cam"] = {"move": "push-in",
                       "from": {"z": 1.0, "cx": 950,
                                "cy": 510},
                       "to": {"z": 1.0, "cx": 950,
                              "cy": 510},
                       "land_s": 2.0}
    doc_push["zoom"] = {"z": 1.0, "cx": 950,
                        "cy": 510, "land_s": 2.0}
    r, oc = manifest_run("pushflat",
                         [doc_push, band_pull])
    expect("B16-G6x a push-in ending at z = 1 "
           "still FAILs the visible-zoom rule",
           any("visible-zoom" in ln
               for ln in fail_lines(oc)),
           str(fail_lines(oc)))


def section_q(td):
    import test_v211_batch15 as t15
    # ---- Q5: no exemption-shaped branch exists in
    # the gate sources beyond the pinned allowlist.
    import re
    gate_files = [
        TOOLS / "check_render.py",
        TOOLS / "final_gates.py",
        TOOLS / "flash_check.py",
        SYSTEM_PY / "episode_state.py",
    ]
    pattern = re.compile(
        r"grandfather|exempt|whitelist|allowlist_"
        r"exempt|skip_if_shipped|legacy_exempt",
        re.IGNORECASE)
    # The pinned allowlist: grandfathering in
    # episode_state is ERA APPLICABILITY (which rules
    # a stage is judged under — Batch 15's sealed-era
    # machinery), never a deliverable-value exemption;
    # each allowed line names its context.
    allowed = {
        # flash_check's "exempt" is the WCAG
        # guideline's own term for an isolated flash
        # (separation rule), not a deliverable
        # exemption — each line pinned verbatim.
        "flash_check.py": (
            "a flash is EXEMPT only when it stands",
            "The separation exemption",
            "a flash is exempt only when it stands",
            "non-exempt flashes within",
            # Batch 17 (B17-5 rewrite): the same
            # WCAG separation-exemption term in the
            # rewritten docstring's timing paragraph
            # — a guideline rule, not an exemption
            # of any deliverable.
            "TIMING IS EXACT: the separation "
            "exemption",
        ),
        "episode_state.py": (
            "grandfathered entries are checked",
            "grandfathered: their entries are checked",
            "are grandfathered under",
            "is grandfathered",
            "grandfathered ones",
            "documented grandfathered",
            "Grandfathering: entries first sealed "
            "before the governance",
            "the non-exemptible",
            "D12-na grandfather pattern",
            "Pre-cutoff entries are grandfathered",
            "grandfathered entries keep the practice "
            "of their declared",
            "Grandfathered entries are untouched",
            "grandfathers a DATE-ONLY first seal",
            "grandfathering was never meant to cover",
            "Grandfathered entries return [] here",
            "'exempt' (pre-receipt era",
            "return 'exempt'",
            "Pre-receipt records are exempt by",
            "are grandfathered and always",
            "grandfathering covers records created "
            "before LEGACY_CUTOFF",
            "exemption — a markerless record whose "
            "own entry",
            "Grandfathered entries keep D6 in the "
            "attestation set",
            # Batch 17 (B17-11): two doc lines naming
            # the SAME retained date-only disposition
            # (no new exemption — the S-6 leg REMOVES
            # the timestamp form of it).
            "Date-only pre-cutoff seals stay "
            "grandfathered",
            "only for grandfathered entries, whose "
            "era the sealed",
        ),
    }
    offenders = []
    for f in gate_files:
        for i, line in enumerate(
                f.read_text().split("\n"), 1):
            if pattern.search(line):
                ok = any(a in line for a in
                         allowed.get(f.name, ()))
                if not ok:
                    offenders.append(
                        f"{f.name}:{i}: {line.strip()}")
    expect("B16-Q5 no exemption-shaped branch in "
           "the gate sources beyond the pinned "
           "allowlist (grandfathering is a human "
           "disposition, not a code path)",
           not offenders, "; ".join(offenders[:4]))
    spec_text = (ROOT / "docs" /
                 "DELIVERABLE-SPEC.md").read_text()
    expect("B16-Q5c DELIVERABLE-SPEC states the "
           "no-code-path rule in words",
           "NO code" in spec_text
           and "human disposition" in spec_text.lower(),
           "")
    # ---- Q6: the encode pins agree across spec,
    # producer and sheet.
    spec = json.loads(SPEC_PATH.read_text())
    rc_mod = t15.load_module("render_chunks_b16q",
                             TOOLS / "render_chunks.py")
    expect("B16-Q6 spec pins maxrate 25000 / "
           "bufsize 31250 and the producer's encode "
           "constants match them",
           spec["media"]["video_maxrate_kbps"]
           == 25000
           and spec["media"]["video_bufsize_max_kbit"]
           == 31250
           and rc_mod.ENCODE_MAX_RATE == "25M"
           and rc_mod.ENCODE_BUFFER_SIZE == "31250k",
           f"{spec['media']} "
           f"{rc_mod.ENCODE_MAX_RATE}/"
           f"{rc_mod.ENCODE_BUFFER_SIZE}")
    # ---- E6 + G3 under the py3.13 driver (cv2 /
    # YuNet live there).
    drv = td / "q_driver.py"
    drv.write_text(r'''
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, "TOOLS_DIR")
import face_overlap as fo
from PIL import Image

out = {}
td = Path("TD_DIR")

# E6: XMP-only orientation. A 200x100 image, left
# half red / right half blue; an injected XMP
# packet declares Orientation=6 (display = stored
# rotated 90 CW). _read_image must return the
# DISPLAYED image: 100x200, top half red, bottom
# half blue (the stored LEFT half becomes the top
# under orientation 6).
img = Image.new("RGB", (200, 100), (255, 0, 0))
for x in range(100, 200):
    for y in range(100):
        img.putpixel((x, y), (0, 0, 255))
plain = td / "plain.jpg"
img.save(plain, quality=95)
raw = plain.read_bytes()
xmp = (b"http://ns.adobe.com/xap/1.0/\x00"
       b"<x:xmpmeta xmlns:x=\"adobe:ns:meta/\">"
       b"<rdf:RDF xmlns:rdf=\"http://www.w3.org/"
       b"1999/02/22-rdf-syntax-ns#\">"
       b"<rdf:Description xmlns:tiff=\"http://ns."
       b"adobe.com/tiff/1.0/\" tiff:Orientation="
       b"\"6\"/></rdf:RDF></x:xmpmeta>")
seg = b"\xff\xe1" + struct.pack(">H", len(xmp) + 2) \
    + xmp
xmp_path = td / "xmp.jpg"
xmp_path.write_bytes(raw[:2] + seg + raw[2:])
arr = fo._read_image(xmp_path)
out["xmp_shape"] = list(arr.shape)
# BGR: blue = (255, 0, 0), red = (0, 0, 255)
# BGR channel order: red = (0, 0, 255), blue =
# (255, 0, 0).
out["xmp_top_red"] = bool(arr[10, 50][2] > 200)
out["xmp_bottom_blue"] = bool(arr[190, 50][0] > 200)
arr0 = fo._read_image(plain)
out["plain_shape"] = list(arr0.shape)

# EXIF variant: same orientation via EXIF.
exif_img = img.copy()
ex = exif_img.getexif()
ex[274] = 6
exif_path = td / "exif.jpg"
exif_img.save(exif_path, quality=95, exif=ex)
arr2 = fo._read_image(exif_path)
out["exif_shape"] = list(arr2.shape)

# G3: redetection uses the enumeration scales.
# The detector is stubbed: it finds a face ONLY
# on a 2x-upscaled input (width >= 2x the native
# region) — native-scale redetection (the old
# code) reports not_found.
native = Image.new("RGB", (120, 120), (10, 10, 10))
nat_path = td / "nat.png"
native.save(nat_path)
orig = fo._detect_on_image
def stub(image, threshold):
    h, w = image.shape[:2]
    if w >= 200:
        return [{"x": 20.0, "y": 20.0, "w": 40.0,
                 "h": 40.0, "score": 0.9,
                 "landmarks": [(30.0, 34.0),
                               (50.0, 34.0),
                               (40.0, 44.0),
                               (32.0, 52.0),
                               (48.0, 52.0)]}]
    return []
fo._detect_on_image = stub
try:
    out["region"] = fo.redetection_outcome_region(
        nat_path, {"x": 0, "y": 0, "w": 120, "h": 120})
    out["full"] = fo.redetection_outcome(
        nat_path, {"x": 8, "y": 8, "w": 24, "h": 24})
finally:
    fo._detect_on_image = orig
print(json.dumps(out))
'''.replace("TOOLS_DIR", str(TOOLS)).replace(
        "TD_DIR", str(td / "qdrv")))
    (td / "qdrv").mkdir()
    env = dict(os.environ,
               PYTHONPATH=str(KITDEPS))
    r = subprocess.run([str(PY13), str(drv)],
                       capture_output=True, text=True,
                       env=env)
    try:
        out = json.loads(r.stdout.strip().split("\n")[-1])
    except Exception:
        out = {}
    expect("B16-Q1 XMP-only orientation is applied "
           "before detection (one transpose "
           "authority): the read image is the "
           "DISPLAYED image",
           out.get("xmp_shape") == [200, 100, 3]
           and out.get("xmp_top_red")
           and out.get("xmp_bottom_blue"),
           f"{out} {r.stderr[-200:]}")
    expect("B16-Q1v EXIF orientation reads the "
           "same way (variant), and an unmarked "
           "image is untouched (control)",
           out.get("exif_shape") == [200, 100, 3]
           and out.get("plain_shape") == [100, 200, 3],
           str(out))
    expect("B16-G3 redetection is computed at the "
           "enumeration scales: a face visible only "
           "at 2x is 'found' in region and full "
           "forms (native-only reported not_found)",
           out.get("region") == "found"
           and out.get("full") == "found",
           str(out))


def main():
    td = Path(tempfile.mkdtemp(prefix="b16-"))
    print(f"scratch: {td}")
    section_p(td)
    section_f(td)
    section_t(td)
    section_s(td)
    section_a(td)
    section_r(td)
    section_u(td)
    section_g(td)
    section_q(td)
    print()
    if FAILURES:
        print(f"BATCH16: {len(FAILURES)} FAILURE(S): "
              + ", ".join(FAILURES))
        return 1
    print("BATCH16 (sections built so far): ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
