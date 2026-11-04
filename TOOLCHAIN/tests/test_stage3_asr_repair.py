"""Offline ASR replay regressions; real workflow, synthetic provider responses."""
import importlib.util, json, os, shutil, sys, unittest
from pathlib import Path
from unittest.mock import patch
R=Path(os.environ.get('REPAIR_TARGET_ROOT',Path(__file__).resolve().parents[1]))
spec=importlib.util.spec_from_file_location('stage3_audio_fixture',R/'tests/phase1_audio_helpers.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
C,W=B.c,B.w
class ASRRepair(unittest.TestCase):
 def setUp(self):
  self.f=B.AudioFlow();self.f.setUp();self.addCleanup(self.f.doCleanups)
  self.pr,self.env,self.calls,self.send,self.plan,self.audio=self.f.cloud()
 def run_now(self,send=None):
  pr=self.f.project();plan=W.make_plan(pr,self.audio)
  return W.run(pr,self.audio,self.env,plan['consent_sha256'],send or self.send)
 def alias(self):
  self.f.cfg['alignment']['api_key_env']='OPENAI_ALIAS';self.env.write_text(self.env.read_text()+'OPENAI_ALIAS=FAKE_TEST_ONLY\n')
 def journal(self):return next((self.pr['workspace']/'request-attempts').glob('*.json'))
 def ambiguous(self):
  def lost(*args):self.send(*args);raise TimeoutError('SYNTHETIC lost response')
  with self.assertRaises(TimeoutError):self.run_now(lost)
 def blocked(self):
  count=len(self.calls)
  with self.assertRaises(C.Blocked):self.run_now()
  self.assertEqual(len(self.calls),count)
 def test_alias_cannot_bypass_ambiguity(self):
  self.ambiguous();p=self.journal();before=p.read_bytes();self.alias();self.blocked();self.assertEqual(p.read_bytes(),before)
 def test_unchanged_retry_blocked(self):self.ambiguous();self.blocked()
 def test_language_change_cannot_bypass_ambiguity(self):
  self.ambiguous();self.f.cfg['language']='fa';self.blocked()
 def test_unsupported_model_stops_before_dispatch(self):
  self.ambiguous();self.f.cfg['alignment']['model']='unsupported';self.blocked()
 def test_completed_alias_reuses_exact_words_and_master(self):
  out=self.run_now();master=(self.pr['workspace']/'master.wav').read_bytes();cache=next((self.pr['workspace']/'asr-cache').glob('*.json'));before=cache.read_bytes()
  self.alias();new=self.run_now();self.assertEqual(len(self.calls),1);self.assertEqual(new['words_sha256'],out['words_sha256']);self.assertEqual(cache.read_bytes(),before);self.assertEqual((self.pr['workspace']/'master.wav').read_bytes(),master)
 def test_completed_language_change_is_not_cache_equivalent(self):
  self.run_now();self.f.cfg['language']='fa';self.run_now();self.assertEqual(len(self.calls),2)
 def test_explicit_reconciliation_reuses_original_journal_once(self):
  self.ambiguous();p=self.journal();old=C.read_json(p);self.alias();pr=self.f.project()
  W.reconcile_request(pr,p.relative_to(pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic decision')
  self.run_now();self.run_now();after=C.read_json(p)
  self.assertEqual(len(self.calls),2);self.assertEqual(len(list(p.parent.glob('*.json'))),1);self.assertEqual(after['binding'],old['binding']);self.assertEqual(len(after['attempts']),2);self.assertEqual(after['status'],'CACHED');self.assertEqual(len(after['reconciliations']),1)
 def test_reconciliation_hash_must_match(self):
  self.ambiguous();p=self.journal()
  with self.assertRaises(C.Blocked):W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),'0'*64,'NOT_CHARGED_RETRY','synthetic')
  self.alias();self.blocked()
 def test_retry_failure_needs_another_reconciliation(self):
  self.ambiguous();p=self.journal();W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic');self.ambiguous();self.alias();self.blocked();self.assertEqual(len(self.calls),2)
 def test_cache_write_interruption_still_blocks_alias(self):
  original=W.atomic_json
  def fail(path,*args,**kw):
   if 'asr-cache' in str(path):raise OSError('SYNTHETIC cache write failure')
   return original(path,*args,**kw)
  with patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.alias();self.blocked();self.assertEqual(len(self.calls),1)
 def test_commit_interruption_blocks_even_with_complete_cache(self):
  original=W.atomic_json
  def fail(path,row,*args,**kw):
   if 'request-attempts' in str(path) and row.get('status')=='CACHED':raise OSError('SYNTHETIC commit failure')
   return original(path,row,*args,**kw)
  with patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.alias();self.blocked();self.assertEqual(len(self.calls),1)
 def test_completed_journal_missing_cache_does_not_resend(self):
  self.run_now()
  for p in (self.pr['workspace']/'asr-cache').glob('*.json'):p.unlink()
  self.alias();self.blocked()
 def test_corrupt_cache_does_not_resend(self):
  self.run_now();next((self.pr['workspace']/'asr-cache').glob('*.json')).write_text('{}');self.alias();self.blocked()
 def test_legacy_ambiguous_alias_fails_closed_without_rewrite(self):
  self.ambiguous();p=self.journal();row=C.read_json(p);row.pop('logical_identity',None);C.atomic_json(p,row);before=p.read_bytes();self.alias();self.blocked();self.assertEqual(p.read_bytes(),before)
 def test_legacy_exact_reconciled_retry_is_supported(self):
  self.ambiguous();p=self.journal();row=C.read_json(p);row.pop('logical_identity',None);C.atomic_json(p,row)
  W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic');self.run_now();self.assertEqual(len(self.calls),2);self.assertEqual(C.read_json(p)['status'],'CACHED')
 def test_legacy_authorized_alias_cannot_guess_mapping(self):
  self.ambiguous();p=self.journal();row=C.read_json(p);row.pop('logical_identity',None);C.atomic_json(p,row)
  W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic');self.alias();self.blocked()
 def test_legacy_exact_completed_cache_unchanged(self):
  # Simulate pre-repair exact-dispatch cache and journal, retaining original bytes.
  self.run_now();pr=self.f.project();key={'audio':C.file_sha(self.audio),'alignment':self.f.cfg['alignment'],'language':self.f.cfg['language'],'imported_words_sha256':None};binding=C.fingerprint(key)
  cache=next((pr['workspace']/'asr-cache').glob('*.json'));row=C.read_json(cache);row['binding']=binding;cache.unlink();old=pr['workspace']/'asr-cache'/(binding+'.json');C.atomic_json(old,row)
  for proposal in (pr['workspace']/'proposals').glob('*/words.proposed.json'):
   observed=C.read_json(proposal);observed['binding']=binding;C.atomic_json(proposal,observed)
  p=self.journal();row=C.read_json(p);row.pop('logical_identity',None);C.atomic_json(p,row);before=old.read_bytes();self.run_now();self.assertEqual(len(self.calls),1);self.assertEqual(old.read_bytes(),before)
 def test_existing_lock_prevents_second_dispatch(self):
  def competing(*args):
   with self.assertRaisesRegex(C.Blocked,'lock'):self.run_now()
   return self.send(*args)
  self.run_now(competing);self.assertEqual(len(self.calls),1)
 def test_copied_workspace_keeps_barrier(self):
  self.ambiguous();dst=self.f.root/'copy';shutil.copytree(self.pr['workspace'],dst);self.f.cfg['workspace']='copy';self.alias();self.blocked()
 def test_unknown_status_fails_closed(self):
  self.ambiguous();p=self.journal();row=C.read_json(p);row['status']='UNKNOWN';C.atomic_json(p,row);self.alias();self.blocked()
 def test_invalid_logical_identity_fails_closed(self):
  self.ambiguous();p=self.journal();row=C.read_json(p);row['logical_identity']={'acquisition':'bad','semantics':'bad'};C.atomic_json(p,row);self.alias();self.blocked()
 def test_journal_symlink_fails_closed(self):
  self.ambiguous();p=self.journal();outside=self.f.root/'outside.json';p.rename(outside);p.symlink_to(outside);self.alias();self.blocked()
 def test_journal_write_failure_sends_nothing(self):
  original=W.atomic_json
  def fail(path,*args,**kw):
   if 'request-attempts' in str(path):raise OSError('SYNTHETIC journal write failure')
   return original(path,*args,**kw)
  with patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.assertEqual(self.calls,[]);self.run_now();self.assertEqual(len(self.calls),1)
 def test_fsync_failure_sends_nothing_and_keeps_barrier(self):
  with patch.object(W.os,'fsync',side_effect=OSError('SYNTHETIC fsync failure')),self.assertRaises(OSError):self.run_now()
  self.assertEqual(self.calls,[])
  # The attempt exists before the transport's durability check fails.
  self.assertTrue(list((self.pr['workspace']/'request-attempts').glob('*.json')));self.alias();self.blocked()
 def test_reconciled_retry_cannot_change_semantics(self):
  self.ambiguous();p=self.journal();W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic');self.f.cfg['language']='fa';self.blocked()
 def test_plan_still_binds_alias(self):
  self.alias();pr=self.f.project()
  with self.assertRaisesRegex(C.Blocked,'consent'):W.run(pr,self.audio,self.env,self.plan['consent_sha256'],self.send)
  self.assertEqual(self.calls,[])
if __name__=='__main__':unittest.main(verbosity=2)
