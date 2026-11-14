"""Native Text Lock recovery; synthetic offline fixtures, no media/render/install."""
from pathlib import Path
import copy,hashlib,json,os,shutil,subprocess,sys,tempfile,time,unittest,uuid,zipfile
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'tests'),str(R/'SYSTEM/scripts/python'),str(R/'SYSTEM/scripts/python/production')]
import checkpoint as K,runlog as L,workflow_state as W,locked_setup as S,routine_consent as RC
import test_owner_audio_v30_2 as F
H=lambda b:hashlib.sha256(b).hexdigest()
class RestoreScript(unittest.TestCase):
 def setUp(self):
  self.f=F.OwnerAudio('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups);self.f.fixture();self.p=self.f.p;self.b=self.f.base
  self.c={'schema':'ledger.project-workflow.v1','run_key':'SYNTHETIC-V30-2','host':'host','inputs':['brief.md'],'routine_consent_policy':RC.SCHEMA,'authorization_contract':'ledger.current-chat-consent.v1','authorization_origin':{'project_id':str(uuid.uuid4()),'created_at':int(time.time())-1,'creator':'project-init-v22'}}
  self.f.write('PROJECT.json',self.c);(self.p/'brief.md').write_text('Synthetic')
  t=self.f.timing(RC.sha(self.p/'OWNER_AUDIO/narration_master.wav'));self.f.write('OWNER_AUDIO/timing.json',t);self.f.write('OWNER_AUDIO/timing_report.json',{'synthetic':True})
  self.master=self.b/'original.wav';shutil.copyfile(self.p/'OWNER_AUDIO/narration_master.wav',self.master)
  self.data=K.collect(self.p)[0];self.zip=self.archive(self.data)
 def archive(self,data):
  p=self.b/'checkpoint.zip';m={'schema':K.SCHEMA,'files':{n:H(b) for n,b in data.items()},'project_dir_name':'project','master_audio':None}
  with zipfile.ZipFile(p,'w') as z:
   for n,b in data.items():z.writestr(n,b)
   z.writestr('CHECKPOINT_MANIFEST.json',json.dumps(m))
  return p
 def snap(self):return {p.relative_to(self.p).as_posix():p.read_bytes() for p in self.p.rglob('*') if p.is_file()}
 def restore(self):return K.restore(self.archive(self.data),self.p,overwrite=True)
 def change(self,n,fn):
  key='PROJECT/'+n;d=json.loads(self.data[key]);fn(d);self.data[key]=json.dumps(d).encode()
 def blocked(self):
  before=self.snap()
  with patch.object(W,'atomic_write',wraps=W.atomic_write) as writes,self.assertRaises(L.RestoreConflict):self.restore()
  writes.assert_not_called();self.assertEqual(self.snap(),before)
 def test_reset_setup_restore_record_show_native_text_lock(self):
  shutil.rmtree(self.p);self.p.mkdir()
  with patch('runtime_reuse.ensure',return_value={'status':'SYNTHETIC_SETUP'}),patch.object(S,'verify_host',return_value=None):
   for flag in ['--fetch','--verify']:self.assertEqual(L.frontdoor(lambda:S.main(['--project',str(self.p),flag]),['setup','--project',str(self.p),flag]),0)
  before=L.rows(self.p);argv=['checkpoint','restore',str(self.zip),'--into',str(self.p),'--overwrite']
  self.assertEqual(L.frontdoor(lambda:K.main(argv[1:]),argv),0)
  # Original OWNER_AUDIO package is separately re-attached, not synthesized.
  shutil.copyfile(self.master,self.p/'OWNER_AUDIO/narration_master.wav')
  from audioflow.owner_audio import _script_path, _verify_text_lock
  script=_script_path(self.p,None);verified=_verify_text_lock(script)
  self.assertEqual(verified['text_lock_sha256'],H(self.data['PROJECT/script.text-lock.json']))
  self.assertEqual(script.read_bytes(),self.data['PROJECT/script.md'])
  after={r['step_id']:r for r in L.rows(self.p)};self.assertTrue(all(after.get(r['step_id'])==r for r in before))
 def test_reconstructs_from_export_not_filename_guess(self):
  v31=copy.deepcopy(self.data);c=json.loads(v31['PROJECT/PROJECT.json']);c.pop('routine_consent_policy');c['front_gate_model']='v31';v31['PROJECT/PROJECT.json']=json.dumps(c).encode();self.assertEqual(K.restore_script_binding(v31)['status'],'REESTABLISHED')
  early=copy.deepcopy(v31);early.pop('PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json');self.assertIsNone(K.restore_script_binding(early))
  broken=copy.deepcopy(v31);broken['PROJECT/script.md']+=b'tampered'
  with self.assertRaises(L.RestoreConflict):K.restore_script_binding(broken)
  result=self.restore();c=json.loads((self.p/'PROJECT.json').read_bytes());self.assertEqual(c['authoritative']['script'],{'file':'script.md','sha256':H(self.data['PROJECT/script.md'])});self.assertEqual(c['inputs'],['brief.md','script.md']);self.assertEqual(result['script_binding']['status'],'REESTABLISHED')
 def test_other_project_fields_and_original_lock_unchanged(self):
  self.restore();c=json.loads((self.p/'PROJECT.json').read_bytes());self.assertEqual({k:v for k,v in c.items() if k not in ['authoritative','inputs']},{k:v for k,v in self.c.items() if k!='inputs'});self.assertEqual((self.p/'script.text-lock.json').read_bytes(),self.data['PROJECT/script.text-lock.json'])
 def test_already_bound_valid_project_byte_exact(self):
  self.change('PROJECT.json',lambda d:d.update(authoritative={'script':{'file':'script.md','sha256':H(self.data['PROJECT/script.md'])}},inputs=['brief.md','script.md']))
  original=self.data['PROJECT/PROJECT.json'];self.assertEqual(self.restore()['script_binding']['status'],'VERIFIED_UNCHANGED');self.assertEqual((self.p/'PROJECT.json').read_bytes(),original)
 def test_bound_conflicting_sha_refused_no_writes(self):self.change('PROJECT.json',lambda d:d.update(authoritative={'script':{'file':'script.md','sha256':'0'*64}}));self.blocked()
 def test_bound_conflicting_path_refused_no_writes(self):self.change('PROJECT.json',lambda d:d.update(authoritative={'script':{'file':'other.md','sha256':H(self.data['PROJECT/script.md'])}}));self.blocked()
 def test_missing_script_no_guess_no_writes(self):self.data.pop('PROJECT/script.md');self.blocked()
 def test_missing_export_with_bound_script_refused(self):self.change('PROJECT.json',lambda d:d.update(authoritative={'script':{'file':'script.md','sha256':H(self.data['PROJECT/script.md'])}}));self.data.pop('PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json');self.blocked()
 def test_export_script_hash_mismatch_no_writes(self):self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d.update(script_sha256='0'*64));self.blocked()
 def test_text_lock_hash_mismatch_no_writes(self):self.data['PROJECT/script.text-lock.json']+=b' ';self.blocked()
 def test_native_stale_script_rejected_even_if_export_rehashed(self):
  self.data['PROJECT/script.md']+=b'CHANGED CONTENT\n';self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d.update(script_sha256=H(self.data['PROJECT/script.md'])));self.blocked()
 def test_missing_original_audit_no_writes(self):self.data.pop('PROJECT/synthetic-text-audit.json');self.blocked()
 def test_changed_original_audit_no_writes(self):self.data['PROJECT/synthetic-text-audit.json']+=b' ';self.blocked()
 def test_unknown_export_schema_no_writes(self):self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d.update(schema='future'));self.blocked()
 def test_path_traversal_no_writes(self):
  for path in ['../script.md','/script.md','dir/../script.md','dir\\script.md']:
   with self.subTest(path=path):
    original=self.data['PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json'];self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d.update(script_file=path));self.blocked();self.data['PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json']=original
 def test_unsafe_audit_locator_rejected_before_normalization(self):
  self.change('script.text-lock.json',lambda d:d['audit'].update(file='dir/../synthetic-text-audit.json'));self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d['text_lock'].update(text_lock_sha256=H(self.data['PROJECT/script.text-lock.json'])));self.blocked()
 def test_duplicate_json_fields_no_writes(self):self.data['PROJECT/PROJECT.json']=self.data['PROJECT/PROJECT.json'].rstrip()[:-1]+b',"inputs":[]}';self.blocked()
 def test_early_checkpoint_without_export_no_binding_invented(self):self.data.pop('PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json');before=self.data['PROJECT/PROJECT.json'];r=self.restore();self.assertNotIn('script_binding',r);self.assertEqual((self.p/'PROJECT.json').read_bytes(),before)
 def test_legacy_project_not_automatically_migrated(self):self.change('PROJECT.json',lambda d:d.pop('routine_consent_policy'));before=self.data['PROJECT/PROJECT.json'];self.assertNotIn('script_binding',self.restore());self.assertEqual((self.p/'PROJECT.json').read_bytes(),before)
 def test_actual_runpy_invalid_audit_has_no_project_writes(self):
  self.data.pop('PROJECT/synthetic-text-audit.json');self.archive(self.data);before=self.snap();r=subprocess.run([sys.executable,'-B',str(R/'run.py'),'checkpoint','restore',str(self.zip),'--into',str(self.p),'--overwrite'],cwd=R,capture_output=True,text=True);self.assertEqual(r.returncode,1,r.stderr);self.assertIn('RESTORE REFUSED',r.stdout);self.assertEqual(before,self.snap())
 def test_new_error_names_real_restore_command_not_routine_script_flag(self):
  from audioflow.owner_audio import _script_path
  with self.assertRaisesRegex(ValueError,'run.py checkpoint restore'):_script_path(self.p,None)
 def test_bound_duration_plan_cannot_be_missing(self):
  self.change('script.text-lock.json',lambda d:d.update(duration_plan_sha256='0'*64));self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d['text_lock'].update(text_lock_sha256=H(self.data['PROJECT/script.text-lock.json'])));self.blocked()
 def duration(self):
  import adaptive_duration as A,script_locks
  script=self.p/'script.md';P=A.parser();parsed=P.read_script(script)
  plan={'schema':A.SCHEMA,'policy':A.POLICY,'script_content_sha256':script_locks.content_sha(script),'spoken_sha256':P.spoken_fingerprint(parsed),'pacing':{'wpm_min':128,'wpm_max':148,'basis':'synthetic','time_stretch':False,'padding':False},'sections':[{'beat_id':1,'spoken_words':sum(P.count_words(c['text']) for c in parsed.beats[0]['chunks']),'question':'synthetic','new_understanding':'synthetic','loss_if_removed':'synthetic','nonoverlap_hold_seconds':0}],'ending_seconds':0,'position':'shorter','editorial_checks':{k:'synthetic' for k in ['compression_loss','redundancy_removed','visual_vs_spoken']}}
  plan.update({k:'SYNTHETIC UNIT FIXTURE NOT EDITORIAL APPROVAL' for k in ['audience_promise','causal_answer','evidence_boundary','runtime_reason','scope_split_decision','limitations']})
  raw=json.dumps(plan).encode();self.data['PROJECT/script.duration-plan.json']=raw
  self.change('synthetic-text-audit.json',lambda d:d.update(duration_plan_sha256=H(raw)))
  self.change('script.text-lock.json',lambda d:d.update(duration_plan_sha256=H(raw),audit={'file':'synthetic-text-audit.json','sha256':H(self.data['PROJECT/synthetic-text-audit.json'])}))
  self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d['text_lock'].update(text_lock_sha256=H(self.data['PROJECT/script.text-lock.json'])))
 def test_native_bound_duration_plan_success(self):self.duration();self.assertEqual(self.restore()['script_binding']['status'],'REESTABLISHED')
 def test_native_duration_plan_content_stale_no_writes(self):self.duration();self.change('script.duration-plan.json',lambda d:d.update(script_content_sha256='0'*64));self.blocked()
 def test_native_duration_plan_hash_stale_no_writes(self):self.duration();self.data['PROJECT/script.duration-plan.json']+=b' ';self.blocked()
 def test_nested_script_locator_uses_relative_original_audit(self):
  for name in ['script.md','script.text-lock.json','synthetic-text-audit.json']:self.data['PROJECT/nested/'+name]=self.data.pop('PROJECT/'+name)
  self.change('AUDIO_HANDOFF/NARRATION_EXPORT.json',lambda d:d.update(script_file='nested/script.md'))
  self.assertEqual(self.restore()['script_binding']['file'],'nested/script.md')
 def test_unrelated_scanner_timing_commit_and_pins_byte_exact(self):
  protected=json.loads((R/'tests/fixtures/restorefix/protected-v3021.json').read_bytes())
  for n,h in protected.items():self.assertEqual(H((R/n).read_bytes()),h,n)
if __name__=='__main__':unittest.main(verbosity=2)
