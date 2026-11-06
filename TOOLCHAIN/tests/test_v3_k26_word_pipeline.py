"""K26 v3 word source: synthetic inputs only, never provider requests."""
from pathlib import Path
import json,sys,tempfile,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'tests'),str(ROOT)]
import front_common as C

class V3Words(unittest.TestCase):
 def test_late_word_end_to_end_v3(self):
  from test_front_milestone2 import FrontM2
  from front_handoff_v3_export import inspect_bindings,record_consent,export
  from front_handoff_v3 import verify_bundle
  from audioflow import v3_words
  f=FrontM2('runTest');f.setUp();self.addCleanup(f.doCleanups)
  original=C.atomic
  def insert(path,raw):
   if str(path).endswith('OWNER_AUDIO/words.json'):
    d=C.decode(raw);d['words'].append({'word':'phantom','start':84.1,'end':84.2});raw=C.encode(d)
   return original(path,raw)
  with patch.object(C,'atomic',side_effect=insert):f.complete_owner_timing()
  ledger=C.project(f.root)['front_handoff_ledger']['file']
  report=C.load(f.root/'audio/ALIGNMENT_REPORT.json')
  self.assertEqual(report['excluded_after_audio'][0]['word'],'phantom')
  self.assertTrue(all(w['word']!='phantom' for w in report['in_audio_words']))
  b=inspect_bindings(f.root,ledger);record_consent(f.root,b,'TEST ONLY exact export','TEST-ONLY:v3',ledger)
  result=export(f.root,f.base/'out-v3',ledger)
  self.assertEqual(verify_bundle(result['archive'])['directing_inputs']['status'],'PASS')
 def test_inside_word_with_bad_end_never_excluded(self):
  from audioflow import v3_words
  r=v3_words.align([{'shot_id':'A','narration':'hello'}],[{'word':'hello','start':.1,'end':.5},{'word':'bad','start':.99,'end':1.2}],1,30)
  self.assertEqual(r['status'],'FAIL');self.assertEqual(r['excluded_after_audio'],[])
  self.assertTrue(any(x['code']=='WORD_OUTSIDE_AUDIO' for x in r['errors']))
  # A forged passing report cannot bypass the unchanged downstream clock gate.
  from test_front_milestone2 import FrontM2
  from front_handoff_v3_export import inspect_bindings
  import workflow_state as W
  f=FrontM2('runTest');f.setUp();self.addCleanup(f.doCleanups);f.complete_owner_timing()
  path=f.root/'audio/ALIGNMENT_REPORT.json';report=C.load(path)
  report['in_audio_words'].append({'word':'bad','start':83.99,'end':84.2});path.write_bytes(C.encode(report))
  st=C.load(f.root/'STATE.json');st['evidence']['audio/ALIGNMENT_REPORT.json']=C.sha(path.read_bytes());st['seal']=W._seal(st);(f.root/'STATE.json').write_bytes(C.encode(st))
  with self.assertRaisesRegex(ValueError,'Invalid/non-monotonic word timestamp'):
   inspect_bindings(f.root,C.project(f.root)['front_handoff_ledger']['file'])
 def test_offline_recovery_preserves_real_confirmation(self):
  from test_front_milestone2 import FrontM2
  from front_handoff_v3_export import inspect_bindings
  from v3_recover_alignment import recover
  import workflow_state as W
  f=FrontM2('runTest');f.setUp();self.addCleanup(f.doCleanups);f.complete_owner_timing()
  original_record=(f.root/'04_REMOTION_EPISODE/out/owner-listening/RECORD.json').read_bytes()
  path=f.root/'audio/ALIGNMENT_REPORT.json';report=C.load(path)
  report.pop('in_audio_words');report.pop('audio_duration_seconds');path.write_bytes(C.encode(report))
  st=C.load(f.root/'STATE.json');st['evidence'].pop('audio/ALIGNMENT_REPORT.json');st['seal']=W._seal(st);(f.root/'STATE.json').write_bytes(C.encode(st))
  result=recover(f.root);self.assertEqual(result['status'],'PASS')
  self.assertEqual(original_record,(f.root/'04_REMOTION_EPISODE/out/owner-listening/RECORD.json').read_bytes())
  self.assertTrue(inspect_bindings(f.root,C.project(f.root)['front_handoff_ledger']['file']))
  with self.assertRaisesRegex(ValueError,'already exists'):recover(f.root)
if __name__=='__main__':unittest.main()
