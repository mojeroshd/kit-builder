#!/usr/bin/env python3
"""v2.11 Batch 17, Segment A — seal binding, registers,
authority. Fixtures are minted by the real tools (INV-3):
run records through render_chunks' own recorder, register
rows through the register file the loader reads, state
records through record_stage. No hand-typed fixture JSON
for those kinds; no monkeypatching the code under test.
"""
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM"
                       / "scripts" / "python"))

import episode_state as E  # noqa: E402
import test_trust_model as tm  # noqa: E402

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name
          + ((" — " + str(detail)[:220]) if (detail and not cond)
             else ""))


def load_tool(name):
    p = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
         / (name + ".py"))
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------
# B17-2 — one register loader (rule / path / stage / expiry for
# waiver, NA and backfill alike) + stored layer verdicts read
# on the receipt-era path (DuckA-F2).
# ---------------------------------------------------------------

class RegisterWorld:
    """A tmp register root: the register file sits at
    <root>/docs/exceptions-register.json (the production
    layout, so register-relative record paths resolve as
    they do in production), reached through the register's
    own env override + test sentinel."""

    def __init__(self, rows):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        docs = self.root / "docs"
        docs.mkdir()
        self.register = docs / "exceptions-register.json"
        self.register.write_text(json.dumps(
            {"version": 1, "exceptions": rows}), encoding="utf-8")
        self.record = self.root / "episode-state.json"
        self.other_record = self.root / "other" / "episode-state.json"
        self._old_reg = os.environ.get(E.REGISTER_ENV)
        self._old_sen = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.REGISTER_ENV] = str(self.register)
        os.environ[E.TEST_SENTINEL_ENV] = "1"

    def close(self):
        if self._old_reg is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_reg
        if self._old_sen is None:
            os.environ.pop(E.TEST_SENTINEL_ENV, None)
        else:
            os.environ[E.TEST_SENTINEL_ENV] = self._old_sen
        self.tmp.cleanup()

    def rel(self, path):
        return path.resolve().relative_to(
            self.register.resolve().parents[1]).as_posix()

    def row(self, rid, rule, path, expires="2999-01-01"):
        return {"id": rid, "rule": rule, "owner": "Nikita",
                "reason": "batch17 fixture row", "path": path,
                "expires": expires}


def attest(stage, **over):
    items = []
    for rule in E.ATTESTATION_RULES[stage]:
        item = {"rule": rule, "status": "done"}
        if rule in over:
            item.update(over[rule])
        items.append(item)
    return items


def backfill_entry(**kw):
    e = {"artifact": "plan.md",
         "sha256": hashlib.sha256(b"plan.md-bytes").hexdigest(),
         "date": "2026-11-20", "recorded_by": "test",
         "sealed_on": "2026-11-25T09:00:00+00:00",
         "attestations": attest("topic")}
    e.update(kw)
    return e


def topic_errors(world, entry, stage="topic"):
    record = {"schema": E.SCHEMA, "episode": "fixture",
              "stage_rules": E.RULES_MARKER, "stages": {}}
    return E.stage_rule_errors(record, stage, entry,
                               base=world.root,
                               record_path=world.record)


def b17_2():
    # A2-1: the Opus F1 executed shape — one row minted for
    # ANOTHER record, rule BACKFILL, far-future expiry,
    # excusing this record's backfill. Path scope refuses it.
    w = RegisterWorld([])
    row = w.row("W-F1", "BACKFILL", w.rel(w.other_record))
    w2 = RegisterWorld([row])
    errs = topic_errors(w2, backfill_entry(backfill_register="W-F1"))
    check("B17-A2-1 F1 shape: a row naming another record "
          "does not excuse this record's backfill",
          any("names " in e and "not this record" in e
              for e in errs), errs)
    # ±1 field: same row, wrong rule.
    w3 = RegisterWorld([w.row("W-F1", "X2", w.rel(w.record))])
    errs = topic_errors(w3, backfill_entry(backfill_register="W-F1"))
    check("B17-A2-1b F1 variant: a row covering another rule "
          "does not excuse a backfill",
          any("covers rule X2, not BACKFILL" in e for e in errs),
          errs)
    # ±1 field: right rule + path, expired before the seal.
    w4 = RegisterWorld([w.row("W-F1", "BACKFILL", w.rel(w.record),
                              expires="2026-11-01")])
    errs = topic_errors(w4, backfill_entry(backfill_register="W-F1"))
    check("B17-A2-1c F1 variant: an expired row does not "
          "excuse a backfill",
          any("expired 2026-11-01" in e for e in errs), errs)
    # Control: the correctly scoped live row applies.
    w5 = RegisterWorld([w.row("W-F1", "BACKFILL", w.rel(w.record))])
    errs = topic_errors(w5, backfill_entry(backfill_register="W-F1"))
    check("B17-A2-1d control: a correctly scoped live "
          "BACKFILL row excuses the backfill",
          not any("more than 24 hours" in e for e in errs), errs)
    for x in (w, w2, w3, w4, w5):
        x.close()

    # A2-2: stage-scoped rows — a row scoped to one stage is
    # inert at another, live at its own (waiver consumer).
    def waiver_entry(stage):
        name = {"text_lock": "lock.json", "voice": "voice.mp3"}[stage]
        return {"artifact": name,
                "sha256": hashlib.sha256(
                    (name + "-bytes").encode()).hexdigest(),
                "date": "2026-11-25", "recorded_by": "test",
                "sealed_on": "2026-11-25T09:00:00+00:00",
                "attestations": attest(
                    stage, X2={"status": "waived",
                               "waiver": "W-SC"})}

    w = RegisterWorld([])
    scoped = w.row("W-SC", "X2",
                   w.rel(w.record) + " (voice stage only)")
    w6 = RegisterWorld([scoped])
    errs = topic_errors(w6, waiver_entry("text_lock"),
                        stage="text_lock")
    check("B17-A2-2 a voice-scoped waiver row is inert at "
          "text_lock",
          any("scoped to the voice stage only" in e for e in errs),
          errs)
    errs = topic_errors(w6, waiver_entry("voice"), stage="voice")
    check("B17-A2-2b the same row stands at its own stage",
          not any("waiver" in e for e in errs), errs)
    w.close()
    w6.close()

    # A2-3: the NA path/stage gap (Opus F1/F2 sub-item) —
    # _na_register_errors previously checked rule + expiry
    # only. A row naming another record no longer stands.
    def na_entry():
        return {"artifact": "plan.md",
                "sha256": hashlib.sha256(
                    b"plan.md-bytes").hexdigest(),
                "date": "2026-11-25", "recorded_by": "test",
                "sealed_on": "2026-11-25T09:00:00+00:00",
                "attestations": attest(
                    "topic", T1={"status": "na", "reason": "r",
                                 "register": "W-NA"})}

    w = RegisterWorld([])
    w7 = RegisterWorld([w.row("W-NA", "T1", w.rel(w.other_record))])
    errs = topic_errors(w7, na_entry())
    check("B17-A2-3 an NA row naming another record does "
          "not stand",
          any("not this record" in e for e in errs), errs)
    w8 = RegisterWorld([w.row("W-NA", "T1", w.rel(w.record))])
    errs = topic_errors(w8, na_entry())
    check("B17-A2-3b control: an NA row naming this record "
          "stands",
          not any("register" in e for e in errs), errs)
    w.close()
    w7.close()
    w8.close()

    # A2-4: no-expires row — the register's own structural
    # validation makes the claim unverifiable (no expiry,
    # no waiver); the claim refuses, never goes eternal.
    w = RegisterWorld([])
    bad = w.row("W-NX", "BACKFILL", w.rel(w.record))
    del bad["expires"]
    w9 = RegisterWorld([bad])
    errs = topic_errors(w9, backfill_entry(backfill_register="W-NX"))
    check("B17-A2-4 a row without expires never excuses "
          "(register defective at the claim)",
          any("more than 24 hours" in e for e in errs), errs)
    w.close()
    w9.close()

    # A2-5: DuckA-F2 — receipt stripped, a stored layer FAIL,
    # a loud override excusing receipt_stripped. The stored
    # FAIL is now read on the receipt-era path and stands.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        rec = tm.build_current_record(pkt)
        rec["layers"]["geometry"] = "FAIL"
        rec.pop("receipt", None)
        tm.seal(rec)
        entry = tm.write_packet(pkt, rec)
        (pkt / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry["preflight"]["sha256"],
                "excuses": ["receipt_stripped"],
                "reason": "receipt lost in transit",
                "by": "test", "date": "2026-11-25"}]}))
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-A2-5 DuckA-F2: stripped receipt + override "
              "no longer silences a stored layer FAIL",
              any("geometry" in e and "FAIL" in e for e in errs),
              errs)
        # Control (the Batch 15 B3 / Batch 16 S4d boundary,
        # unchanged): honest layers + stripped receipt + the
        # same override still seals — receipt_stripped stays
        # the override's legitimate domain.
        pkt = Path(td) / "control"
        pkt.mkdir()
        rec = tm.build_current_record(pkt)
        rec.pop("receipt", None)
        tm.seal(rec)
        entry = tm.write_packet(pkt, rec)
        (pkt / "overrides.json").write_text(json.dumps(
            {"overrides": [{
                "gate": "D6",
                "preflight_sha256": entry["preflight"]["sha256"],
                "excuses": ["receipt_stripped"],
                "reason": "receipt lost in transit",
                "by": "test", "date": "2026-11-25"}]}))
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-A2-5b control: honest record, receipt "
              "stripped + override -> seals (H6 boundary "
              "intact)", errs == [], errs)


# ---------------------------------------------------------------
# B17-11 — authority + era pinning: the H13 floor unconditional
# (DuckA-F13), governance from seal format not stamp dates
# (S-6/DuckA-F6), markerless governed records get the full
# check set (CP-1), adjudication ordering by ancestry (CP-2),
# the gate->row mapping completed (CP-3), and still_preflight
# stamps what it executed (S-4).
# ---------------------------------------------------------------

def strip_face(rec):
    rec = json.loads(json.dumps(rec))
    rec.get("layers", {}).pop("face_overlap", None)
    rec.pop("face_check", None)
    rec.pop("manifest_540p_sha256", None)
    rec.get("receipt", {}).get("tools", {}).pop(
        "face_overlap.py", None)
    return rec


def b17_11():
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        # A11-1 DuckA-F13: a receipt-era, non-face-era record
        # stamped "2.9" (and the ±1 variant "2.7") — the stamp
        # used to select the regime and silence the H13 floor.
        for stamp in ("2.9", "2.7"):
            rec = strip_face(tm.build_current_record(pkt))
            rec["version"] = stamp
            tm.seal(rec)
            entry = tm.write_packet(pkt, rec)
            errs = E._d6_machine_errors(entry, pkt)
            check("B17-A11-1 DuckA-F13: H13 floor fires with "
                  "version stamp " + stamp + " (stamp no "
                  "longer selects the regime)",
                  any("no face-era content" in e for e in errs),
                  errs)
        # Control: face content present, stamp "2.9" — the
        # stamp is ignored in the honest direction too.
        rec = tm.build_current_record(pkt)
        rec["version"] = "2.9"
        tm.seal(rec)
        entry = tm.write_packet(pkt, rec)
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-A11-1b control: current-shape record with "
              "a 2.9 stamp passes", errs == [], errs)

    # A11-2 S-6/DuckA-F6: a full-timestamp first seal dated
    # before the governance cutoff is governed (the format
    # postdates the cutoff); a date-only seal of the same
    # day stays grandfathered (the shipped E1-E8 shape).
    base = {"artifact": "plan.md",
            "sha256": hashlib.sha256(b"plan.md-bytes").hexdigest(),
            "date": "2026-11-20", "recorded_by": "test",
            "attestations": attest("topic")}
    ts_entry = dict(base, sealed_on="2026-11-20T09:00:00+00:00")
    do_entry = dict(base, sealed_on="2026-11-20")
    check("B17-A11-2 S-6: timestamp seal predating the "
          "cutoff is governed",
          E._is_governed(ts_entry) is True)
    check("B17-A11-2b control: date-only seal of the same "
          "day stays grandfathered",
          E._is_governed(do_entry) is False)
    # Gate-level: the D6 machine leg over an era-less bound
    # record — governed entries get the era floor FAIL, the
    # date-only twin keeps the binding-level pass (the S-6
    # adjudication's own executed shape).
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        rec = {"tool": "still_preflight.py"}
        raw = (json.dumps(rec, indent=1) + "\n").encode()
        (pkt / "preflight.json").write_bytes(raw)
        binding = {"artifact": "preflight.json",
                   "sha256": hashlib.sha256(raw).hexdigest()}

        def d6_entry(seal, date_only=False):
            return {"artifact": "sample.mp4",
                    "sha256": hashlib.sha256(
                        b"sample.mp4-bytes").hexdigest(),
                    "date": "2026-11-20",
                    "recorded_by": "test",
                    "sealed_on": seal,
                    "preflight": binding,
                    "attestations": attest("scene_sample")}

        errs = E._d6_machine_errors(
            d6_entry("2026-11-20T09:00:00+00:00"), pkt)
        check("B17-A11-2c the backdated-timestamp entry is "
              "judged by the D6 machine leg (governed "
              "BLOCKED/FAIL, never the legacy pass)",
              len(errs) > 0
              and any("D6" in e for e in errs), errs)
        errs = E._d6_machine_errors(d6_entry("2026-11-20"), pkt)
        check("B17-A11-2d control: the date-only twin keeps "
              "the binding-level pass",
              errs == [], errs)

    # A11-3 CP-1: a markerless GOVERNED record receives the
    # A4 proof on the transition path (the adapters used to
    # gate on the marker alone); a markerless legacy record
    # stays vacuous (the shipped E3/E4/E5 shape).
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        (pkt / "lock.json").write_text(
            "The the bank held the gold.\n", encoding="utf-8")
        entry = {"artifact": "lock.json",
                 "sha256": hashlib.sha256(
                     (pkt / "lock.json").read_bytes()).hexdigest(),
                 "date": "2026-11-25", "recorded_by": "test",
                 "sealed_on": "2026-11-25T09:00:00+00:00",
                 "attestations": attest("text_lock")}
        markerless = {"schema": E.SCHEMA, "episode": "fixture",
                      "stages": {"text_lock": entry}}
        errs = E._stage_check_proof(markerless, "text_lock",
                                    entry, pkt)
        check("B17-A11-3 CP-1: markerless governed text_lock "
              "receives the A4 proof (doubled word caught)",
              len(errs) > 0, errs)
        legacy_entry = dict(entry, date="2026-11-20",
                            sealed_on="2026-11-20")
        legacy = {"schema": E.SCHEMA, "episode": "fixture",
                  "stages": {"text_lock": legacy_entry}}
        errs = E._stage_check_proof(legacy, "text_lock",
                                    legacy_entry, pkt)
        check("B17-A11-3b control: markerless legacy "
              "text_lock stays proof-vacuous",
              errs == [], errs)
        # The X7 date hole: a governed text_lock first-sealed
        # on the cutoff day (timestamp) binds the quote plan;
        # its date-only twin does not.
        check("B17-A11-3c CP-1: X7 binds a governed entry "
              "sealed on the cutoff day",
              E._x7_binds(dict(entry,
                               date="2026-11-24",
                               sealed_on="2026-11-24T09:00:00+00:00"))
              is True)
        check("B17-A11-3d control: X7 does not bind the "
              "date-only cutoff-day entry",
              E._x7_binds(dict(entry,
                               date="2026-11-24",
                               sealed_on="2026-11-24")) is False)

    # A11-4 CP-2: adjudication ordering by commit ancestry.
    # Manifest leg is covered end-to-end by
    # check_render_outcome_negative_tests.py; here the
    # SEGMENT leg: the entry's commit must precede-or-equal
    # the artifact hash's first citation in the packet.
    cr = load_tool("check_render")
    import subprocess as sp

    def git(cwd, *argv):
        return sp.run(["git", "-C", str(cwd), *argv],
                      capture_output=True, text=True)

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        git(repo, "init", "-q")
        git(repo, "config", "user.email", "t@example.invalid")
        git(repo, "config", "user.name", "b17")
        reg = repo / "adjudications.json"
        art_sha = "ab" * 32
        entry = {"id": "ADJ-1", "artifact_sha256": art_sha,
                 "recorded_on": "2026-11-25"}
        # citation first, entry second -> NOT pre-registered
        (repo / "record.md").write_text("cites " + art_sha + "\n")
        git(repo, "add", "record.md")
        git(repo, "commit", "-q", "-m", "citation")
        reg.write_text(json.dumps([entry]))
        git(repo, "add", "adjudications.json")
        git(repo, "commit", "-q", "-m", "entry after citation")
        ok, why = cr.adjudication_proof(
            reg, entry, art_sha, repo / "manifest.json", True,
            None)
        check("B17-A11-4 CP-2: entry committed after the "
              "artifact's first citation does not prove",
              ok is False, why)
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        git(repo, "init", "-q")
        git(repo, "config", "user.email", "t@example.invalid")
        git(repo, "config", "user.name", "b17")
        reg = repo / "adjudications.json"
        art_sha = "cd" * 32
        entry = {"id": "ADJ-2", "artifact_sha256": art_sha,
                 "recorded_on": "2020-01-01"}
        reg.write_text(json.dumps([entry]))
        git(repo, "add", "adjudications.json")
        git(repo, "commit", "-q", "-m", "entry first")
        (repo / "record.md").write_text("cites " + art_sha + "\n")
        git(repo, "add", "record.md")
        git(repo, "commit", "-q", "-m", "citation after")
        ok, why = cr.adjudication_proof(
            reg, entry, art_sha, repo / "manifest.json", True,
            None)
        check("B17-A11-4b CP-2: entry committed before the "
              "first citation proves (its recorded_on, "
              "forged to 2020, is not a proof input)",
              ok is True, why)

    # A11-5 CP-3: the gate->row mapping names the sync_offset
    # gate and the render_chunks tool.
    plan = (ROOT / "docs" / "CONTROL-PLAN.md").read_text(
        encoding="utf-8")
    block = plan.split("```json", 1)[1].split("```", 1)[0]
    mapping = json.loads(block)
    check("B17-A11-5 CP-3: mapping carries "
          "final_gates:sync_offset and tool:render_chunks",
          "final_gates:sync_offset" in mapping
          and "tool:render_chunks" in mapping,
          sorted(k for k in mapping if "sync" in k
                 or "render_chunks" in k))

    # A11-6 S-4: still_preflight stamps the hashes of the
    # spec/limits it EXECUTED. Runs the real tool on the
    # Batch 1 minimal-episode harness with a custom --spec.
    import test_v211_batch1 as b1
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        assets, stills, narr = b1.preflight_episode(pkt)
        # EndCard-only episode: this environment has no face
        # detector (cv2 unavailable to the system python), so
        # a photo shot would land the run INCOMPLETE at the
        # face layer before any record is written. The S-4
        # behaviour (which bytes get stamped) is independent
        # of shot content.
        (pkt / "shotlist.json").write_text(json.dumps(
            {"shots": [{"shot_id": "T-END",
                        "template": "EndCard",
                        "start": 6.0, "end": 12.0,
                        "duration_s": 6.0,
                        "narration": {"cue_id": "C2"},
                        "props": {"card": {
                            "title": "THE LEDGER",
                            "subline": "Time And Ledger",
                            "reveal": [0.3, 0.9],
                            "out": 5.8}}}]}))
        (pkt / "cues.json").write_text(json.dumps(
            {"spans": [{"id": "C2", "span_start": 6.0,
                        "span_end": 12.0,
                        "text": "the ledger closes the story"}]}))
        spec_src = (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
                    / "src" / "deliverable-spec.json")
        shipped_spec = spec_src.read_bytes()
        custom = json.loads(shipped_spec)
        # B17-4 migration: the mutation moves a
        # surviving spec key (the loudness group left
        # the spec; the subject is the spec HASH the
        # preflight stamps, not the group).
        custom["media"]["width"] = 160
        custom_raw = json.dumps(custom).encode()
        (pkt / "custom-spec.json").write_bytes(custom_raw)
        tools = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
        r = sp.run(
            [sys.executable, str(tools / "still_preflight.py"),
             "--shotlist", str(pkt / "shotlist.json"),
             "--pool", str(pkt / "pool.json"),
             "--cues", str(pkt / "cues.json"),
             "--assets-dir", str(assets),
             "--stills-dir", str(stills),
             "--asr-words", str(pkt / "asr-words.json"),
             "--alignment", str(pkt / "narration-alignment.json"),
             "--narration", str(narr),
             "--spec", str(pkt / "custom-spec.json"),
             "--out", str(pkt / "preflight-record.json")],
            capture_output=True, text=True)
        rec_p = pkt / "preflight-record.json"
        got = None
        if rec_p.is_file():
            got = json.loads(rec_p.read_text())["receipt"]
        check("B17-A11-6 S-4: a custom --spec run stamps the "
              "EXECUTED spec's hash, not the shipped file's",
              r.returncode == 0 and got is not None
              and got.get("spec_sha256")
              == hashlib.sha256(custom_raw).hexdigest()
              and got.get("spec_sha256")
              != hashlib.sha256(shipped_spec).hexdigest(),
              (r.stdout + r.stderr)[-200:])


# ---------------------------------------------------------------
# B17-1 — the seal binds ONLY a signed, structurally valid,
# complete machine run record (S-3, DuckA-F3/F4/F5/F12,
# Hark S-F1/S-F6 run leg, seed r3v). Run records are minted
# ONLY through the real recorder (render_chunks), signing
# with this suite's OWN throwaway key (INV-3).
# ---------------------------------------------------------------

def sha(b):
    return hashlib.sha256(b).hexdigest()


class SealWorld:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.key = self.root / "throwaway-seal-key.txt"
        self.key.write_text("batch17-throwaway-key\n",
                            encoding="utf-8")
        self._old = os.environ.get("TAL_SEAL_HMAC_KEY_FILE")
        os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(self.key)
        self.rc = load_tool("render_chunks")

    def close(self):
        if self._old is None:
            os.environ.pop("TAL_SEAL_HMAC_KEY_FILE", None)
        else:
            os.environ["TAL_SEAL_HMAC_KEY_FILE"] = self._old
        self.tmp.cleanup()

    def fg(self, **kw):
        e = {"gate": "final_gates",
             "check_id": "final_gates:final", "section": "",
             "outcome": "PASS", "file_sha256": sha(b"film"),
             "spec_sha256": E._in_force_spec_sha256()}
        e.update(kw)
        return e

    def packet(self, name, entries, write_deliverable=True):
        pkt = self.root / name
        pkt.mkdir()
        if write_deliverable:
            (pkt / "final.mp4").write_bytes(b"film")
        self.rc.record_gate_outcomes(
            pkt / "run-record.json", entries)
        raw = (pkt / "run-record.json").read_bytes()
        doc = {"deliverable": {"sha256": sha(b"film")},
               "run_record": {"artifact": "run-record.json",
                              "sha256": sha(raw)}}
        (pkt / "full-render-record.json").write_text(
            json.dumps(doc), encoding="utf-8")
        return pkt

    def entry(self, sealed="2026-11-29T00:00:00+00:00"):
        return {"artifact": "full-render-record.json",
                "sealed_on": sealed, "date": sealed[:10]}

    def bind(self, pkt):
        """Re-bind the full-render record to the run
        record currently on disk (the Batch 16 hash leg),
        so a refusal below is the NEW leg's, not the
        hash leg's."""
        raw = (pkt / "run-record.json").read_bytes()
        doc = {"deliverable": {"sha256": sha(b"film")},
               "run_record": {"artifact": "run-record.json",
                              "sha256": sha(raw)}}
        (pkt / "full-render-record.json").write_text(
            json.dumps(doc), encoding="utf-8")


def b17_1():
    w = SealWorld()
    try:
        # A1-1: the honest recorder-minted record seals.
        pkt = w.packet("ok", [w.fg()])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-1 honest signed run record seals",
              errs == [], errs[:1])

        # A1-2: S-3 / Hark S-F1 — the hand-typed record
        # (Batch 16's S5z shape): PASS typed by hand,
        # spec "s"*64, never near the recorder. Refuses
        # at the signature leg.
        pkt = w.root / "handtyped"
        pkt.mkdir()
        (pkt / "final.mp4").write_bytes(b"film")
        raw = (json.dumps({"gate_outcomes": [w.fg(
            spec_sha256="s" * 64)]}, indent=1) + "\n").encode()
        (pkt / "run-record.json").write_bytes(raw)
        (pkt / "full-render-record.json").write_text(
            json.dumps({"deliverable": {"sha256": sha(b"film")},
                        "run_record": {
                            "artifact": "run-record.json",
                            "sha256": sha(raw)}}),
            encoding="utf-8")
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-2 hand-typed run record refuses "
              "(signature)", errs != []
              and "signature" in errs[0], errs[:1])

        # A1-3: a record edited AFTER the recorder signed
        # it (binding hash refreshed, so the Batch 16 leg
        # passes) refuses at the signature leg.
        pkt = w.packet("edited", [w.fg()])
        doc = json.loads((pkt / "run-record.json").read_text())
        doc["gate_outcomes"][0]["detail"] = "edited by hand"
        (pkt / "run-record.json").write_text(
            json.dumps(doc, indent=1) + "\n", encoding="utf-8")
        w.bind(pkt)
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-3 post-signing edit refuses "
              "(signature)", errs != []
              and "signature" in errs[0], errs[:1])

        # A1-4: signed under ANOTHER key refuses.
        pkt = w.packet("wrongkey", [w.fg()])
        other = w.root / "other-key.txt"
        other.write_text("a different key\n", encoding="utf-8")
        os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(other)
        try:
            errs = E._final_gates_binding_errors(w.entry(), pkt)
        finally:
            os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(w.key)
        check("B17-A1-4 record signed under another key "
              "refuses", errs != []
              and "signature" in errs[0], errs[:1])

        # A1-5: no key available at verify time = refusal
        # (no unkeyed fallback).
        pkt = w.packet("nokey", [w.fg()])
        os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(
            w.root / "does-not-exist.txt")
        try:
            errs = E._final_gates_binding_errors(w.entry(), pkt)
        finally:
            os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(w.key)
        check("B17-A1-5 absent key at verify refuses",
              errs != [] and "signature" in errs[0], errs[:1])

        # A1-6: DuckA-F4 — the final entry omitted, a
        # sibling PASS left behind: no verdict binds.
        pkt = w.packet("omitted", [{
            "gate": "check_render",
            "check_id": "check_render:overall",
            "section": "", "outcome": "PASS"}])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-6 omitted final_gates entry refuses",
              errs != [], errs[:1])

        # A1-7: completeness — a blocking sibling outcome
        # behind the PASS refuses.
        pkt = w.packet("siblingfail", [w.fg(), {
            "gate": "check_render",
            "check_id": "check_render:overall",
            "section": "", "outcome": "FAIL"}])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-7 sibling FAIL outcome refuses "
              "(completeness)", errs != []
              and "non-PASS" in errs[0], errs[:1])

        # A1-7b: ADJUDICATED / NOT_APPLICABLE siblings are
        # the recorder's honest non-verdicts — control.
        pkt = w.packet("siblingok", [w.fg(), {
            "gate": "determinism_check",
            "check_id": "spot-check", "section": "",
            "outcome": "NOT_APPLICABLE"}, {
            "gate": "check_render", "check_id": "check_render:B",
            "section": "", "outcome": "ADJUDICATED"}])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-7b ADJUDICATED/NOT_APPLICABLE siblings "
              "seal (control)", errs == [], errs[:1])

        # A1-8: DuckA-F5 / Hark S-F6 run leg — the spec
        # field deleted from the entry: the value compare
        # refuses (the Batch 16 presence check's hole).
        e = w.fg()
        del e["spec_sha256"]
        pkt = w.packet("nospec", [e])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-8 deleted spec_sha256 refuses "
              "(value compare)", errs != []
              and "spec_sha256" in errs[0], errs[:1])

        # A1-8b: ±1 field — a spec hash one digit off the
        # in-force spec refuses the same way.
        good = E._in_force_spec_sha256()
        off = ("0" if good[0] != "0" else "1") + good[1:]
        pkt = w.packet("offspec", [w.fg(spec_sha256=off)])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-8b one-digit-off spec hash refuses",
              errs != [] and "spec_sha256" in errs[0],
              errs[:1])

        # A1-9: DuckA-F12 — cross-file substitution: the
        # PASS names another file's hash.
        pkt = w.packet("crossfile",
                       [w.fg(file_sha256=sha(b"other"))])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-9 PASS for another file refuses",
              errs != [], errs[:1])

        # A1-9b: the named deliverable is absent from the
        # packet (DuckA-F5's empty-hash family): refuses
        # at the existence leg.
        pkt = w.packet("nodeliverable", [w.fg()],
                       write_deliverable=False)
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-9b deliverable absent from packet "
              "refuses", errs != []
              and "not a" in errs[0], errs[:1])

        # A1-9c: DuckA-F5's literal shape — BOTH hashes
        # the empty string, consistently typed: the
        # Batch 16 string compare passed it; the
        # existence leg refuses ("" names no file).
        pkt = w.packet("emptyhash", [w.fg(file_sha256="")])
        raw = (pkt / "run-record.json").read_bytes()
        (pkt / "full-render-record.json").write_text(
            json.dumps({"deliverable": {"sha256": ""},
                        "run_record": {
                            "artifact": "run-record.json",
                            "sha256": sha(raw)}}),
            encoding="utf-8")
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-9c empty-string deliverable hash "
              "refuses", errs != []
              and "not a" in errs[0], errs[:1])

        # A1-10: structural ±1 variants — an outcome
        # outside the vocabulary, minted through the
        # recorder verbatim, refuses as not-the-shape.
        pkt = w.packet("badoutcome",
                       [w.fg(outcome="PASS ")])
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-10 outcome outside the vocabulary "
              "refuses (structure)", errs != []
              and "recorder's shape" in errs[0], errs[:1])

        # A1-11: Hark seed r3v — the entry binds a
        # preflight record whose own layer reports FAIL:
        # refuses. Control: the same record with all
        # layers PASS seals.
        with tempfile.TemporaryDirectory() as td:
            pkt0 = Path(td)
            rec = tm.build_current_record(pkt0)
            rec["layers"]["geometry"] = "FAIL"
            tm.seal(rec)
            pf_raw = (json.dumps(rec, indent=1)
                      + "\n").encode()
            pkt = w.packet("r3v", [w.fg(
                preflight_sha256=sha(pf_raw))])
            (pkt / "preflight.json").write_bytes(pf_raw)
            errs = E._final_gates_binding_errors(
                w.entry(), pkt)
            check("B17-A1-11 bound FAIL preflight refuses "
                  "(r3v)", errs != []
                  and "preflight" in errs[0], errs[:1])
            rec["layers"]["geometry"] = "PASS"
            tm.seal(rec)
            pf_raw = (json.dumps(rec, indent=1)
                      + "\n").encode()
            pkt = w.packet("r3v-ok", [w.fg(
                preflight_sha256=sha(pf_raw))])
            (pkt / "preflight.json").write_bytes(pf_raw)
            errs = E._final_gates_binding_errors(
                w.entry(), pkt)
            check("B17-A1-11b bound PASS preflight seals "
                  "(r3v control)", errs == [], errs[:1])

        # A1-12: Hark S-medium — the deliverable present
        # only as a symlink OUT of the packet does not
        # count as present.
        pkt = w.packet("symlink", [w.fg()],
                       write_deliverable=False)
        outside = w.root / "outside.mp4"
        outside.write_bytes(b"film")
        (pkt / "final.mp4").symlink_to(outside)
        errs = E._final_gates_binding_errors(w.entry(), pkt)
        check("B17-A1-12 deliverable via escaping symlink "
              "refuses", errs != [], errs[:1])
        check("B17-A1-12b by-hash lookup skips the escape",
              E._find_packet_file_by_hash(pkt, sha(b"film"))
              is None)
    finally:
        w.close()


# ---------------------------------------------------------------
# B17-1 (render consumer) — the lean release contract's
# advisory excuse in render_chunks' preflight-record
# check. The seal excused advisory layers from c7bb683
# while this consumer kept refusing them, which blocked
# the E15 Gate 5 smoke: the same record fed the render
# and the seal must get the same answer from both.
# The base record is minted by the real writer-shape
# builder (test_trust_model.build_current_record) and
# then given the advisory layers, exactly as A1-11
# mutates it for the seal side.
# ---------------------------------------------------------------

def _b17_1_render_record():
    with tempfile.TemporaryDirectory() as td:
        rec = tm.build_current_record(Path(td))
    rec["layers"]["validator"] = "FAIL"
    rec["layers"]["face_overlap"] = "FAIL"
    rec["layers"]["zoom_framing"] = "FAIL"
    rec["face_check"] = {
        "tool": "face_overlap/2.11",
        "violations": [{"shot_id": "E99_01",
                        "rule": "text_over_face",
                        "frame": 10,
                        "detail": "plate covers the "
                                  "recorded face"}],
        "shots": []}
    rec["zoom_framing"] = {
        "status": "FAIL",
        "violations": [{"shot_id": "E99_01",
                        "rule": "eye_target",
                        "dy": 0.3}],
        "shots": [{"state": "FAIL"}]}
    rec["advisory"] = {
        "contract": "lean-release-contract/2026-12-06",
        "layers": {
            "validator": {"findings": [
                "E99_02: props.focal lies outside the "
                "recorded face box (focal-face audit, "
                "post-E8 fix build)"]},
            "face_overlap": {"findings": [
                "E99_01: rule text_over_face at frame 10 "
                "— plate covers the recorded face"]},
            "zoom_framing": {"findings": [
                "E99_01: rule eye_target (dy=0.3)"]}}}
    return rec


def b17_1_render():
    rc = load_tool("render_chunks")
    base = _b17_1_render_record()

    # R1: the E15 shape — three advisory FAILs under a
    # validated marking feed the render, and the seal's
    # mirror agrees (no drift between the consumers).
    rec = json.loads(json.dumps(base))
    check("B17-R1 marked advisory FAILs feed the render",
          rc.preflight_verdict_problems(rec) == [],
          rc.preflight_verdict_problems(rec))
    check("B17-R1b seal mirror agrees (no drift)",
          E._bound_preflight_verdict_errors(rec) == [],
          E._bound_preflight_verdict_errors(rec))

    # R2: the same FAILs with NO advisory section refuse
    # on both consumers, exactly as before the contract.
    rec = json.loads(json.dumps(base))
    del rec["advisory"]
    want = ["layer validator reports FAIL",
            "layer face_overlap reports FAIL",
            "layer zoom_framing reports FAIL"]
    check("B17-R2 unmarked advisory FAILs refuse (render)",
          rc.preflight_verdict_problems(rec) == want,
          rc.preflight_verdict_problems(rec))
    check("B17-R2b unmarked advisory FAILs refuse (seal)",
          E._bound_preflight_verdict_errors(rec) == want,
          E._bound_preflight_verdict_errors(rec))

    # R3: a blocking FAIL refuses beside excused advisory
    # FAILs; only the blocking layer is listed.
    rec = json.loads(json.dumps(base))
    rec["layers"]["geometry"] = "FAIL"
    check("B17-R3 blocking FAIL refuses beside excused "
          "advisory (render)",
          rc.preflight_verdict_problems(rec)
          == ["layer geometry reports FAIL"],
          rc.preflight_verdict_problems(rec))
    check("B17-R3b blocking FAIL refuses beside excused "
          "advisory (seal)",
          E._bound_preflight_verdict_errors(rec)
          == ["layer geometry reports FAIL"],
          E._bound_preflight_verdict_errors(rec))

    # R4: the marking validates but its face findings no
    # longer cover the record (a second violation the
    # marking does not list): only the face layer refuses.
    rec = json.loads(json.dumps(base))
    rec["face_check"]["violations"].append(
        {"shot_id": "E99_02", "rule": "text_over_face",
         "frame": 3, "detail": "a second violation"})
    check("B17-R4 short face marking refuses (render)",
          rc.preflight_verdict_problems(rec)
          == ["layer face_overlap reports FAIL"],
          rc.preflight_verdict_problems(rec))

    # R5: a validator finding without the focal stamp
    # excuses nothing, even beside a valid contract id.
    rec = json.loads(json.dumps(base))
    rec["advisory"]["layers"]["validator"] = {
        "findings": ["E99_03: claim C99 is not in the "
                     "ledger"]}
    check("B17-R5 unstamped validator finding refuses",
          rc.preflight_verdict_problems(rec)
          == ["layer validator reports FAIL"],
          rc.preflight_verdict_problems(rec))

    # R6: window gates and the receipt are not
    # advisory-capable — they refuse beside excused
    # advisory FAILs.
    rec = json.loads(json.dumps(base))
    rec["window_gates"] = {"text_hold": {"pass": False}}
    check("B17-R6 window gate refuses beside excused "
          "advisory",
          rc.preflight_verdict_problems(rec)
          == ["window gate text_hold reports pass=false"],
          rc.preflight_verdict_problems(rec))
    rec = json.loads(json.dumps(base))
    rec["receipt"] = {"exit_status": "failed"}
    check("B17-R6b receipt refuses beside excused advisory",
          rc.preflight_verdict_problems(rec)
          == ["receipt exit_status is 'failed', "
              "not 'complete'"],
          rc.preflight_verdict_problems(rec))


# ---------------------------------------------------------------
# Hark addendum — the seven items in Segment A territory,
# each executed against the real code before adjudication.
# ---------------------------------------------------------------

def b17_hark():
    # H-1 (S-F4d): format_library spellings "V2.11" and a
    # bare "2.11" claim the v2.11 era like "v2.11" does —
    # a backdated seal cannot shed the binding through
    # spelling. Control: the v2.10 spelling stays exempt.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        (pkt / "final.mp4").write_bytes(b"film")
        ent = {"artifact": "full-render-record.json",
               "sealed_on": "2026-11-20T00:00:00+00:00",
               "date": "2026-11-20"}
        for lib, binds in (
                ("Frozen Format v2.11 (kit main x)", True),
                ("Frozen Format V2.11 (kit main x)", True),
                ("Frozen Format 2.11 (kit main x)", True),
                ("Frozen Format v2.10 (kit main x)", False)):
            (pkt / "full-render-record.json").write_text(
                json.dumps({"format_library": lib,
                            "deliverable":
                            {"sha256": sha(b"film")}}),
                encoding="utf-8")
            errs = E._final_gates_binding_errors(ent, pkt)
            check("B17-H1 format_library " + lib.split()[2]
                  + (" binds" if binds else " stays exempt"),
                  (errs != []) == binds, errs[:1])

    # H-2 (S-F6 receipt leg): the H9 spec pair must
    # agree — exactly one present is a strip. Both
    # present with true values, and both absent (the
    # pre-H9 shape), are the honest controls.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        spec_hash = sha((ROOT / "TOOLCHAIN"
                         / "FROZEN_FORMAT_V1" / "src"
                         / "deliverable-spec.json"
                         ).read_bytes())
        loader_hash = sha((ROOT / "TOOLCHAIN"
                           / "FROZEN_FORMAT_V1" / "tools"
                           / "deliverable_spec.py"
                           ).read_bytes())

        def d6_with(receipt_mut):
            rec = tm.build_current_record(pkt)
            receipt_mut(rec["receipt"])
            tm.seal(rec)
            entry = tm.write_packet(pkt, rec)
            return E._d6_machine_errors(entry, pkt)

        errs = d6_with(lambda r: r.update(
            spec_sha256=spec_hash))
        check("B17-H2 spec_sha256 without the loader key "
              "refuses (pair)", errs != []
              and any("only one of the spec binding pair"
                      in e for e in errs), errs[:1])
        errs = d6_with(lambda r: r["tools"].update(
            {"deliverable_spec.py": loader_hash}))
        check("B17-H2b loader key without spec_sha256 "
              "refuses (pair)", errs != []
              and any("only one of the spec binding pair"
                      in e for e in errs), errs[:1])

        def both(r):
            r.update(spec_sha256=spec_hash)
            r["tools"].update(
                {"deliverable_spec.py": loader_hash})
        errs = d6_with(both)
        check("B17-H2c the honest pair seals (control)",
              errs == [], errs[:1])
        errs = d6_with(lambda r: None)
        check("B17-H2d pre-H9 pair-absent receipt seals "
              "(control)", errs == [], errs[:1])

    # H-3 (S-F10): a full v2.2 shape whose unread keys
    # carry nulls is NOT pre-receipt evidence — values,
    # not presence. Control: the same shape with genuine
    # values is evidenced and passes at binding level.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        import window_gates as wg
        shotlist, manifest = tm.tiny_inputs()
        sl_raw = (json.dumps(shotlist, indent=1)
                  + "\n").encode()
        mf_raw = (json.dumps(manifest, indent=1)
                    + "\n").encode()
        (pkt / "shotlist.json").write_bytes(sl_raw)
        (pkt / "manifest.json").write_bytes(mf_raw)
        gates = wg.compute(shotlist, manifest,
                           tm.LIMITS)["window_gates"]
        base_rec = {
            "tool": "still_preflight.py", "version": "2.2",
            "shotlist_sha256": sha(sl_raw),
            "manifest_sha256": sha(mf_raw),
            "window_gates": gates,
            "layers": {k: "PASS" for k in E._V22_LAYERS}}
        nulls = dict(base_rec)
        nulls.update({
            "adjudications_sha256": None,
            "asr_words_sha256": None, "asset_mix": None,
            "created": None, "cues_sha256": None,
            "fps": None, "pack_dir": None,
            "pack_sha256": None, "pool_sha256": None,
            "probes": None, "stills": None,
            "stills_dir": None})
        tm.seal(nulls)
        check("B17-H3 null-valued v2.2 shape is not "
              "evidenced (S-F10)",
              not E._pre_receipt_evidenced(nulls))
        entry = tm.write_packet(pkt, nulls)
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-H3b null-valued v2.2 shape refuses on "
              "a governed entry", errs != [], errs[:1])
        genuine = dict(base_rec)
        genuine.update({
            "adjudications_sha256": sha(b"a"),
            "asr_words_sha256": sha(b"b"),
            "asset_mix": {}, "created":
            "2026-11-25T10:59:10+00:00",
            "cues_sha256": sha(b"c"), "fps": 30,
            "pack_dir": "packet",
            "pack_sha256": sha(b"d"),
            "pool_sha256": sha(b"e"), "probes": [],
            "stills": {}, "stills_dir": "stills"})
        tm.seal(genuine)
        check("B17-H3c genuine-valued v2.2 shape stays "
              "evidenced (control)",
              E._pre_receipt_evidenced(genuine))
        entry = tm.write_packet(pkt, genuine)
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-H3d genuine v2.2 record passes at "
              "binding level (control)", errs == [],
              errs[:1])

    # H-4 (S-medium, run_id): run_id is indeed never
    # read — and re-deriving it is disproven (the
    # lab-v29 receipt's run_id does not reproduce under
    # the current formula, so the check would refuse
    # genuine records). The identity binding that DOES
    # exist: a receipt-era record is bound to its
    # episode's locked narration — a copied record
    # refuses against a foreign narration.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        rec = tm.build_current_record(pkt)
        narr_a = sha(b"episode A locked narration")
        rec["narration_sha256"] = narr_a
        tm.seal(rec)
        entry = tm.write_packet(pkt, rec)
        narr_b = sha(b"episode B locked narration")
        errs_own = E._d6_machine_errors(
            entry, pkt, narration_sha256=narr_a)
        errs_foreign = E._d6_machine_errors(
            entry, pkt, narration_sha256=narr_b)
        check("B17-H4 copied record refuses against a "
              "foreign narration (identity binding)",
              errs_own == [] and errs_foreign != [],
              (errs_own[:1], errs_foreign[:1]))

    # H-5 (S-medium, overrides): an entry carrying the
    # seal-time overrides binding honors the file only
    # as sealed — a row appended afterwards is inert
    # and the BLOCKED item it names resurfaces. (The
    # stamp itself is written by record_stage; the
    # entry here is built by the suites' packet builder
    # and stamped with the same digest record_stage
    # writes.)
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        rec = tm.build_current_record(pkt, dirty=True)
        tm.seal(rec)
        entry = tm.write_packet(pkt, rec)
        ov = {"overrides": [{
            "gate": "D6",
            "preflight_sha256": entry["preflight"]["sha256"],
            "excuses": ["dirty_tree"],
            "reason": "named staleness accepted",
            "by": "owner", "date": "2026-11-28"}]}
        ov_raw = (json.dumps(ov, indent=1) + "\n").encode()
        (pkt / "overrides.json").write_bytes(ov_raw)
        entry["overrides_sha256"] = sha(ov_raw)
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-H5 overrides as sealed excuse "
              "dirty_tree (control)", errs == [], errs[:1])
        ov["overrides"].append({
            "gate": "D6",
            "preflight_sha256": entry["preflight"]["sha256"],
            "excuses": ["stale_tool"],
            "reason": "appended after the seal",
            "by": "red-team", "date": "2026-11-29"})
        (pkt / "overrides.json").write_text(
            json.dumps(ov, indent=1) + "\n", encoding="utf-8")
        errs = E._d6_machine_errors(entry, pkt)
        check("B17-H5b post-seal append is inert — the "
              "sealed excusal no longer applies",
              errs != [] and any("dirty" in e for e in errs),
              errs[:1])

    # H-6 (seed r6v): a quotation restated only in a
    # claim-ledger-shaped file under sources/ does NOT
    # verify — the ledger is not corpus wherever it
    # sits. Control: the same quote in a genuine source
    # file verifies.
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        quote = "The syndicate took the gold and vanished."
        plan = [{"text": quote, "source": "ledger"}]
        (pkt / "quotes.json").write_text(
            json.dumps(plan), encoding="utf-8")
        entry = {"date": "2026-11-26",
                 "sealed_on": "2026-11-26T00:00:00+00:00",
                 "evidence": {"files": {"quotes_plan": {
                     "artifact": "quotes.json",
                     "sha256": sha((pkt / "quotes.json")
                                   .read_bytes())}}}}
        (pkt / "sources").mkdir()
        (pkt / "sources" / "claim-ledger.csv").write_text(
            "claim,quote,source\n1,\"" + quote + "\",x\n",
            encoding="utf-8")
        errs = E._quote_errors(pkt, entry)
        check("B17-H6 quote sourced only from a ledger "
              "under sources/ refuses (r6v)", errs != [],
              errs[:1])
        (pkt / "sources" / "claim-ledger.csv").unlink()
        (pkt / "sources" / "memo.txt").write_text(
            "Contemporary memo: " + quote + "\n",
            encoding="utf-8")
        errs = E._quote_errors(pkt, entry)
        check("B17-H6b quote in a genuine source verifies "
              "(control)", errs == [], errs[:1])

    # H-7 (S-F4a): a null prev_digest on a NON-first
    # stage breaks the chain (the first stage's null is
    # the honest value and is not the construction).
    with tempfile.TemporaryDirectory() as td:
        pkt = Path(td)
        for n in ("plan.md", "comparison.md"):
            (pkt / n).write_bytes((n + "-bytes").encode())

        def ent(stage, art):
            return {"artifact": art,
                    "sha256": sha((art + "-bytes").encode()),
                    "date": "2026-11-25", "recorded_by": "t",
                    "sealed_on": "2026-11-25T09:00:00+00:00",
                    "attestations": attest(stage)}
        stages = {"topic": ent("topic", "plan.md"),
                  "comparison": ent("comparison",
                                    "comparison.md")}
        prev = None
        for st in E.STAGES:
            if st in stages:
                stages[st]["prev_digest"] = (
                    E._entry_digest(prev)
                    if prev is not None else None)
                prev = stages[st]
        record = {"schema": E.SCHEMA, "episode": "fixture",
                  "stage_rules": E.RULES_MARKER,
                  "stages": stages}
        record["state_sha256"] = E._seal(record)
        p = pkt / "episode-state.json"
        p.write_text(json.dumps(record, indent=1) + "\n",
                     encoding="utf-8")
        check("B17-H7 honest chain verifies (control)",
              E._chain_errors(E.load(p)) == [])
        record["stages"]["comparison"]["prev_digest"] = None
        record["state_sha256"] = E._seal(record)
        p.write_text(json.dumps(record, indent=1) + "\n",
                     encoding="utf-8")
        check("B17-H7b null prev_digest mid-chain refuses "
              "(S-F4)", E._chain_errors(E.load(p)) != [])


def main():
    b17_1()
    b17_1_render()
    b17_2()
    b17_11()
    b17_hark()
    failed = [n for n, ok in RESULTS if not ok]
    print()
    print("%d/%d Batch 17 Segment A checks pass"
          % (len(RESULTS) - len(failed), len(RESULTS)))
    if failed:
        print("FAILURES: " + "; ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
