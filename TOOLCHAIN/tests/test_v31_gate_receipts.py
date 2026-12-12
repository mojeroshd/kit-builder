"""Synthetic tests for a v3.1 pre-lock shot witness; no provider calls."""
import unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import front_common as C


def T_current_rows(root):
 import front_text as T
 return T.current(root)[-1]

class NumberReadings(unittest.TestCase):
 def test_proposal_preserves_original_and_identifies_currency_percent_year(self):
  import v31_gate_receipts as V
  text='In 2008, losses reached $1.2 billion and 5%.'
  result=V.number_readings([{'sentence_id':'S1','text':text}])
  row=result['sentences'][0]
  self.assertEqual(row['text'],text)
  self.assertEqual({r['kind'] for r in row['readings']},{'year','currency','percent'})
  for r in row['readings']:
   self.assertEqual(text[r['start']:r['end']],r['original'])
  self.assertIn('one point two billion dollars',[r['spoken'] for r in row['readings']])
  self.assertIn('five percent',[r['spoken'] for r in row['readings']])
  self.assertEqual(result['status'],'PROPOSED_NOT_APPLIED')

class TextShotReview(unittest.TestCase):
 def setUp(self):
  import test_front_milestone2 as F, front_text as T
  self.f=F.FrontM2('test_init_only_identity_empty_project');self.f.setUp();self.addCleanup(self.f.doCleanups)
  self.root=self.f.root;config=C.project(self.root);config['front_gate_model']='v31';C.atomic(self.root/'PROJECT.json',C.encode(config));self.spec=F.draft_spec();self.f.ledger()
  rows=[q for b in self.spec['beats'] for chunk in b['chunks'] for q in chunk]
  for i,row in enumerate(rows): row['text']=row['text'].replace('authority','authority'+str(i))
  self.visual=self.root/'DRAFT_SCRIPT_v2.md';self.visual.write_text('\n'.join(r['text']+' [cause_chain]' for r in rows)+'\n')
  T.draft(self.root,self.f.file('draft-shots.json',self.spec))
 def prepare(self):
  import front_cli as CLI
  return CLI.dispatch(CLI.parser().parse_args(['v31-shots',str(self.root)]))
 def locked(self):
  import front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):T.lock(self.root)
 def test_packet_contains_auditable_numeric_proposal(self):
  import v31_gate_receipts as V
  c=C.project(self.root);script=self.root/c['front_draft']['directory']/'script.md';before=script.read_bytes()
  self.prepare();packet=C.load(self.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json')
  self.assertEqual(packet['v31_number_readings'],V.number_readings(T_current_rows(self.root)))
  self.assertEqual(script.read_bytes(),before)
 def test_numeric_proposal_changes_are_refused_before_lock(self):
  import front_text as T,v31_gate_receipts as V
  self.prepare();T.record_review(self.root,self.f.answer());c=C.project(self.root);p=self.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json'
  packet=C.load(p);packet['v31_number_readings']['sentences'].append({'sentence_id':'tampered'});C.atomic(p,C.encode(packet))
  with self.assertRaises(ValueError):V.verify_shot_packet(self.root)
 def test_packet_shows_and_binds_shots(self):
  import v31_gate_receipts as V
  self.locked();c=C.project(self.root);packet=C.load(self.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json')
  import front_research as R
  from unittest.mock import patch
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):receipt=V.verify_shot_review(self.root)
  self.assertEqual(len(packet['v31_shots']['shots']),14)
  self.assertEqual(receipt['shots_sha256'],C.sha(C.encode(packet['v31_shots'])))
  self.assertEqual(receipt['owner_message'],C.load(self.root/c['front_review']['file'])['answer']['owner_message'])
 def test_changed_shot_after_lock_is_refused(self):
  import v31_gate_receipts as V
  self.locked();self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[changed]',1))
  with self.assertRaises(ValueError):V.verify_shot_review(self.root)
 def test_cli_text_lock_writes_shot_receipt(self):
  import front_cli as CLI,front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   result=CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
   receipt=C.load(self.root/result['v31_shot_receipt']['file'])
  self.assertEqual(receipt['shots_sha256'],result['v31_shot_receipt']['shots_sha256'])
 def test_returned_text_lock_checkpoint_contains_shot_receipt(self):
  import front_cli as CLI,front_text as T,front_research as R,zipfile
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   result=CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
  with zipfile.ZipFile(result['checkpoint']['zip']) as archive:
   self.assertEqual(archive.read('PROJECT/'+result['v31_shot_receipt']['file']), (self.root/result['v31_shot_receipt']['file']).read_bytes())
 def test_receipt_cannot_be_created_inside_git_checkout(self):
  (self.root/'.git').mkdir()
  with self.assertRaisesRegex(ValueError,'outside Git checkouts'):self.prepare()
 def test_missing_visual_intent_refused(self):
  self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[none]',1))
  with self.assertRaises(ValueError):self.prepare()
 def test_cannot_attach_shots_after_owner_review(self):
  import front_text as T
  T.record_review(self.root,self.f.answer())
  with self.assertRaises(ValueError):self.prepare()

 def test_changed_shot_before_lock_is_refused_without_lock(self):
  import front_cli as CLI,front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[changed]',1))
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   with self.assertRaises(ValueError):CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
  c=C.project(self.root)
  self.assertFalse((self.root/c['front_draft']['directory']/'script.text-lock.json').exists())

class ContentAudio(unittest.TestCase):
 def setUp(self):
  import front_text as T,v31_gate_receipts as V,test_auto_audio_route as F
  from unittest.mock import patch
  self.f=F.AutomaticRoute('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups);self.root=self.f.root
  config=C.project(self.root);config['front_gate_model']='v31';C.atomic(self.root/'PROJECT.json',C.encode(config))
  draft=T.draft;lock=T.lock
  def prepare(root,path):
   spec=C.load(path);rows=[q for b in spec['beats'] for chunk in b['chunks'] for q in chunk]
   (self.root/'DRAFT_SCRIPT_v2.md').write_text('\n'.join(q['text']+' [cause_chain]' for q in rows)+'\n')
   result=draft(root,path);V.prepare_shot_review(root);return result
  def do_lock(root):
   V.verify_shot_packet(root);result=lock(root);V.record_shot_review(root);return result
  original_answer=self.f.fixture.answer
  def explicit_answer(*args,**kwargs):
   path=original_answer(*args,**kwargs);answer=C.load(path);answer['owner_message']='approve';C.atomic(path,C.encode(answer));return path
  with patch.object(T,'draft',side_effect=prepare),patch.object(T,'lock',side_effect=do_lock),patch.object(self.f.fixture,'answer',side_effect=explicit_answer):self.f.ready()
  self.f.calls=[]
 def test_plan_is_bound_to_text_and_shots(self):
  import v31_content_audio as A,v31_gate_receipts as V
  plan=A.plan(self.root,1);receipt=V.require_shot_receipt(self.root)
  self.assertEqual(plan['text_receipt_sha256'],C.sha(C.encode(receipt)))
  self.assertEqual(plan['text_owner_message'],receipt['owner_message'])
  self.assertEqual(plan,A.plan(self.root,1))
 def test_visual_change_before_plan_never_reaches_provider(self):
  import v31_content_audio as A
  p=self.root/'DRAFT_SCRIPT_v2.md';p.write_text(p.read_text().replace('[cause_chain]','[changed]',1))
  with self.assertRaises((ValueError,OSError)):A.plan(self.root,1)
  self.assertEqual(self.f.calls,[])
 def test_plan_requires_current_epoch_consent(self):
  import v31_content_audio as A
  (self.root/'.front-runtime/CONSENT.json').unlink()
  with self.assertRaises((ValueError,OSError)):A.plan(self.root,1)
  self.assertEqual(self.f.calls,[])
 def test_cli_plan_creates_private_checkpoint_without_echoing_message(self):
  import front_cli as CLI,zipfile
  result=CLI.dispatch(CLI.parser().parse_args(['audio',str(self.root),'v31-plan','--asr-max-requests','1']))
  self.assertNotIn('text_owner_message',result)
  with zipfile.ZipFile(result['checkpoint']['zip']) as z:
   record=C.decode(z.read('PROJECT/'+result['record']))
  self.assertEqual(record['plan_sha256'],result['plan_sha256'])
 def test_restored_plan_requires_fresh_consent_then_rebinds(self):
  import front_safety as S,v31_content_audio as A
  import tempfile
  from unittest.mock import patch
  first=A.plan(self.root,1);checkpoint=S.create(self.root,'audio')
  restored=self.f.base/'restored-v31-plan'
  # The restore's read-only Text Lock verification runs in
  # a fresh temp sandbox; keep that sandbox inside this
  # fixture's declared tree (tempdir pointed at the base)
  # so the stage gate's legacy marker covers it — the
  # sandbox holds hash-bound checkpoint evidence only.
  with patch.object(tempfile,'tempdir',str(self.f.base)):
   S.restore(checkpoint['zip'],restored)
  # F2: the carried epoch and consent rebind the plan exactly after restore.
  self.assertEqual(first,A.plan(restored,1))
  # A changed epoch with no recorded grant still requires fresh consent, and
  # recording it rebinds the plan to the new epoch consent.
  (restored/'.front-runtime/CONSENT.json').unlink();S.new_epoch(restored)
  with self.assertRaises((ValueError,OSError)):A.plan(restored,1)
  S.consent(restored,'SYNTHETIC TEST ONLY fresh consent','TEST-ONLY:fresh',0)
  second=A.plan(restored,1)
  self.assertEqual(first['text_receipt_sha256'],second['text_receipt_sha256'])
  self.assertNotEqual(first['epoch_consent_sha256'],second['epoch_consent_sha256'])
 def test_cli_v31_run_uses_text_receipt_and_caps(self):
  import v31_gate_receipts as V,front_safety as S,front_cli as CLI
  from unittest.mock import patch
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  with patch('audioflow.providers.request',side_effect=self.f.transport):
   result=CLI.dispatch(CLI.parser().parse_args(['audio',str(self.root),'v31-run','--asr-max-requests','1']))
  self.assertEqual(result['status'],'LISTENING_REVIEW_PENDING');self.assertEqual(len(self.f.calls),2)
  self.assertEqual(result['checkpoint']['stage'],'audio')
 def test_legacy_provider_routes_cannot_bypass_v31_witness(self):
  import front_cli as CLI
  from unittest.mock import patch
  for action,flags in [('auto-run',['--confirm-plan','0'*64]),('asr-run',['--asr-config','unused','--confirm-plan','0'*64])]:
   with self.subTest(action=action),patch('audioflow.providers.request',side_effect=self.f.transport):
    with self.assertRaisesRegex(ValueError,'v31-run'):
     CLI.dispatch(CLI.parser().parse_args(['audio',str(self.root),action]+flags))
  self.assertEqual(self.f.calls,[])
 def test_v31_run_refuses_planning_only_grant(self):
  import v31_content_audio as A
  A.plan(self.root,1)
  with self.assertRaisesRegex(ValueError,'action-scoped'):A.run(self.root,1,send=self.f.transport)
  self.assertEqual(self.f.calls,[])
 def test_restored_audio_consent_packet_is_the_accepted_sentence(self):
  import front_cli as CLI, v31_gate_receipts as V,front_safety as S,v31_content_audio as A
  receipt=V.require_shot_receipt(self.root);digest=C.sha(C.encode(receipt));S.new_epoch(self.root)
  packet=CLI.dispatch(CLI.parser().parse_args(['v31-consent-packet',str(self.root),'--scope','audio','--receipt',digest]))
  # A stale grant and a missing grant must reveal the same existing verifier sentence at the CLI precheck.
  args=CLI.parser().parse_args(['audio',str(self.root),'v31-run','--asr-max-requests','1'])
  with self.assertRaises(ValueError) as stale:CLI.dispatch(args)
  self.assertIn(packet['accepted_sentence'],str(stale.exception))
  (self.root/'.front-runtime/CONSENT.json').unlink()
  with self.assertRaises(ValueError) as missing:CLI.dispatch(args)
  self.assertIn(packet['accepted_sentence'],str(missing.exception))
  import contextlib,io,json
  stderr=io.StringIO()
  with contextlib.redirect_stderr(stderr):status=CLI.main(['audio',str(self.root),'v31-run','--asr-max-requests','1'])
  self.assertEqual(status,2);self.assertIn(packet['accepted_sentence'],json.loads(stderr.getvalue())['error_text'])
  self.assertEqual(self.f.calls,[])
  S.consent(self.root,packet['accepted_sentence']+' please','TEST-ONLY:variant',0)
  with self.assertRaises(ValueError) as rejected:A._require_audio_authority(self.root,receipt)
  self.assertIn(packet['accepted_sentence'],str(rejected.exception))
  S.consent(self.root,packet['accepted_sentence'],'TEST-ONLY:exact',0)
  A._require_audio_authority(self.root,receipt)
 def test_v31_run_restored_epoch_requires_fresh_action_scope(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  from unittest.mock import patch
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  checkpoint=S.create(self.root,'audio');restored=self.f.base/'restored-v31-run'
  import tempfile
  with patch.object(tempfile,'tempdir',str(self.f.base)):
   S.restore(checkpoint['zip'],restored)
  # F2: the carried grant is the action-scoped Text Lock grant and the epoch is
  # unchanged, so the restored project passes the audio authority check as-is.
  A._require_audio_authority(restored,V.require_shot_receipt(restored))
  S.consent(restored,'TEST ONLY planning consent','TEST-ONLY:planning',0)
  with self.assertRaisesRegex(ValueError,'action-scoped'):A.run(restored,1,send=self.f.transport)
  self.assertEqual(self.f.calls,[])
  # Once the epoch actually changes, the fresh action-scoped sentence is required.
  S.new_epoch(restored);S.consent(restored,'TEST ONLY planning consent','TEST-ONLY:planning',0)
  with self.assertRaisesRegex(ValueError,'Fresh action-scoped'):A.run(restored,1,send=self.f.transport)
  self.assertEqual(self.f.calls,[])
  S.consent(restored,A.fresh_audio_consent_sentence(C.sha(C.encode(receipt))),'TEST-ONLY:fresh',0)
  result=A.run(restored,1,send=self.f.transport)
  self.assertEqual(result['status'],'LISTENING_REVIEW_PENDING')
 def test_v31_run_refuses_negative_text_lock_message(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=dict(V.require_shot_receipt(self.root));receipt['owner_message']='no'
  S.consent(self.root,'no',receipt['intent_ref'],0)
  with self.assertRaisesRegex(ValueError,'Explicit'):A._require_audio_authority(self.root,receipt)
 def test_v31_run_refuses_negative_text_lock_after_new_epoch(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=dict(V.require_shot_receipt(self.root));receipt['owner_message']='no';S.new_epoch(self.root)
  S.consent(self.root,A.fresh_audio_consent_sentence(C.sha(C.encode(receipt))),'TEST-ONLY:fresh',0)
  with self.assertRaisesRegex(ValueError,'Explicit'):A._require_audio_authority(self.root,receipt)
 def test_v31_run_unknown_account_balance_uses_documented_caps(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  record=A.plan(self.root,1);result=A.run(self.root,1,send=self.f.transport)
  self.assertEqual(result['status'],'LISTENING_REVIEW_PENDING')
  self.assertEqual(record['plan']['external_requests'][1]['maximum_requests'],1)
  self.assertEqual(len(self.f.calls),2)
 def test_v31_run_requires_bound_owner_grant_and_respects_caps(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=V.require_shot_receipt(self.root)
  S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  from unittest.mock import patch
  A.plan(self.root,1)
  result=A.run(self.root,1,send=self.f.transport)
  self.assertEqual(result['status'],'LISTENING_REVIEW_PENDING');self.assertEqual(len(self.f.calls),2)
 def test_v31_run_stops_before_asr_when_visual_changes_during_synthesis(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  A.plan(self.root,1)
  def changed(url,headers,body):
   result=self.f.transport(url,headers,body)
   if 'generativelanguage' in url:
    p=self.root/'DRAFT_SCRIPT_v2.md';p.write_text(p.read_text().replace('[cause_chain]','[changed]',1))
   return result
  from unittest.mock import patch
  with self.assertRaises((ValueError,OSError)):A.run(self.root,1,send=changed)
  self.assertEqual(len(self.f.calls),1)
 def test_v31_run_refuses_changed_metadata_bytes_before_dispatch(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  A.plan(self.root,1);p=self.root/'AUDIO_HANDOFF/speech_metadata.json';p.write_bytes(p.read_bytes()+b' ')
  with self.assertRaises((ValueError,OSError)):A.run(self.root,1,send=self.f.transport)
  self.assertEqual(self.f.calls,[])
 def test_v31_run_refuses_each_changed_audio_input(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V,workflow_state as W
  from unittest.mock import patch
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  kit=W.kit_config;channel=W.channel_file;copies={}
  for role,getter in [('kit',kit),('channel',channel)]:
   for name in ('AUDIO_POLICY.json','AUDIO_ALIASES.json'):
    path=self.f.base/(role+'-'+name);path.write_bytes(getter(name).read_bytes());copies[(role,name)]=path
  def kit_file(name):return copies.get(('kit',name)) or kit(name)
  def channel_file(name):return copies.get(('channel',name)) or channel(name)
  with patch.object(W,'kit_config',side_effect=kit_file),patch.object(W,'channel_file',side_effect=channel_file):
   record=A.plan(self.root,1)
   for name in record['input_sha256']:
    if name.startswith('kit:'):path=copies[('kit',name[4:])]
    elif name.startswith('channel:'):path=copies[('channel',name[8:])]
    elif name.startswith('project:'):path=self.root/name[8:]
    else:path=self.root/name
    old=path.read_bytes() if path.exists() else None
    try:
     path.write_bytes((old if old is not None else b'{}')+b' ')
     with self.subTest(input=name):
      with self.assertRaises((ValueError,OSError)):A.run(self.root,1,send=self.f.transport)
      self.assertEqual(self.f.calls,[])
    finally:
     if old is None:path.unlink()
     else:path.write_bytes(old)
 def test_v31_run_stops_on_verbatim_provider_quota_error(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  from audioflow.providers import ProviderHTTPFailure
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  A.plan(self.root,1)
  def fail(url,headers,body):
   self.f.calls.append((url,body));raise ProviderHTTPFailure(429,'TEST ONLY quota response')
  with self.assertRaisesRegex(ProviderHTTPFailure,'TEST ONLY quota response'):A.run(self.root,1,send=fail)
  self.assertEqual(len(self.f.calls),1)
 def test_changed_audio_plan_is_refused(self):
  import v31_content_audio as A
  A.plan(self.root,1)
  with self.assertRaises((ValueError,OSError)):A.plan(self.root,2)
  self.assertEqual(self.f.calls,[])

class NewProjectRouting(unittest.TestCase):
 def test_new_cli_project_requires_topic_and_witnessed_routes(self):
  import tempfile,front_cli as CLI
  from pathlib import Path
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as tmp,patch.dict('os.environ',{'LEDGER_CHANNEL_DIR':str(Path(tmp)/'channel'),'LEDGER_FRONT_CHECKPOINT_DIR':str(Path(tmp)/'checkpoints')}):
   root=Path(tmp)/'project';parse=CLI.parser().parse_args
   CLI.dispatch(parse(['init',str(root),'--slug','new-route','--episode','1']))
   self.assertEqual(C.project(root).get('front_gate_model'),'autonomous')
   for command in (['research','plan',str(root),'--config','unused'],['comments','plan',str(root),'--config','unused','--video-id','abcdefghijk'],['audio',str(root),'auto-run','--confirm-plan','0'*64],['handoff',str(root),'--out',str(Path(tmp)/'out')]):
    with self.subTest(command=command),self.assertRaises(ValueError):CLI.dispatch(parse(command))

class TopicPlanning(unittest.TestCase):
 def setUp(self):
  import test_front_milestone2 as F
  self.f=F.FrontM2('test_init_only_identity_empty_project');self.f.setUp();self.addCleanup(self.f.doCleanups);self.root=self.f.root
  config=C.project(self.root);config['front_gate_model']='v31';C.atomic(self.root/'PROJECT.json',C.encode(config))
  for name,value in [('topic.txt','Synthetic topic'),('brief.txt','Synthetic research brief'),('limits.txt','Synthetic limits')]: (self.root/name).write_text(value)
 def accepted(self):
  import v31_topic as V,front_safety as S
  p=V.prepare(self.root,'topic.txt','brief.txt','limits.txt')
  r=V.accept(self.root,p['packet_sha256'],'approve','TEST-ONLY:topic')
  S.consent(self.root,'approve','TEST-ONLY:topic',0)
  return r
 def test_topic_receipt_refuses_each_mutated_input(self):
  import v31_topic as V
  r=self.accepted()
  for name in ('topic.txt','brief.txt','limits.txt'):
   p=self.root/name;raw=p.read_bytes()
   try:
    p.write_bytes(raw+b' ')
    with self.subTest(name=name),self.assertRaises(ValueError):V.require_topic(self.root,r['receipt_sha256'])
   finally:p.write_bytes(raw)
 def test_new_topic_choice_supersedes_old_receipt(self):
  import v31_topic as V,front_safety as S
  old=self.accepted()
  (self.root/'topic2.txt').write_text('A different synthetic topic')
  p=V.prepare(self.root,'topic2.txt','brief.txt','limits.txt')
  new=V.accept(self.root,p['packet_sha256'],'approve','TEST-ONLY:second-topic')
  with self.assertRaisesRegex(ValueError,'superseded'):V.require_topic(self.root,old['receipt_sha256'])
  S.consent(self.root,'approve','TEST-ONLY:second-topic',0)
  self.assertEqual(V.require_topic(self.root,new['receipt_sha256'])['receipt_sha256'],new['receipt_sha256'])
 def test_topic_receipt_refuses_negative_message(self):
  import v31_topic as V
  p=V.prepare(self.root,'topic.txt','brief.txt','limits.txt')
  with self.assertRaises(ValueError):V.accept(self.root,p['packet_sha256'],'no','TEST-ONLY:topic')
 def test_restored_topic_consent_packet_is_the_accepted_sentence(self):
  import front_cli as CLI, v31_topic as V,front_safety as S
  r=self.accepted();S.new_epoch(self.root)
  packet=CLI.dispatch(CLI.parser().parse_args(['v31-consent-packet',str(self.root),'--scope','topic','--receipt',r['receipt_sha256']]))
  with self.assertRaises(ValueError) as stale:V.require_topic(self.root,r['receipt_sha256'])
  self.assertIn(packet['accepted_sentence'],str(stale.exception))
  (self.root/'.front-runtime/CONSENT.json').unlink()
  with self.assertRaises(ValueError) as missing:V.require_topic(self.root,r['receipt_sha256'])
  self.assertIn(packet['accepted_sentence'],str(missing.exception))
  S.consent(self.root,packet['accepted_sentence']+' please','TEST-ONLY:variant',0)
  with self.assertRaises(ValueError) as rejected:V.require_topic(self.root,r['receipt_sha256'])
  self.assertIn(packet['accepted_sentence'],str(rejected.exception))
  S.consent(self.root,packet['accepted_sentence'],'TEST-ONLY:exact',0)
  self.assertEqual(V.require_topic(self.root,r['receipt_sha256'])['receipt_sha256'],r['receipt_sha256'])
 def test_topic_requires_new_epoch_consent(self):
  import v31_topic as V,front_safety as S
  r=self.accepted();S.new_epoch(self.root);S.consent(self.root,'approve','TEST-ONLY:topic',0)
  with self.assertRaises(ValueError):V.require_topic(self.root,r['receipt_sha256'])
  S.consent(self.root,V.fresh_consent_sentence(r['receipt_sha256']),'TEST-ONLY:fresh',0)
  self.assertEqual(V.require_topic(self.root,r['receipt_sha256'])['receipt_sha256'],r['receipt_sha256'])
 def test_cli_topic_receipt_and_plans(self):
  import front_cli as CLI,front_safety as S
  from unittest.mock import patch
  parse=CLI.parser().parse_args
  p=CLI.dispatch(parse(['v31-topic','prepare',str(self.root),'--topic','topic.txt','--brief','brief.txt','--limitations','limits.txt']))
  msg=self.f.base/'owner-message.txt';msg.write_text('approve')
  r=CLI.dispatch(parse(['v31-topic','accept',str(self.root),'--packet-sha256',p['packet_sha256'],'--message-file',str(msg),'--intent-ref','TEST-ONLY:topic']))
  S.consent(self.root,'approve','TEST-ONLY:topic',0);cfg=self.f.research_config()
  with patch('front_research.subprocess.run',side_effect=AssertionError('No research execution')):
   a=CLI.dispatch(parse(['research','v31-plan',str(self.root),'--config',str(cfg),'--topic-receipt',r['receipt_sha256']]))
   b=CLI.dispatch(parse(['comments','v31-plan',str(self.root),'--config',str(cfg),'--video-id','abcdefghijk','--topic-receipt',r['receipt_sha256']]))
  self.assertEqual(a['topic_receipt_sha256'],r['receipt_sha256']);self.assertEqual(b['topic_receipt_sha256'],r['receipt_sha256'])
  for kind,flags in [('research',['--config',str(cfg)]),('comments',['--config',str(cfg),'--video-id','abcdefghijk'])]:
   with self.subTest(kind=kind),self.assertRaisesRegex(ValueError,'v31-plan'):CLI.dispatch(parse([kind,'plan',str(self.root)]+flags))
 def test_standing_topic_choice_authorizes_bounded_research(self):
  import v31_topic as V,front_cli as CLI,sqlite3,contextlib,subprocess
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  calls=[]
  def fake(*args,**kwargs):
   calls.append(1)
   with contextlib.closing(sqlite3.connect(self.root/'research.db')) as con:
    con.execute("INSERT INTO runs(created_at,updated_at,status,stage,config_json) VALUES('test','test','completed','done','{}')");con.commit()
   return subprocess.CompletedProcess(args,0,'TEST ONLY','')
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=fake):
   result=CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
  self.assertEqual(result['status'],'completed');self.assertEqual(calls,[1])
 def test_standing_topic_choice_required_for_comment_execution(self):
  import v31_topic as V,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  result=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1);plan=result['plan']
  with patch.object(CC,'_config',side_effect=AssertionError('NO DISPATCH')):
   with self.assertRaisesRegex(ValueError,'topic.receipt'): CC.run(self.root,plan['consent_sha256'])
 def test_standing_topic_comment_single_request_and_all_input_mutations(self):
  import v31_topic as V,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  plan=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1)['plan']
  class Response:
   status_code=200;content=b'{}';text='';headers={}
   def json(self):return {'items':[]}
  class Session:
   def __init__(self):self.calls=[]
   def get(self,*a,**k):self.calls.append(1);return Response()
  sess=Session()
  for name in ('topic.txt','brief.txt','limits.txt'):
   p=self.root/name;before=p.read_bytes();p.write_bytes(before+b' ')
   with self.subTest(name=name),self.assertRaises(ValueError):CC.run(self.root,plan['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
   p.write_bytes(before)
  self.assertEqual(sess.calls,[])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}):
   result=CC.run(self.root,plan['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
  self.assertEqual(result['status'],'NO_COMMENT_EVIDENCE');self.assertEqual(sess.calls,[1])
  with self.assertRaises(ValueError):CC.run(self.root,plan['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
 def test_paged_comments_recheck_changed_brief_before_next_request(self):
  import v31_topic as V,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  plan=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',2)['plan']
  class Response:
   status_code=200;content=b'{}';text='';headers={}
   def json(self):return {'items':[],'nextPageToken':'next'}
  class Session:
   def __init__(self):self.calls=[]
   def get(inner,*a,**k):inner.calls.append(1);(self.root/'brief.txt').write_text('changed');return Response()
  sess=Session()
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),self.assertRaisesRegex(ValueError,'Topic review input changed'):
   CC.run(self.root,plan['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
  self.assertEqual(sess.calls,[1])
  history=C.load(self.root/'FRONT/COMMENT_ATTEMPTS.json');self.assertEqual(history['attempts'][-1]['status'],'FAILED')
 def test_topic_execution_rejects_caps_and_restored_epoch(self):
  import v31_topic as V,front_safety as S,front_research as R,yaml
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();data=yaml.safe_load(cfg.read_text());data['quota']['general_daily_limit']=10001;cfg.write_text(yaml.safe_dump(data));V.research_plan(self.root,r['receipt_sha256'],cfg)
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch.object(R.subprocess,'run',side_effect=AssertionError('DISPATCHED')) as send:
   with self.assertRaisesRegex(ValueError,'shipped free-tier cap'):R.run(self.root,r['receipt_sha256'])
   send.assert_not_called()
  S.new_epoch(self.root);S.consent(self.root,'approve','TEST-ONLY:topic',0)
  with self.assertRaisesRegex(ValueError,'Fresh scoped topic'):V.require_research_run(self.root,r['receipt_sha256'])
 def test_topic_witness_prevents_project_marker_downgrade(self):
  import v31_topic as V,front_research as R,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  p=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1)['plan']
  project=C.project(self.root);project.pop('front_gate_model');C.atomic(self.root/'PROJECT.json',C.encode(project))
  with patch.object(R.subprocess,'run',side_effect=AssertionError('DISPATCHED')):
   with self.assertRaisesRegex(ValueError,'topic.receipt'):R.run(self.root)
  with self.assertRaisesRegex(ValueError,'topic.receipt'):CC.run(self.root,p['consent_sha256'])
 def test_packet_cannot_misstate_execution_scope(self):
  import v31_topic as V
  p=V.prepare(self.root,'topic.txt','brief.txt','limits.txt');packet=C.load(self.root/p['packet'])
  packet['limits']='Offline planning only; no provider calls, paid services or publication.'
  raw=C.encode(packet);digest=C.sha(raw);C.publish_dir(self.root/'FRONT/v31-topic-reviews'/digest,{'packet.json':raw})
  with self.assertRaisesRegex(ValueError,'scope'):V.accept(self.root,digest,'approve','TEST-ONLY:topic')
 def test_comment_quota_error_is_reported_without_retry(self):
  import v31_topic as V,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  plan=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1)['plan']
  class Response:
   status_code=403;content=b'{}';text='';headers={}
   def json(self):return {'error':{'message':'Fixture quota exceeded','errors':[{'reason':'quotaExceeded'}]}}
  class Session:
   def __init__(self):self.calls=[]
   def get(self,*a,**k):self.calls.append(1);return Response()
  sess=Session()
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),self.assertRaisesRegex(Exception,'Fixture quota exceeded'):
   CC.run(self.root,plan['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
  again=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1)['plan']
  with self.assertRaisesRegex(ValueError,'failed or is incomplete'):
   CC.run(self.root,again['consent_sha256'],session=sess,topic_receipt=r['receipt_sha256'])
  self.assertEqual(sess.calls,[1])
 def test_research_launcher_checks_each_request(self):
  import v31_topic as V,front_research as R,runpy,sys
  from unittest.mock import patch
  R.tool()
  from yt_outlier.api import YouTubeAPI
  r=self.accepted();cfg=self.f.research_config();V.research_plan(self.root,r['receipt_sha256'],cfg)
  launcher=ROOT/'SYSTEM/scripts/python/v31_research_dispatch.py'
  for name in ('topic.txt','brief.txt','limits.txt','research.yaml'):
   path=self.root/name;raw=path.read_bytes();calls=[]
   def native(*a,**k):calls.append(1);return {}
   def execute(*a,**k):
    YouTubeAPI.request(None,'videos',{})
    path.write_bytes(raw+b' ')
    with self.assertRaises(ValueError):YouTubeAPI.request(None,'videos',{})
   try:
    with self.subTest(name=name),patch.object(YouTubeAPI,'request',side_effect=native),patch.object(runpy,'run_module',side_effect=execute),patch.object(sys,'argv',[str(launcher),str(self.root),r['receipt_sha256'],str(cfg)]):
     runpy.run_path(str(launcher),run_name='__test__')
    self.assertEqual(calls,[1])
   finally:path.write_bytes(raw)
 def test_research_run_refuses_changed_topic_before_dispatch(self):
  import v31_topic as V,front_safety as S,front_cli as CLI
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan']
  (self.root/'topic.txt').write_text('changed topic')
  args=CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('DISPATCHED')) as send:
   with self.assertRaises(ValueError):CLI.dispatch(args)
   send.assert_not_called()
 def test_research_run_uses_topic_scope_and_existing_quota(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,sqlite3,contextlib,subprocess
  from unittest.mock import patch
  cfg=self.f.research_config();p=V.prepare(self.root,'topic.txt','brief.txt','limits.txt');packet=C.load(self.root/p['packet'])
  packet['schema']='timeledger.v31-topic-review.v1';packet['actions']=['topic-choice','offline-research-plan','offline-comment-plan'];packet['limits']='Offline planning only; no provider calls, paid services or publication.'
  raw=C.encode(packet);digest=C.sha(raw);C.publish_dir(self.root/'FRONT/v31-topic-reviews'/digest,{'packet.json':raw})
  old=V.accept(self.root,digest,'approve','TEST-ONLY:topic');S.consent(self.root,'approve','TEST-ONLY:topic',0);V.research_plan(self.root,old['receipt_sha256'],cfg)
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('PLANNING CONSENT DISPATCHED')) as send:
   with self.assertRaisesRegex(ValueError,'Planning-only topic approval'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',old['receipt_sha256']]))
   send.assert_not_called()
  r=self.accepted();V.research_plan(self.root,r['receipt_sha256'],cfg);calls=[]
  def fake(*args,**kwargs):
   calls.append(1)
   with contextlib.closing(sqlite3.connect(self.root/'research.db')) as con:
    con.execute("INSERT INTO runs(created_at,updated_at,status,stage,config_json) VALUES('test','test','completed','done','{}')");con.commit()
   return subprocess.CompletedProcess(args,0,'TEST ONLY','')
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=fake):
   result=CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
  self.assertEqual(result['status'],'completed');self.assertEqual(calls,[1])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('RETRY DISPATCHED')):
   with self.assertRaisesRegex(ValueError,'already reserved|already attempted'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
 def test_research_run_rejects_configured_automatic_retries(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,yaml
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();doc=yaml.safe_load(cfg.read_text());doc['runtime']['max_retries']=1;cfg.write_text(yaml.safe_dump(doc))
  plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan']
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('RETRY POLICY DISPATCHED')) as send:
   with self.assertRaisesRegex(ValueError,'max_retries'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
   send.assert_not_called()
 def test_research_run_checks_topic_again_before_dispatch(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,front_research as R
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan'];native=R.reservation
  def changed(config):
   result=native(config);(self.root/'topic.txt').write_text('changed during preparation');return result
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch.object(R,'reservation',side_effect=changed),patch.object(R.subprocess,'run',side_effect=AssertionError('DISPATCHED')) as send:
   with self.assertRaises(ValueError):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
   send.assert_not_called()
 def test_research_run_requires_recorded_topic_receipt(self):
  import front_cli as CLI
  with self.assertRaisesRegex(ValueError,'topic-receipt'):
   CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root)]))
 def test_topic_plans_bind_receipt_and_do_not_run_network(self):
  import v31_topic as V,front_research as R,front_comments as CC
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config()
  with patch.object(R.subprocess,'run',side_effect=AssertionError('No research execution')):
   research=V.research_plan(self.root,r['receipt_sha256'],cfg)
   comments=V.comments_plan(self.root,r['receipt_sha256'],cfg,'abcdefghijk',1)
  self.assertEqual(research['topic_receipt_sha256'],r['receipt_sha256'])
  self.assertEqual(comments['topic_receipt_sha256'],r['receipt_sha256'])
  self.assertEqual(research['plan']['network_calls'],0)

class ListeningExport(unittest.TestCase):
 def setUp(self):ContentAudio.setUp(self)
 def pending(self):
  import v31_gate_receipts as V,front_safety as S,v31_content_audio as A
  r=V.require_shot_receipt(self.root);S.consent(self.root,r['owner_message'],r['intent_ref'],0)
  A.run(self.root,1,send=self.f.transport)
 def test_listening_approval_produces_private_bound_export(self):
  import v31_listening as L
  self.pending();p=L.prepare(self.root);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening')
  out=L.export(self.root,r['receipt_sha256'],self.f.base/'v31-handoff')
  self.assertTrue(out['status'].startswith('EXPORTED'))
 def test_pre_listening_bound_input_mutations_refused(self):
  import v31_listening as L
  self.pending();p=L.prepare(self.root);packet=C.load(self.root/p['packet'])
  for rel in packet['inputs']:
   path=self.root/rel;raw=path.read_bytes()
   try:
    path.write_bytes(raw+b' ')
    with self.subTest(input=rel),self.assertRaises((ValueError,OSError)):L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening')
   finally:path.write_bytes(raw)
 def test_post_listening_bound_input_mutations_refused(self):
  import v31_listening as L
  self.pending();p=L.prepare(self.root);packet=C.load(self.root/p['packet']);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening')
  for rel in packet['inputs']:
   path=self.root/rel;raw=path.read_bytes()
   try:
    path.write_bytes(raw+b' ')
    with self.subTest(input=rel),self.assertRaises((ValueError,OSError)):L.export(self.root,r['receipt_sha256'],self.f.base/'must-not-export')
   finally:path.write_bytes(raw)
 def test_listening_cli_and_legacy_handoff_refusal(self):
  import front_cli as CLI
  self.pending();parse=CLI.parser().parse_args
  p=CLI.dispatch(parse(['v31-listening','prepare',str(self.root)]))
  msg=self.f.base/'listening-owner.txt';msg.write_text('approve')
  r=CLI.dispatch(parse(['v31-listening','confirm',str(self.root),'--packet-sha256',p['packet_sha256'],'--message-file',str(msg),'--intent-ref','TEST-ONLY:listening']))
  with self.assertRaisesRegex(ValueError,'listening-bound'):CLI.dispatch(parse(['handoff',str(self.root),'--out',str(self.f.base/'legacy')]))
  out=CLI.dispatch(parse(['handoff-v31',str(self.root),'--out',str(self.f.base/'v31-cli'),'--listening-receipt',r['receipt_sha256']]))
  self.assertTrue(out['status'].startswith('EXPORTED'))
 def test_legacy_listening_confirm_cannot_skip_review_packet(self):
  import front_cli as CLI
  self.pending();args=CLI.parser().parse_args(['audio',str(self.root),'confirm','--message','approve','--all-pass'])
  with self.assertRaisesRegex(ValueError,'v31-listening'):CLI.dispatch(args)
  self.assertEqual(C.load(self.root/'STATE.json')['state'],'LISTENING_REVIEW_PENDING')
 def test_listening_derived_confirmation_mutations_refused(self):
  import v31_listening as L
  self.pending();p=L.prepare(self.root);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening');receipt=C.load(self.root/r['receipt'])
  for rel in receipt['derived']:
   path=self.root/rel;raw=path.read_bytes()
   try:
    path.write_bytes(raw+b' ')
    with self.subTest(input=rel),self.assertRaises((ValueError,OSError)):L.export(self.root,r['receipt_sha256'],self.f.base/'must-not-export')
   finally:path.write_bytes(raw)
 def test_restored_handoff_consent_packet_is_the_accepted_sentence(self):
  import front_cli as CLI,v31_listening as L,front_safety as S
  self.pending();p=L.prepare(self.root);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening');S.new_epoch(self.root)
  packet=CLI.dispatch(CLI.parser().parse_args(['v31-consent-packet',str(self.root),'--scope','handoff','--receipt',r['receipt_sha256']]))
  S.consent(self.root,packet['accepted_sentence']+' please','TEST-ONLY:variant',0)
  with self.assertRaisesRegex(ValueError,'Fresh scoped'):L.require_export(self.root,r['receipt_sha256'])
  # Listening packets bind producer bytes, even error-only edits.
  from unittest.mock import patch
  with patch.object(L,'_producer_hashes',return_value={'synthetic':'different'}):
   with self.assertRaisesRegex(ValueError,'Handoff producer changed'):L.require_export(self.root,r['receipt_sha256'])
  S.consent(self.root,packet['accepted_sentence'],'TEST-ONLY:exact',0)
  L.require_export(self.root,r['receipt_sha256'])
 def test_listening_export_after_restore_needs_fresh_scoped_consent(self):
  import v31_listening as L,front_safety as S,front_cli as CLI
  self.pending();p=L.prepare(self.root);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening');checkpoint=S.create(self.root,'timing')
  dest=self.f.base/'restore-listening'
  import tempfile
  from unittest.mock import patch
  with patch.object(tempfile,'tempdir',str(self.f.base)):
   S.restore(checkpoint['zip'],dest)
  expected=L.consent_packet(dest,r['receipt_sha256'])['accepted_sentence']
  args=CLI.parser().parse_args(['handoff-v31',str(dest),'--out',str(self.f.base/'cli-restored-out'),'--listening-receipt',r['receipt_sha256']])
  # F2: the carried epoch and consent keep the epoch-bound listening packet
  # valid, so the restored export proceeds without re-recording consent.
  self.assertTrue(CLI.dispatch(args)['status'].startswith('EXPORTED'))
  # Once the epoch actually changes, the fresh scoped sentence is required again.
  S.consent(dest,'approve','TEST-ONLY:stale',0);S.new_epoch(dest)
  with self.assertRaises(ValueError) as stale:CLI.dispatch(args)
  self.assertIn(expected,str(stale.exception))
  with self.assertRaises((ValueError,OSError)):L.export(dest,r['receipt_sha256'],self.f.base/'restored-out')
  S.consent(dest,'approve','TEST-ONLY:fresh',0)
  with self.assertRaises(ValueError) as mismatch:CLI.dispatch(args)
  self.assertIn(expected,str(mismatch.exception))
  with self.assertRaisesRegex(ValueError,'Fresh scoped'):L.export(dest,r['receipt_sha256'],self.f.base/'restored-out')
  S.consent(dest,L.fresh_consent_sentence(r['receipt_sha256']),'TEST-ONLY:fresh',0)
  out=L.export(dest,r['receipt_sha256'],self.f.base/'restored-out');self.assertTrue(out['status'].startswith('EXPORTED'))
 def test_disclosed_word_projection_in_listening_scope(self):
  import v31_gate_receipts as V,front_safety as S,v31_content_audio as A,v31_listening as L,json
  r=V.require_shot_receipt(self.root);S.consent(self.root,r['owner_message'],r['intent_ref'],0)
  def transport(url,headers,body):
   if 'generativelanguage' in url:return self.f.transport(url,headers,body)
   result=json.loads(self.f.transport(url,headers,body));result['words'][3]['start']=0.7
   return json.dumps(result).encode()
  A.run(self.root,1,send=transport);p=L.prepare(self.root);packet=C.load(self.root/p['packet'])
  self.assertTrue(packet['word_projection_gaps'])
  r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening')
  self.assertTrue(L.export(self.root,r['receipt_sha256'],self.f.base/'word-out')['status'].startswith('EXPORTED'))
 def test_listening_negative_message_refused(self):
  import v31_listening as L
  self.pending();p=L.prepare(self.root)
  with self.assertRaises(ValueError):L.confirm(self.root,p['packet_sha256'],'no','TEST-ONLY:listening')


if __name__ == '__main__': unittest.main()
