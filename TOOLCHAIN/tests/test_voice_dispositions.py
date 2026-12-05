"""Programme item (d): take dispositions — recorded
once in the TTS journal (the gate's ACCEPTED /
DEFECTIVE-DISCARDED vocabulary), and the repair log
rendered from the journal. The E14 proof runs the
gate's own journal + repair-log verification over a
voice record whose Repair sections are the generated
ones, against E14's real journal and counts."""
import hashlib, json, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'),
                str(ROOT / 'SYSTEM/scripts/python')]
import episode_state as ES
import voice_dispatch as VD
import voice_dispositions as D

FIX = ROOT / 'tests/fixtures/progd'

DEFECT = {'locus': 'silver total',
          'expected': '168,674,682.53',
          'heard': '168,647,682.53',
          'proof': 'Groq full pass + clip agree'}


def seed_journal(work, takes=('main', 'r1')):
    rows = []
    for take in takes:
        rows.append({'part': 1, 'take': take,
                     'status': 'DISPATCH'})
        rows.append({'part': 1, 'take': take,
                     'status': 'OK', 'bytes': 10,
                     'sha256': 'x', 'duration_s': 1.0})
    (Path(work) / 'tts-journal.jsonl').write_text(
        ''.join(json.dumps(r) + '\n' for r in rows))


class Adjudicate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        seed_journal(self.work)

    def test_defective_writes_gate_shaped_row(self):
        row = D.adjudicate(self.work, 'main', 'defective',
                           defects=[DEFECT])
        self.assertEqual(row['status'],
                         'DEFECTIVE-DISCARDED')
        self.assertEqual(row['defects'], [DEFECT])
        self.assertIn('168,647,682.53', row['basis'])
        rows = VD.journal_rows(self.work)
        self.assertEqual(rows[-1]['status'],
                         'DEFECTIVE-DISCARDED')
        self.assertIsInstance(rows[-1]['part'], int)

    def test_accepted_writes_row(self):
        D.adjudicate(self.work, 'main', 'defective',
                     defects=[DEFECT])
        row = D.adjudicate(self.work, 'r1', 'accepted',
                           basis='full audit clean')
        self.assertEqual(row['status'], 'ACCEPTED')

    def test_refusals_write_nothing(self):
        before = (self.work / 'tts-journal.jsonl').read_text()
        for call in (
                lambda: D.adjudicate(
                    self.work, 'r9', 'defective',
                    defects=[DEFECT]),          # no OK row
                lambda: D.adjudicate(
                    self.work, 'main', 'defective'),  # no defects
                lambda: D.adjudicate(
                    self.work, 'main', 'accepted',
                    defects=[DEFECT]),          # accepted w/ defects
                lambda: D.adjudicate(
                    self.work, 'main', 'accepted'),  # no basis
                lambda: D.adjudicate(
                    self.work, 'main', 'defective',
                    defects=[{'locus': 'x'}]),  # incomplete defect
                ):
            with self.assertRaises(D.DispositionRefused):
                call()
        self.assertEqual(
            (self.work / 'tts-journal.jsonl').read_text(),
            before)

    def test_recorded_once(self):
        D.adjudicate(self.work, 'main', 'defective',
                     defects=[DEFECT])
        with self.assertRaises(D.DispositionRefused):
            D.adjudicate(self.work, 'main', 'defective',
                         defects=[DEFECT])


class Render(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        seed_journal(self.work)

    def test_sections_carry_both_blocks(self):
        D.adjudicate(self.work, 'main', 'defective',
                     defects=[DEFECT])
        D.adjudicate(self.work, 'r1', 'accepted',
                     basis='full audit clean: every '
                           'figure digit-exact')
        text = D.render_repair_log(
            VD.journal_rows(self.work))
        sections = ES._repair_sections(text)
        self.assertEqual(sorted(sections), [1])
        body = sections[1]
        self.assertTrue(ES._repair_block_present(
            body, 'Defect proof', 'Post-repair '
                                  'verification'))
        self.assertTrue(ES._repair_block_present(
            body, 'Post-repair verification'))
        self.assertIn('168,647,682.53', body)
        self.assertIn('ACCEPTED', body)
        self.assertIn('| main | DEFECTIVE-DISCARDED |',
                      text)

    def test_render_refuses_a_recording_gap(self):
        # r1 exists but main was never adjudicated: the
        # render will not fabricate its defect proof
        with self.assertRaises(D.DispositionRefused):
            D.render_repair_sections(
                VD.journal_rows(self.work))

    def test_cli_round_trip(self):
        self.assertEqual(D.main(
            ['adjudicate', '--work', str(self.work),
             '--take', 'main', '--verdict', 'defective',
             '--defect', 'silver total|168,674,682.53|'
                         '168,647,682.53|Groq full pass '
                         '+ clip agree']), 0)
        self.assertEqual(D.main(
            ['adjudicate', '--work', str(self.work),
             '--take', 'main', '--verdict', 'defective',
             '--defect', 'a|b|c|d']), 2)  # recorded once
        out = self.work / 'log.md'
        self.assertEqual(D.main(
            ['render', '--work', str(self.work),
             '--out', str(out)]), 0)
        self.assertIn('## Repair 1', out.read_text())


# The garbled tokens the sealed E14 record names, per
# defective take — the substance the generated sections
# must reproduce (journal side / sealed-prose side).
GENERATED_TOKENS = {
    'main': ['168,647,682.53'],
    'r1': ['168,644,682', '64,873,324.06'],
    'r2': ['83,042,247'],
    'r3': ['168,674,482.53', '1894'],
    'r4': ['58,632,295.71', '1894'],
    'r5': ['1894'],
    'r6': ['80,042,247', '1894'],
    'r7': ['168,644,682.53'],
    'r8': ['.25', '247'],
    'r9': ['247', '1894'],
    'r10': ['58,333,295.71', '1894'],
    'r11': ['four hundred']}
SEALED_TOKENS = {
    'main': ['168,647,682.53'],
    'r1': ['168,644,682', '64,873,324.06'],
    'r2': ['83,042,247'],
    'r3': ['168,674,482.53', '1894'],
    'r4': ['58,632,295.71', '1894'],
    'r5': ['1894'],
    'r6': ['80,042,247'],
    'r7': ['168,644,682.53'],
    'r8': ['.25', '83,042,247'],
    'r9': ['247'],
    'r10': ['58,333,295.71', '644'],
    'r11': ['four hundred']}
TAKE_ORDER = ['main'] + ['r' + str(i) for i in range(1, 13)]


class E14Proof(unittest.TestCase):
    """E14's sealed voice record, regenerated: the
    journal is E14's real one (13 takes, 12 adjudicated
    defective, r12 accepted); the generated Repair
    sections replace the hand-written ones in a copy of
    voice.md, and the gate's own verification passes
    over the result exactly as it passes over the
    sealed original."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(
            (FIX / 'e14-episode-state.json').read_text())
        cls.entry = cls.record['stages']['voice']
        cls.journal = (FIX / 'e14-tts-journal.jsonl').read_bytes()
        cls.sealed = (FIX / 'e14-voice.md').read_text()
        with tempfile.TemporaryDirectory() as td:
            w = Path(td)
            (w / 'tts-journal.jsonl').write_bytes(
                cls.journal)
            cls.rows = VD.journal_rows(w)
        cls.generated = D.render_repair_sections(cls.rows)

    def _gate_errors(self, voice_text):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            (base / 'tts-journal.jsonl').write_bytes(
                self.journal)
            (base / 'voice.md').write_text(voice_text)
            entry = json.loads(json.dumps(self.entry))
            digest = hashlib.sha256(
                voice_text.encode()).hexdigest()
            entry['checks']['repair_log']['sha256'] = \
                digest
            entry['sha256'] = digest
            rp = base / 'episode-state.json'
            return (ES._tts_journal_errors(
                        entry, base, self.record, rp) +
                    ES._repair_log_errors(
                        entry, base, self.record, rp))

    def test_sealed_baseline_verifies(self):
        self.assertEqual(self._gate_errors(self.sealed),
                         [])

    def test_generated_sections_verify(self):
        head = self.sealed.split('## Repair 1')[0]
        self.assertEqual(
            self._gate_errors(head + self.generated +
                              '\n'), [])

    def test_every_take_accounted_for(self):
        adj = D.adjudications(self.rows)
        self.assertEqual(sorted(adj), sorted(TAKE_ORDER))
        verdicts = {t: adj[t]['status']
                    for t in TAKE_ORDER}
        self.assertEqual(verdicts['r12'], 'ACCEPTED')
        for t in TAKE_ORDER[:-1]:
            self.assertEqual(verdicts[t],
                             'DEFECTIVE-DISCARDED')
        self.assertEqual(
            sorted(ES._repair_sections(self.generated)),
            list(range(1, 13)))

    def test_substance_matches_the_sealed_record(self):
        gen = ES._repair_sections(self.generated)
        sealed = ES._repair_sections(self.sealed)
        self.assertEqual(sorted(sealed),
                         list(range(1, 13)))
        for i, take in enumerate(TAKE_ORDER[:-1], 1):
            for tok in GENERATED_TOKENS[take]:
                self.assertIn(
                    tok, gen[i],
                    'generated Repair ' + str(i) +
                    ' lost ' + tok)
            for tok in SEALED_TOKENS[take]:
                self.assertIn(
                    tok, sealed[i],
                    'sealed Repair ' + str(i) +
                    ' expectation wrong: ' + tok)
        # the acceptance lands in Repair 12's
        # verification block, as in the sealed record
        self.assertIn('ACCEPTED', gen[12])
        self.assertIn('digit-exact', gen[12])


if __name__ == '__main__':
    unittest.main()
