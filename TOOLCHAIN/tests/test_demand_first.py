"""Synthetic offline market/consent regressions; no real owner grant or market truth.
Real handoff, native/owner-transcript, current-consent and topic-check logic execute.
Only legacy accounting during fixture generation is mocked; fresh-project validation
uses the real unsigned contract. No production signing setup or analytics needed.
"""
import copy,csv,io,json,os,sys,tempfile,unittest
from pathlib import Path
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src')]
import research_bridge as B,project_workflow as W,current_consent as C,owner_state as O,artifact_security as A
import test_owner_subtitle_stop_v16 as transcript_fixtures

class DemandFirst(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'project'
  fixture=transcript_fixtures.OwnerSubtitleStop();
  with patch.dict(os.environ,{'LEDGER_OWNER_STATE':'SYNTHETIC_NOT_READ'}),patch.object(O,'session_state',return_value={'head_sha256':'0'*64,'cumulative_api_calls':0}):
   fixture.setUp();self.addCleanup(fixture.doCleanups);self.files=fixture.formal_payload()
  self.decision_name=next(n for n in self.files if n.startswith('Episode_Decision_Log_'))
  self.brief=next(n for n in self.files if n.startswith('Episode_Research_Brief_'))
  self.decision=B.section(self.files[self.decision_name],'TOPIC DECISION');self.run=B.section(self.files[self.brief],'RESEARCH TO STORY')['run_key']
  W.init(self.root,'host','story.md',self.run,[])
  self.decision['cumulative_api_calls']=None;self.decision['cumulative_budget_reference']=None;self.decision['current_project_reference']=C.accounting_reference(self.root)
  self.selection=self.decision['selection'];self.intent='current-chat:https://example.invalid/SYNTHETIC-owner-message-specific-editorial-exception'
 def pack(self,refresh_refs=True):
  if refresh_refs:self.selection['topic_check_evidence']={n:B.digest(self.files[n]) for n in ('evidence/topic_check/topic_check.csv','evidence/topic_check/manifest.json','evidence/topic_check/topic_check_videos.csv') if n in self.files}
  self.files[self.decision_name]=('Run Key: '+self.run+'\n\n## TOPIC DECISION\n```json\n'+json.dumps(self.decision)+'\n```\n').encode()
  self.files['REGISTRY_ROW.json']=json.dumps(O.registry_row(self.run,self.decision,B.digest(self.files[self.brief]),B.digest(self.files[self.decision_name]),project_root=self.root)).encode()
  self.manifest();return self.files
 def manifest(self):
  raw='Run Key: '+self.run+'\nTranscript coverage: 1/1\nTranscript gate: COMPLETE\nResearch bridge: '+B.SCHEMA+'\nSelection policy: '+B.SELECTION_POLICY+'\n| file | role | bytes | sha256 |\n|---|---|---|---|\n'
  raw+=''.join('| '+n+' | test | '+str(len(b))+' | '+B.digest(b)+' |\n' for n,b in self.files.items() if n!='HANDOFF_README.md')
  self.files['HANDOFF_README.md']=(raw+'| HANDOFF_README.md | test | 0 | self |\n').encode()
 def inspect(self,**kwargs):return B.inspect_payload(self.pack(),project_root=self.root,**kwargs)
 def blocked(self,message):
  with self.assertRaisesRegex((ValueError,csv.Error),message):self.inspect()
 def verdict(self,value):self.files['evidence/topic_check/topic_check.csv']=('topic,verdict\nSynthetic promise family,'+value+'\n').encode()
 def permission(self):
  self.selection['route']='EDITORIAL_TEST';self.selection['market_basis']['confidence']='LIMITED'
  doc={'run_key':self.run,'scope':'editorial-test-route','decision':'ALLOW_EDITORIAL_TEST','topic_check_topic':self.selection['topic_check_topic'],'exception':'SYNTHETIC owner explicitly permits this episode despite limited market evidence; no other grant.','owner_message_reference':self.intent}
  (self.root/'editorial-decision.json').write_text(json.dumps(doc))
  record=W.record(self.root,'editorial-decision.json','user','editorial-test-route',intent_reference=self.intent)
  file=next((self.root/'.ledger/reviews').glob('*.json'))
  self.selection['editorial_exception_permission']={'file':file.relative_to(self.root).as_posix(),'sha256':B.digest(file.read_bytes())}
  return file,record
 def test_market_led_without_permission_signing_or_prior_analytics(self):
  with patch.object(A,'trusted_public_key',side_effect=AssertionError('no keys')),patch.object(A,'protected_file',side_effect=AssertionError('no signing setup')),patch.object(O,'session_state',side_effect=AssertionError('no legacy state')):
   result=self.inspect()
  self.assertEqual(result['market_demand_verdict'],'OPEN');self.assertEqual(result['outcome_guarantee'],'NOT_PROVEN');self.assertIsNone(result['editorial_exception_permission']);self.assertFalse(result['production_authorized'])
  self.assertNotIn('prior_episode_review',self.selection['test_plan']);self.assertFalse(any('analytics' in n for n in self.files));self.assertNotIn('market_success',result)
 def test_missing_topic_csv(self):del self.files['evidence/topic_check/topic_check.csv'];self.blocked('requires topic-check CSV')
 def test_missing_topic_manifest(self):del self.files['evidence/topic_check/manifest.json'];self.blocked('requires topic-check CSV')
 def test_market_led_blocked_verdicts(self):
  for verdict in ('INSUFFICIENT','THIN','CROWDED','INCUMBENT-HELD'):
   with self.subTest(verdict=verdict):self.verdict(verdict);self.blocked('MARKET_LED selection blocked by topic_check verdict: '+verdict)
 def test_unknown_verdict_rejected(self):self.verdict('UNKNOWN');self.blocked('Unknown topic-check verdict')
 def test_missing_topic_identity(self):self.selection.pop('topic_check_topic');self.blocked('topic_check_topic')
 def test_mismatching_topic(self):self.selection['topic_check_topic']='Other family';self.blocked('match exactly one')
 def test_duplicate_topic_rows(self):self.files['evidence/topic_check/topic_check.csv']+=b'Synthetic promise family,THIN\n';self.blocked('unique')
 def test_duplicate_csv_headers(self):self.files['evidence/topic_check/topic_check.csv']=b'topic,verdict,verdict\nSynthetic promise family,OPEN,THIN\n';self.blocked('duplicate columns')
 def test_malformed_csv_row(self):self.files['evidence/topic_check/topic_check.csv']=b'topic,verdict\nSynthetic promise family,OPEN,extra\n';self.blocked('malformed')
 def test_topic_hash_drift(self):
  self.pack();self.verdict('THIN');files=self.pack(refresh_refs=False)
  with self.assertRaisesRegex(ValueError,'topic-check hash mismatch'):B.inspect_payload(files,project_root=self.root)
 def test_limited_unknown_market_led_blocked(self):
  for confidence in ('LIMITED','UNKNOWN'):
   with self.subTest(confidence=confidence):self.selection['market_basis']['confidence']=confidence;self.blocked('supported market')
 def test_three_distinct_witnesses_required(self):self.selection['market_basis']['witness_videos'].pop();self.blocked('minimum 3')
 def test_duplicate_witnesses_rejected(self):self.selection['market_basis']['witness_videos'][1]=self.selection['market_basis']['witness_videos'][0];self.blocked('Duplicate witness')
 def test_witness_schema_negatives(self):
  row=self.selection['market_basis']['witness_videos'][0]
  for field,bad in [('video_id','bad'),('channel_id',''),('views',True),('views',-1),('subscribers',False),('subscribers',-1),('published_at','2026-02-30'),('transferability_basis','')]:
   with self.subTest(field=field,bad=bad):
    before=row[field];row[field]=bad
    with self.assertRaises(ValueError):B.validate_selection(self.selection)
    row[field]=before
  for field,changed in [('video_id','ZYXWVUTSRQP'),('channel_id','SYNTHETIC-OTHER'),('views',999999999)]:
   with self.subTest(witness_capture_field=field):
    before=row[field];row[field]=changed
    try:
     with self.assertRaisesRegex(ValueError,'Witness capture'):self.inspect()
    finally:row[field]=before
  videos='evidence/topic_check/topic_check_videos.csv';manifest='evidence/topic_check/manifest.json'
  original=self.files.pop(videos)
  try:
   with self.assertRaisesRegex(ValueError,'Witness capture missing'):self.inspect()
  finally:self.files[videos]=original
  old_manifest=self.files[manifest]
  for value in (b'{}',b'{"observed_at":"not-a-date"}',b'{"observed_at":"2026-01-01T00:00:00"}'):
   self.files[manifest]=value
   with self.assertRaisesRegex(ValueError,'Witness capture requires a dated'):self.inspect()
  self.files[manifest]=old_manifest
  self.files[videos]=original+b'Synthetic promise family,abcdefghijk,SYNTHETIC-channel-0,3\n'
  with self.assertRaisesRegex(ValueError,'Witness capture missing or mismatched'):self.inspect()
  self.files[videos]=original
  self.pack();self.files[videos]=original+b'\n';files=self.pack(refresh_refs=False)
  with self.assertRaisesRegex(ValueError,'topic-check hash mismatch'):B.inspect_payload(files,project_root=self.root)
 def test_unknown_subscribers_valid(self):self.selection['market_basis']['witness_videos'][0]['subscribers']=None;self.inspect()
 def test_counter_examples_required(self):self.selection['market_basis']['counter_examples']=[];self.blocked('counter_examples')
 def test_counter_examples_string_list_valid(self):self.selection['market_basis']['counter_examples']=['Synthetic failed vague title; avoid by specifying the collection payoff.'];self.inspect()
 def test_editorial_without_permission_blocked(self):self.selection['route']='EDITORIAL_TEST';self.blocked('specific current owner permission')
 def test_editorial_current_consent_named_episode_only(self):
  with patch.object(A,'trusted_public_key',side_effect=AssertionError('no key')),patch.object(A,'verify_owner',side_effect=AssertionError('no signature')):
   self.permission();self.verdict('THIN');result=self.inspect()
  self.assertEqual(result['editorial_exception_permission'],C.LABEL);self.assertEqual(result['market_demand_verdict'],'THIN');self.assertFalse(result['production_authorized'])
 def test_permission_needs_project_context(self):
  self.permission();fs=self.pack()
  # Existing registry also needs project context, so test the exact exception consumer.
  with self.assertRaisesRegex(ValueError,'project context'):B.editorial_permission(self.selection,self.run,None)
 def test_previous_episode_permission_not_inherited(self):
  self.permission()
  with self.assertRaisesRegex(ValueError,'episode mismatch'):B.editorial_permission(self.selection,self.run+'-other',self.root)
 def test_previous_project_permission_not_inherited(self):
  self.permission();other=self.root.parent/'other';W.init(other,'host','story.md',self.run,[])
  # Same Run Key does not transfer permission across project identity/root.
  import shutil
  shutil.copytree(self.root/'.ledger',other/'.ledger',dirs_exist_ok=True);shutil.copyfile(self.root/'editorial-decision.json',other/'editorial-decision.json')
  with self.assertRaisesRegex(ValueError,'consent record mismatch'):B.editorial_permission(self.selection,self.run,other)
 def test_permission_not_other_topic(self):self.permission();self.selection['topic_check_topic']='other';self.blocked('match exactly one')
 def test_permission_topic_bound_at_consumer(self):
  self.permission();self.selection['topic_check_topic']='other'
  with self.assertRaisesRegex(ValueError,'permission topic mismatch'):B.editorial_permission(self.selection,self.run,self.root)
 def test_generic_continue_document_not_specific_permission(self):
  doc={'run_key':self.run,'scope':'editorial-test-route','decision':'continue','topic_check_topic':'Synthetic promise family','exception':'generic continue','owner_message_reference':self.intent}
  (self.root/'generic.json').write_text(json.dumps(doc))
  with self.assertRaisesRegex(ValueError,'Explicit named-episode'):W.record(self.root,'generic.json','user','editorial-test-route',intent_reference=self.intent)
 def test_ai_authored_record_not_permission(self):
  file,record=self.permission();record['role']='AI1';file.write_text(json.dumps(record));self.selection['editorial_exception_permission']['sha256']=B.digest(file.read_bytes());self.blocked('Specific chat-based user')
 def test_owner_message_reference_must_match(self):
  file,record=self.permission();record['owner_authorization']['intent_reference']='current-chat:OTHER-SYNTHETIC-MESSAGE';file.write_text(json.dumps(record));self.selection['editorial_exception_permission']['sha256']=B.digest(file.read_bytes());self.blocked('specific current owner message')
 def test_changed_permission_document_blocked(self):self.permission();(self.root/'editorial-decision.json').write_text('{}');self.blocked('Changed editorial exception document')
 def test_permission_record_hash_drift(self):file,_=self.permission();file.write_bytes(file.read_bytes()+b' ');self.blocked('Changed editorial permission record')
 def test_expired_permission_blocked(self):
  file,record=self.permission();proof=record['owner_authorization'];future=proof['expires_at']+1
  with patch.object(C.time,'time',return_value=future):self.assertEqual(self.inspect()['editorial_exception_permission'],C.LABEL)
 def test_wrong_scope_cannot_reuse_permission(self):
  file,record=self.permission();record['scope']='final-render-consent';file.write_text(json.dumps(record));self.selection['editorial_exception_permission']['sha256']=B.digest(file.read_bytes());self.blocked('Specific chat-based user')
 def test_editorial_still_requires_topic_check(self):self.permission();del self.files['evidence/topic_check/topic_check.csv'];self.blocked('requires topic-check CSV')
 def test_editorial_still_requires_witness(self):self.permission();self.selection['market_basis']['witness_videos']=[];self.blocked('minimum 1')
 def test_editorial_does_not_waive_native_gate(self):self.permission();del self.files['native/transcript_gate.json'];self.blocked('Incomplete native transcript')
 def test_editorial_does_not_waive_source_integrity(self):self.permission();name=self.selection['proof_claim_refs'][0];self.files[self.brief]=self.files[self.brief].replace(b'"sha256": "',b'"sha256": "0',1);self.blocked('captured source|registry|Changed')
 def test_editorial_not_production_or_publication_scope(self):
  _,record=self.permission();proof=record['owner_authorization'];expected=dict(proof['payload']);expected['scope']='publication-consent'
  with self.assertRaisesRegex(ValueError,'consent record mismatch'):C.verify(proof,expected,self.root,'dispatch')
 def test_legacy_authorization_path_unchanged(self):
  proof={'payload':{},'signature':'SYNTHETIC-LEGACY'}
  with patch.object(A,'verify_owner',side_effect=ValueError('legacy signature failed')) as legacy:
   with self.assertRaisesRegex(ValueError,'legacy signature failed'):A.authorize_owner(proof,{},self.root,current_consent_mode='evidence')
   legacy.assert_called_once()
 def test_no_analytics_gates_in_template(self):
  template=json.loads((ROOT/'../docs/archive/TOOLCHAIN-RULES/reference/shared/evidence_templates.json').read_text())['topic_decision']['selection']
  self.assertEqual(set(template['test_plan']),{'resource_boundary','falsifier','post_publication_observation','stop_condition'})

class TopicMatching(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  try:
   from yt_outlier import topic_check
  except ModuleNotFoundError as e:
   if e.name!='langdetect':raise
   raise unittest.SkipTest('langdetect not installed; skipped, no install') from e
  cls.T=topic_check
 def setUp(self):
  self.topic={'topic':'History','query':'interstate money','_match':self.T.compile_groups('interstate|highway;1956|eisenhower'),'_exclude':self.T.compile_groups('football')}
 def test_description_lead_matches_required_groups(self):self.assertTrue(self.T.on_topic('The Road That Changed Everything',self.topic,'How Eisenhower financed the interstate.')[0])
 def test_group_can_span_title_and_description(self):self.assertTrue(self.T.on_topic('The Interstate Deal',self.topic,'The 1956 act.')[0])
 def test_description_beyond_300_not_used(self):self.assertFalse(self.T.on_topic('Metaphorical title',self.topic,'x'*300+' interstate 1956')[0])
 def test_exclude_stays_title_only(self):
  self.assertFalse(self.T.on_topic('Football: the big deal',self.topic,'interstate 1956')[0]);self.assertTrue(self.T.on_topic('Interstate 1956',self.topic,'football analogy')[0])
 def test_none_description_backwards_compatible(self):self.assertTrue(self.T.on_topic('Interstate 1956',self.topic,None)[0])
 def run_topic(self,win=False,hits=0,same_channel=False,count=6,crowded=False):
  now=datetime(2026,10,20,tzinfo=timezone.utc)
  def video(id,ch,views,days=50):return {'id':id,'snippet':{'title':'A Hidden Bargain','description':'The 1956 interstate finance story','channelId':ch,'publishedAt':(now-timedelta(days=days)).isoformat(),'defaultAudioLanguage':'en'},'statistics':{'viewCount':str(views)},'contentDetails':{'duration':'PT15M'}}
  demand=[video('d'+str(i),'big'+str(i),50000,900) for i in range(count)]
  if win:demand[-1]=video('winner','small',120000)
  recent=[video('h'+str(i),'small' if same_channel else 'small'+str(i),6000,30) for i in range(hits)]
  if crowded:recent=[video('c'+str(i),'small'+str(i),100,30) for i in range(12)]
  all_v={v['id']:v for v in demand+recent}
  class API:
   def search(self,**kwargs):return {'items':[{'id':{'videoId':v['id']}} for v in (demand if kwargs['order']=='viewCount' else recent)]}
   def videos(self,ids):return {'items':[all_v[x] for x in ids]}
   def channels(self,ids):return {'items':[{'id':c,'statistics':{'subscriberCount':'5000' if c.startswith('small') else '500000'}} for c in ids]}
  pending=self.T.run(API(),{'search':{'relevance_language':'en','region_code':'US'}},[self.topic],now=now)
  reviewed={}
  for row in pending['videos']:
   if row.get('candidate'):
    reviewed[(row['topic'],row['video_id'])]={'topic':row['topic'],'video_id':row['video_id'],'metadata_sha256':self.T.review_metadata_sha(row),'on_topic':True,'reason':'Synthetic interstate finance fixture.'}
  return self.T.finalize_reviews(pending,list(reviewed.values()))['summary'][0]
 def test_small_win_precedes_demand_floor(self):
  row=self.run_topic(win=True);self.assertLess(row['top10_median_views'],200000);self.assertEqual(row['verdict'],'OPEN')
 def test_two_small_channel_hits_precede_demand_floor(self):self.assertEqual(self.run_topic(hits=2)['verdict'],'OPEN')
 def test_two_hits_same_channel_not_independent_proof(self):self.assertEqual(self.run_topic(hits=2,same_channel=True)['verdict'],'THIN')
 def test_no_small_proof_stays_thin(self):self.assertEqual(self.run_topic()['verdict'],'THIN')
 def test_small_win_cannot_override_minimum_evidence(self):self.assertEqual(self.run_topic(win=True,count=3)['verdict'],'INSUFFICIENT')
 def test_crowded_precedence_preserved(self):self.assertEqual(self.run_topic(win=True,crowded=True)['verdict'],'CROWDED')

class ExactPreservation(unittest.TestCase):
 def test_v30_edits_reverse_to_supplied_parent(self):
  from demand_parent_v30 import DELTAS,parent_text_v30
  import hashlib
  for rel,d in DELTAS.items():self.assertEqual(hashlib.sha256(parent_text_v30(rel).encode()).hexdigest(),d['parent_sha256'])
 def test_unrelated_source_mutation_is_not_hidden(self):
  from demand_parent_v30 import DELTAS,parent_text_v30
  for rel in DELTAS:
   with self.subTest(source=rel),self.assertRaisesRegex(AssertionError,'outside exact authorized (?:V30|round2)'):
    parent_text_v30(rel,(ROOT/rel).read_text()+'\nUNAUTHORIZED_MUTATION = True\n')

if __name__=='__main__':unittest.main(verbosity=2)
