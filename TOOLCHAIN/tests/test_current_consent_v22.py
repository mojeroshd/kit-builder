"""SYNTHETIC offline consent records/fixtures only. No real user grant, provider, render or platform authentication."""
from pathlib import Path
from unittest.mock import patch
import copy,hashlib,inspect,json,os,re,subprocess,sys,tempfile,time,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'SYSTEM/scripts/python/production')]
import current_consent as C,artifact_security as A,project_workflow as W,module_acceptance as M,owner_state as O,execution_readiness as E,production_guard as G,research_bridge as B
class CurrentConsent(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.p=Path(self.t.name)/'new';self.c=W.init(self.p,'host','story.md','RUN-SYNTHETIC-ONLY',[])
  self.intent='current-chat:SYNTHETIC UNIT FIXTURE ONLY NOT REAL USER PERMISSION'
 def expected(self,scope='final-render-consent'):
  return {'schema':'ledger.owner-authorization.v1','run_key':self.c['run_key'],'scope':scope,'artifact_sha256':'a'*64,'record_sha256':'b'*64,'source_inventory_sha256':'c'*64}
 def proof(self,scope='final-render-consent'):return C.make(self.expected(scope),self.p,self.intent)
 def test_new_channel_init_has_no_grant_or_signature(self):
  self.assertEqual(self.c['authorization_contract'],C.CONTRACT);self.assertNotIn('signature',self.c);self.assertFalse((self.p/'PROJECT_CONSENT.json').exists());self.assertNotIn('current_grant',self.c)
 def test_existing_project_not_overwritten_or_auto_migrated(self):
  before=(self.p/'PROJECT.json').read_bytes()
  with self.assertRaises(ValueError):W.init(self.p,'x','x','other',[])
  self.assertEqual(before,(self.p/'PROJECT.json').read_bytes())
 def test_real_shared_verifier_accepts_unsigned_and_labels_honestly(self):
  with patch.object(A,'trusted_public_key',side_effect=AssertionError('no key')),patch.object(A,'current_state_head',side_effect=AssertionError('no state')):identity=A.authorize_owner(self.proof(),self.expected(),self.p,current_consent_mode='dispatch')
  self.assertEqual(A.authorization_kind(identity),C.LABEL);self.assertNotEqual(A.authorization_kind(identity),'OWNER_SIGNATURE_VERIFIED')
 def test_no_auth_env_or_manual_session_switch(self):
  before=dict(os.environ)
  with patch('manual_chat.load_session',side_effect=AssertionError('not old manual')):A.authorize_owner(self.proof(),self.expected(),self.p,current_consent_mode='dispatch')
  self.assertEqual(before,dict(os.environ))
 def test_missing_current_intent_rejected(self):
  with self.assertRaises(ValueError):C.make(self.expected(),self.p,'old-narration:123')
 def test_wrong_project_rejected(self):
  other=self.p.parent/'other';W.init(other,'host','story.md',self.c['run_key'],[])
  with self.assertRaises(ValueError):C.verify(self.proof(),self.expected(),other,'dispatch')
 def test_wrong_action_rejected(self):
  with self.assertRaises(ValueError):C.verify(self.proof(),self.expected('publication-consent'),self.p,'dispatch')
 def test_wrong_artifact_rejected(self):
  expected=self.expected();expected['artifact_sha256']='d'*64
  with self.assertRaises(ValueError):C.verify(self.proof(),expected,self.p,'dispatch')
 def test_expired_record_rejected(self):
  p=self.proof();p['recorded_at']-=86401;p['expires_at']-=86401
  with self.assertRaises(ValueError):C.verify(p,self.expected(),self.p,'dispatch')
 def test_expired_record_remains_historical_evidence_only(self):
  recorded=self.c['authorization_origin']['created_at']+100
  with patch.object(C.time,'time',return_value=recorded):p=self.proof()
  # Relocation tolerance holds inside the recorded validity window (F12).
  with patch.object(C.time,'time',return_value=recorded+3600):
   import shutil
   moved=self.p.parent/'moved';shutil.copytree(self.p,moved)
   self.assertTrue(C.verify(p,self.expected(),moved,'dispatch'))
   p['project_root']='.';self.assertTrue(C.verify(p,self.expected(),moved,'dispatch'))
  # After the window the record is evidence of a past grant, never dispatch authority.
  with patch.object(C.time,'time',return_value=recorded+86401):
   self.assertTrue(C.verify(p,self.expected(),self.p,'evidence'))
   with self.assertRaises(ValueError):C.verify(p,self.expected(),self.p,'dispatch')
 def test_future_record_is_rejected_in_both_modes(self):
  p=self.proof();p['recorded_at']+=1;p['expires_at']+=1
  for mode in ('dispatch','evidence'):
   with self.subTest(mode=mode),self.assertRaises(ValueError):C.verify(p,self.expected(),self.p,mode)
 def test_fabricated_signature_label_rejected(self):
  p=self.proof();p['authentication']='OWNER_SIGNATURE_VERIFIED'
  with self.assertRaises(ValueError):C.verify(p,self.expected(),self.p,'dispatch')
 def test_unsigned_cannot_make_lifetime_checkpoint_or_transcript_waiver(self):
  for schema in ['ledger.owner-state-head.v1','ledger.owner-waiver.v1','ledger.module-acceptance.v1']:
   with self.subTest(schema=schema):
    with self.assertRaises(ValueError):C.make({'schema':schema},self.p,self.intent)
 def test_legacy_project_does_not_adopt_unsigned_records(self):
  other=self.p.parent/'old';W.init(other,'host','story.md','old',[],channel_contract=False);raw=(other/'PROJECT.json').read_bytes()
  with self.assertRaises(ValueError):C.make(self.expected(),other,self.intent)
  self.assertEqual(raw,(other/'PROJECT.json').read_bytes());self.assertIsNone(C.project(other))
 def test_legacy_signed_records_still_go_to_original_verifier(self):
  proof={'payload':{},'signature':'SYNTHETIC'}
  with patch.object(A,'verify_owner',return_value='e'*64) as old:self.assertEqual(A.authorize_owner(proof,self.expected(),self.p,current_consent_mode='dispatch'),'e'*64);old.assert_called_once()
 def test_new_preflight_never_reads_trust_root(self):
  with patch.object(E,'metadata',side_effect=AssertionError('no trust files')):d=E.inspect_context(self.p)
  self.assertTrue(d['metadata_prerequisites_available']);self.assertFalse(d['execution_authorized']);self.assertFalse(d['approval_created'])
 def test_empty_fresh_start_does_not_require_signing_files(self):
  empty=self.p.parent/'fresh';empty.mkdir()
  with patch.object(E,'metadata',side_effect=AssertionError('no trust files')):d=E.inspect_context(empty)
  self.assertEqual(d['status'],'CURRENT_CHAT_CONSENT_REQUIRED_NO_SIGNATURE');self.assertFalse(d['render_unblocked'])
 def test_legacy_preflight_still_reports_legacy_requirements(self):
  old=self.p.parent/'old';W.init(old,'host','story.md','old',[],channel_contract=False)
  with patch.object(E,'metadata',return_value='ABSENT'):self.assertEqual(E.inspect_context(old)['status'],'SIGNED_INFRASTRUCTURE_UNAVAILABLE')
 def manifest(self):
  r=self.p.parent/'runtime';r.mkdir();raw=b'SYNTHETIC_MODULE_NOT_EXECUTED';(r/'only.py').write_bytes(raw);e={'source_files':{'synthetic.py':hashlib.sha256(raw).hexdigest()},'runtime_files':{'only.py':hashlib.sha256(raw).hexdigest()}};e['sha256']=hashlib.sha256(A.canonical(e)).hexdigest();return {'modules':{'workflow':e},'_runtime_root':str(r)}
 def test_module_integrity_does_not_demand_owner_signature(self):
  m=self.manifest()
  with patch.object(M,'verify_owner',side_effect=AssertionError('no signing ceremony')):rows=M.report(m,self.p)
  self.assertTrue(rows[0]['accepted']);self.assertIn('INTEGRITY_ONLY',rows[0]['reason']);self.assertFalse(rows[0]['owner_authentication_required'])
 def test_module_changed_bytes_still_block(self):
  m=self.manifest();(Path(m['_runtime_root'])/'only.py').write_text('CHANGED');self.assertFalse(M.report(m,self.p)[0]['accepted'])
 def test_native_final_dispatch_refuses_absent_consent_even_without_signature_gate(self):
  with self.assertRaisesRegex(ValueError,'final-render consent'):G.authorize_final_render(self.p/'host',{'project_root':str(self.p)},W)
 def test_actual_review_and_native_dispatch_boundary_use_new_contract(self):
  (self.p/'decision.md').write_text('SYNTHETIC UNIT TEST, no actual human render permission')
  d=W.record(self.p,'decision.md','user','final-render-consent',intent_reference=self.intent)
  self.assertEqual(d['authenticity'],C.LABEL);self.assertNotIn('owner_key_sha256',d)
  rows=G.authorize_final_render(self.p/'host',{'project_root':str(self.p)},W)
  self.assertTrue(rows and all(r['accepted'] for r in rows));self.assertFalse((self.p/'host/out').exists())
 def test_changed_source_invalidates_record_at_native_boundary(self):
  (self.p/'decision.md').write_text('SYNTHETIC');W.record(self.p,'decision.md','user','final-render-consent',intent_reference=self.intent)
  d=W.load_project(self.p);d['inputs'].append('changed.md');(self.p/'changed.md').write_text('changed');(self.p/'PROJECT.json').write_bytes(W.js(d))
  with self.assertRaises(ValueError):G.authorize_final_render(self.p/'host',{'project_root':str(self.p)},W)
 def test_publication_not_granted_by_render_consent(self):
  (self.p/'decision.md').write_text('SYNTHETIC');W.record(self.p,'decision.md','user','final-render-consent',intent_reference=self.intent)
  rows=W.review_records(self.p,W.snapshot(self.p,W.load_project(self.p))['sha256'],'evidence');self.assertEqual([r['scope'] for r in rows],['final-render-consent']);self.assertFalse(rows[0]['grants_final_gate_approval'])
 def test_expired_acceptance_remains_evidence_but_not_dispatch_authority(self):
  (self.p/'acceptance.md').write_text('SYNTHETIC ACCEPTANCE RECORD')
  (self.p/'candidate.mp4').write_bytes(b'SYNTHETIC VIDEO BYTES')
  recorded=self.c['authorization_origin']['created_at']+100
  with patch.object(C.time,'time',return_value=recorded):
   W.record(self.p,'acceptance.md','user','final-acceptance','candidate.mp4',self.intent)
  current=W.snapshot(self.p,W.load_project(self.p))['sha256']
  with patch.object(C.time,'time',return_value=recorded+86401):
   evidence=W.review_records(self.p,current,'evidence')
   dispatch=W.review_records(self.p,current,'dispatch')
   status=W.status(self.p,run_guard=False,write=False)
  self.assertTrue(evidence[0]['record_integrity'])
  self.assertFalse(dispatch[0]['record_integrity'])
  self.assertEqual(evidence[0]['authenticity'],C.LABEL)
  self.assertTrue(status['review_records'][0]['record_integrity'])
  packet=self.p.parent/'historical-acceptance.zip'
  with patch.object(C.time,'time',return_value=recorded+86401):
   W.packet(self.p,packet,media='candidate.mp4')
  self.assertTrue(packet.is_file())
 def test_expired_render_consent_blocks_native_dispatch(self):
  (self.p/'render.md').write_text('SYNTHETIC RENDER CONSENT')
  recorded=self.c['authorization_origin']['created_at']+100
  with patch.object(C.time,'time',return_value=recorded):
   W.record(self.p,'render.md','user','final-render-consent',intent_reference=self.intent)
  with patch.object(C.time,'time',return_value=recorded+86401):
   with self.assertRaisesRegex(ValueError,'final-render consent required'):
    G.authorize_final_render(self.p/'host',{'project_root':str(self.p)},W)
 def test_actual_current_cli_record_no_owner_json(self):
  (self.p/'decision.md').write_text('SYNTHETIC CLI TEST')
  r=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),'project','record',str(self.p),'--file','decision.md','--role','user','--scope','final-render-consent','--intent-ref',self.intent],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertEqual(json.loads(r.stdout)['authenticity'],C.LABEL);self.assertFalse((self.p/'decision.md.owner.json').exists())
 def test_unknown_history_is_not_zeroed_or_opened_by_new_registry(self):
  h=self.p.parent/'old-history.json';h.write_text('{"historical_usage":"UNKNOWN","state":"AMBIGUOUS"}');raw=h.read_bytes();d={'decision':'SELECT','current_project_reference':C.accounting_reference(self.p),'cumulative_api_calls':None,'cumulative_budget_reference':None}
  with patch.object(O,'session_state',side_effect=AssertionError('no old state')):row=O.registry_row(self.c['run_key'],d,'a'*64,'b'*64,project_root=self.p)
  self.assertEqual(row['historical_usage'],'UNKNOWN');self.assertIsNone(row['cumulative_api_calls']);self.assertEqual(row['provider_permission'],'NOT_GRANTED');self.assertEqual(h.read_bytes(),raw)
 def test_numeric_zero_cannot_replace_unknown_new_reference(self):
  d={'decision':'SELECT','current_project_reference':C.accounting_reference(self.p),'cumulative_api_calls':0,'cumulative_budget_reference':None}
  with self.assertRaises(ValueError):O.registry_row(self.c['run_key'],d,'a'*64,'b'*64,project_root=self.p)
 def test_new_registry_refuses_wrong_project_and_absent_context(self):
  d={'decision':'SELECT','current_project_reference':C.accounting_reference(self.p),'cumulative_api_calls':None,'cumulative_budget_reference':None}
  with self.assertRaises(ValueError):O.registry_row(self.c['run_key'],d,'a'*64,'b'*64)
  d['current_project_reference']['project_id']='00000000-0000-4000-8000-000000000000'
  with self.assertRaises(ValueError):O.registry_row(self.c['run_key'],d,'a'*64,'b'*64,project_root=self.p)
 def test_formal_research_pack_validator_runs_without_signed_state(self):
  from test_owner_subtitle_stop_v16 import OwnerSubtitleStop
  f=OwnerSubtitleStop();f.setUp()
  try:
   # Synthetic helper was authored for legacy accounting; use that only to generate its data, not for the validation under test.
   with patch.dict(os.environ,{'LEDGER_OWNER_STATE':'SYNTHETIC_UNREAD'}),patch.object(O,'session_state',return_value={'head_sha256':'0'*64,'cumulative_api_calls':0}):fs=f.formal_payload()
   name=next(n for n in fs if n.startswith('Episode_Decision_Log_'));run=fs[name].decode().splitlines()[0].split(': ',1)[1]
   root=self.p.parent/'formal';W.init(root,'host','story.md',run,[]);decision=B.section(fs[name],'TOPIC DECISION');decision['cumulative_api_calls']=None;decision['cumulative_budget_reference']=None;decision.pop('observation_reference',None);decision['current_project_reference']=C.accounting_reference(root)
   fs[name]=('Run Key: '+run+'\n\n## TOPIC DECISION\n```json\n'+json.dumps(decision)+'\n```\n').encode();brief=next(n for n in fs if n.startswith('Episode_Research_Brief_'))
   fs['REGISTRY_ROW.json']=json.dumps(O.registry_row(run,decision,B.digest(fs[brief]),B.digest(fs[name]),project_root=root)).encode()
   raw='Run Key: '+run+'\nTranscript coverage: 1/1\nTranscript gate: COMPLETE\nResearch bridge: '+B.SCHEMA+'\nSelection policy: '+B.SELECTION_POLICY+'\n| file | role | required_at | sha256 |\n|---|---|---|---|\n'
   raw+=''.join('| '+n+' | test | pack | '+B.digest(b)+' |\n' for n,b in fs.items() if n!='HANDOFF_README.md');fs['HANDOFF_README.md']=(raw+'| HANDOFF_README.md | test | pack | self |\n').encode()
   with patch.object(O,'session_state',side_effect=AssertionError('signature/lifetime state not needed')):d=B.inspect_payload(fs,require_native=True,project_root=root)
   self.assertTrue(d['youtube_research']['ready_for_research_review']);self.assertFalse(d['production_authorized'])
  finally:f.fixture.tearDown()
 def test_recovery_scope_cannot_mean_retry_or_acceptance(self):
  with self.assertRaises(ValueError):C.make({'schema':'ledger.render-recovery.v1','operation':'RENDER_RETRY'},self.p,self.intent)
 def test_all_preserved_budget_runtime_quality_bytes_match(self):
  d=json.loads((ROOT/'QUALITY/FULL_WORKFLOW_V25/PRESERVATION.json').read_bytes())
  self.assertIn('SYSTEM/scripts/python/audioflow/workflow.py',d['approved_changes']);self.assertIn('SYSTEM/scripts/python/production/check.py',d['unchanged']);self.assertIn('SYSTEM/scripts/python/manual_chat.py',d['unchanged'])
  for n,h in {**d['unchanged'],**{n:v['after_sha256'] for n,v in d['approved_changes'].items()}}.items():
   from test_scope_preservation_v26 import SCOPED_EVOLUTIONS,assert_parent_contract
   if n in SCOPED_EVOLUTIONS:
    assert_parent_contract(self,n)
   else:
    raw=(ROOT/n).read_bytes()
    self.assertEqual(hashlib.sha256(raw).hexdigest(),h,n)
if __name__=='__main__':unittest.main()
