#!/usr/bin/env python3
"""FROZEN FORMAT — regression tests for the post-E8 fix build's
still_preflight layers (workstream B1):

  BAD  E8's sealed manifest through tools/window_gates.py ->
       exit 1, plate_lead FAILS on exactly one pair: E8_09's
       value-plate vs its value (gated lead 3.60 s from full
       opacity; raw lead 3.77 s — the addendum's figure)
  GOOD every other E8 plate passes, including the E8_58
       boundary pair (raw lead 0.33 s over the 0.30 s limit,
       lead from full opacity 0.17 s — PASS, which is what
       settles the full-opacity convention)
  GOOD E8's other window gates (text_hold, band_draw,
       count_window, first_reveal) all pass on the sealed data
  BAD  the R7-F3 PoC at audit level: E8_55's real words-mode
       shot shifted +2.0 s — word_sync_audit passes it
       unshifted and FAILS it shifted
  BAD  the same class through still_preflight itself: E8_55
       shifted +1.0 s (a shift the validator/layout/geometry
       layers all pass) -> preflight FAILS at the word-sync
       layer and writes NO record; unshifted -> record
       written, word_sync + window_gates layers PASS
  GOOD the produced record's self-hash verifies
       (still_preflight --verify-record, exit 0)
  BAD  the same record with one byte flipped in a bound hash
       -> --verify-record exits 1
  GOOD the record binds stills provenance: a fingerprint over
       ALL stills in the dir (3 for the E8_55 fixture), not
       only the key still in probes

E8 data: ~/workspace/studio-work/runtime/e8/frozen/ when
present, else the kit packet copies in
docs/ledger/task/e8-panic-1792/ (shotlist + manifest only —
the preflight PoC needs the runtime pool/cues/assets/stills).

Usage: python3 tools/window_gates_negative_tests.py
Exit 0 when every expectation holds.
"""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import window_gates  # noqa: E402
import word_sync_audit as wsa  # noqa: E402

PREFLIGHT = HERE / "still_preflight.py"
WINDOW_GATES = HERE / "window_gates.py"
LIMITS = HERE.parent / "src" / "limits.json"
RUNTIME_E8 = Path.home() / "workspace/studio-work/runtime/e8/frozen"
PACKET_E8 = (HERE.parents[2] / "docs/ledger/task/e8-panic-1792")


def run(cmd):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True)


def e8_source():
    if (RUNTIME_E8 / "manifest.json").exists():
        return RUNTIME_E8
    return PACKET_E8


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    src = e8_source()
    shotlist = json.loads((src / "shotlist.json").read_text())
    manifest = json.loads((src / "manifest.json").read_text())
    limits = json.loads(LIMITS.read_text())

    # ---- text_hold window binding (v2.6 red-team A3) ---------
    # Two props in one shot carry the SAME text at different
    # windows; the manifest elements carry no role the props
    # claim, so identity cannot bind them — each must be judged
    # against the STRICTEST window. v2.5 bound both to the FIRST
    # text match (the long window) and PASSed a real D6 violation.
    def th(props, elements):
        mshots = [{"shot_id": "SX_01", "elements": elements}]
        sshots = {"SX_01": {"shot_id": "SX_01", "template": "DocPage",
                            "duration_s": 6.0, "props": props}}
        return window_gates.gate_text_hold(mshots, sshots, limits, 30)

    def tel(eid, text, role=None):
        e = {"id": eid, "kind": "text", "text": text,
             "frames": {"from": 0, "to": 180}}
        if role:
            e["role"] = role
        return e

    # ---- word definition (v2.6 red-team G5) ------------------
    # A standalone dash is punctuation, not a word: the label
    # "WALL STREET — THE BROKERS' GROUND" is 5 documented words
    # (needs 2.00 s); its 2.20 s hold is valid. v2.5 counted
    # whitespace tokens (6 -> 2.40 s) and false-FAILed it.
    expect("G5 word_count uses the documented definition "
           "(dash/bullet/slash tokens are not words)",
           window_gates.word_count("WALL STREET — THE BROKERS' GROUND") == 5
           and window_gates.word_count("a / b — c") == 3
           and window_gates.word_count("$10.2B and 1,832") == 3,
           str(window_gates.word_count("WALL STREET — THE BROKERS' GROUND")))
    dash = th({"label": {"text": "WALL STREET — THE BROKERS' GROUND",
                         "reveal": [0.0, 1.0], "out": 3.2}},
              [tel("SX_01:value-label",
                   "WALL STREET — THE BROKERS' GROUND", "value-label")])
    expect("G5 dash label with a valid 2.20 s hold PASSes "
           "text_hold", dash["status"] == "pass",
           json.dumps(dash)[:300])

    dup = th({"caption_long": {"text": "Panic", "reveal": [0.0, 0.5],
                               "out": 5.0},
              "caption_short": {"text": "Panic", "reveal": [0.0, 0.5],
                                "out": 0.6}},
             [tel("SX_01:cap-A", "Panic"), tel("SX_01:cap-B", "Panic")])
    expect("BAD (A3) duplicate-text shot: short-hold element is "
           "judged against the strictest window -> text_hold FAILs",
           dup["status"] == "fail" and dup["checked"] == 2
           and len(dup["violations"]) == 2,
           json.dumps(dup)[:300])

    ctl = th({"caption_short": {"text": "Panic", "reveal": [0.0, 0.5],
                                "out": 0.6}},
             [tel("SX_01:cap-B", "Panic")])
    expect("BAD (A3) single short caption control still FAILs",
           ctl["status"] == "fail" and len(ctl["violations"]) == 1,
           json.dumps(ctl)[:300])

    legit = th({"caption_long": {"text": "Panic", "reveal": [0.0, 0.5],
                                 "out": 5.0},
                "caption_short": {"text": "Panic", "reveal": [0.0, 0.5],
                                  "out": 4.0}},
               [tel("SX_01:cap-A", "Panic"), tel("SX_01:cap-B", "Panic")])
    expect("GOOD (A3) duplicate text with both holds sufficient "
           "PASSes", legit["status"] == "pass" and legit["checked"] == 2,
           json.dumps(legit)[:300])

    # Identity binding: the same text on props.caption (short,
    # violating) and props.label (long) — the caption element
    # binds to its OWN window by role and fails; the value-label
    # element binds to the label window and passes. Strictest-for-
    # all would fail both; first-match would pass both.
    ident = th({"caption": {"text": "1792", "reveal": [0.0, 0.5],
                            "out": 0.6},
                "label": {"text": "1792", "reveal": [0.0, 0.5],
                          "out": 5.0}},
               [tel("SX_01:caption", "1792", "caption"),
                tel("SX_01:value-label", "1792", "value-label")])
    expect("BAD (A3) identity binding: caption element fails on "
           "its own short window, value-label passes on its own",
           ident["status"] == "fail" and len(ident["violations"]) == 1
           and ident["violations"][0]["element"] == "SX_01:caption",
           json.dumps(ident)[:300])

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---- window gates CLI on E8's sealed data -------------
        out = td / "e8-window-gates.json"
        r = run([sys.executable, WINDOW_GATES,
                 "--shotlist", src / "shotlist.json",
                 "--manifest", src / "manifest.json",
                 "--out", out])
        wg = json.loads(out.read_text())["window_gates"] \
            if out.exists() else {}
        pl = wg.get("plate_lead") or {}
        viols = pl.get("violations") or []
        expect("BAD E8 window-gates CLI exits 1 on the sealed "
               "manifest (E8_09 plate lead)",
               r.returncode == 1 and pl.get("status") == "fail",
               f"rc={r.returncode} stderr={r.stderr[-300:]}")
        expect("E8 plate_lead fails on exactly one pair: "
               "E8_09 value-plate vs value, gated lead 3.60 s / "
               "raw lead 3.77 s",
               len(viols) == 1
               and viols[0]["shot_id"] == "E8_09"
               and viols[0]["backed"] == "E8_09:value"
               and abs(viols[0]["lead_s"] - 3.60) < 0.01
               and abs(viols[0]["raw_lead_s"] - 3.77) < 0.01,
               json.dumps(viols)[:400])
        expect("GOOD every other E8 window gate passes on the "
               "sealed data (band_draw, count_window, first_reveal)",
               all((wg.get(n) or {}).get("status") == "pass"
                   for n in ("count_window", "first_reveal"))
               # v2.11 (CE-6, F-42): E8's sealed data carries
               # no band subjects at all (zero kind="band"
               # manifest elements, zero bandWindow props —
               # counted in the packet), so band_draw's
               # verdict is the derived NOT_APPLICABLE, not
               # the v2.10 vacuous "pass" over zero checked.
               and (wg.get("band_draw") or {}).get("status")
               in ("pass", "not_applicable"),
               json.dumps({n: (wg.get(n) or {}).get("status")
                           for n in wg})[:300])
        # v2.7 (harvest-6 RT-06): credits are D6-checked, and
        # E8's sealed credits predate the rule — text_hold now
        # FAILs on exactly the four under-held credits and
        # nothing else. Pinning the named outcome: a new-rule
        # failure on pre-rule sealed data is a recorded result,
        # not a silent expectation edit.
        th = wg.get("text_hold") or {}
        thv = th.get("violations") or []
        expect("E8 text_hold fails on exactly its four "
               "under-held credits (v2.7 credit rule, sealed "
               "data predates it)",
               th.get("status") == "fail" and len(thv) == 4
               and {v["shot_id"] for v in thv}
               == {"E8_04", "E8_08", "E8_13", "E8_21"}
               and all("credit" in (v.get("detail") or "")
                       for v in thv),
               json.dumps(thv)[:400])

        # E8_58 boundary pair, measured directly: raw lead
        # 0.33 s > 0.30 s limit, lead from full opacity 0.17 s.
        rec = window_gates.compute(shotlist, manifest, limits)
        pairs = []
        fps = manifest["env"]["fps"]
        for shot in manifest["shots"]:
            if shot["shot_id"] != "E8_58":
                continue
            plate = next(e for e in shot["elements"]
                         if e["id"] == "E8_58:value-plate")
            value = next(e for e in shot["elements"]
                         if e["id"] == "E8_58:value")
            raw = (value["frames"]["from"]
                   - plate["frames"]["from"]) / fps
            lead = (value["frames"]["from"]
                    - (plate["frames"]["from"]
                       + window_gates.PLATE_FADE_FRAMES)) / fps
            pairs.append((raw, lead))
        expect("GOOD E8_58 boundary pair passes under the "
               "full-opacity convention (raw 0.33 s, gated "
               "0.17 s <= 0.30 s) and is not among the violations",
               pairs and abs(pairs[0][0] - 0.33) < 0.01
               and abs(pairs[0][1] - 0.17) < 0.01
               and pairs[0][1] <= pl.get("limit_s", 0.3)
               and not any(v["shot_id"] == "E8_58" for v in viols),
               f"pairs={pairs}")

        # ---- R7-F3 PoC at audit level (+2.0 s, the triage's
        # exact construction): ASR onsets = the original `at`s.
        shot55 = next(s for s in shotlist["shots"]
                      if s["shot_id"] == "E8_55")
        words = shot55["props"]["statement"]["words"]
        asr = [{"word": w["text"],
                "start": shot55["start"] + w["at"],
                "end": shot55["start"] + w["at"] + 0.2}
               for w in words]
        # PM-B13-5: the word-sync tolerance pair migrated
        # to the ONE deliverable spec (W5); the suite's
        # expectation source follows the keys.
        spec_doc = json.loads(
            (HERE.parent / "src"
             / "deliverable-spec.json").read_text())
        ws_early = spec_doc["word_sync"]["early_tolerance_s"]
        ws_late = spec_doc["word_sync"]["late_tolerance_s"]
        v0, _ = wsa.audit({"shots": [shot55]}, asr,
                          ws_early, ws_late)
        expect("GOOD word_sync_audit passes E8_55 unshifted",
               v0 == [], "; ".join(v0[:3]))
        shifted = copy.deepcopy(shot55)
        for w in shifted["props"]["statement"]["words"]:
            w["at"] = round(w["at"] + 2.0, 3)
        v2, _ = wsa.audit({"shots": [shifted]}, asr,
                          ws_early, ws_late)
        expect("BAD word_sync_audit FAILS E8_55 shifted +2.0 s "
               "(every word 2.00 s after its spoken onset)",
               len(v2) == len(words)
               and all("2.00s AFTER" in v for v in v2),
               "; ".join(v2[:3]))

        # ---- the same class through still_preflight itself --
        if not (RUNTIME_E8 / "pool.json").exists():
            expect("E8 runtime pool/cues/assets present for "
                   "the preflight PoC", False,
                   f"{RUNTIME_E8} incomplete")
        else:
            cues = json.loads((RUNTIME_E8 / "cues.json").read_text())
            key = "spans" if "spans" in cues else "sentences"
            sub = {key: [c for c in cues[key]
                         if c["id"] == shot55["narration"]["cue_id"]]}
            (td / "cues55.json").write_text(json.dumps(sub))
            (td / "asr55.json").write_text(json.dumps(
                {"words": asr}))
            # v2.12 item 9: the fixture's sealed alignment
            # binds this stream (master mode).
            (td / "narration-alignment.json").write_text(
                json.dumps(
                    {"schema": "narration-alignment.fixture",
                     "asr_sha256": hashlib.sha256(
                         (td / "asr55.json").read_bytes()
                     ).hexdigest()}))
            stills = td / "stills55"
            stills.mkdir()
            for f in (RUNTIME_E8 / "stills").glob("E8_55*"):
                shutil.copy(f, stills / f.name)

            # Gate repair Z3 (2026-12-04): E8_55's backing
            # carries no face (the face layer reports 0
            # protected faces on it) — under the repaired
            # zoom layer that absence must be attested by a
            # no_face adjudication row, as a real episode
            # now records it.
            face_adj55 = td / "face-adjudications55.json"
            face_adj55.write_text(json.dumps(
                [{"shot_id": "E8_55", "kind": "no_face",
                  "basis": "the E8_55 backing carries no "
                           "face (face layer: 0 protected "
                           "faces)"}]))

            def preflight(shot, name):
                sl_p = td / f"sl-{name}.json"
                sl_p.write_text(json.dumps({"shots": [shot]}))
                rec_p = td / f"record-{name}.json"
                r = run([sys.executable, PREFLIGHT,
                         "--shotlist", sl_p,
                         "--pool", RUNTIME_E8 / "pool.json",
                         "--cues", td / "cues55.json",
                         "--assets-dir",
                         RUNTIME_E8 / "pool-src-files",
                         "--stills-dir", stills,
                         "--asr-words", td / "asr55.json",
                         "--face-adjudications", face_adj55,
                         "--alignment",
                         td / "narration-alignment.json",
                         # v2.11 (CE-4, F-39): the sealed E8
                         # narration from the repo packet —
                         # no record is written without it.
                         "--narration",
                         PACKET_E8 / "narration.md",
                         "--out", rec_p])
                return r, rec_p

            r, rec_p = preflight(shot55, "good")
            record = json.loads(rec_p.read_text()) \
                if rec_p.exists() else {}
            expect("GOOD still_preflight passes E8_55 unshifted "
                   "and the record carries the word_sync + "
                   "window_gates layers and the window_gates "
                   "section",
                   r.returncode == 0
                   and record.get("layers", {}).get("word_sync")
                   == "PASS"
                   and record.get("layers", {}).get("window_gates")
                   == "PASS"
                   and set(record.get("window_gates") or {})
                   == {"plate_lead", "text_hold", "band_draw",
                       "count_window", "first_reveal"},
                   r.stdout[-400:] + r.stderr[-400:])
            expect("GOOD the record binds stills provenance: "
                   "fingerprint + one entry per still in the "
                   "dir (3), beyond the single key-still probe",
                   (record.get("stills") or {}).get("count") == 3
                   and len((record.get("stills") or {})
                           .get("files") or []) == 3
                   and bool((record.get("stills") or {})
                            .get("fingerprint"))
                   and len(record.get("probes") or []) == 1,
                   json.dumps(record.get("stills"))[:300])

            r = run([sys.executable, PREFLIGHT,
                     "--verify-record", rec_p])
            expect("GOOD the produced record's self-hash "
                   "verifies (--verify-record exit 0)",
                   r.returncode == 0 and "self-hash OK" in r.stdout,
                   r.stdout + r.stderr)
            tampered = td / "record-tampered.json"
            raw = rec_p.read_text()
            i = raw.index('"pack_sha256": "') + len('"pack_sha256": "')
            raw = raw[:i] + ("0" if raw[i] != "0" else "1") + raw[i + 1:]
            tampered.write_text(raw)
            r = run([sys.executable, PREFLIGHT,
                     "--verify-record", tampered])
            expect("BAD the same record with one byte flipped "
                   "fails --verify-record",
                   r.returncode == 1, r.stdout + r.stderr)

            # +1.0 s: a shift the validator, layout and
            # geometry layers all pass (the +2.0 s shift
            # breaks the layout tail rule first) — the
            # word-sync layer must be what stops it.
            shifted1 = copy.deepcopy(shot55)
            for w in shifted1["props"]["statement"]["words"]:
                w["at"] = round(w["at"] + 1.0, 3)
            r, rec_bad = preflight(shifted1, "shifted")
            expect("BAD still_preflight FAILS E8_55 shifted "
                   "+1.0 s at the word-sync layer (validator, "
                   "layout, geometry PASS first) and writes "
                   "no record",
                   r.returncode == 1
                   and "validator PASS" in r.stdout
                   and "geometry PASS" in r.stdout
                   and "FAIL at word-sync" in r.stdout
                   and not rec_bad.exists(),
                   r.stdout[-500:] + r.stderr[-200:])

            # missing --asr-words fails closed:
            sl_p = td / "sl-noasr.json"
            sl_p.write_text(json.dumps({"shots": [shot55]}))
            r = run([sys.executable, PREFLIGHT,
                     "--shotlist", sl_p,
                     "--pool", RUNTIME_E8 / "pool.json",
                     "--cues", td / "cues55.json",
                     "--assets-dir", RUNTIME_E8 / "pool-src-files",
                     "--stills-dir", stills,
                     # v2.11 (CE-4): narration supplied so the
                     # run reaches the layer under test — the
                     # missing --asr-words, not F-39, is this
                     # case's variable. (v2.12 item 9: the
                     # alignment is supplied for the same
                     # reason — it must not become the variable
                     # either.)
                     "--alignment",
                     td / "narration-alignment.json",
                     "--narration", PACKET_E8 / "narration.md",
                     "--out", td / "record-noasr.json"])
            expect("BAD still_preflight without --asr-words "
                   "fails closed at the word-sync layer",
                   r.returncode == 1
                   and "FAIL at word-sync" in r.stdout
                   and not (td / "record-noasr.json").exists(),
                   r.stdout[-300:] + r.stderr[-200:])

    print()
    if fails:
        print(f"WINDOW-GATES NEGATIVE TESTS: FAIL ({len(fails)})")
        for f in fails:
            print(" -", f)
        return 1
    print("WINDOW-GATES NEGATIVE TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
