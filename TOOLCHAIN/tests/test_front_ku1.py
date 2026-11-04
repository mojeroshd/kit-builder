"""K-U1 regression tests. Synthetic fixtures only; network is never used."""
from pathlib import Path
import copy,sys,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python'),str(ROOT)]
import front_common as C,front_text as T,front_research as R
import test_front_milestone2 as M2
draft_spec=M2.draft_spec

class KU1(unittest.TestCase):
 def setUp(self):
  self.f=M2.FrontM2('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups)
 def prepared(self,message='approve',reviewer='TEST_OWNER',name='answer.json'):
  (self.f.root/'message.txt').write_text(message)
  return T.prepare_review_answer(self.f.root,'message.txt',reviewer,'TEST ONLY actual message reference',name)
 def test_style_warnings_and_numeric_word_backed(self):
  s=draft_spec();s['beats'][0]['chunks'][0][0]['text']='Maybe the authority collected fifty public payments through its office while local households bore costs '+('word '*30)
  r=self.f.draft(s);self.assertTrue(r['owner_review_ready']);self.assertTrue(any('number words' in x for x in r['report']['warnings']));self.assertTrue(any('25 words' in x for x in r['report']['warnings']));self.assertTrue(any('hedging' in x for x in r['report']['warnings']))
 def test_unbacked_number_word_blocks(self):
  s=draft_spec();s['beats'][0]['chunks'][0][0]['text']='The authority collected fifty one payments through its documented office while households bore costs.'
  r=self.f.draft(s);self.assertFalse(r['owner_review_ready']);self.assertTrue(any('numeric claim' in x for x in r['report']['errors']))
 def test_missing_visual_intent_warns_but_invalid_index_blocks(self):
  s=draft_spec();s['beats'][0]['chunks'][0][0]['visual_words']=[];r=self.f.draft(s);self.assertTrue(r['owner_review_ready']);self.assertTrue(any('no visual-word' in x for x in r['report']['warnings']))
  s['revision']='r2';s['beats'][0]['chunks'][0][0]['visual_words']=[999];r=T.draft(self.f.root,self.f.file('bad-visual.json',s));self.assertFalse(r['owner_review_ready'])
 def test_missing_claim_still_blocks(self):
  s=draft_spec();s['beats'][0]['chunks'][0][0]['claim_ids']=[];r=self.f.draft(s);self.assertFalse(r['owner_review_ready'])
 def test_approval_only_from_explicit_message(self):
  self.f.draft();a=self.prepared();self.assertEqual(a['result'],'PASS');d=C.load(self.f.root/'answer.json');self.assertEqual(d['owner_message'],'approve');self.assertTrue(all(x['result']=='PASS' for x in d['answers'].values()));T.record_review(self.f.root,self.f.root/'answer.json');T.verify_review(self.f.root,C.project(self.f.root))
 def test_changes_and_ambiguous_not_approved(self):
  self.f.draft()
  for i,msg in enumerate(('Please shorten sentence S1','looks fine')):
   self.assertEqual(self.prepared(msg,name='answer%d.json'%i)['result'],'FAIL');self.assertTrue(all(x['result']=='FAIL' for x in C.load(self.f.root/('answer%d.json'%i))['answers'].values()))
 def test_producer_as_reviewer_rejected(self):
  self.f.draft()
  with self.assertRaises(ValueError):self.prepared(reviewer='TEST_PRODUCER')
 def test_unsafe_output_rejected(self):
  self.f.draft()
  with self.assertRaises(ValueError):self.prepared(name='../escape.json')
 def test_delta_review_binds_prior_receipt_and_diff(self):
  self.f.reviewed();s=draft_spec();s['revision']='r2';s['beats'][0]['chunks'][0][0]['text']='The authority collected public payments through its own office while local households bore costs.'
  r=T.draft(self.f.root,self.f.file('r2.json',s));self.assertTrue(r['owner_review_ready']);p=C.load(self.f.root/r['directory']/'OWNER_REVIEW_PACKET.json');self.assertEqual(len(p['delta']['changed_sentences']),1);self.assertEqual(self.prepared(name='r2-answer.json')['scope'],'focused');T.record_review(self.f.root,self.f.root/'r2-answer.json');T.verify_review(self.f.root,C.project(self.f.root))
 def test_changed_owner_cannot_carry_review(self):
  self.f.reviewed();s=draft_spec();s['revision']='r2';s['beats'][0]['chunks'][0][0]['text']+=' Here.';T.draft(self.f.root,self.f.file('r2.json',s))
  with self.assertRaisesRegex(ValueError,'same owner'):self.prepared(reviewer='ANOTHER_OWNER')
 def test_structural_edit_falls_back_to_full(self):
  self.f.reviewed();s=draft_spec();s['revision']='r2';s['speech_metadata']['delivery_notes']='Changed';r=T.draft(self.f.root,self.f.file('r2.json',s));self.assertNotIn('delta',C.load(self.f.root/r['directory']/'OWNER_REVIEW_PACKET.json'));self.assertEqual(self.prepared()['scope'],'full')
 def test_tampered_previous_review_blocks(self):
  self.f.reviewed();old=self.f.root/C.project(self.f.root)['front_review']['file'];s=draft_spec();s['revision']='r2';s['beats'][0]['chunks'][0][0]['text']+=' Here.';T.draft(self.f.root,self.f.file('r2.json',s));old.write_text('{}')
  with self.assertRaises(ValueError):self.prepared()
 def test_stale_packet_rejected(self):
  self.f.draft();self.prepared();c=C.project(self.f.root);p=self.f.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json';p.write_text(p.read_text()+' ')
  with self.assertRaises(ValueError):T.record_review(self.f.root,self.f.root/'answer.json')
 def test_two_empty_rounds_warn_no_retry(self):
  C.atomic(self.f.root/'FRONT/RESEARCH_ROUNDS.json',C.encode({'rounds':[{'completed':True,'qualified':0},{'completed':True,'qualified':0}]}))
  with patch.object(R.subprocess,'run',side_effect=AssertionError('network forbidden')):
   self.assertIn('EDITORIAL_TEST',R.round_state(self.f.root)['warning'])
   with self.assertRaises(ValueError):R.run(self.f.root)
 def test_unfinished_round_still_blocks(self):
  C.atomic(self.f.root/'FRONT/RESEARCH_ROUNDS.json',C.encode({'rounds':[{'status':'IN_PROGRESS'}]}))
  with self.assertRaisesRegex(ValueError,'Unfinished'):R.round_state(self.f.root)
 def test_forged_delta_is_rejected(self):
  self.f.reviewed();s=draft_spec();s['revision']='r2';s['beats'][0]['chunks'][0][0]['text']+=' Here.';r=T.draft(self.f.root,self.f.file('r2.json',s));p=self.f.root/r['directory']/'OWNER_REVIEW_PACKET.json';d=C.load(p);d['delta']['changed_sentences'][0]['after']='forged';p.write_bytes(C.encode(d))
  with self.assertRaisesRegex(ValueError,'diff'):self.prepared()
 def test_packet_binding_tamper_rejected(self):
  self.f.draft();c=C.project(self.f.root);p=self.f.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json';d=C.load(p);d['bindings']['script_sha256']='0'*64;p.write_bytes(C.encode(d))
  with self.assertRaisesRegex(ValueError,'bindings'):self.prepared()
 def test_four_changes_require_full_review(self):
  self.f.reviewed();s=draft_spec();s['revision']='r2'
  for row in s['beats'][0]['chunks'][0][:4]:row['text']+=' Here.'
  r=T.draft(self.f.root,self.f.file('r2.json',s));self.assertNotIn('delta',C.load(self.f.root/r['directory']/'OWNER_REVIEW_PACKET.json'))
 def test_word_narration_preserved_through_lock_and_export(self):
  s=draft_spec();s['beats'][0]['chunks'][0][0]['text']='The authority collected fifty public payments through its office while local households bore costs.'
  self.f.draft(s);self.prepared();T.record_review(self.f.root,self.f.root/'answer.json')
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   T.lock(self.f.root)
   from audioflow import owner_audio as O
   r=O.export(self.f.root);self.assertEqual(r['status'],'PASS');self.assertIn('fifty',(self.f.root/'AUDIO_HANDOFF/NARRATION_SCRIPT.txt').read_text())
if __name__=='__main__':unittest.main()
