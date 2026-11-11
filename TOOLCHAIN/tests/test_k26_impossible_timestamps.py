"""Owner-approved K26 impossible timestamp regressions, offline only."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))

class ImpossibleTimestamps(unittest.TestCase):
 def test_impossible_reversals_excluded_with_evidence_and_count_as_uncovered(self):
  from audioflow import v3_words
  words=[{'word':'first','start':1.,'end':1.1},{'word':'lost','start':.6,'end':.7},
         {'word':'next','start':.8,'end':1.0},{'word':'last','start':2.,'end':2.1},
         {'word':'phantom','start':3.1,'end':3.2}]
  result=v3_words.align([{'shot_id':'A','narration':'first lost next last'}],words,3,30)
  excluded=result['excluded_impossible'];self.assertEqual([x['word'] for x in excluded],['lost','phantom'])
  self.assertEqual([x['reason'] for x in excluded],['start_before_preceding_kept_over_one_third_second','start_after_audio_end'])
  self.assertTrue(all(x['audio_duration_seconds']==3 and 'start' in x and 'end' in x for x in excluded))
  self.assertEqual([w['word'] for w in result['in_audio_words']],['first','next','last'])
  self.assertLess(result['coverage_percent'],95.0);self.assertEqual(result['status'],'FAIL')
  self.assertTrue(any(e['code']=='LOW_COVERAGE' for e in result['errors']))
  self.assertTrue(any(d['type']=='bounded_backward_start' for d in result['decisions']))
  self.assertEqual(words[1]['start'],.6)
 def test_reversal_compares_preceding_kept_word(self):
  from audioflow import v3_words
  words=[{'word':'a','start':1.,'end':1.1},{'word':'bad','start':.3,'end':.4},{'word':'b','start':.7,'end':.8}]
  r=v3_words.align([{'shot_id':'A','narration':'a b'}],words,2,30)
  self.assertEqual([w['word'] for w in r['in_audio_words']],['a','b'])
  self.assertEqual([w['word'] for w in r['excluded_impossible']],['bad'])
 def test_reversal_with_other_invalid_clock_is_not_hidden(self):
  from audioflow import v3_words
  words=[{'word':'first','start':1.,'end':1.1},{'word':'bad','start':.5,'end':3.2}]
  r=v3_words.align([{'shot_id':'A','narration':'first bad'}],words,3,30)
  self.assertEqual(r['excluded_impossible'],[])
  self.assertTrue(any(e['code']=='WORD_OUTSIDE_AUDIO' for e in r['errors']))
  eligible,excluded,_=v3_words.exclude_impossible(words,5,30,1,local_duration=3)
  self.assertEqual(eligible,words);self.assertEqual(excluded,[])
