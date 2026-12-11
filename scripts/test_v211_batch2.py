#!/usr/bin/env python3
"""v2.11 Batch 2 — DATE + A1 + M2 (the seal complex) fixture suite.

Every fixture pairs a must-build with a must-refuse (the brief's
acceptance discipline). The suite was written against the frozen
BUILD-BRIEF-v3 (rows 1, 3, 5) and run RED against the batch-start
HEAD e2b7ee1 before any fix landed; the red receipt is recorded
verbatim in docs/ledger/task/v211/fixtures-red-batch2.txt and the
green receipt in fixtures-green-batch2.txt.

Coverage:
 DATE  D-1 history-rewritten clone (git dates stop being a
       verdict input); D-2 epoch / .git-removed clones give
       identical verdicts; D-3 a forged declared date inside the
       backfill tolerance moves no verdict; D-4 a pre-v2.9 record
       evaluates under its own era's rules (control); D-5 a lock
       sealed on the v2.9 release day binds that release's checks
       (proof + X7 derive from LIBRARY_RELEASES); D-6 the receipt
       chain is trusted for ORDER — out-of-order first seals
       refuse.
 A1    A-1 restamping the preflight writer version (string /
       numeric / deleted) moves no verdict — era derives from
       content; A-2 narration_sha256 recomputed at seal time
       (mismatch FAILs, absence on a receipt-era record BLOCKs,
       match passes); A-3 depiction receipts stand or fall
       (violation under a PASS layer FAILs; a standing
       adjudication derives ADJUDICATED, never PASS; unsigned /
       expired / unbound receipts fall); A-4 a governed
       full_render entry's preflight binding is derived
       (entry / artifact inputs / refusal shapes); A-5 the
       samples kind derives from the plan envelope at the
       packager and at --verify-inputs; A-6 both render.yml
       copies carry the derivation gate and stay byte-identical;
       A-7 the 7-package lock stub still refuses (Batch 1
       control, re-proved).
 M2    M-1 a probe check appended to the shared STAGE_CHECKS
       registry fires in record, transition and verify; M-2 the
       fabricated-quote packet refuses at RECORD and fails at
       TRANSITION; M-3 the proof refuses at RECORD in the proof
       era; M-4 pool-src membership: additions are free, removals
       need a recorded deletion, the equal-count swap refuses.

Run: python3 scripts/test_v211_batch2.py  (exit 0 = all pass)
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
                       / "python"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1"
                       / "tools"))
import episode_state as E  # noqa: E402  (the native core module)
sys.path.append(str(ROOT / "scripts"))
import test_trust_model as tm  # noqa: E402  (record builders)

TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def attest(stage, exclude=(), **overrides):
    """A complete attestation block for `stage` from the code
    table (the test_episode_state helper's shape)."""
    out = []
    for rule in E.ATTESTATION_RULES[stage]:
        if rule in exclude:
            continue
        item = {'rule': rule, 'status': 'done'}
        item.update(overrides.get(rule, {}))
        out.append(item)
    if stage == 'scene_sample' and 'D6' not in exclude:
        item = {'rule': 'D6', 'status': 'done'}
        item.update(overrides.get('D6', {}))
        out.insert(5, item)
    return out


def load_tool(name):
    spec = importlib.util.spec_from_file_location(
        name, TOOLS / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Fixture(unittest.TestCase):
    def setUp(self):
        self._old_sentinel = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.TEST_SENTINEL_ENV] = '1'
        self.addCleanup(self._restore_sentinel)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.state = self.dir / 'episode-state.json'
        for name in ('plan.md', 'comparison.md', 'lock.json',
                     'voice.mp3', 'sample.mp4', 'full.mp4',
                     'package.zip'):
            (self.dir / name).write_bytes((name + '-bytes').encode())
        (self.dir / 'narration.md').write_text(
            'The bank received the gold. The window stayed '
            'shut.\n', encoding='utf-8')
        # Registered-role evidence files (Batch 1's F-18
        # registry): a claim ledger whose header names a claim
        # column, a review sheet carrying verdicts.
        (self.dir / 'claim-ledger.csv').write_text(
            'claim,source\nThe bank received the gold,ledger\n',
            encoding='utf-8')
        (self.dir / 'review.md').write_text(
            'Independent review: PASS on all claims.\n',
            encoding='utf-8')

    def _restore_sentinel(self):
        if self._old_sentinel is None:
            os.environ.pop(E.TEST_SENTINEL_ENV, None)
        else:
            os.environ[E.TEST_SENTINEL_ENV] = self._old_sentinel

    def evidence(self):
        """The entry-side evidence binding (hand-built entries)."""
        return {'reviewer': 'test', 'files': {
            'claim_ledger': {
                'artifact': 'claim-ledger.csv',
                'sha256': sha((self.dir / 'claim-ledger.csv')
                              .read_bytes())},
            'independent_review': {
                'artifact': 'review.md',
                'sha256': sha((self.dir / 'review.md')
                              .read_bytes())}}}

    def record_evidence(self):
        """record_stage's evidence argument: {name: path} —
        the tool builds the hash bindings itself."""
        return {'claim_ledger': 'claim-ledger.csv',
                'independent_review': 'review.md',
                'reviewer': 'test'}

    def entry(self, artifact, day, seal, atts, **kw):
        e = {'artifact': artifact,
             'sha256': sha((self.dir / artifact).read_bytes()),
             'date': day, 'recorded_by': 'test',
             'sealed_on': seal, 'attestations': atts}
        e.update(kw)
        return e

    def build_record(self, entries):
        """A hand-built, correctly chained + sealed record."""
        rec = {'schema': E.SCHEMA, 'episode': 'fixture',
               'stage_rules': E.RULES_MARKER, 'stages': {}}
        prev = None
        for stage in E.STAGES:
            if stage not in entries:
                continue
            e = dict(entries[stage])
            e['prev_digest'] = (E._entry_digest(prev)
                                if prev is not None else None)
            rec['stages'][stage] = e
            prev = e
        rec['state_sha256'] = E._seal(rec)
        self.state.write_text(json.dumps(rec, indent=1) + '\n',
                              encoding='utf-8')
        return self.state

    def verrors(self, stage):
        """verify_stage's refusal text ('' when it passes)."""
        try:
            E.verify_stage(self.state, stage)
        except ValueError as exc:
            return str(exc)
        return ''

    def base_entries(self, tl_entry):
        return {
            'topic': self.entry('plan.md', '2026-11-22',
                                '2026-11-22T12:00:00+00:00',
                                attest('topic')),
            'comparison': self.entry('comparison.md', '2026-11-22',
                                     '2026-11-22T12:00:00+00:00',
                                     attest('comparison')),
            'text_lock': tl_entry}


class DateFixtures(Fixture):
    """Row 5 — DATE."""

    def _git(self, args, env_dates=None):
        env = dict(os.environ)
        if env_dates:
            env['GIT_AUTHOR_DATE'] = env_dates
            env['GIT_COMMITTER_DATE'] = env_dates
        return subprocess.run(
            ['git', '-C', str(self.dir), '-c', 'user.email=f@f',
             '-c', 'user.name=f'] + args,
            capture_output=True, text=True, env=env, timeout=60)

    def _dated_record(self):
        # Sealed 2026-11-22 — before EVIDENCE_FROM (2026-11-23),
        # so no evidence binding is owed; the git shapes below
        # are the variable under test, nothing else.
        # v2.11 Batch 17 migration (B17-11, S-6/DuckA-F6): the
        # seal is DATE-ONLY — the pre-cutoff era's true format
        # (every shipped pre-cutoff seal, E1-E8, is date-only).
        # This fixture previously used a full-timestamp seal
        # dated 2026-11-22; that shape is self-contradictory
        # (the timestamp format postdates the cutoff) and is
        # governed under B17-11, which would move these tests'
        # subject from git-dates to governance.
        tl = self.entry('narration.md', '2026-11-22',
                        '2026-11-22',
                        attest('text_lock', exclude=('X7',)))
        return self.build_record(self.base_entries(tl))

    def test_d1_history_rewritten_clone_passes(self):
        # Seals 2026-11-22/23; every git commit dated 2026-11-25
        # (a fresh import of an exported packet — the ML.ai
        # shape). Git commit dates are not a verdict input:
        # the record verifies exactly as it does with no .git.
        self._dated_record()
        self.assertEqual(self.verrors('text_lock'), '')
        self._git(['init', '-q'])
        self._git(['add', '.'])
        r = self._git(['commit', '-q', '-m', 'import'],
                      env_dates='2026-11-25T12:00:00+00:00')
        self.assertEqual(r.returncode, 0, r.stderr)
        errs = self.verrors('text_lock')
        self.assertEqual(errs, '',
                         'git history moved a verdict: ' + errs)

    def test_d2_epoch_and_removed_git_clones_identical(self):
        verdicts = {}
        for label, dates in (('nogit', None),
                             ('epoch', '1970-01-01T00:00:00+00:00'),
                             ('import', '2026-11-25T12:00:00+00:00')):
            with tempfile.TemporaryDirectory() as td:
                d = Path(td)
                saved = (self.dir, self.state)
                self.dir, self.state = d, d / 'episode-state.json'
                for name in ('plan.md', 'comparison.md'):
                    (d / name).write_bytes((name + '-bytes').encode())
                (d / 'narration.md').write_text(
                    'The bank received the gold. The window '
                    'stayed shut.\n', encoding='utf-8')
                self._dated_record()
                if dates is not None:
                    self._git(['init', '-q'])
                    self._git(['add', '.'])
                    r = self._git(['commit', '-q', '-m', 'x'],
                                  env_dates=dates)
                    self.assertEqual(r.returncode, 0, r.stderr)
                verdicts[label] = self.verrors('text_lock')
                self.dir, self.state = saved
        self.assertEqual(verdicts['nogit'], '')
        self.assertEqual(verdicts['epoch'], verdicts['nogit'])
        self.assertEqual(verdicts['import'], verdicts['nogit'])

    def _proof_era_entry(self, day, narration, with_x7):
        (self.dir / 'narration.md').write_text(narration,
                                              encoding='utf-8')
        excl = () if with_x7 else ('X7',)
        return self.entry('narration.md', day,
                          '2026-11-25T12:00:00+00:00',
                          attest('text_lock', exclude=excl),
                          evidence=self.evidence())

    def test_d3_forged_declared_date_moves_no_verdict(self):
        # Governed entry sealed 2026-11-25 (the v2.9 release
        # day) with its declared date forged back to 2026-11-24
        # — inside the 24h backfill tolerance, so the forgery
        # itself is not the refusal. Applicability follows the
        # first seal + the derived release date: the proof runs
        # and X7 binds, exactly as for the honest entry (D-5).
        tl = self._proof_era_entry(
            '2026-11-24',
            'The bank organised the silver pool.\n', False)
        self.build_record(self.base_entries(tl))
        errs = self.verrors('text_lock')
        self.assertIn('A4 proof', errs)
        self.assertIn('organised', errs)
        self.assertIn('must cover exactly', errs)
        self.assertIn('X7', errs)

    def test_d4_pre_v29_record_keeps_its_eras_rules(self):
        # Control: sealed 2026-11-24 — before the v2.9 release.
        # The proof does not bind it (the proof's own
        # PROOF_FROM is 2026-11-25, by its own table).
        # v2.11 Batch 17 verdict change (B17-11, CP-1,
        # pre-declared by the finding's fix shape): X7 DOES
        # bind it now. This entry is GOVERNED (a timestamp
        # seal on the governance cutoff day), and CP-1's
        # adjudication closes exactly this hole — a governed
        # text_lock sealed 2026-11-24 escaping the quote plan
        # through X7's release-date keying. Governance is the
        # regime; the release-date path remains only for
        # grandfathered entries.
        tl = self._proof_era_entry(
            '2026-11-24',
            'The bank organised the silver pool.\n', False)
        tl['sealed_on'] = '2026-11-24T12:00:00+00:00'
        self.build_record(self.base_entries(tl))
        errs = self.verrors('text_lock')
        # Era deletion family 4: the proof binds every
        # open entry, pre-release dates included.
        self.assertIn('A4 proof', errs)
        self.assertIn('X7', errs)

    def test_d5_release_day_lock_binds_the_releases_checks(self):
        tl = self._proof_era_entry(
            '2026-11-25',
            'The bank organised the silver pool.\n', False)
        self.build_record(self.base_entries(tl))
        errs = self.verrors('text_lock')
        self.assertIn('A4 proof', errs)
        self.assertIn('must cover exactly', errs)
        self.assertIn('X7', errs)
        # The clean twin on the same day passes both checks.
        tl = self._proof_era_entry(
            '2026-11-25',
            'The bank organized the silver pool.\n', True)
        self.build_record(self.base_entries(tl))
        errs = self.verrors('text_lock')
        self.assertNotIn('A4 proof', errs)
        self.assertNotIn('must cover exactly', errs)

    def test_d5b_no_release_date_table_remains(self):
        # Era deletion family 4: PROOF_FROM /
        # LIBRARY_RELEASES / RULE_EFFECTIVE_DATES are
        # deleted; the proof binds unconditionally.
        self.assertFalse(hasattr(E, 'PROOF_FROM'))
        self.assertFalse(hasattr(E, 'LIBRARY_RELEASES'))
        self.assertFalse(hasattr(E, 'RULE_EFFECTIVE_DATES'))

    def test_d6_receipt_chain_order_refuses(self):
        # First seals out of order along the chain (text_lock
        # sealed BEFORE comparison): hash-linkage is intact —
        # only the order is wrong. The chain is trusted for
        # order, so the seal refuses.
        entries = self.base_entries(self.entry(
            'narration.md', '2026-11-25', '2026-11-25T08:00:00+00:00',
            attest('text_lock'), evidence=self.evidence()))
        entries['topic']['sealed_on'] = '2026-11-25T09:00:00+00:00'
        entries['comparison']['sealed_on'] = \
            '2026-11-25T10:00:00+00:00'
        for st in ('topic', 'comparison', 'text_lock'):
            entries[st]['date'] = '2026-11-25'
        self.build_record(entries)
        errs = self.verrors('text_lock')
        self.assertIn('order', errs.lower())
        # In-order twin: no chain-order error.
        entries['text_lock']['sealed_on'] = \
            '2026-11-25T12:00:00+00:00'
        self.build_record(entries)
        errs = self.verrors('text_lock')
        self.assertNotIn('chain order', errs)


class A1EraFixtures(Fixture):
    """Row 1 — era from content, narration re-derivation."""

    def _stale_record_errors(self, mutate):
        rec = tm.build_current_record(self.dir)
        # v2.11 Batch 17 migration (B17-11): the trust-model
        # builder now models the CURRENT writer (face-era
        # complete, no version stamp). This class's subject
        # is a pre-face-era record, so the face content is
        # stripped explicitly — the shape the A1 restamp
        # variants then re-stamp.
        rec.get('layers', {}).pop('face_overlap', None)
        rec.pop('face_check', None)
        rec.pop('manifest_540p_sha256', None)
        rec.get('receipt', {}).get('tools', {}).pop(
            'face_overlap.py', None)
        rec['receipt']['tools']['window_gates.py'] = '0' * 64
        mutate(rec)
        tm.seal(rec)
        entry = tm.write_packet(self.dir, rec)
        return E._d6_machine_errors(entry, self.dir)

    def test_a1_restamp_moves_no_verdict(self):
        variants = {
            'stamped 2.10': lambda r: r.update(version='2.10'),
            'stamped 2.9': lambda r: r.update(version='2.9'),
            'numeric 2.1': lambda r: r.update(version=2.1),
            'stamp deleted': lambda r: r.pop('version', None),
        }
        seen = {}
        for label, mutate in variants.items():
            errs = self._stale_record_errors(mutate)
            seen[label] = errs
            self.assertTrue(
                any('BLOCKED' in e and 'gate code changed' in e
                    for e in errs),
                label + ': the stale receipt must BLOCK under '
                'every stamp: ' + str(errs)[:200])
        # v2.11 Batch 15 (§3.2 face floor) made the stamp
        # decisive in exactly one place: a receipt-era
        # record with no face-era content was excused when
        # its stamp predated the face era (< 2.10).
        # v2.11 Batch 17 verdict change (B17-11, DuckA-F13,
        # CONFIRMED by execution in the final red-team):
        # that decisiveness was the hole — the record's own
        # stamp selected its regime. The floor is
        # UNCONDITIONAL now: the face FAIL fires under
        # EVERY stamp, so a restamp moves no verdict
        # anywhere, the A-1 subject in its purest form.
        # The face error's text names the stamp it declined
        # to consult, so the lists are compared with that
        # mention normalised.
        import re as _re

        def norm(errs):
            return [_re.sub(r"stamp [^ ]+ is not consulted",
                            'stamp X is not consulted', e)
                    for e in errs]
        self.assertEqual(norm(seen['stamped 2.10']),
                         norm(seen['stamp deleted']))
        self.assertEqual(norm(seen['stamped 2.9']),
                         norm(seen['numeric 2.1']))
        self.assertEqual(norm(seen['stamped 2.10']),
                         norm(seen['stamped 2.9']))
        for label, errs in seen.items():
            extra = [e for e in errs
                     if 'face-era content' in e]
            self.assertEqual(len(extra), 1,
                             label + ': ' + str(errs)[:200])

    TRIAGE_TEXT = ('# Stills-review triage (fixture)\n\n'
                   '- E7_13 route reads as overland — ACCEPTED: '
                   'route redrawn along the coast.\n'
                   '- E7_02 plate texture — REJECTED: period '
                   'engraving, frame evidence.\n')
    PACK_TEXT = '{"sheets": ["sheet-00.jpg"], "questions": 2}\n'

    def _scene_entry(self, pf_name, pf_sha):
        (self.dir / 'stills-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')
        (self.dir / 'stills-pack.json').write_text(
            self.PACK_TEXT, encoding='utf-8')
        triage_sha = sha(self.TRIAGE_TEXT.encode())
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        return {
            'artifact': 'sample.mp4',
            'sha256': sha(b'sample.mp4-bytes'),
            'date': '2026-11-25', 'recorded_by': 'test',
            'sealed_on': '2026-11-25T12:00:00+00:00',
            'attestations': atts,
            'preflight': {'artifact': pf_name, 'sha256': pf_sha},
            'cold_review': {
                'file_sha256': sha(b'sample.mp4-bytes'),
                'routes': ['gemini-web'],
                'triage_ref': 'stills-triage.md',
                'triage_sha256': triage_sha},
            'stills_review': {
                'pack_ref': 'stills-pack.json',
                'pack_sha256': sha(self.PACK_TEXT.encode()),
                'routes': ['gemini-web'],
                'triage_ref': 'stills-triage.md',
                'triage_sha256': triage_sha,
                'muted_probe': {
                    'questions': 2,
                    'results': [
                        {'qid': 'Q-G5', 'verdict': 'match'},
                        {'qid': 'Q-G4', 'verdict': 'mismatch',
                         'note': 'triage note'}]}}}

    def _narration_case(self, pf_mutate):
        rec = tm.build_current_record(self.dir)
        pf_mutate(rec)
        tm.seal(rec)
        raw = (json.dumps(rec, indent=1) + '\n').encode()
        (self.dir / 'preflight.json').write_bytes(raw)
        entry = self._scene_entry('preflight.json', sha(raw))
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {'text_lock': {
                      'artifact': 'narration.md',
                      'sha256': sha((self.dir / 'narration.md')
                                    .read_bytes()),
                      'date': '2026-11-25',
                      'sealed_on': '2026-11-25T09:00:00+00:00'}}}
        return E.stage_rule_errors(record, 'scene_sample', entry,
                                   base=self.dir)

    def test_a2_narration_sha_recomputed_at_seal(self):
        good = sha((self.dir / 'narration.md').read_bytes())
        errs = self._narration_case(
            lambda r: r.update(narration_sha256=sha(b'other')))
        self.assertTrue(
            any('narration_sha256' in e for e in errs),
            'a forged narration hash must refuse: '
            + str(errs)[:240])
        errs = self._narration_case(lambda r: None)
        self.assertTrue(
            any('narration_unbound' in e or 'narration_sha256' in e
                for e in errs),
            'a receipt-era record with no narration binding '
            'must BLOCK: ' + str(errs)[:240])
        errs = self._narration_case(
            lambda r: r.update(narration_sha256=good))
        self.assertFalse(
            any('narration' in e for e in errs),
            'the matching hash must pass: ' + str(errs)[:240])


class A1FaceFixtures(Fixture):
    """Row 1 — depiction receipts stand or fall."""

    FACE = {'x': 100, 'y': 100, 'w': 50, 'h': 50}
    # The live adjudication pair (ROW + _adjudicated_entry)
    # carries the never-expiring horizon (date-bomb repair,
    # 2026-12-06): the record is sealed at the run clock and
    # the row is judged against that seal, so the fixed
    # 2027-01-01 horizon both once carried became a fuse.
    # The deliberately expired control below overrides both
    # to 2026-11-01 explicitly and is unaffected.
    ROW = {'shot_id': 'T_01', 'kind': 'depiction',
           'face': [100, 100, 50, 50], 'note': 'engraving',
           'by': 'coordinator', 'expires': '2999-01-01'}

    def _face_record(self, face_check, rows_marker):
        rec = tm.build_current_record(self.dir)
        rec['version'] = '2.10'
        rec['layers']['face_overlap'] = 'PASS'
        rec['face_check'] = face_check
        rec['manifest_540p_sha256'] = 'ab' * 32
        tools_dir = TOOLS
        rec['receipt']['tools']['face_overlap.py'] = sha(
            (tools_dir / 'face_overlap.py').read_bytes())
        if rows_marker is not None:
            raw = (json.dumps(rows_marker, indent=1)
                   + '\n').encode()
            (self.dir / 'face-adjudications.json').write_bytes(raw)
            rec['face_adjudications_sha256'] = sha(raw)
        else:
            rec['face_adjudications_sha256'] = None
        tm.seal(rec)
        entry = tm.write_packet(self.dir, rec)
        return E._d6_machine_errors(entry, self.dir), rec, entry

    def _adjudicated_entry(self, **over):
        e = {'shot_id': 'T_01', 'face': dict(self.FACE),
             'coverage': 0.5, 'note': 'engraving',
             'by': 'coordinator', 'expires': '2999-01-01'}
        e.update(over)
        return e

    def test_a3_violation_under_pass_layer_fails(self):
        fc = {'tool': 'face_overlap/2.10', 'violations': [
            {'shot_id': 'T_01', 'coverage': 0.5,
             'face': dict(self.FACE)}], 'adjudicated': []}
        errs, _, _e = self._face_record(fc, None)
        self.assertTrue(
            any('face' in e.lower() for e in errs),
            'a recorded violation under a PASS layer must '
            'FAIL the seal: ' + str(errs)[:240])

    def test_a3_standing_receipt_derives_adjudicated(self):
        fc = {'tool': 'face_overlap/2.10', 'violations': [],
              'adjudicated': [self._adjudicated_entry()]}
        errs, rec, entry = self._face_record(fc, [dict(self.ROW)])
        self.assertFalse(
            any('face' in e.lower() and 'FAIL' in e
                for e in errs), str(errs)[:240])
        status = E._derived_face_status(rec, self.dir)
        self.assertEqual(status, 'ADJUDICATED')
        # The seal's stored summary carries the derived
        # status — a visible non-PASS, never folded into PASS.
        diff = E._seal_diff(entry, self.dir, rec, [])
        self.assertEqual(diff.get('face_status'), 'ADJUDICATED')

    def test_a3_unsigned_receipt_falls(self):
        row = {k: v for k, v in self.ROW.items() if k != 'by'}
        fc = {'tool': 'face_overlap/2.10', 'violations': [],
              'adjudicated': [self._adjudicated_entry()]}
        errs, _, _e = self._face_record(fc, [row])
        self.assertTrue(any('adjudicat' in e.lower() for e in errs),
                        str(errs)[:240])

    def test_a3_expired_receipt_falls(self):
        row = dict(self.ROW, expires='2026-11-01')
        fc = {'tool': 'face_overlap/2.10', 'violations': [],
              'adjudicated': [self._adjudicated_entry(
                  expires='2026-11-01')]}
        errs, _, _e = self._face_record(fc, [row])
        self.assertTrue(any('adjudicat' in e.lower() for e in errs),
                        str(errs)[:240])

    def test_a3_unbound_receipt_falls(self):
        fc = {'tool': 'face_overlap/2.10', 'violations': [],
              'adjudicated': [self._adjudicated_entry()]}
        errs, _, _e = self._face_record(fc, None)
        self.assertTrue(any('adjudicat' in e.lower() for e in errs),
                        str(errs)[:240])


class A1FullRenderBinding(Fixture):
    """Row 1 — the full_render preflight binding is derived."""

    def setUp(self):
        super().setUp()
        self.triage = '# triage\n- FULL route — ACCEPTED.\n'
        (self.dir / 'triage.md').write_text(self.triage,
                                            encoding='utf-8')
        rec = tm.build_current_record(self.dir)
        # Era deletion family 4: the audio-denylist PASS
        # binds every full_render seal; the current
        # writer's preflight record carries the layer.
        rec.setdefault('layers', {})['audio_denylist'] = 'PASS'
        tm.seal(rec)
        self.pf = rec
        raw = (json.dumps(rec, indent=1) + '\n').encode()
        (self.dir / 'preflight-record.json').write_bytes(raw)
        self.pf_raw = raw

    def _entry(self, artifact_bytes, **kw):
        (self.dir / 'full-render-record.json').write_bytes(
            artifact_bytes)
        h = sha(artifact_bytes)
        e = {'artifact': 'full-render-record.json', 'sha256': h,
             'date': '2026-11-25', 'recorded_by': 'test',
             'sealed_on': '2026-11-25T12:00:00+00:00',
             'attestations': attest('full_render'),
             'cold_review': {
                 'file_sha256': h, 'routes': ['gemini-web'],
                 'triage_ref': 'triage.md',
                 'triage_sha256': sha(self.triage.encode())}}
        e.update(kw)
        return e

    def _errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'full_render', entry,
                                   base=self.dir)

    def test_a4_unbound_full_render_refuses(self):
        errs = self._errors(self._entry(b'{"inputs": {}}\n'))
        self.assertTrue(any('preflight' in e for e in errs),
                        str(errs)[:240])

    def test_a4_artifact_inputs_binding_resolves(self):
        # E10's shipped shape: the entry binds nothing; the
        # artifact's inputs name the preflight record's
        # self-hash, and the packet carries that record.
        body = json.dumps({'inputs': {
            'preflight_record_sha256':
                self.pf['record_sha256']}}).encode()
        errs = self._errors(self._entry(body))
        self.assertFalse(any('preflight' in e for e in errs),
                         str(errs)[:240])

    def test_a4_unknown_preflight_hash_refuses(self):
        body = json.dumps({'inputs': {
            'preflight_record_sha256': 'f' * 64}}).encode()
        errs = self._errors(self._entry(body))
        self.assertTrue(any('preflight' in e for e in errs),
                        str(errs)[:240])

    def test_a4_samples_kind_binding_refuses(self):
        raw = (json.dumps({'kind': 'samples-package',
                           'shotlist_sha256': 'a' * 64},
                          indent=1) + '\n').encode()
        (self.dir / 'samples-record.json').write_bytes(raw)
        e = self._entry(b'{"inputs": {}}\n', preflight={
            'artifact': 'samples-record.json', 'sha256': sha(raw)})
        errs = self._errors(e)
        self.assertTrue(any('samples' in e for e in errs),
                        str(errs)[:240])

    def test_a4_entry_bound_preflight_passes(self):
        e = self._entry(b'{"inputs": {}}\n', preflight={
            'artifact': 'preflight-record.json',
            'sha256': sha(self.pf_raw)})
        errs = self._errors(e)
        self.assertFalse(any('preflight' in e for e in errs),
                         str(errs)[:240])


class A1PackagerKind(unittest.TestCase):
    """Row 1 — the samples kind derives from the plan envelope."""

    PLAN = ['S1', 'S2', 'S3', 'S4']

    def test_a5_derivation_unit(self):
        pri = load_tool('package_render_inputs')
        derive = pri.derive_package_kind
        self.assertEqual(derive(self.PLAN[:2], {(960, 540)},
                                self.PLAN), 'SAMPLES')
        self.assertEqual(derive(self.PLAN, {(1920, 1080)},
                                self.PLAN), 'FULL')
        self.assertEqual(derive(self.PLAN, {(960, 540)},
                                self.PLAN), 'INCOMPLETE')
        self.assertEqual(derive(self.PLAN + ['SX'],
                                {(1920, 1080)}, self.PLAN),
                         'INCOMPLETE')
        # An empty package is vacuously a subset — it
        # renders nothing and can smuggle nothing; an empty
        # plan under a non-empty package is underivable.
        # (Reworked at the A1 landing: the first red run's
        # empty-package INCOMPLETE expectation had no brief
        # basis and collided with the shipped fix3_packager
        # stub shape — see the batch ledger.)
        self.assertEqual(derive([], {(960, 540)}, self.PLAN),
                         'SAMPLES')
        self.assertEqual(derive([], {(960, 540)}, []),
                         'SAMPLES')
        self.assertEqual(derive(self.PLAN, {(1920, 1080)}, []),
                         'INCOMPLETE')

    def test_a5_e8_full_packet_derives_full(self):
        pri = load_tool('package_render_inputs')
        e8 = json.loads((ROOT / 'docs' / 'ledger' / 'task'
                         / 'e8-panic-1792' / 'shotlist.json')
                        .read_text())
        ids = [s['shot_id'] for s in e8['shots']]
        self.assertEqual(len(ids), 66)
        self.assertEqual(pri.derive_package_kind(
            ids, {(1920, 1080)}, ids), 'FULL')
        self.assertEqual(pri.derive_package_kind(
            ids, {(960, 540)}, ids), 'INCOMPLETE')
        self.assertEqual(pri.derive_package_kind(
            ids[:9], {(960, 540)}, ids), 'SAMPLES')

    def _project(self, td, shot_ids, w, h):
        project = td / 'project'
        (project / 'src').mkdir(parents=True)
        (project / 'public' / 'img').mkdir(parents=True)
        shots = []
        for i, sid in enumerate(shot_ids):
            fname = sid.lower() + '.jpg'
            (project / 'public' / 'img' / fname).write_bytes(
                b'\xff\xd8\xff\xd9')
            shots.append({'from': i * 30, 'shot': {
                'shot_id': sid, 'asset': {'file': fname}}})
        seg = {'id': 'SegA', 'frames': 360, 'w': w, 'h': h,
               'shots': shots}
        (project / 'src' / 'data.json').write_text(json.dumps(
            {'fps': 30, 'segments': [seg]}))
        (project / 'src' / 'index.tsx').write_text('export {};\n')
        (project / 'public' / 'img' / 'grain.png').write_bytes(
            b'\x89PNG')
        deps = {'@remotion/cli': '4.0.546', 'remotion': '4.0.546'}
        deps.update({f'dep{i}': '1.0.0' for i in range(5)})
        (project / 'package.json').write_text(json.dumps(
            {'name': 'fixture', 'private': True,
             'dependencies': deps}))
        packages = {'': {'name': 'fixture', 'version': '1.0.0',
                         'dependencies': deps},
                    'node_modules/@remotion/cli': {
                        'version': '4.0.546',
                        'bin': {'remotion': 'remotion-cli.js'}},
                    'node_modules/remotion': {'version': '4.0.546'}}
        for i in range(5):
            packages[f'node_modules/dep{i}'] = {'version': '1.0.0'}
        (project / 'package-lock.json').write_text(json.dumps(
            {'name': 'fixture', 'version': '1.0.0',
             'lockfileVersion': 3, 'packages': packages}))
        shotlist = td / 'shotlist.json'
        shotlist.write_text(json.dumps({'shots': [
            {'shot_id': s} for s in self.PLAN]}))
        return project, shotlist

    def _package(self, td, shot_ids, w, h, extra=()):
        project, shotlist = self._project(td, shot_ids, w, h)
        out_zip = td / 'inputs.zip'
        r = subprocess.run(
            [sys.executable, str(TOOLS / 'package_render_inputs.py'),
             '--project', str(project), '--out', str(out_zip),
             '--shotlist', str(shotlist)] + list(extra),
            capture_output=True, text=True, timeout=300)
        return r, out_zip

    def test_a5_subset_samples_packages(self):
        with tempfile.TemporaryDirectory() as td:
            r, out_zip = self._package(
                Path(td), self.PLAN[:2], 960, 540,
                extra=('--samples',))
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-300:])
            with zipfile.ZipFile(out_zip) as z:
                rec = json.loads(z.read('gates/samples-record.json'))
            self.assertEqual(rec['derived_kind'], 'SAMPLES')

    def test_a5_full_packet_labelled_samples_refuses(self):
        with tempfile.TemporaryDirectory() as td:
            r, out_zip = self._package(
                Path(td), self.PLAN, 1920, 1080,
                extra=('--samples',))
            self.assertNotEqual(r.returncode, 0,
                                'a full packet labelled samples '
                                'must refuse at packaging')
            self.assertFalse(out_zip.exists())

    def test_a5_full_count_at_proxy_is_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            r, out_zip = self._package(
                Path(td), self.PLAN, 960, 540,
                extra=('--samples',))
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-300:])
            self.assertIn('INCOMPLETE', r.stdout + r.stderr)
            self.assertFalse(out_zip.exists())

    def _inputs_dir(self, td, shot_ids, w, h, gate):
        inputs = td / 'inputs'
        (inputs / 'project' / 'src').mkdir(parents=True)
        (inputs / 'gates').mkdir(parents=True)
        shots = [{'from': i * 30, 'shot': {'shot_id': sid}}
                 for i, sid in enumerate(shot_ids)]
        (inputs / 'project' / 'src' / 'data.json').write_text(
            json.dumps({'fps': 30, 'segments': [
                {'id': 'SegA', 'frames': 360, 'w': w, 'h': h,
                 'shots': shots}]}))
        sl_raw = (json.dumps({'shots': [
            {'shot_id': s} for s in self.PLAN]}, indent=1)
            + '\n').encode()
        (inputs / 'gates' / 'shotlist.json').write_bytes(sl_raw)
        if gate == 'samples':
            (inputs / 'gates' / 'samples-record.json').write_text(
                json.dumps({'kind': 'samples-package',
                            'shotlist_sha256': sha(sl_raw)}))
        elif gate == 'preflight':
            rec = {'shotlist_sha256': sha(sl_raw)}
            tm.seal(rec)
            (inputs / 'gates' / 'preflight-record.json').write_text(
                json.dumps(rec, indent=1) + '\n')
        return inputs

    def _verify_inputs(self, inputs):
        return subprocess.run(
            [sys.executable, str(TOOLS / 'package_render_inputs.py'),
             '--verify-inputs', str(inputs)],
            capture_output=True, text=True, timeout=300)

    def test_a5_verify_inputs_refuses_mislabelled_full(self):
        with tempfile.TemporaryDirectory() as td:
            inputs = self._inputs_dir(Path(td), self.PLAN,
                                      1920, 1080, 'samples')
            r = self._verify_inputs(inputs)
            self.assertNotEqual(r.returncode, 0,
                                'the workflow gate must refuse a '
                                'full packet labelled samples')

    def test_a5_verify_inputs_accepts_true_samples(self):
        with tempfile.TemporaryDirectory() as td:
            inputs = self._inputs_dir(Path(td), self.PLAN[:2],
                                      960, 540, 'samples')
            r = self._verify_inputs(inputs)
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-300:])

    def test_a5_verify_inputs_accepts_preflight_full(self):
        with tempfile.TemporaryDirectory() as td:
            inputs = self._inputs_dir(Path(td), self.PLAN,
                                      1920, 1080, 'preflight')
            r = self._verify_inputs(inputs)
            self.assertEqual(r.returncode, 0,
                             (r.stdout + r.stderr)[-300:])

    def test_a6_workflow_gate_step(self):
        a = (ROOT / '.github' / 'workflows' / 'render.yml') \
            .read_bytes()
        b = (ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'workflows'
             / 'render.yml').read_bytes()
        self.assertEqual(a, b, 'the two render.yml copies must '
                               'stay byte-identical')
        self.assertIn(b'--verify-inputs', a)
        self.assertNotIn(b'Require a gate record', a)

    def test_a7_seven_package_stub_refuses(self):
        # Batch 1's F-41 shape, re-proved as this batch's
        # pass-by-design control: >= 7 lock entries present,
        # the root closure unresolvable (dep4 missing) —
        # INCOMPLETE, exit 3, no zip.
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            project, _sl = self._project(td, self.PLAN[:1],
                                         1920, 1080)
            lock = json.loads((project / 'package-lock.json')
                              .read_text())
            del lock['packages']['node_modules/dep4']
            (project / 'package-lock.json').write_text(
                json.dumps(lock))
            out_zip = td / 'inputs.zip'
            r = subprocess.run(
                [sys.executable,
                 str(TOOLS / 'package_render_inputs.py'),
                 '--project', str(project), '--out', str(out_zip)],
                capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 3,
                             (r.stdout + r.stderr)[-300:])
            self.assertIn('INCOMPLETE', r.stdout + r.stderr)
            self.assertFalse(out_zip.exists())


class M2Fixtures(Fixture):
    """Row 3 — one shared check set; pool membership."""

    QUOTE_NARRATION = ('The chairman said "we hold all the '
                       'silver in the world" that spring.\n')

    def setUp(self):
        super().setUp()
        # v2.11 Batch 15 migration (CE-B15-B1): the seal is
        # the real clock, so this class's historical declared
        # dates (2026-11-22/25) are backfills and must name a
        # register row. The fixture register is the real one
        # plus one BACKFILL row, in this class's tmp dir.
        reg = json.loads((ROOT / 'docs/exceptions-register.json')
                         .read_text(encoding='utf-8'))
        # v2.11 Batch 17 migration (B17-2): register rows are
        # record-scoped for the backfill check now too — the
        # row names this fixture record by its true
        # register-relative path.
        reg_path = self.dir / 'exceptions-register.json'
        record_rel = self.state.resolve().relative_to(
            reg_path.resolve().parents[1]).as_posix()
        reg['exceptions'].append({
            'id': 'W-BF', 'rule': 'BACKFILL', 'owner': 'Nikita',
            'reason': 'fixture backfill row (Batch 15 migration)',
            'path': record_rel,
            'expires': '2999-01-01'})
        reg_path.write_text(json.dumps(reg), encoding='utf-8')
        self._old_register_env = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(reg_path)
        self.addCleanup(self._restore_register_env)

    def _restore_register_env(self):
        if self._old_register_env is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_register_env

    def _record_base(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-22', attestations=attest('topic'),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'comparison', 'comparison.md',
                       'test', '2026-11-22',
                       attestations=attest('comparison'),
                       backfill_register='W-BF')

    def _quote_packet(self, narration):
        (self.dir / 'narration.md').write_text(narration,
                                              encoding='utf-8')
        src = self.dir / 'sources'
        src.mkdir(exist_ok=True)
        (src / 'doc.txt').write_text(
            'A committee report about silver markets and the '
            'events of that spring.\n', encoding='utf-8')
        # v2.11 (Class C, CE-7C-1/2): X5 anchors on the
        # plan's DECLARED passages — punctuation-pairing
        # discovery is deleted — so the packet declares its
        # quotation in a bound quotes_plan, and the entry
        # moves to the adoption day where X7 binds. The M2
        # property under test is unchanged: a fabricated
        # quote fails at RECORD and at TRANSITION, not only
        # at verify, because all three paths run ONE set.
        import json as _json
        (self.dir / 'quotes-plan.json').write_text(
            _json.dumps([{'text': 'we hold all the silver '
                                   'in the world',
                          'source': 'hearing transcript'}]),
            encoding='utf-8')

    def _quote_evidence(self):
        ev = self.record_evidence()
        ev['quotes_plan'] = 'quotes-plan.json'
        return ev

    def test_m2_fabricated_quote_refuses_at_record(self):
        self._quote_packet(self.QUOTE_NARRATION)
        self._record_base()
        with self.assertRaises(ValueError) as ctx:
            E.record_stage(self.state, 'text_lock', 'narration.md',
                           'test', '2026-11-25',
                           attestations=attest('text_lock'),
                           evidence=self._quote_evidence(),
                           backfill_register='W-BF')
        self.assertIn('not found verbatim', str(ctx.exception))

    def test_m2_true_quote_records(self):
        self._quote_packet(self.QUOTE_NARRATION)
        (self.dir / 'sources' / 'doc.txt').write_text(
            'Witness: "we hold all the silver in the world" — '
            'from the hearing transcript.\n', encoding='utf-8')
        self._record_base()
        E.record_stage(self.state, 'text_lock', 'narration.md',
                       'test', '2026-11-25',
                       attestations=attest('text_lock'),
                       evidence=self._quote_evidence(),
                       backfill_register='W-BF')
        rec = E.load(self.state)
        self.assertIn('text_lock', rec['stages'])

    def test_m2_fabricated_quote_fails_at_transition(self):
        self._quote_packet(self.QUOTE_NARRATION)
        ev = self.evidence()
        ev['files']['quotes_plan'] = {
            'artifact': 'quotes-plan.json',
            'sha256': sha((self.dir / 'quotes-plan.json')
                          .read_bytes())}
        tl = self.entry('narration.md', '2026-11-25',
                        '2026-11-25T12:00:00+00:00',
                        attest('text_lock'),
                        evidence=ev)
        self.build_record(self.base_entries(tl))
        with self.assertRaises(ValueError) as ctx:
            E.verify_previous(self.state, 'voice')
        self.assertIn('not found verbatim', str(ctx.exception))

    def test_m3_proof_refuses_at_record(self):
        (self.dir / 'narration.md').write_text(
            'The bank organised the silver pool.\n',
            encoding='utf-8')
        self._record_base()
        with self.assertRaises(ValueError) as ctx:
            E.record_stage(self.state, 'text_lock', 'narration.md',
                           'test', '2026-11-25',
                           attestations=attest(
                               'text_lock', exclude=('X7',)),
                           evidence=self.record_evidence(),
                           backfill_register='W-BF')
        self.assertIn('A4 proof', str(ctx.exception))

    def test_m1_probe_check_propagates_to_all_three_paths(self):
        self.assertTrue(hasattr(E, 'STAGE_CHECKS'),
                        'the shared check-set registry must exist')
        marker = 'PROBE-CHECK-MARKER'

        def probe(record, stage, entry, base, record_path=None):
            return [marker] if stage == 'text_lock' else []

        original = E.STAGE_CHECKS
        E.STAGE_CHECKS = tuple(original) + (probe,)
        try:
            # record path
            self._record_base()
            with self.assertRaises(ValueError) as ctx:
                E.record_stage(
                    self.state, 'text_lock', 'narration.md',
                    'test', '2026-11-24',
                    attestations=attest('text_lock',
                                        exclude=('X7',)),
                    evidence=self.record_evidence(),
                    backfill_register='W-BF')
            self.assertIn(marker, str(ctx.exception))
            # transition + verify paths over a recorded entry
            tl = self.entry('narration.md', '2026-11-24',
                            '2026-11-24T12:00:00+00:00',
                            attest('text_lock', exclude=('X7',)),
                            evidence=self.evidence())
            self.build_record(self.base_entries(tl))
            with self.assertRaises(ValueError) as ctx:
                E.verify_previous(self.state, 'voice')
            self.assertIn(marker, str(ctx.exception))
            self.assertIn(marker, self.verrors('text_lock'))
        finally:
            E.STAGE_CHECKS = original

    def test_m4_pool_membership(self):
        import pool_src
        cur = {'assets': [{'asset_id': f'a{i}'}
                          for i in range(12)]}
        add = {'assets': cur['assets'] + [{'asset_id': 'new1'}]}
        self.assertEqual(pool_src.membership_errors(cur, add), [])
        swap = {'assets': cur['assets'][:6] + [
            {'asset_id': f'b{i}'} for i in range(6)]}
        errs = pool_src.membership_errors(cur, swap)
        self.assertEqual(len(errs), 6, errs)
        for i in range(6, 12):
            self.assertIn(f'a{i}', ' '.join(errs))
        dels = [{'asset_id': f'a{i}', 'by': 'coordinator',
                 'date': '2026-11-26', 'reason': 'replaced'}
                for i in range(6, 12)]
        self.assertEqual(
            pool_src.membership_errors(cur, swap, dels), [])
        drop1 = {'assets': cur['assets'][:-1]}
        self.assertEqual(
            len(pool_src.membership_errors(cur, drop1)), 1)
        bad = [{'asset_id': 'a11', 'date': '2026-11-26',
                'reason': 'no decider named'}]
        self.assertEqual(
            len(pool_src.membership_errors(cur, drop1, bad)), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
