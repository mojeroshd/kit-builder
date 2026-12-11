#!/usr/bin/env python3
"""WS5 attestation deletions — real-path negative tests.

The six machine-covered rules (M3, F1, P1, P2,
P3, P7; X5/X7 restored by red-team landed 1) lose their attestation line from episode 18:
not demanded, refused if present. Earlier episodes keep
the attestation form exactly as sealed. Driven through
episode_state.stage_rule_errors, the seal's own surface.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(
    ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'))
import episode_state as E  # noqa: E402


def attest(stage, drop=()):
    return [{'rule': r, 'status': 'done'}
            for r in E.ATTESTATION_RULES[stage]
            if r not in drop]


def attestation_errors(episode, stage, attestations):
    record = {'schema': E.SCHEMA, 'episode': episode,
              'stage_rules': E.RULES_MARKER, 'stages': {}}
    entry = {'artifact': 'x.md', 'sha256': '0' * 64,
             'date': '2026-12-10', 'recorded_by': 'test',
             'sealed_on': '2026-12-10T09:00:00+00:00',
             'attestations': attestations}
    return [e for e in E.stage_rule_errors(
        record, stage, entry)
        if 'attestation' in e]


def converted_at(stage, episode):
    return tuple(
        rule for rule in
        E.CONVERTED_ATTESTATION_RULES.get(stage, ())
        if episode >=
        E.converted_attestation_from_episode(stage, rule))


class ConvertedAttestations(unittest.TestCase):
    def test_e18_missing_converted_lines_pass(self):
        for stage in E.CONVERTED_ATTESTATION_RULES:
            with self.subTest(stage=stage):
                errs = attestation_errors(
                    'e18-fixture', stage,
                    attest(stage,
                           drop=converted_at(stage, 18)))
                self.assertEqual(errs, [], errs)

    def test_e18_converted_line_refused(self):
        for stage in E.CONVERTED_ATTESTATION_RULES:
            with self.subTest(stage=stage):
                errs = attestation_errors(
                    'e18-fixture', stage, attest(stage))
                for rule in converted_at(stage, 18):
                    self.assertTrue(
                        any(rule in e
                            and 'not accepted' in e
                            for e in errs), errs)

    def test_m1_attestation_kept_at_e18_deleted_e19(self):
        # Verification round-2 Batch 1: E18 comparison
        # sealed WITH M1 before the deletion existed;
        # the deletion binds from E19 only.
        self.assertEqual(
            E.converted_attestation_from_episode(
                'comparison', 'M1'), 19)
        errs = attestation_errors(
            'e18-fixture', 'comparison',
            attest('comparison', drop=('M3',)))
        self.assertEqual(errs, [], errs)
        errs = attestation_errors(
            'e19-fixture', 'comparison',
            attest('comparison', drop=('M3',)))
        self.assertTrue(any('M1' in e
                            and 'not accepted' in e
                            for e in errs), errs)

    def test_e17_keeps_attestation_form(self):
        for stage, rules in \
                E.CONVERTED_ATTESTATION_RULES.items():
            with self.subTest(stage=stage):
                if not rules:
                    continue
                errs = attestation_errors(
                    'e17-fixture', stage,
                    attest(stage, drop=rules))
                self.assertTrue(
                    any('must cover exactly' in e
                        for e in errs), errs)
                errs = attestation_errors(
                    'e17-fixture', stage, attest(stage))
                self.assertEqual(errs, [], errs)

    def test_unconverted_rules_still_demanded_e18(self):
        # X3 (mixed) missing at E18 still blocks: only the
        # machine-covered lines were deleted (X5 restored by
        # red-team landed 1 until its conversion decides).
        errs = attestation_errors(
            'e18-fixture', 'text_lock',
            attest('text_lock', drop=('X5', 'X7', 'X3')))
        self.assertTrue(
            any('must cover exactly' in e for e in errs),
            errs)


if __name__ == '__main__':
    unittest.main()
