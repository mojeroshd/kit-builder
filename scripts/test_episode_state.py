#!/usr/bin/env python3
"""Episode state record + hard transition gates (owner decision, 2026-11-19).

Covers: record order enforcement, seal tampering, per-transition
blocked-when-missing / blocked-when-changed / passes-when-valid,
and the live wiring at Text Lock (script_locks.text_lock) and at
the final package step (scripts/publication_step.py).
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(NATIVE))
import episode_state as E  # the native core module, not scripts/episode_state.py (CLI)


def attest(stage, **overrides):
    """A complete attestation block for `stage` from the code table."""
    out = []
    for rule in E.ATTESTATION_RULES[stage]:
        item = {'rule': rule, 'status': 'done'}
        item.update(overrides.get(rule, {}))
        out.append(item)
    return out


class EpisodeStateFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.state = self.dir / 'episode-state.json'
        for name in ('plan.md', 'comparison.md', 'lock.json', 'voice.mp3',
                     'sample.mp4', 'full.mp4', 'package.zip'):
            (self.dir / name).write_bytes((name + '-bytes').encode())

    def record_all(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test', '2026-11-19',
                       attestations=attest('topic'))
        E.record_stage(self.state, 'comparison', 'comparison.md', 'test', '2026-11-19',
                       attestations=attest('comparison'))


class RecordAndVerify(EpisodeStateFixture):
    def test_record_order_enforced(self):
        with self.assertRaisesRegex(ValueError, "previous stage 'topic'"):
            E.record_stage(self.state, 'comparison', 'comparison.md', 'test')
        self.record_all()
        rec = E.load(self.state)
        self.assertEqual(rec['stages']['topic']['recorded_by'], 'test')
        self.assertEqual(rec['stages']['comparison']['date'], '2026-11-19')

    def test_verify_missing_stage_blocks(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       attestations=attest('topic'))
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_changed_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_missing_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').unlink()
        with self.assertRaisesRegex(ValueError, 'artifact is missing'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_valid_passes(self):
        self.record_all()
        self.assertEqual(E.verify_previous(self.state, 'text_lock'), 'comparison')

    def test_tampered_record_blocks(self):
        self.record_all()
        text = self.state.read_text()
        self.state.write_text(text.replace('plan.md', 'forged.md'))
        with self.assertRaisesRegex(ValueError, 'altered since it was sealed'):
            E.load(self.state)

    def test_status_reports_stale(self):
        self.record_all()
        (self.dir / 'plan.md').write_bytes(b'changed')
        st = E.status(self.state)
        self.assertEqual(st['topic'], 'STALE')
        self.assertEqual(st['comparison'], 'recorded')
        self.assertEqual(st['voice'], 'missing')

    def test_enforce_near_legacy_is_inactive(self):
        self.assertIsNone(E.enforce_near([self.dir], 'voice'))


class TextLockWiring(EpisodeStateFixture):
    def test_text_lock_blocked_without_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       attestations=attest('topic'))
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            text_lock(script, 'a' * 64)

    def test_text_lock_blocked_on_changed_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            text_lock(script, 'a' * 64)

    def test_text_lock_gate_passes_with_valid_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        # The gate passes; the lock itself then fails for its own reasons
        # (no front lock/audit fixtures here) with a non-stage-gate error.
        with self.assertRaises(Exception) as ctx:
            text_lock(script, 'a' * 64)
        self.assertNotIn('Stage gate', str(ctx.exception))


class VoiceWiring(unittest.TestCase):
    def test_audioflow_run_enforces_voice_gate(self):
        source = (NATIVE / 'audioflow/workflow.py').read_text()
        self.assertIn("enforce_near([project['root']],'voice')", source)


class PublicationWiring(EpisodeStateFixture):
    def run_step(self):
        return subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts/publication_step.py'),
             '--handoff', str(self.dir / 'handoff.json'), '--ledger', str(self.dir / 'ledger.json'),
             '--authored-json', str(self.dir / 'authored.json'), '--srt', str(self.dir / 'captions.srt'),
             '--srt-sha256', 'a' * 64, '--studio-release', 'fixture',
             '--studio-checksums', str(self.dir / 'SHA256SUMS'), '--checksums-sha256', 'b' * 64,
             '--fixture', '--out', str(self.dir / 'out')],
            capture_output=True, text=True)

    def test_publication_blocked_without_full_render(self):
        self.record_all()
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'full_render' is not recorded", result.stderr + result.stdout)

    def test_publication_gate_inactive_without_record(self):
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('Stage gate', result.stderr + result.stdout)


class StageRules(EpisodeStateFixture):
    """Stage hard rules (owner decision, 2026-11-20; docs/STAGE_RULES.md)."""

    def record_through_text_lock(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test', '2026-11-19',
                       attestations=attest('text_lock'))

    def record_voice(self, count=2, repairs=0, log=None):
        checks = {'synthesis_requests': count, 'repair_requests': repairs}
        if log is not None:
            checks['repair_log'] = log
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test', '2026-11-19',
                       checks=checks,
                       attestations=attest('voice'))

    def test_new_record_is_rules_bound(self):
        self.record_all()
        self.assertEqual(E.load(self.state)['stage_rules'], E.RULES_MARKER)

    def test_record_without_attestations_blocks(self):
        with self.assertRaisesRegex(ValueError, 'attestations list covering'):
            E.record_stage(self.state, 'topic', 'plan.md', 'test')

    def test_incomplete_attestations_block(self):
        with self.assertRaisesRegex(ValueError, 'must cover exactly'):
            E.record_stage(self.state, 'topic', 'plan.md', 'test',
                           attestations=attest('topic')[:-1])

    def test_na_attestation_needs_a_reason(self):
        bad = attest('topic', T1={'status': 'na'})
        with self.assertRaisesRegex(ValueError, "'na' without a reason"):
            E.record_stage(self.state, 'topic', 'plan.md', 'test', attestations=bad)
        good = attest('topic', T1={'status': 'na', 'reason': 'no narration claim'})
        E.record_stage(self.state, 'topic', 'plan.md', 'test', attestations=good)

    def test_voice_record_requires_synthesis_count(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.synthesis_requests'):
            E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                           attestations=attest('voice'))

    def test_voice_record_over_cap_blocks(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'the cap is at most 2'):
            self.record_voice(count=3)

    def test_voice_record_within_cap_passes_and_verifies(self):
        self.record_through_text_lock()
        self.record_voice(count=2)
        self.assertEqual(E.verify_stage(self.state, 'voice'), 'voice')
        self.assertEqual(E.verify_previous(self.state, 'scene_sample'), 'voice')

    def test_voice_mains_and_repairs_with_log_pass(self):
        # Owner counting ruling, 2026-11-20: the [K06] cap counts the
        # planned main takes; proven-defect repairs count separately
        # when the repair log is referenced.
        self.record_through_text_lock()
        self.record_voice(count=2, repairs=7, log='voice.md')
        self.assertEqual(E.verify_stage(self.state, 'voice'), 'voice')
        self.assertEqual(E.verify_previous(self.state, 'scene_sample'), 'voice')

    def test_voice_main_takes_over_cap_block_even_with_repairs(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'the cap is at most 2'):
            self.record_voice(count=3, repairs=7, log='voice.md')

    def test_voice_repairs_without_log_reference_block(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.repair_log'):
            self.record_voice(count=2, repairs=3)

    def test_voice_missing_repair_count_blocks(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.repair_requests'):
            E.record_stage(self.state, 'voice', 'voice.mp3', 'test', '2026-11-19',
                           checks={'synthesis_requests': 2},
                           attestations=attest('voice'))

    def test_verify_blocks_a_resealed_rule_violation(self):
        self.record_through_text_lock()
        self.record_voice(count=2)
        record = E.load(self.state)
        record['stages']['voice']['checks']['synthesis_requests'] = 5
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(ValueError, 'violates hard rules'):
            E.verify_previous(self.state, 'scene_sample')
        with self.assertRaisesRegex(ValueError, 'violates hard rules'):
            E.verify_stage(self.state, 'voice')

    def test_legacy_record_without_marker_is_grandfathered(self):
        # A record in the pre-2026-11-20 format: no marker, no checks,
        # no attestations. Existence and integrity checks only.
        record = {'schema': E.SCHEMA, 'episode': 'legacy', 'stages': {}}
        import hashlib
        for stage, name in (('topic', 'plan.md'), ('comparison', 'comparison.md')):
            record['stages'][stage] = {
                'artifact': name,
                'sha256': hashlib.sha256((name + '-bytes').encode()).hexdigest(),
                'date': '2026-11-19', 'recorded_by': 'test'}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        loaded = E.load(self.state)
        self.assertEqual(E.stage_rule_errors(loaded, 'topic'), [])
        self.assertEqual(E.verify_previous(self.state, 'text_lock'), 'comparison')
        # Recording a further stage without new-format data keeps it legacy.
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test')
        self.assertNotIn('stage_rules', E.load(self.state))

    def test_real_legacy_episode_records_still_verify(self):
        for packet in ('e3-1907', 'e4-1832', 'e5-1873'):
            state = (ROOT / 'docs/ledger/task' / packet / 'episode-state.json')
            with self.subTest(packet=packet):
                record = E.load(state)
                self.assertNotIn('stage_rules', record)
                for stage in E.STAGES:
                    self.assertEqual(E.stage_rule_errors(record, stage), [])
                for transition in E.TRANSITIONS:
                    self.assertEqual(E.verify_previous(state, transition),
                                     E.PREVIOUS[transition])

    def test_stage_rules_doc_matches_code_tables(self):
        import re
        text = (ROOT / 'docs/STAGE_RULES.md').read_text(encoding='utf-8')
        doc = {}
        stage = None
        for line in text.splitlines():
            head = re.match(r'^## .*\(state stage: (\w+)\)', line)
            if head:
                stage = head.group(1)
                doc[stage] = {'machine': [], 'attestation': []}
                continue
            rule = re.match(r'^- ([A-Z]\d+) — .*\[(machine|attestation)\]', line)
            if rule and stage:
                doc[stage][rule.group(2)].append(rule.group(1))
        self.assertEqual(sorted(doc), sorted(E.STAGES))
        for stage in E.STAGES:
            with self.subTest(stage=stage):
                self.assertEqual(doc[stage]['machine'],
                                 list(E.MACHINE_RULES.get(stage, ())))
                self.assertEqual(doc[stage]['attestation'],
                                 list(E.ATTESTATION_RULES[stage]))

    def test_cli_record_and_check(self):
        import json
        for stage in ('topic', 'comparison', 'text_lock'):
            att = self.dir / ('att-' + stage + '.json')
            att.write_text(json.dumps(attest(stage)), encoding='utf-8')
        def run(*args):
            return subprocess.run(
                [sys.executable, '-B', str(ROOT / 'scripts/episode_state.py'), *args],
                capture_output=True, text=True)
        art = {'topic': 'plan.md', 'comparison': 'comparison.md',
               'text_lock': 'lock.json'}
        for stage in ('topic', 'comparison', 'text_lock'):
            result = run('record', str(self.state), stage, art[stage],
                         '--by', 'test', '--attestations',
                         str(self.dir / ('att-' + stage + '.json')))
            self.assertEqual(result.returncode, 0, result.stderr)
        att = self.dir / 'att-voice.json'
        att.write_text(json.dumps(attest('voice')), encoding='utf-8')
        blocked = run('record', str(self.state), 'voice', 'voice.mp3',
                      '--by', 'test', '--attestations', str(att))
        self.assertEqual(blocked.returncode, 2)
        self.assertIn('synthesis_requests', blocked.stderr)
        ok = run('record', str(self.state), 'voice', 'voice.mp3', '--by', 'test',
                 '--synthesis-requests', '2', '--repair-requests', '0',
                 '--attestations', str(att))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        checked = run('check', str(self.state), 'voice')
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn('Stage rules OK', checked.stdout)


if __name__ == '__main__':
    unittest.main()
