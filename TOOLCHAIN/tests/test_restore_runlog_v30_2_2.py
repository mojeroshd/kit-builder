"""Restore-only audit merge; setup/verify operations mocked, no fetch/render."""
from pathlib import Path
import concurrent.futures,hashlib,json,os,shutil,subprocess,sys,tempfile,threading,types,unittest,zipfile
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'SYSTEM/scripts/python')]
import checkpoint as K,runlog as L,workflow_state as W,locked_setup as S
H=lambda b:hashlib.sha256(b).hexdigest()
class RestoreRunlog(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.b=Path(self.tmp.name);self.p=self.b/'project';self.p.mkdir()
  self.env=patch.dict(os.environ,{'LEDGER_CHANNEL_DIR':str(self.b/'channel'),'LEDGER_CHECKPOINT_DIR':str(self.b/'checkpoints')});self.env.start();self.addCleanup(self.env.stop)
  old=os.environ.pop('LEDGER_RUNLOG_STEP_ID',None)
  if old is not None:self.addCleanup(os.environ.__setitem__,'LEDGER_RUNLOG_STEP_ID',old)
  (self.p/'keep.txt').write_text('checkpoint version');self.original=L.append_step(self.p,'before reset','accepted',step_id='original');self.raw=(self.p/'runlog.jsonl').read_bytes();self.zip=Path(K.create(self.p,'scenes')['zip'])
 def snap(self):
  return {str(p.relative_to(self.b)):p.read_bytes() for p in self.b.rglob('*') if p.is_file() and not p.is_relative_to(self.b/'checkpoints')}
 def reset_setup_verify(self):
  shutil.rmtree(self.p);self.p.mkdir();(self.p/'keep.txt').write_text('reset version')
  # Real CLI dispatch and native runlog wrapper; no installation/verification of
  # actual binaries is claimed by this isolated mock.
  with patch('runtime_reuse.ensure',return_value={'status':'SYNTHETIC_SETUP_ONLY'}),patch.object(S,'verify_host',return_value=None):
   self.assertEqual(L.frontdoor(lambda:S.main(['--project',str(self.p),'--fetch']),['setup','--project',str(self.p),'--fetch']),0)
   self.assertEqual(L.frontdoor(lambda:S.main(['--project',str(self.p),'--verify']),['setup','--project',str(self.p),'--verify']),0)
  return L.rows(self.p)
 def restore_cli(self):
  argv=['checkpoint','restore',str(self.zip),'--into',str(self.p),'--overwrite']
  return L.frontdoor(lambda:K.main(argv[1:]),argv)
 def altered_archive(self,raw):
  with zipfile.ZipFile(self.zip) as z:files={n:z.read(n) for n in z.namelist()}
  files['PROJECT/runlog.jsonl']=raw;m=json.loads(files['CHECKPOINT_MANIFEST.json']);m['files']['PROJECT/runlog.jsonl']=H(raw);files['CHECKPOINT_MANIFEST.json']=json.dumps(m).encode()
  p=self.b/'altered.zip'
  with zipfile.ZipFile(p,'w') as z:
   for n,b in files.items():z.writestr(n,b)
  self.zip=p
 def test_reset_setup_verify_restore_preserves_all_records_and_verifies(self):
  setup=self.reset_setup_verify();ids=[r['step_id'] for r in setup];self.assertEqual(len(ids),2)
  self.assertEqual(self.restore_cli(),0);rows=L.rows(self.p)
  self.assertEqual([r['step_id'] for r in rows[:-1]],['original',*ids]);self.assertEqual(len(L.restore_records((self.p/'runlog.jsonl').read_bytes())),4)
  self.assertEqual(rows[-1]['detail']['checkpoint_sha256'],H(self.zip.read_bytes()));self.assertEqual(rows[-1]['detail']['merged_record_count'],2)
  self.assertEqual((self.p/'keep.txt').read_text(),'checkpoint version')
 def test_empty_target_exactly_matches_v3021(self):
  old=types.ModuleType('checkpoint_v3021');old.__file__=str(R/'SYSTEM/scripts/python/checkpoint.py')
  raw=(R/'tests/fixtures/restorefix/predecessor-checkpoint.py.txt').read_text();exec(compile(raw,old.__file__,'exec'),old.__dict__)
  a=self.b/'old-empty';b=self.b/'new-empty';oa=old.restore(self.zip,a);nb=K.restore(self.zip,b)
  read=lambda d:{p.relative_to(d).as_posix():p.read_bytes() for p in d.rglob('*') if p.is_file()}
  self.assertEqual(read(a),read(b));self.assertEqual((b/'runlog.jsonl').read_bytes(),self.raw);self.assertNotIn('runlog_merge',nb)
  self.assertEqual({k:v for k,v in oa.items() if k not in ('project','line')},{k:v for k,v in nb.items() if k not in ('project','line')})
 def test_cli_identity_conflict_fails_without_any_project_or_channel_writes(self):
  bad=dict(self.original,stage='changed');(self.p/'runlog.jsonl').write_text(json.dumps(bad)+'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_direct_identity_conflict_does_not_call_atomic_write(self):
  bad=dict(self.original,detail={'changed':True});(self.p/'runlog.jsonl').write_text(json.dumps(bad)+'\n')
  with patch.object(W,'atomic_write') as write,self.assertRaises(L.RestoreConflict):K.restore(self.zip,self.p,overwrite=True)
  write.assert_not_called()
 def test_same_id_different_content_inside_checkpoint_fails_no_writes(self):
  self.altered_archive(self.raw+json.dumps(dict(self.original,stage='conflict')).encode()+b'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_same_id_different_content_inside_existing_fails_no_writes(self):
  (self.p/'runlog.jsonl').write_bytes(self.raw+json.dumps(dict(self.original,attempt=7)).encode()+b'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_unknown_chain_fields_fail_closed_without_writes(self):
  bad=dict(self.original,prev_hash='0'*64,record_hash='1'*64);(self.p/'runlog.jsonl').write_text(json.dumps(bad)+'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_unknown_checkpoint_chain_fails_before_empty_target_creation(self):
  self.altered_archive(json.dumps(dict(self.original,prev_hash='0'*64)).encode()+b'\n');target=self.b/'absent'
  with self.assertRaises(L.RestoreConflict):K.restore(self.zip,target)
  self.assertFalse(target.exists())
 def test_unknown_schema_fails_no_writes(self):
  (self.p/'runlog.jsonl').write_text(json.dumps(dict(self.original,schema='future-chain.v2'))+'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_duplicate_json_key_fails_no_writes(self):
  row=self.raw.decode().rstrip();(self.p/'runlog.jsonl').write_text(row[:-1]+',"stage":"shadow"}\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_nonfinite_json_fails_no_writes(self):
  (self.p/'runlog.jsonl').write_text(json.dumps(dict(self.original,detail=float('nan')))+'\n');before=self.snap()
  self.assertEqual(self.restore_cli(),1);self.assertEqual(self.snap(),before)
 def test_semantic_duplicate_dedup_preserves_checkpoint_record_bytes(self):
  (self.p/'runlog.jsonl').write_text(json.dumps(self.original,sort_keys=True,indent=None)+'\n')
  K.restore(self.zip,self.p,overwrite=True);raw=(self.p/'runlog.jsonl').read_bytes();self.assertTrue(raw.startswith(self.raw));self.assertEqual(len(L.rows(self.p)),2)
 def test_merge_order_checkpoint_then_existing_order_not_timestamp_sort(self):
  existing=[]
  for sid in ['z-late','a-early']:existing.append(L.append_step(self.p,'extra','accepted',step_id=sid))
  oldraw=(self.p/'runlog.jsonl').read_bytes();K.restore(self.zip,self.p,overwrite=True);rows=L.rows(self.p)
  self.assertEqual([r['step_id'] for r in rows[:-1]],['original','z-late','a-early']);self.assertTrue((self.p/'runlog.jsonl').read_bytes().startswith(oldraw))
 def test_checkpoint_without_runlog_keeps_existing_and_adds_audit(self):
  with zipfile.ZipFile(self.zip) as z:files={n:z.read(n) for n in z.namelist() if n!='PROJECT/runlog.jsonl'}
  m=json.loads(files['CHECKPOINT_MANIFEST.json']);m['files'].pop('PROJECT/runlog.jsonl');files['CHECKPOINT_MANIFEST.json']=json.dumps(m).encode();p=self.b/'no-log.zip'
  with zipfile.ZipFile(p,'w') as z:
   for n,b in files.items():z.writestr(n,b)
  K.restore(p,self.p,overwrite=True);rows=L.rows(self.p);self.assertEqual(rows[0],self.original);self.assertEqual(rows[-1]['detail']['merged_record_count'],1)
 def test_nonempty_target_without_log_restores_checkpoint_plus_one_audit(self):
  (self.p/'runlog.jsonl').unlink();K.restore(self.zip,self.p,overwrite=True);rows=L.rows(self.p);self.assertEqual(rows[0],self.original);self.assertEqual(rows[-1]['detail']['merged_record_count'],0)
 def test_repeated_restore_retains_prior_restore_audit(self):
  K.restore(self.zip,self.p,overwrite=True);old=(self.p/'runlog.jsonl').read_bytes();K.restore(self.zip,self.p,overwrite=True)
  self.assertTrue((self.p/'runlog.jsonl').read_bytes().startswith(old));self.assertEqual(len(L.rows(self.p)),3)
 def test_other_file_overlay_and_excluded_runtime_behavior_unchanged(self):
  (self.p/'keep.txt').write_text('newer');p=self.p/'node_modules/existing';p.parent.mkdir();p.write_bytes(b'installed-runtime')
  K.restore(self.zip,self.p,overwrite=True);self.assertEqual((self.p/'keep.txt').read_text(),'checkpoint version');self.assertEqual(p.read_bytes(),b'installed-runtime')
 def test_restore_audit_step_identity_collision_fails_no_writes(self):
  before=self.snap()
  with patch.dict(os.environ,{'LEDGER_RUNLOG_STEP_ID':'original'}),self.assertRaises(L.RestoreConflict):K.restore(self.zip,self.p,overwrite=True)
  self.assertEqual(self.snap(),before)
 def test_concurrent_canonical_append_is_not_lost_across_restore(self):
  ready=threading.Event();release=threading.Event();started=threading.Event();original=W.atomic_write
  def pause(path,raw):
   if Path(path).name=='keep.txt':ready.set();self.assertTrue(release.wait(10))
   return original(path,raw)
  def append():started.set();return L.append_step(self.p,'concurrent','accepted',step_id='concurrent')
  with patch.object(W,'atomic_write',side_effect=pause),concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
   r=pool.submit(K.restore,self.zip,self.p,None,True);self.assertTrue(ready.wait(10));a=pool.submit(append);self.assertTrue(started.wait(10));release.set();r.result(timeout=10);a.result(timeout=10)
  self.assertEqual([x['step_id'] for x in L.rows(self.p)][-1],'concurrent');self.assertEqual(len(L.restore_records((self.p/'runlog.jsonl').read_bytes())),3)
 def test_empty_target_cli_keeps_v3021_generic_frontdoor_record(self):
  shutil.rmtree(self.p);self.p.mkdir();self.assertEqual(self.restore_cli(),0)
  rows=L.rows(self.p);self.assertEqual(len(rows),2);self.assertEqual(rows[0],self.original);self.assertIsNone(rows[-1]['detail'])
  self.assertTrue((self.p/'runlog.jsonl').read_bytes().startswith(self.raw))
 def test_actual_runpy_conflict_has_zero_writes(self):
  (self.p/'runlog.jsonl').write_text(json.dumps(dict(self.original,stage='changed'))+'\n');before=self.snap()
  result=subprocess.run([sys.executable,'-B',str(R/'run.py'),'checkpoint','restore',str(self.zip),'--into',str(self.p),'--overwrite'],capture_output=True,text=True,cwd=R)
  self.assertEqual(result.returncode,1,result.stderr);self.assertIn('RESTORE REFUSED',result.stdout);self.assertEqual(self.snap(),before)
 def test_runtime_scanner_staging_timing_and_pins_unchanged(self):
  hashes=json.loads((R/'tests/fixtures/restorefix/protected-v3021.json').read_bytes())
  for n,digest in hashes.items():self.assertEqual(H((R/n).read_bytes()),digest,n)
if __name__=='__main__':unittest.main(verbosity=2)
