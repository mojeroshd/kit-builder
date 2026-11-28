#!/usr/bin/env python3
"""v2.7 Group H — trust-model fixture suite (H5).

The suite's minimum per the شورا synthesis: known-good passes,
known-bad fails, and one tamper case through the REAL
orchestration path (stage_rule_errors — the function
record_stage itself calls), not only the checker function.
Cases:

 1. harvest-6 forged preflight records (hand-written, right
    shape) — FAIL: no input hashes tie them to any episode.
 2. A legacy (pre-receipt) record properly bound to real
    packet inputs with an intact self-hash — PASSES at the
    binding level.
 3. A current record (receipt + re-derivation) built from a
    real window_gates.compute run — PASSES.
 4. The same record with a stored verdict flipped AND the
    self-hash re-sealed — FAILS by re-derivation.
 5. A receipt claiming a dirty tree — BLOCKED.
 6. A receipt whose tool hashes are stale — BLOCKED.
 7. A record whose declared inputs are absent from the packet
    — BLOCKED; a loud override bound to its hash excuses the
    BLOCKED items; the same override does NOT excuse a FAIL
    (broken self-hash).
 8. Production path: stage_rule_errors over a governed entry
    binding the forged record returns the D6 failure.
 9. Strip-receipt (harvest-7 N1 residual): a current-era
    record (writer version 2.7) with its receipt removed and
    its self-hash re-sealed must come back BLOCKED, not
    binding-level-accepted — and the BLOCKED gap remains
    excusable by a loud override (H6). Legacy records
    (case 2) keep the binding-level path.
10. Packet lookup by hash (harvest-7 N2): bound inputs in a
    packet subdirectory, and under a non-.json name, are
    found by content hash; a same-named file with wrong
    bytes is still rejected.
11. v2.9 per-reason excusal: an override naming the wrong
    reason key excuses nothing; the right key excuses
    exactly its reason (audit-3 #4 / audit-4 F7).
12. v2.9: re-derivation runs despite a BLOCKED receipt —
    stale receipt + tampered stored margin yields the FAIL
    as well as the BLOCKED (audit-3 #4).
13. v2.9: the record's layers verdicts and the receipt's
    exit_status are read at seal time (audit-3 #2).
14. v2.9: every required window gate's PASS is enforced,
    not text_hold's alone (audit-3 #3 / audit-4 F2).
15. v2.9: D15 re-derives the asset mix from the bound
    shotlist + pool; a fabricated stored percentage fails,
    the honest one passes on the derived value
    (audit-2 F2/F3).

Run: python3 scripts/test_trust_model.py  (exit 0 = all pass)
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
                       / "python"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
                       / "tools"))
import episode_state as es  # noqa: E402
import window_gates as wg  # noqa: E402

FIXTURES = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
            / "redteam_fixtures" / "harvest6" / "rt" / "d6reader")
LIMITS = json.loads((ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
                     / "src" / "limits.json").read_text())

RESULTS = []


def case(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name
          + ((" — " + detail) if detail and not cond else ""))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def seal(rec):
    body = {k: v for k, v in rec.items() if k != "record_sha256"}
    canon = (json.dumps(body, sort_keys=True, ensure_ascii=False,
                        indent=2, allow_nan=False) + "\n").encode()
    rec["record_sha256"] = sha(canon)
    return rec


def governed_entry(pf_name, pf_sha):
    return {"date": "2026-11-25",
            "sealed_on": "2026-11-25T12:00:00+00:00",
            "preflight": {"artifact": pf_name, "sha256": pf_sha}}


def write_packet(tmp, record, extra_files=None):
    raw = (json.dumps(record, indent=1) + "\n").encode()
    (tmp / "preflight.json").write_bytes(raw)
    for name, data in (extra_files or {}).items():
        (tmp / name).write_bytes(data)
    return governed_entry("preflight.json", sha(raw))


def tiny_inputs():
    """A minimal real shotlist + manifest pair whose window
    gates PASS (one statement shot, generous windows)."""
    shotlist = {"fps": 30, "shots": [{
        "shot_id": "T_01", "template": "KineticStatement",
        "start_s": 0.0, "end_s": 8.0,
        "props": {"mode": "words", "cues": ["c1"]},
        "words": [{"text": "Gold", "at": 0.5},
                  {"text": "held", "at": 1.0},
                  {"text": "fast", "at": 1.5}],
    }]}
    manifest = {"shots": [{
        "shot_id": "T_01", "template": "KineticStatement",
        "frames": {"from": 0, "to": 240},
        "elements": [{
            "kind": "text", "role": "statement",
            "id": "t1", "text": "Gold held fast",
            "wordTimes": [{"w": "Gold", "at": 0.5},
                          {"w": "held", "at": 1.0},
                          {"w": "fast", "at": 1.5}],
            "frames": {"from": 15, "to": 240},
            "revealStart": 15, "revealEnd": 45, "holdTo": 240,
            "wordCount": 3,
            "geometry": {"x": 100, "y": 100, "w": 800, "h": 60,
                         "fontSize": 40},
            "window": {"reveal": [0.5, 1.5], "out": 8.0},
        }],
    }]}
    return shotlist, manifest


def build_current_record(tmp, dirty=False, stale_tool=False):
    shotlist, manifest = tiny_inputs()
    sl_raw = (json.dumps(shotlist, indent=1) + "\n").encode()
    mf_raw = (json.dumps(manifest, indent=1) + "\n").encode()
    (tmp / "shotlist.json").write_bytes(sl_raw)
    (tmp / "manifest.json").write_bytes(mf_raw)
    gates = wg.compute(shotlist, manifest, LIMITS)["window_gates"]
    tools_dir = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
    src_dir = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
    tools = {}
    for name in es.D6_GATE_MANIFEST["receipt_tools"]:
        p = tools_dir / name
        if not p.is_file():
            p = src_dir / name
        tools[name] = sha(p.read_bytes())
    if stale_tool:
        tools["window_gates.py"] = "0" * 64
    record = {
        "tool": "still_preflight.py",
        "shotlist_sha256": sha(sl_raw),
        "manifest_sha256": sha(mf_raw),
        "window_gates": gates,
        "layers": {name: "PASS" for name in
                   es.D6_GATE_MANIFEST["receipt_layers"]},
        "receipt": {
            "run_id": "test-run",
            "tools": tools,
            "config_sha256": sha((src_dir / "limits.json")
                                 .read_bytes()),
            "git": {"commit": "x", "dirty": dirty},
            "exit_status": "complete",
        },
    }
    # v2.11 Batch 17 migration (B17-11): this builder models
    # the CURRENT writer, and the current writer (a) stamps
    # no version — the "2.7" stamp this builder carried was
    # the DuckA-F13 shape itself (a receipt-era, non-face-era
    # record selecting its regime by self-declared stamp) —
    # and (b) always emits face-era content, exactly as
    # build_210 below adds it. The builder now carries that
    # content directly; build_210's additions are redundant
    # but harmless.
    record["layers"]["face_overlap"] = "PASS"
    record["face_check"] = {"tool": "face_overlap/2.10",
                            "violations": []}
    record["manifest_540p_sha256"] = "ab" * 32
    record["receipt"]["tools"]["face_overlap.py"] = sha(
        (tools_dir / "face_overlap.py").read_bytes())
    return seal(record)


def main():
    # 1. forged harvest-6 records fail
    for name in ("pf_forged.json", "pf_allskipped.json",
                 "pf_control_fail.json"):
        raw = (FIXTURES / name).read_bytes()
        entry = governed_entry(name, sha(raw))
        errs = es._d6_machine_errors(entry, FIXTURES)
        case("forged record refused: " + name, len(errs) > 0,
             str(errs)[:160])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 3. current record passes (re-derivation agrees)
        rec = build_current_record(tmp)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("current record passes with re-derivation",
             errs == [], str(errs)[:200])

        # 4. tampered INPUT under an honest-looking record: the
        # manifest on disk now derives a text_hold violation
        # the stored record does not carry (record re-pointed
        # at the tampered file and re-sealed) — re-derivation
        # must disagree with the stored verdict.
        import copy
        mf_path = tmp / "manifest.json"
        manifest = json.loads(mf_path.read_text())
        manifest["shots"][0]["elements"][0]["holdTo"] = 60
        manifest["shots"][0]["elements"][0]["frames"]["to"] = 60
        mf_raw2 = (json.dumps(manifest, indent=1) + "\n").encode()
        mf_path.write_bytes(mf_raw2)
        rec2 = copy.deepcopy(rec)
        rec2["manifest_sha256"] = sha(mf_raw2)
        seal(rec2)
        entry2 = write_packet(tmp, rec2)
        errs2 = es._d6_machine_errors(entry2, tmp)
        case("tampered verdict caught by re-derivation",
             any("re-derivation disagrees" in e
                 or "different violation set" in e for e in errs2),
             str(errs2)[:240])

        # 5. dirty receipt blocked
        rec3 = build_current_record(tmp, dirty=True)
        entry3 = write_packet(tmp, rec3)
        errs3 = es._d6_machine_errors(entry3, tmp)
        case("dirty-tree receipt BLOCKED",
             any("dirty" in e for e in errs3), str(errs3)[:160])

        # 6. stale tool hash blocked
        rec4 = build_current_record(tmp, stale_tool=True)
        entry4 = write_packet(tmp, rec4)
        errs4 = es._d6_machine_errors(entry4, tmp)
        case("stale gate code BLOCKED",
             any("gate code changed" in e for e in errs4),
             str(errs4)[:160])

        # 9. strip-receipt: the current record with its
        # receipt removed and its self-hash honestly
        # re-sealed must NOT fall back to binding-level
        # acceptance — its retained receipt-era CONTENT (the
        # full layer set) marks it as a receipt-era record
        # (harvest-7 N1 residual; v2.11 Batch 2, CE-B2-3: era
        # membership derives from content — the writer
        # version self-stamp this case originally keyed on
        # is deleted as a verdict input).
        rec5 = build_current_record(tmp)
        del rec5["receipt"]
        seal(rec5)
        entry5 = write_packet(tmp, rec5)
        errs5 = es._d6_machine_errors(entry5, tmp)
        case("stripped receipt on a current-era record BLOCKED",
             any("BLOCKED" in e and "receipt" in e
                 for e in errs5), str(errs5)[:200])
        # the BLOCKED gap stays overridable (H6)
        (tmp / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry5["preflight"]["sha256"],
                "excuses": ["receipt_stripped"],
                "reason": "receipt lost in packet migration; "
                          "inputs re-verified by hand",
                "by": "test", "date": "2026-11-25"}]}))
        errs5b = es._d6_machine_errors(entry5, tmp)
        case("stripped-receipt BLOCKED excused by loud override",
             errs5b == [], str(errs5b)[:200])
        (tmp / "overrides.json").unlink()

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 2. legacy record, properly bound, passes at binding
        # level; 7. missing inputs BLOCKED + override semantics
        shotlist, manifest = tiny_inputs()
        sl_raw = (json.dumps(shotlist, indent=1) + "\n").encode()
        mf_raw = (json.dumps(manifest, indent=1) + "\n").encode()
        gates = wg.compute(shotlist, manifest,
                           LIMITS)["window_gates"]
        legacy = seal({
            "tool": "still_preflight.py", "version": "2.2",
            "shotlist_sha256": sha(sl_raw),
            "manifest_sha256": sha(mf_raw),
            "window_gates": gates})
        (tmp / "shotlist.json").write_bytes(sl_raw)
        (tmp / "manifest.json").write_bytes(mf_raw)
        entry = write_packet(tmp, legacy)
        errs = es._d6_machine_errors(entry, tmp)
        case("legacy bound record passes (binding level)",
             errs == [], str(errs)[:200])

        # inputs removed -> BLOCKED
        (tmp / "manifest.json").unlink()
        errs = es._d6_machine_errors(entry, tmp)
        case("missing declared input BLOCKED",
             any("BLOCKED" in e for e in errs), str(errs)[:160])
        # loud override excuses the BLOCKED gap
        binding_sha = entry["preflight"]["sha256"]
        (tmp / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6", "preflight_sha256": binding_sha,
                "excuses": ["inputs"],
                "reason": "inputs archived off-packet for this "
                          "fixture", "by": "test",
                "date": "2026-11-25"}]}))
        errs = es._d6_machine_errors(entry, tmp)
        case("loud override excuses BLOCKED gap", errs == [],
             str(errs)[:200])
        # the same override cannot excuse a FAIL (broken
        # self-hash)
        raw = (tmp / "preflight.json").read_bytes()
        bad = json.loads(raw)
        bad["window_gates"]["text_hold"]["min_margin_s"] = 99.0
        (tmp / "preflight.json").write_text(
            json.dumps(bad, indent=1) + "\n")
        entry_bad = governed_entry(
            "preflight.json",
            sha((tmp / "preflight.json").read_bytes()))
        # rebind the override to the edited record's hash too —
        # even a perfectly bound override must not flip a FAIL
        (tmp / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry_bad["preflight"]["sha256"],
                "reason": "trying to excuse a tamper",
                "by": "test", "date": "2026-11-25"}]}))
        errs = es._d6_machine_errors(entry_bad, tmp)
        case("override cannot excuse a FAIL (self-hash)",
             any("record_sha256 does not verify" in e
                 for e in errs), str(errs)[:200])

        # 8. production path: stage_rule_errors (the function
        # record_stage calls) surfaces the forged-record failure
        raw = (FIXTURES / "pf_forged.json").read_bytes()
        (tmp / "forged.json").write_bytes(raw)
        entry8 = governed_entry("forged.json", sha(raw))
        entry8["attestations"] = []
        errs = es.stage_rule_errors(
            {"stage_rules": es.RULES_MARKER}, "scene_sample",
            entry8, base=tmp)
        case("production path (stage_rule_errors) refuses the "
             "forged record",
             any("D6" in e for e in errs), str(errs)[:200])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 10. N2: the hash lookup recurses and is not bound
        # to flat *.json — trust is the hash, never the name.
        shotlist, manifest = tiny_inputs()
        sl_raw = (json.dumps(shotlist, indent=1) + "\n").encode()
        mf_raw = (json.dumps(manifest, indent=1) + "\n").encode()
        sub = tmp / "inputs"
        sub.mkdir()
        (sub / "shotlist.json").write_bytes(sl_raw)
        found = es._find_packet_file_by_hash(tmp, sha(sl_raw))
        case("hash lookup finds inputs in a subdirectory",
             found == sub / "shotlist.json", str(found))
        (sub / "manifest.txt").write_bytes(mf_raw)
        found = es._find_packet_file_by_hash(tmp, sha(mf_raw))
        case("hash lookup is not restricted to *.json",
             found == sub / "manifest.txt", str(found))
        (sub / "decoy.json").write_bytes(b"{}\n")
        case("hash lookup rejects wrong bytes, any name",
             es._find_packet_file_by_hash(tmp, sha(b"absent"))
             is None)
        # end to end: a legacy record whose inputs live only
        # in the subdirectory still passes at binding level
        gates = wg.compute(shotlist, manifest,
                           LIMITS)["window_gates"]
        legacy = seal({
            "tool": "still_preflight.py", "version": "2.2",
            "shotlist_sha256": sha(sl_raw),
            "manifest_sha256": sha(mf_raw),
            "window_gates": gates})
        entry = write_packet(tmp, legacy)
        errs = es._d6_machine_errors(entry, tmp)
        case("legacy record with subdirectory inputs passes",
             errs == [], str(errs)[:200])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 11. v2.9 per-reason excusal (item 10): an override
        # naming the WRONG reason key excuses nothing; the
        # right key excuses exactly its reason.
        rec = build_current_record(tmp, dirty=True)
        entry = write_packet(tmp, rec)
        (tmp / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry["preflight"]["sha256"],
                "excuses": ["inputs"],
                "reason": "wrong key on purpose",
                "by": "test", "date": "2026-11-25"}]}))
        errs = es._d6_machine_errors(entry, tmp)
        case("override naming the wrong reason excuses nothing",
             any("dirty" in e for e in errs), str(errs)[:200])
        (tmp / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry["preflight"]["sha256"],
                "excuses": ["dirty_tree"],
                "reason": "the right key",
                "by": "test", "date": "2026-11-25"}]}))
        errs = es._d6_machine_errors(entry, tmp)
        case("override naming its reason excuses exactly it",
             errs == [], str(errs)[:200])
        (tmp / "overrides.json").unlink()

        # 12. v2.9: re-derivation runs DESPITE a BLOCKED
        # receipt (audit-3 #4) — a stale receipt over tampered
        # stored gates yields the FAIL too, not just BLOCKED.
        import copy
        rec = build_current_record(tmp, stale_tool=True)
        rec["window_gates"]["text_hold"]["min_margin_s"] = 99.0
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("re-derivation fires despite BLOCKED (stale + "
             "tampered margin)",
             any("gate code changed" in e for e in errs)
             and any("min_margin_s" in e and "re-derivation" in e
                     for e in errs), str(errs)[:240])

        # 13. v2.9 layers + exit_status are read (audit-3 #2)
        rec = build_current_record(tmp)
        rec["layers"]["geometry"] = "FAIL"
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("a FAIL layer verdict fails the seal",
             any("layer" in e and "geometry" in e for e in errs),
             str(errs)[:200])
        rec = build_current_record(tmp)
        del rec["layers"]
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("a receipt record without layers is BLOCKED",
             any("BLOCKED" in e and "layers" in e for e in errs),
             str(errs)[:200])
        rec = build_current_record(tmp)
        rec["receipt"]["exit_status"] = "partial"
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("a non-complete exit_status is BLOCKED",
             any("BLOCKED" in e and "exit_status" in e
                 for e in errs), str(errs)[:200])

        # 14. v2.9: every required gate's PASS is enforced
        # (audit-3 #3) — a stored plate_lead FAIL fails.
        rec = build_current_record(tmp)
        rec["window_gates"]["plate_lead"]["status"] = "fail"
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("a stored non-text_hold gate FAIL fails the seal",
             any("plate_lead" in e and "not PASS" in e
                 for e in errs), str(errs)[:200])

        # 15. v2.9: D15 re-derives the mix (audit-2 F2) — a
        # fabricated stored percentage is a FAIL; the honest
        # one is judged on the derived value (here 100% flat,
        # over the cap, so the cap error — not a binding
        # error — is what comes back).
        import asset_mix as am
        shotlist, _mf = tiny_inputs()
        shotlist["shots"][0]["duration_s"] = 8.0
        pool = {}
        sl_raw = (json.dumps(shotlist, indent=1) + "\n").encode()
        pool_raw = (json.dumps(pool, indent=1) + "\n").encode()
        (tmp / "shotlist.json").write_bytes(sl_raw)
        (tmp / "pool.json").write_bytes(pool_raw)
        true_flat = am.compute_mix(shotlist, pool)[
            "asset_mix"]["text_flat_pct"]
        base_rec = {
            "tool": "still_preflight.py", "version": "2.2",
            "shotlist_sha256": sha(sl_raw),
            "pool_sha256": sha(pool_raw)}
        rec = dict(base_rec, asset_mix={"text_flat_pct": 5.0})
        entry = write_packet(tmp, seal(rec))
        errs = es._d15_machine_errors(entry, tmp)
        case("fabricated D15 mix caught by re-derivation",
             any("re-derived" in e for e in errs)
             and true_flat != 5.0, str(errs)[:200])
        rec = dict(base_rec,
                   asset_mix={"text_flat_pct": true_flat})
        entry = write_packet(tmp, seal(rec))
        errs = es._d15_machine_errors(entry, tmp)
        case("honest D15 mix passes on the derived value",
             errs == [], "true_flat=" + str(true_flat)
             + " " + str(errs)[:160])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 16. v2.10 (items B + D3): the face era is keyed on
        # the record's content (v2.11 Batch 2, CE-B2-3:
        # originally the writer stamp; the derivation now
        # reads the receipt's tool bindings, the 540p
        # binding, the layer set and the face_check section —
        # this case's stripped variant keeps the receipt's
        # face_overlap.py binding, so it stays face-era and
        # BLOCKED). A complete face-era record passes; the
        # same record stripped of its face bindings is
        # BLOCKED; a FAIL face verdict fails; a pre-face-era
        # record needs none of it (the existing cases above
        # carry no face-era content).
        tools_dir = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
                     / "tools")
        face_sha = sha((tools_dir / "face_overlap.py")
                       .read_bytes())

        def build_210():
            rec = build_current_record(tmp)
            rec["version"] = "2.10"
            rec["layers"]["face_overlap"] = "PASS"
            rec["face_check"] = {"tool": "face_overlap/2.10",
                                 "violations": []}
            rec["manifest_540p_sha256"] = "ab" * 32
            rec["receipt"]["tools"]["face_overlap.py"] = \
                face_sha
            return seal(rec)

        rec = build_210()
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("v2.10 record with face layer + 540p binding "
             "passes", errs == [], str(errs)[:240])

        rec = build_210()
        del rec["layers"]["face_overlap"]
        del rec["face_check"]
        del rec["manifest_540p_sha256"]
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("v2.10 record stripped of face bindings is "
             "BLOCKED",
             any("face_overlap" in e and "BLOCKED" in e
                 for e in errs)
             and any("manifest_540p_sha256" in e
                     for e in errs), str(errs)[:240])

        rec = build_210()
        rec["layers"]["face_overlap"] = "FAIL"
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("v2.10 FAIL face verdict fails the seal",
             any("face_overlap" in e and "not PASS" in e
                 for e in errs), str(errs)[:240])

        rec = build_210()
        rec["receipt"]["tools"]["face_overlap.py"] = "0" * 64
        seal(rec)
        entry = write_packet(tmp, rec)
        errs = es._d6_machine_errors(entry, tmp)
        case("v2.10 stale face tool is BLOCKED",
             any("face_overlap.py" in e and "BLOCKED" in e
                 for e in errs), str(errs)[:240])

    failed = [n for n, ok, _ in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} "
          "trust-model cases pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
