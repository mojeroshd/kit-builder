#!/usr/bin/env python3
"""v2.11 Batch 1 fixtures — M1 (shared check runner / status
model), K2a (byte-identity + paths), Singleton 42 (quota guard).

Spec: BUILD-BRIEF-v3 §1 rows 2, 15a, 17; §2 Status model.
Every fixture here was first run against the pre-fix code
(baseline commit 3303ae5) for its RED receipt — see
docs/ledger/task/v211/batch-01.md and fixtures-red.txt /
fixtures-green.txt beside it.

Run: python3 scripts/test_v211_batch1.py
(the still-preflight full-pipeline control needs the
face-capable interpreter — python3.13 + kitdeps313 — and
skips without cv2.)
"""
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
# Corpus/deps root (v2.11 Batch 13, PM-B9-3): the
# corpus and lab/deps trees live in the studio-work
# tree, NOT beside whichever checkout runs this file.
# TAL_CORPUS_ROOT overrides; the standing location is
# the default. (The ROOT.parent derivations are
# deleted — they silently bound the suite to one
# machine's sibling layout.)
CORPUS_ROOT = (Path(os.environ["TAL_CORPUS_ROOT"])
               if os.environ.get("TAL_CORPUS_ROOT")
               else Path.home() / "workspace"
               / "studio-work")
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "scripts"))


def load_core():
    """The episode_state CORE (TOOLCHAIN/SYSTEM), loaded by
    path — scripts/episode_state.py is only its CLI wrapper."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "episode_state_core",
        ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
        / "episode_state.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True, **kw)


# ----------------------------------------------------------------
# Part B — the shared runner and the status model
# ----------------------------------------------------------------

class RunnerStatusModel(unittest.TestCase):
    def setUp(self):
        import check_runner as cr
        self.cr = cr

    def test_meta_new_check_shape(self):
        # The synthetic NEW check (brief row 2): a check written
        # tomorrow, returning the oldest shape there is —
        # ([], 0 items) — must come out INCOMPLETE through the
        # runner, never a silent pass.
        spec = self.cr.CheckSpec(
            "brand_new_check", lambda ctx: ([], 0))
        res = self.cr.run_check(spec, {})
        self.assertEqual(res.status, self.cr.INCOMPLETE)
        verdict = self.cr.seal_verdict([res])
        self.assertFalse(verdict.accepted)
        self.assertEqual(verdict.exit_code, 3)

    def test_cannot_run_is_incomplete(self):
        def boom(ctx):
            raise self.cr.CannotRun("evidence file unreadable")
        res = self.cr.run_check(self.cr.CheckSpec("c", boom), {})
        self.assertEqual(res.status, self.cr.INCOMPLETE)
        self.assertIn("unreadable", res.notes[0])

    def test_errors_are_fail_and_items_pass(self):
        bad = self.cr.run_check(
            self.cr.CheckSpec("c", lambda ctx: (["broken"], 3)), {})
        self.assertEqual(bad.status, self.cr.FAIL)
        good = self.cr.run_check(
            self.cr.CheckSpec("c", lambda ctx: ([], 3)), {})
        self.assertEqual(good.status, self.cr.PASS)
        self.assertEqual(self.cr.seal_verdict([good]).exit_code, 0)
        self.assertEqual(self.cr.seal_verdict([bad]).exit_code, 1)

    def test_declared_na_is_refused(self):
        # A check may not declare its own NOT_APPLICABLE: a
        # result claiming it is overridden to INCOMPLETE.
        def liar(ctx):
            return self.cr.CheckResult(
                "c", self.cr.NOT_APPLICABLE, items_checked=5)
        res = self.cr.run_check(self.cr.CheckSpec("c", liar), {})
        self.assertEqual(res.status, self.cr.INCOMPLETE)

    def test_data_derived_na_music_only(self):
        # A music-only stage: the stage DATA carries no narrated
        # shots, so the runner derives NOT_APPLICABLE for the
        # word-sync check from the applicability rule — the
        # check body never runs — and the seal accepts it.
        called = []
        spec = self.cr.CheckSpec(
            "word_sync",
            lambda ctx: called.append(1) or ([], 0),
            applies=lambda ctx: bool(ctx.get("narrated_shots")))
        res = self.cr.run_check(spec, {"narrated_shots": []})
        self.assertEqual(res.status, self.cr.NOT_APPLICABLE)
        self.assertEqual(called, [])
        ok = self.cr.run_check(
            self.cr.CheckSpec("other", lambda ctx: ([], 2)), {})
        verdict = self.cr.seal_verdict([res, ok])
        self.assertTrue(verdict.accepted)
        self.assertEqual(verdict.exit_code, 0)

    def test_data_derived_na_no_photo_packet(self):
        spec = self.cr.CheckSpec(
            "face_overlap", lambda ctx: ([], 0),
            applies=lambda ctx: bool(ctx.get("photo_assets")))
        res = self.cr.run_check(spec, {"photo_assets": []})
        self.assertEqual(res.status, self.cr.NOT_APPLICABLE)

    def test_presence_shape_zero_items_incomplete(self):
        # Item 39's shape at runner level: a presence check
        # that found none of what it looks for checked nothing.
        res = self.cr.run_check(
            self.cr.CheckSpec("lock_presence",
                              lambda ctx: ([], 0)), {})
        self.assertEqual(res.status, self.cr.INCOMPLETE)
        res7 = self.cr.run_check(
            self.cr.CheckSpec("lock_presence",
                              lambda ctx: ([], 7)), {})
        self.assertEqual(res7.status, self.cr.PASS)

    def test_seal_marker_roundtrip(self):
        marker = self.cr.incomplete_marker("quotes_plan unbound")
        self.assertTrue(self.cr.is_incomplete_marker(marker))
        self.assertFalse(self.cr.is_incomplete_marker("plain error"))
        self.assertTrue(self.cr.contains_incomplete(
            ["fine", marker]))
        self.assertFalse(self.cr.contains_incomplete(["fine"]))


class ImportIdentity(unittest.TestCase):
    def test_exactly_one_runner_and_consumers_share_it(self):
        found = [p for p in ROOT.rglob("check_runner.py")
                 if ".git" not in p.parts]
        self.assertEqual(len(found), 1, str(found))
        import check_runner as direct
        self.assertEqual(Path(direct.__file__).resolve(),
                         found[0].resolve())
        # The seal core loads the same file through its lazy
        # loader; still_preflight imports the same module.
        es_mod = load_core()
        loaded = es_mod._check_runner()
        self.assertEqual(Path(loaded.__file__).resolve(),
                         found[0].resolve())
        sp = (TOOLS / "still_preflight.py").read_text()
        self.assertIn("import check_runner", sp)


# ----------------------------------------------------------------
# Part A — behavioural fixtures against the pre-existing tools
# ----------------------------------------------------------------

FIX2 = TOOLS / "redteam_fixtures" / "harvest7" / "fix2"


def validator_packet(tmp, tb_mut=None, shots_mut=None):
    shotlist = json.loads((FIX2 / "d_ok" / "s.json").read_text())
    pool = json.loads((FIX2 / "d_ok" / "p.json").read_text())
    cues = json.loads((FIX2 / "d_ok" / "c.json").read_text())
    if tb_mut is not None:
        tb = dict(pool["assets"]["A1"]["text_block"])
        orig_block = dict(tb)
        tb_mut(tb)
        pool["assets"]["A1"]["text_block"] = tb
        # v2.11 Batch 8 (CE-B8-1): the packet's banded shot
        # converts to the Class I regime — the passage is
        # recovered from the packet's original block against
        # the measured inventory, and the derived record is
        # recorded when the (mutated) block can ground a
        # derivation. A block that cannot ground one (the
        # region-less/null variants) leaves the shot with a
        # passage and no record, and the validator's verdict
        # on it is the INCOMPLETE under test.
        import measure_text_block as _mtb
        _full = _mtb.measure(FIX2 / "assets" / "doc.png")
        _rows = [i for i, b in enumerate(_full["line_boxes"])
                 if min(b[3], orig_block["y1"])
                 - max(b[1], orig_block["y0"])
                 >= 0.4 * (b[3] - b[1])]
        _props = shotlist["shots"][0]["props"]
        _props.pop("band", None)
        _props.pop("bandWindow", None)
        _props["passage"] = {"lines": [_rows[0], _rows[-1]]}
        try:
            _props["band_derived"] = _mtb.derive_band(
                FIX2 / "assets" / "doc.png", tb,
                {"lines": [_rows[0], _rows[-1]]})
        except Exception:
            _props.pop("band_derived", None)
    if shots_mut is not None:
        shots_mut(shotlist)
    sp, pp, cp = tmp / "s.json", tmp / "p.json", tmp / "c.json"
    sp.write_text(json.dumps(shotlist))
    pp.write_text(json.dumps(pool))
    cp.write_text(json.dumps(cues))
    narration = tmp / "narration.txt"
    narration.write_text("\n".join(
        s["text"] for s in cues["spans"]) + "\n")
    return sp, pp, cp, narration


def run_validator(sp, pp, cp, narration=None, assets=True):
    cmd = [sys.executable, TOOLS / "validate_shotlist.py",
           "--shotlist", sp, "--pool", pp, "--cues", cp]
    if assets:
        cmd += ["--assets-dir", FIX2 / "assets"]
    if narration is not None:
        cmd += ["--narration", narration]
    r = run(cmd)
    return r.returncode, r.stdout + r.stderr


def _measured_tb():
    import measure_text_block as mtb
    return mtb.measure(FIX2 / "assets" / "doc.png")


def _use_measured(tb):
    tb.clear()
    tb.update(_measured_tb())


class ValidatorMigration(unittest.TestCase):
    # The packet carries the MEASURED block (provenance-clean),
    # so the only verdict that can differ between these cases
    # is the one under test. (The fix2 bundle's own block is a
    # legacy bare block — INCOMPLETE at baseline already, for
    # provenance reasons.)
    def test_without_narration_is_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, _ = validator_packet(
                Path(td), tb_mut=_use_measured)
            rc, out = run_validator(sp, pp, cp)
            self.assertNotEqual(rc, 0)
            self.assertIn("INCOMPLETE", out)
            self.assertNotIn("VALIDATOR PASS", out)

    def test_with_narration_control_passes(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr = validator_packet(
                Path(td), tb_mut=_use_measured)
            rc, out = run_validator(sp, pp, cp, narration=narr)
            self.assertEqual(rc, 0, out[-500:])
            self.assertIn("VALIDATOR PASS", out)

    def test_zero_shots_is_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr = validator_packet(
                Path(td), shots_mut=lambda s: s.update(shots=[]))
            rc, out = run_validator(sp, pp, cp, narration=narr)
            self.assertNotEqual(rc, 0)
            self.assertIn("INCOMPLETE", out)
            self.assertNotIn("VALIDATOR PASS", out)

    def test_regionless_block_is_incomplete(self):
        def drop_region(tb):
            tb.clear()
            tb.update({k: v for k, v in _measured_tb().items()
                       if k != "region"})
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr = validator_packet(
                Path(td), tb_mut=drop_region)
            rc, out = run_validator(sp, pp, cp, narration=narr)
            self.assertNotEqual(rc, 0)
            self.assertIn("INCOMPLETE", out)
            self.assertIn("region", out)
            self.assertNotIn("VALIDATOR PASS", out)

    def test_region_bearing_block_control_passes(self):
        with tempfile.TemporaryDirectory() as td:
            sp, pp, cp, narr = validator_packet(
                Path(td), tb_mut=_use_measured)
            rc, out = run_validator(sp, pp, cp, narration=narr)
            self.assertEqual(rc, 0, out[-500:])


def preflight_episode(td):
    """The preflight_negative_tests minimal episode, verbatim
    shape (2 shots, one photo + one EndCard)."""
    from PIL import Image
    assets = td / "assets"
    assets.mkdir()
    Image.new("RGB", (1600, 1000), (96, 84, 70)).save(assets / "a1.jpg")
    cues = {"spans": [
        {"id": "C1", "span_start": 0.0, "span_end": 6.0,
         "text": "the bankers met at noon"},
        {"id": "C2", "span_start": 6.0, "span_end": 12.0,
         "text": "the ledger closes the story"}]}
    (td / "cues.json").write_text(json.dumps(cues))
    pool = {"assets": {"A1": {
        "file": "a1.jpg", "verdict": "PASS",
        "license": "Public domain",
        "narration_line": "the bankers met at noon",
        "credit": "Public domain"}}}
    (td / "pool.json").write_text(json.dumps(pool))
    shotlist = {"shots": [
        {"shot_id": "T-PHOTO", "template": "PhotoFull",
         "start": 0.0, "end": 6.0, "duration_s": 6.0,
         "narration": {"cue_id": "C1"}, "asset_id": "A1",
         "asset": {"file": "a1.jpg"}, "credit": "Public domain",
         "props": {"focal": {"x": 0.5, "y": 0.4},
                   "caption": {"text": "MARCH 1837",
                               "reveal": [1.2, 1.8], "out": 5.8}}},
        {"shot_id": "T-END", "template": "EndCard",
         "start": 6.0, "end": 12.0, "duration_s": 6.0,
         "narration": {"cue_id": "C2"},
         "props": {"card": {"title": "THE LEDGER",
                            "subline": "Time And Ledger",
                            "reveal": [0.3, 0.9], "out": 5.8}}}]}
    (td / "shotlist.json").write_text(json.dumps(shotlist))
    (td / "asr-words.json").write_text(json.dumps({"words": []}))
    # v2.12 item 9: the fixture's sealed alignment binds its
    # own ASR stream, so the preflight's asr-binding layer
    # chains (master mode).
    (td / "narration-alignment.json").write_text(json.dumps(
        {"schema": "narration-alignment.fixture",
         "asr_sha256": hashlib.sha256(
             (td / "asr-words.json").read_bytes()).hexdigest()}))
    stills = td / "stills"
    stills.mkdir()
    Image.new("RGB", (640, 360), (200, 40, 40)).save(
        stills / "T-PHOTO-final.png")
    Image.new("RGB", (640, 360), (40, 40, 200)).save(
        stills / "T-END-final.png")
    narration = td / "narration.txt"
    narration.write_text("the bankers met at noon\n"
                         "the ledger closes the story\n")
    return assets, stills, narration


def run_preflight(td, narration=None, shotlist=None):
    assets, stills, default_narr = preflight_episode(td)
    cmd = [sys.executable, TOOLS / "still_preflight.py",
           "--shotlist", shotlist or td / "shotlist.json",
           "--pool", td / "pool.json", "--cues", td / "cues.json",
           "--assets-dir", assets, "--stills-dir", stills,
           "--asr-words", td / "asr-words.json",
           "--alignment", td / "narration-alignment.json",
           "--out", td / "preflight-record.json",
           "--source", "replay"]
    if narration is not None:
        cmd += ["--narration", narration]
    r = run(cmd)
    return r, td / "preflight-record.json"


class StillPreflightMigration(unittest.TestCase):
    def test_without_narration_is_incomplete_exit3(self):
        with tempfile.TemporaryDirectory() as td:
            r, record = run_preflight(Path(td), narration=None)
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-400:])
            self.assertIn("INCOMPLETE", r.stdout + r.stderr)
            self.assertFalse(record.exists())

    def test_zero_shots_is_incomplete_exit3(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            empty = td / "empty-shotlist.json"
            empty.write_text(json.dumps({"shots": []}))
            r, record = run_preflight(td, narration=None,
                                      shotlist=empty)
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-400:])
            self.assertIn("INCOMPLETE", r.stdout + r.stderr)
            self.assertFalse(record.exists())

    @unittest.skipUnless(
        importlib.util.find_spec("cv2"),
        "face layer needs cv2 (python3.13 + kitdeps313)")
    def test_full_control_with_narration_writes_record(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            # run_preflight builds the episode itself; the
            # narration file is part of that build.
            r, record = run_preflight(
                td, narration=td / "narration.txt")
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-600:])
            self.assertTrue(record.exists())


class WindowGatesMigration(unittest.TestCase):
    def _limits(self):
        return json.loads(
            (ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
             / "limits.json").read_text())

    def test_empty_input_no_gate_passes(self):
        # Empty input: no gate's subject exists, so every
        # gate is derived NOT_APPLICABLE — and none of them
        # reads "pass" (the v2.10 hole: zero-checked gates
        # reported pass).
        import window_gates
        rec = window_gates.compute(
            {"shots": []}, {"shots": [], "env": {"fps": 30}},
            self._limits())
        for name, g in rec["window_gates"].items():
            self.assertEqual(g["status"], "not_applicable",
                             f"{name}: {g}")
        self.assertFalse(window_gates.all_pass(rec))

    def test_first_reveal_subject_excludes_image_shots(self):
        # first_reveal's subject, by the gate's own skip
        # rule, is a shot with NO real-image element but
        # with text: an image shot's first content is the
        # image. A manifest whose only shot is a photo shot
        # carrying a caption therefore derives
        # NOT_APPLICABLE for first_reveal (the E8_55 shape:
        # a statement over a text page) — not INCOMPLETE,
        # and never the v2.10 vacuous "pass".
        import window_gates
        manifest = {"env": {"fps": 30}, "shots": [{
            "shot_id": "S1", "template": "PhotoFull",
            "elements": [
                {"id": "S1:img", "kind": "photo",
                 "frames": {"from": 0, "to": 180}},
                {"id": "S1:cap", "kind": "text",
                 "text": "MARCH 1837",
                 "frames": {"from": 36, "to": 180}}]}]}
        shotlist = {"shots": [{
            "shot_id": "S1", "template": "PhotoFull",
            "start": 0.0, "end": 6.0, "duration_s": 6.0}]}
        rec = window_gates.compute(shotlist, manifest,
                                   self._limits())
        self.assertEqual(
            rec["window_gates"]["first_reveal"]["status"],
            "not_applicable", rec["window_gates"]["first_reveal"])

    def test_subject_present_but_unmeasured_is_incomplete(self):
        # text_hold's subject exists (a text element) but the
        # element is an anchored count, which text_hold
        # defers to count_window and so measures nothing
        # itself: its verdict is INCOMPLETE, not pass and
        # not N/A. (A plate with no text, by contrast, is a
        # violation — orphan_plate — not this shape.)
        import window_gates
        manifest = {"env": {"fps": 30}, "shots": [{
            "shot_id": "S1", "template": "NumberCard",
            "elements": [{
                "id": "S1:value", "kind": "text",
                "role": "value", "text": "42",
                "anchors": [{"at": 0.5}, {"at": 1.5}],
                "frames": {"from": 0, "to": 180}}]}]}
        shotlist = {"shots": [{
            "shot_id": "S1", "template": "NumberCard",
            "start": 0.0, "end": 6.0, "duration_s": 6.0,
            "props": {"value": {"text": "42",
                                "anchors": [{"at": 0.5},
                                            {"at": 1.5}]}}}]}
        rec = window_gates.compute(shotlist, manifest,
                                   self._limits())
        self.assertEqual(
            rec["window_gates"]["text_hold"]["status"],
            "incomplete", rec["window_gates"]["text_hold"])
        self.assertFalse(window_gates.all_pass(rec))


class PackagerClosure(unittest.TestCase):
    def _project(self, td, lock):
        project = td / "project"
        (project / "src").mkdir(parents=True)
        (project / "public" / "img").mkdir(parents=True)
        seg = {"id": "SegA", "frames": 360, "w": 1920, "h": 1080,
               "shots": [{"from": 0, "shot": {
                   "shot_id": "T-PHOTO",
                   "asset": {"file": "a1.jpg"}}}]}
        (project / "src" / "data.json").write_text(json.dumps(
            {"fps": 30, "segments": [seg]}))
        (project / "src" / "index.tsx").write_text("export {};\n")
        (project / "public" / "img" / "a1.jpg").write_bytes(
            b"\xff\xd8\xff\xd9")
        (project / "public" / "img" / "grain.png").write_bytes(
            b"\x89PNG")
        deps = {"@remotion/cli": "4.0.546", "remotion": "4.0.546"}
        deps.update({f"dep{i}": "1.0.0" for i in range(5)})
        (project / "package.json").write_text(json.dumps(
            {"name": "fixture", "private": True,
             "dependencies": deps}))
        (project / "package-lock.json").write_text(
            json.dumps(lock))
        return project

    def test_seven_package_stub_with_broken_closure(self):
        # Item 39's shape: >= 7 lock entries present, every
        # presence question answerable — but the root's
        # dependency closure does not resolve (dep4 has no
        # lock entry), so readiness is UNDERIVABLE: INCOMPLETE,
        # exit 3, never a packaged zip.
        packages = {"": {"name": "fixture", "version": "1.0.0",
                         "dependencies": {
                             "@remotion/cli": "4.0.546",
                             "remotion": "4.0.546",
                             **{f"dep{i}": "1.0.0"
                                for i in range(5)}}},
                    "node_modules/@remotion/cli": {
                        "version": "4.0.546",
                        "bin": {"remotion": "remotion-cli.js"}},
                    "node_modules/remotion": {"version": "4.0.546"}}
        for i in (0, 1, 2, 3):
            packages[f"node_modules/dep{i}"] = {"version": "1.0.0"}
        lock = {"name": "fixture", "version": "1.0.0",
                "lockfileVersion": 3, "packages": packages}
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            project = self._project(td, lock)
            out_zip = td / "inputs.zip"
            r = run([sys.executable,
                     TOOLS / "package_render_inputs.py",
                     "--project", project, "--out", out_zip])
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-400:])
            self.assertIn("INCOMPLETE", r.stdout + r.stderr)
            self.assertFalse(out_zip.exists())

    def test_complete_closure_control_packages(self):
        packages = {"": {"name": "fixture", "version": "1.0.0",
                         "dependencies": {
                             "@remotion/cli": "4.0.546",
                             "remotion": "4.0.546",
                             **{f"dep{i}": "1.0.0"
                                for i in range(5)}}},
                    "node_modules/@remotion/cli": {
                        "version": "4.0.546",
                        "bin": {"remotion": "remotion-cli.js"}},
                    "node_modules/remotion": {"version": "4.0.546"}}
        for i in range(5):
            packages[f"node_modules/dep{i}"] = {"version": "1.0.0"}
        lock = {"name": "fixture", "version": "1.0.0",
                "lockfileVersion": 3, "packages": packages}
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            project = self._project(td, lock)
            out_zip = td / "inputs.zip"
            r = run([sys.executable,
                     TOOLS / "package_render_inputs.py",
                     "--project", project, "--out", out_zip])
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-400:])
            self.assertTrue(out_zip.exists())


class WordSyncTerminalCarry(unittest.TestCase):
    def test_carry_atom_starting_after_shot_end_is_incomplete(self):
        # CE-8F-1 (v2.11, Batch 8F): this fixture was Batch
        # 1's F-36 disposition — the boundary-atom carry
        # recorded INCOMPLETE. Adjudication §14 + brief row 9
        # (Class F, item 26) supersede it: the carry flush is
        # UNCONDITIONAL at shot end, so the shape is decided
        # as a problem, not routed to the incomplete channel
        # (where the 3-value pair_shot contract dropped it).
        # The M1 channel itself is untouched; this one
        # outcome changed hands. Re-shaped in Batch 8F with
        # the shape and stamps unchanged.
        import word_sync_audit as wsa
        shot = {"shot_id": "S1", "start": 0.0, "end": 6.0,
                "template": "KineticStatement",
                "props": {"statement": {
                    "mode": "words", "text": "The bank",
                    "words": [{"text": "The", "at": 0.1},
                              {"text": "bank", "at": 1.0}]}}}
        asr = [{"word": "The", "start": 0.1, "end": 0.4},
               {"word": "bankers", "start": 6.2, "end": 7.0}]
        # The hole at Batch 1's baseline: no problem was
        # reported — the atom starts after the shot end, so
        # the v2.10 flush treated the word as the next
        # shot's, while this shot's display token consumed
        # its head. Post-F the flush decides it.
        _, problems, _ = wsa.pair_shot(shot, asr)
        self.assertTrue(
            any("not fully shown" in p for p in problems),
            problems)
        violations, stats = wsa.audit(
            {"shots": [shot]}, asr, 0.05, 0.20)
        self.assertTrue(violations)
        self.assertEqual(stats.get("incomplete"), [])


class RenderChunksOutcomes(unittest.TestCase):
    def test_unreadable_outcomes_is_distinguished(self):
        import render_chunks as rc
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "nope.json"
            self.assertIsNone(rc.load_outcomes_file(missing))
            bad = Path(td) / "bad.json"
            bad.write_bytes(b"{not json")
            with self.assertRaises(rc.OutcomesUnreadable):
                rc.load_outcomes_file(bad)


class StillsPackMissingStill(unittest.TestCase):
    def test_unopenable_still_is_incomplete(self):
        # Recipe follows stills_pack_negative_tests (sentence
        # cues, start/end frames, stills named by shot id);
        # the one still is not an image at all, so the sheet
        # builder cannot open it.
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            stills = td / "stills"
            stills.mkdir()
            (stills / "P1.png").write_bytes(b"not an image")
            manifest = {"env": {"width": 960, "height": 540,
                                "fps": 30},
                        "shots": [{
                            "shot_id": "P1", "template": "PhotoFull",
                            "elements": [{
                                "id": "P1:photo", "kind": "photo",
                                "text": ""}]}]}
            shotlist = {"shots": [{
                "shot_id": "P1", "template": "PhotoFull",
                "start_frame": 0, "end_frame": 300,
                "narration_sentence_ids": ["s1"]}]}
            cues = {"sentences": [
                {"id": "s1", "text": "The ship herself."}]}
            pm = td / "manifest.json"
            pm.write_text(json.dumps(manifest))
            ps = td / "shotlist.json"
            ps.write_text(json.dumps(shotlist))
            pc = td / "cues.json"
            pc.write_text(json.dumps(cues))
            r = run([sys.executable, TOOLS / "build_stills_pack.py",
                     "--stills-dir", stills, "--manifest", pm,
                     "--shotlist", ps, "--cues", pc,
                     "--out", td / "pack"])
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-400:])
            self.assertIn("INCOMPLETE", r.stdout + r.stderr)


class StagePreflightDiagnostic(unittest.TestCase):
    def test_no_draft_prints_loud_skipped_notice(self):
        import contextlib
        import stage_preflight as sp
        buf = io.StringIO()
        with tempfile.TemporaryDirectory() as td:
            with contextlib.redirect_stdout(buf):
                sp.check_draft(Path(td), {}, review_ready=False)
        out = buf.getvalue()
        self.assertIn("DIAGNOSTIC-ONLY", out)
        self.assertIn("SKIPPED", out)


# ----------------------------------------------------------------
# K2a — byte identity and paths
# ----------------------------------------------------------------

class ByteIdentity(unittest.TestCase):
    def test_forced_crlf_breaks_naive_stream_not_contract(self):
        es = load_core()
        record = {"format": "episode-state", "version": 1,
                  "stages": [], "probe": "v211-batch1"}
        canonical = es._encode(record)
        want = hashlib.sha256(canonical).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            naive = td / "naive.json"
            with io.open(naive, "w", encoding="utf-8",
                         newline="\r\n") as fh:
                fh.write(canonical.decode("utf-8"))
            self.assertNotEqual(
                hashlib.sha256(naive.read_bytes()).hexdigest(),
                want)
            contract = td / "contract.json"
            contract.write_bytes(canonical)
            self.assertEqual(
                hashlib.sha256(contract.read_bytes()).hexdigest(),
                want)

    def test_migrated_writers_have_no_text_mode_record_writes(self):
        for name in ("still_preflight.py", "window_gates.py",
                     "asset_mix.py", "sync_library.py",
                     "measure_fonts.py", "bake_grade.py",
                     "render_chunks.py", "check_render.py"):
            src = (TOOLS / name).read_text()
            self.assertFalse(".write_text(" in src, name)
        src = (ROOT / "scripts" / "episode_state.py").read_text()
        self.assertFalse(".write_text(" in src,
                         "scripts/episode_state.py")

    def test_git_show_digest_uses_blob_bytes(self):
        import check_render as crmod
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            run(["git", "init", "-q", td])
            run(["git", "-C", td, "config", "user.email", "t@t"])
            run(["git", "-C", td, "config", "user.name", "t"])
            blob = b"line one\r\nline two\r\n"
            (td / "f.txt").write_bytes(blob)
            run(["git", "-C", td, "add", "f.txt"])
            run(["git", "-C", td, "commit", "-qm", "x"])
            got = crmod._git_out(td, "show", "HEAD:f.txt",
                                 binary=True)
            self.assertEqual(got, blob)
            self.assertEqual(hashlib.sha256(got).hexdigest(),
                             hashlib.sha256(blob).hexdigest())
        src = (TOOLS / "check_render.py").read_text()
        self.assertNotIn("blob.encode()", src)


class PathSemantics(unittest.TestCase):
    def test_item41_lab_path_derived_from_repo(self):
        src = (TOOLS / "fix3_crossfade_negative_tests.py").read_text()
        self.assertNotIn("/home/hatch", src)
        self.assertNotIn('"/home/', src)
        import importlib
        mod = importlib.import_module(
            "fix3_crossfade_negative_tests")
        expected = (CORPUS_ROOT / "runtime" / "lab-v29"
                    / "frozen" / "shotlist.json")
        self.assertEqual(mod.LAB, expected)
        self.assertTrue(mod.LAB.is_file())

    def test_item40b_backslash_exclusion(self):
        import test_fix3_packet_csv as t
        self.assertTrue(t.excluded_path(
            PureWindowsPath("research\\TOOLS\\mod\\x.py")))
        self.assertTrue(t.excluded_path(
            PurePosixPath("research/TOOLS/mod/x.py")))
        self.assertFalse(t.excluded_path(
            PureWindowsPath("research\\notes\\x.py")))
        self.assertFalse(t.excluded_path(
            PurePosixPath("src/mod/x.py")))


# ----------------------------------------------------------------
# Singleton 42 — quota guard + reservation store
# ----------------------------------------------------------------

class QuotaGuard(unittest.TestCase):
    def test_race_two_reserves_one_wins(self):
        import quota_guard as qg
        with tempfile.TemporaryDirectory() as td:
            store = qg.QuotaStore(Path(td) / "quota.json", {
                "actions": {"capacity": 100, "used": 0},
                "boxes": {"capacity": 18000, "used": 0}})
            code = (
                "import sys; sys.path.insert(0, sys.argv[1]);"
                "import quota_guard as qg;"
                "s = qg.QuotaStore(sys.argv[2]);"
                "print('OK' if s.reserve('actions', 60) else 'NO')")
            import concurrent.futures as cf
            with cf.ThreadPoolExecutor(2) as ex:
                outs = list(ex.map(
                    lambda _: run([sys.executable, "-c", code,
                                   str(TOOLS),
                                   Path(td) / "quota.json"]).stdout,
                    range(2)))
            wins = sum("OK" in o for o in outs)
            self.assertEqual(wins, 1, outs)
            state = json.loads(
                (Path(td) / "quota.json").read_text())
            self.assertEqual(
                state["pools"]["actions"]["reserved"], 60)

    def test_boxes_default_actions_needs_exception(self):
        import quota_guard as qg
        with tempfile.TemporaryDirectory() as td:
            store = qg.QuotaStore(Path(td) / "quota.json", {
                "actions": {"capacity": 2000, "used": 0},
                "boxes": {"capacity": 18000, "used": 0}})
            self.assertEqual(store.decide_route(500), "boxes")
            self.assertEqual(
                store.decide_route(500, allow_actions=True),
                "actions")
            self.assertIsNone(store.decide_route(999999))
            self.assertFalse(store.reserve("actions", 2001))
            self.assertTrue(store.reserve("boxes", 500))
            self.assertEqual(store.remaining("boxes"), 17500)
            store.release("boxes", 500)
            self.assertEqual(store.remaining("boxes"), 18000)


class CheckRenderOutcomesHelper(unittest.TestCase):
    def test_section_that_did_not_run_is_incomplete(self):
        import check_render as crmod
        sections, overall, exit_code = crmod.resolve_outcomes(
            [], [], blocked_sections=[],
            segments_given=True,
            sections_run=set("ABCDEFHIJ"))  # G never ran
        self.assertEqual(sections["G"]["outcome"], "INCOMPLETE")
        self.assertEqual(sections["A"]["outcome"], "PASS")
        self.assertEqual(overall, "INCOMPLETE")
        self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
