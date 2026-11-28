#!/usr/bin/env python3
"""v2.11 Batch 7C — Class C (quote opt-in, items 13–14).

Row 7 of BUILD-BRIEF-v3 §1: the quotes_plan binding becomes
required text_lock data unconditionally (the attestation-date
trigger is deleted), the narration is identified by its seal
binding (the filename-suffix path is deleted), and extraction
anchors on the plan's DECLARED passages verified verbatim —
punctuation-pairing discovery is deleted.

Applicability adjudication (batch-07c.md §0.1, measured):
the plan regime binds exactly when X7 binds the entry under
the DATE machinery (`_rule_binds` on the applicability
date) — the borrowed PROOF_FROM gate is deleted, a dateless
entry binds (fail closed), and a pre-adoption entry carrying
no X7 attestation keeps its era (the sealed corpus E1/E7/
E8/E9 is the standing control).
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(NATIVE))
import episode_state as E  # noqa: E402


def attest(stage, exclude=(), **overrides):
    """A complete attestation block for `stage` (Batch 2's
    idiom: a pre-adoption entry EXCLUDES the later rule)."""
    out = []
    for rule in E.ATTESTATION_RULES[stage]:
        if rule in exclude:
            continue
        item = {'rule': rule, 'status': 'done'}
        item.update(overrides.get(rule, {}))
        out.append(item)
    return out


def sha(b):
    import hashlib
    return hashlib.sha256(b).hexdigest()


CLEAN_NARRATION = ('The bank received the gold. The window '
                   'stayed shut.\n')


class Batch7CFixture(unittest.TestCase):
    def setUp(self):
        self._old_sentinel = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.TEST_SENTINEL_ENV] = '1'
        self.addCleanup(self._restore_sentinel)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.state = self.dir / 'episode-state.json'
        for name in ('plan.md', 'comparison.md'):
            (self.dir / name).write_bytes((name + '-bytes').encode())
        (self.dir / 'claim-ledger.csv').write_text(
            'claim,source\nThe bank received the gold,ledger\n',
            encoding='utf-8')
        (self.dir / 'review.md').write_text(
            'Independent review: PASS on all claims.\n',
            encoding='utf-8')
        # v2.11 Batch 15 migration (CE-B15-B1): the seal is
        # the real clock, so this suite's historical
        # declared dates are backfills and must name a
        # register row. The fixture register is the real
        # one plus one BACKFILL row, in this test's tmp dir.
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

    def _restore_sentinel(self):
        if self._old_sentinel is None:
            os.environ.pop(E.TEST_SENTINEL_ENV, None)
        else:
            os.environ[E.TEST_SENTINEL_ENV] = self._old_sentinel

    # -- packet helpers -------------------------------------
    def write_narration(self, text, name='narration.md'):
        (self.dir / name).write_text(text, encoding='utf-8')
        return name

    def write_plan(self, plan, name='quotes-plan.json', raw=None):
        (self.dir / name).write_text(
            raw if raw is not None else json.dumps(plan),
            encoding='utf-8')
        return name

    def write_corpus(self, text, name='source-map.md'):
        (self.dir / name).write_text(text, encoding='utf-8')

    def entry(self, artifact='narration.md', date='2026-11-27',
              plan_name=None, plan_spec='bound', **kw):
        """A hand-built text_lock entry. plan_spec: 'bound'
        (a real {artifact, sha256} binding), 'null' (the
        evidence key present with a null spec), 'absent'
        (no quotes_plan key at all)."""
        e = {'artifact': artifact, 'date': date}
        if plan_spec != 'absent':
            files = {}
            if plan_spec == 'bound':
                files['quotes_plan'] = {
                    'artifact': plan_name or 'quotes-plan.json',
                    'sha256': 'x'}
            elif plan_spec == 'null':
                files['quotes_plan'] = None
            e['evidence'] = {'reviewer': 'test', 'files': files}
        e.update(kw)
        return e

    def record_base(self, day='2026-11-19'):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       day, attestations=attest('topic'),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'comparison', 'comparison.md',
                       'test', day, attestations=attest('comparison'),
                       backfill_register='W-BF')

    def record_evidence(self, with_plan=False):
        ev = {'claim_ledger': 'claim-ledger.csv',
              'independent_review': 'review.md',
              'reviewer': 'test'}
        if with_plan:
            ev['quotes_plan'] = 'quotes-plan.json'
        return ev


class QuotePlanRequiredData(Batch7CFixture):
    """C-1: an X7-'done' packet with an unbound plan fails
    text_lock record at ANY attestation date at which X7
    binds — the adoption day, the old hand-typed trigger
    day, and after — and a dateless entry binds (the old
    gate returned [] for both the pre-era dates it borrowed
    and for no date at all)."""

    def test_c1_unbound_plan_refuses_record_at_any_binding_date(self):
        self.write_narration(CLEAN_NARRATION)
        # The binding dates constructible at record time:
        # the adoption day itself and the day after (the old
        # hand-typed trigger day). Later dates are refused
        # as future-dated before any check runs.
        for day in ('2026-11-25', '2026-11-26'):
            with self.subTest(day=day):
                self.record_base()
                with self.assertRaises(ValueError) as ctx:
                    E.record_stage(
                        self.state, 'text_lock', 'narration.md',
                        'test', day,
                        attestations=attest('text_lock'),
                        evidence=self.record_evidence(),
                        backfill_register='W-BF')
                self.assertIn('quotes_plan', str(ctx.exception))
                self.state.unlink()

    def test_c1_dateless_entry_binds(self):
        # The old gate: entry_date is None -> []. The regime
        # keys on X7's own binding, whose standing semantics
        # fail closed on an unparseable/absent date.
        self.write_narration(CLEAN_NARRATION)
        e = {'artifact': 'narration.md'}
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)

    def test_c1_forged_declared_date_does_not_escape(self):
        # Governed entry: declared date forged back to
        # 2026-11-24 inside the backfill tolerance, first
        # seal on the adoption day. Applicability follows
        # the seal (Batch 2, D-3 shape).
        self.write_narration(CLEAN_NARRATION)
        e = {'artifact': 'narration.md', 'date': '2026-11-24',
             'sealed_on': '2026-11-25T12:00:00+00:00',
             'attestations': attest('text_lock')}
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)

    def test_c1_control_pre_adoption_entry_keeps_its_era(self):
        # CONTROL (green before and after): a pre-adoption
        # entry carrying no X7 attestation binds no plan and
        # is not retro-checked — E1/E7/E8/E9's sealed shape.
        self.write_narration(CLEAN_NARRATION)
        e = {'artifact': 'narration.md', 'date': '2026-11-24',
             'attestations': attest('text_lock', exclude=('X7',))}
        self.assertEqual(E._quote_plan_errors(self.dir, e), [])
        self.assertEqual(E._quote_errors(self.dir, e), [])

    def test_c1_bound_empty_plan_is_a_valid_declaration(self):
        # Binding an empty plan is an explicit declaration
        # (the episode plans no quotes), not the opt-in
        # escape: the binding exists, both halves run.
        self.write_narration(CLEAN_NARRATION)
        self.write_plan([])
        e = self.entry()
        self.assertEqual(E._quote_plan_errors(self.dir, e), [])
        self.assertEqual(E._quote_errors(self.dir, e), [])


class MissingInputsIncomplete(Batch7CFixture):
    """C-2: missing narration / null spec record INCOMPLETE
    (via M1) — never a silent pass."""

    def test_c2_null_spec_is_incomplete(self):
        self.write_narration(CLEAN_NARRATION)
        e = self.entry(plan_spec='null')
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)

    def test_c2_missing_narration_is_incomplete(self):
        # Plan bound; the bound narration file is absent.
        self.write_plan([{'text': 'The window stayed shut.',
                          'source': 'ledger'}])
        e = self.entry()  # narration.md never written
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)


class SuffixEscapeDeleted(Batch7CFixture):
    """C-3: a narration file NOT ending in .md (the .txt
    escape) is identified by its seal binding and checked —
    the suffix path admits no escape."""

    PASSAGE = 'The window stayed shut through the winter.'

    def _packet(self, corpus_has_passage):
        self.write_narration(
            'The clerk wrote: "' + self.PASSAGE + '" and '
            'filed the page.\n', name='narration.txt')
        self.write_plan([{'text': self.PASSAGE,
                          'source': 'ledger'}])
        self.write_corpus(
            ('Source notes. ' + self.PASSAGE + '\n')
            if corpus_has_passage else 'Source notes only.\n')
        return self.entry(artifact='narration.txt')

    def test_c3_txt_narration_declared_quote_checked_vs_corpus(self):
        e = self._packet(corpus_has_passage=False)
        errs = E._quote_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('not found verbatim', errs[0])
        self.assertIn('[X5]', errs[0])

    def test_c3_txt_narration_clean_twin_passes_both_halves(self):
        e = self._packet(corpus_has_passage=True)
        self.assertEqual(E._quote_errors(self.dir, e), [])
        self.assertEqual(E._quote_plan_errors(self.dir, e), [])

    def test_c3_txt_narration_plan_verified_vs_narration(self):
        self.write_narration('Nothing quoted here.\n',
                             name='narration.txt')
        self.write_plan([{'text': self.PASSAGE,
                          'source': 'ledger'}])
        e = self.entry(artifact='narration.txt')
        errs = E._quote_plan_errors(self.dir, e)
        self.assertTrue(
            any('not a contiguous passage' in x for x in errs),
            errs)


class ByteSourceNoSubstitute(Batch7CFixture):
    """C-4: a bound plan with the narration absent plus a
    byte_source present records INCOMPLETE — byte_source is
    no substitute for the bound narration."""

    def test_c4_absent_txt_narration_with_byte_source(self):
        self.write_plan([{'text': 'The window stayed shut.',
                          'source': 'ledger'}])
        e = self.entry(
            artifact='narration.txt',  # never written
            byte_source={'repo': 'mojeroshd/Studio',
                         'tag': 'e-fixture',
                         'path': 'narration.txt'})
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)

    def test_c4_absent_md_narration_with_byte_source(self):
        self.write_plan([{'text': 'The window stayed shut.',
                          'source': 'ledger'}])
        e = self.entry(
            byte_source={'repo': 'mojeroshd/Studio',
                         'tag': 'e-fixture',
                         'path': 'narration.md'})
        errs = E._quote_plan_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '), errs)


class DeclaredPassagesVerbatim(Batch7CFixture):
    """C-5: declared passages in mixed curly/straight marks
    and spanning a newline verify verbatim — against the
    narration (X7) and against the source corpus (X5)."""

    NARRATION = ('The clerk said the figures don\u2019t lie '
                 'and read on: "The window stayed shut '
                 'through the winter\nand the ledger '
                 'balanced."\n')
    MIXED = 'the figures don\u2019t lie'      # curly in narration
    MIXED_PLAN = "the figures don't lie"      # straight in plan
    SPANNING = ('The window stayed shut through the winter '
                'and the ledger balanced.')

    def _packet(self, plan_texts, corpus_text):
        self.write_narration(self.NARRATION)
        self.write_plan([{'text': t, 'source': 'ledger'}
                         for t in plan_texts])
        self.write_corpus(corpus_text)
        return self.entry()

    def test_c5_mixed_marks_and_newline_span_verify(self):
        e = self._packet(
            [self.MIXED_PLAN, self.SPANNING],
            'Notes: the figures don\u2019t lie, he said. '
            + self.SPANNING + '\n')
        self.assertEqual(E._quote_plan_errors(self.dir, e), [])
        self.assertEqual(E._quote_errors(self.dir, e), [])

    def test_c5_newline_spanning_passage_missing_from_corpus_fails(self):
        # The old discovery dropped newline-spanning spans,
        # so this declared passage was never corpus-checked.
        e = self._packet([self.SPANNING],
                         'Notes with none of it.\n')
        errs = E._quote_errors(self.dir, e)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('not found verbatim', errs[0])

    def test_c5_mutated_mixed_mark_passage_fails_x7(self):
        # Proves the mixed-mark passage is VERIFIED, not
        # skipped: one word changed and X7 refuses it.
        e = self._packet(["the figures don't lie today"],
                         'irrelevant\n')
        errs = E._quote_plan_errors(self.dir, e)
        self.assertTrue(
            any('not a contiguous passage' in x for x in errs),
            errs)


class NoPromotion(Batch7CFixture):
    """C-6: a narration with inch marks (5'11", 6" pipe) and
    a two-paragraph quotation promotes NO un-declared text
    to a quote. The old pairing discovery paired the two
    inch marks and fabricated a quotation out of the prose
    between them (' tall and carried a 6')."""

    NARRATION = ('He stood 5\'11" tall and carried a 6" pipe '
                 'to the vault. The report opened: "We find '
                 'the bank acted with care\n\nand with full '
                 'knowledge of the risk." She closed the '
                 'folder.\n')
    DECLARED = 'She closed the folder.'

    def test_c6_undeclared_text_is_not_a_quote(self):
        self.write_narration(self.NARRATION)
        self.write_plan([{'text': self.DECLARED,
                          'source': 'ledger'}])
        # The corpus holds ONLY the declared passage: the
        # fabricated inch-mark span and the two-paragraph
        # quotation are absent, so any promotion of either
        # would fail X5 here.
        self.write_corpus('Notes. ' + self.DECLARED + '\n')
        e = self.entry()
        self.assertEqual(E._quote_errors(self.dir, e), [])
        self.assertEqual(E._quote_plan_errors(self.dir, e), [])


class EvidenceRoleSchema(Batch7CFixture):
    """C-7: the quotes_plan evidence role carries a
    registered content schema (the registry's own rule: a
    role in production use requires one). Before this
    batch the role had none, so every honest plan binding
    — E10's included — recorded the F-18 INCOMPLETE."""

    def test_c7_wellformed_plan_passes_its_schema(self):
        self.write_plan([{'text': 'The window stayed shut.',
                          'source': 'ledger'}])
        self.assertEqual(
            E._evidence_content_errors(
                'quotes_plan', self.dir / 'quotes-plan.json'),
            [])

    def test_c7_malformed_plan_fails_its_schema(self):
        self.write_plan(None, raw='{"not": "a list"}')
        errs = E._evidence_content_errors(
            'quotes_plan', self.dir / 'quotes-plan.json')
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('bound as a quotes plan', errs[0])


if __name__ == '__main__':
    unittest.main(verbosity=2)
