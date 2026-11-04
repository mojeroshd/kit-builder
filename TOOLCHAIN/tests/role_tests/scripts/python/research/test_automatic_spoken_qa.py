"""Static regression guards for instruction wiring, not editorial-quality tests."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parent
class AutomaticSpokenQATest(unittest.TestCase):
    def test_startup_triggers_review(self):
        s=(ROOT/'START_PROMPT.md').read_text()
        self.assertIn('AUTOMATIC_SPOKEN_QA.md',s)
        self.assertIn('no separate review prompt is required',s)
    def test_final_qa_invokes_review(self):
        s=(ROOT/'FINAL_QA_PROMPT.md').read_text()
        self.assertIn('Automatic spoken review (mandatory)',s)
        self.assertIn('Spoken QA',s)
    def test_prelisten_is_not_acceptance(self):
        s=(ROOT/'AUTOMATIC_SPOKEN_QA.md').read_text()
        self.assertIn('Prelisten verdict: READY FOR LISTENING REVIEW',s)
        self.assertIn('not a script lock',s)
    def test_review_evidence_boundaries(self):
        s=(ROOT/'AUTOMATIC_SPOKEN_QA.md').read_text()
        for marker in ['Human read-aloud','Generated-audio listen-pass','A sample verifies only that sample','AI1 must not rewrite production files','Optional stylistic preferences; these never block']:
            self.assertIn(marker,s)
if __name__=='__main__': unittest.main()
