"""Synthetic tests for a v3.1 pre-lock shot witness; no provider calls."""
import unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import front_common as C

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
  first=A.plan(self.root,1);checkpoint=S.create(self.root,'audio')
  restored=self.f.base/'restored-v31-plan';S.restore(checkpoint['zip'],restored)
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
 def test_v31_run_restored_epoch_requires_fresh_action_scope(self):
  import v31_content_audio as A,front_safety as S,v31_gate_receipts as V
  from unittest.mock import patch
  receipt=V.require_shot_receipt(self.root);S.consent(self.root,receipt['owner_message'],receipt['intent_ref'],0)
  checkpoint=S.create(self.root,'audio');restored=self.f.base/'restored-v31-run';S.restore(checkpoint['zip'],restored)
  S.consent(restored,'TEST ONLY planning consent','TEST-ONLY:planning',0)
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
   self.assertEqual(C.project(root).get('front_gate_model'),'v31')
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
 def test_topic_receipt_refuses_negative_message(self):
  import v31_topic as V
  p=V.prepare(self.root,'topic.txt','brief.txt','limits.txt')
  with self.assertRaises(ValueError):V.accept(self.root,p['packet_sha256'],'no','TEST-ONLY:topic')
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
 def test_research_run_refuses_changed_topic_before_dispatch(self):
  import v31_topic as V,front_safety as S,front_cli as CLI
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan']
  S.consent(self.root,V.research_consent_sentence(r['receipt_sha256'],C.sha((self.root/'FRONT/RESEARCH_PLAN.json').read_bytes())),'TEST-ONLY:research',plan['reservation_units'])
  (self.root/'topic.txt').write_text('changed topic')
  args=CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('DISPATCHED')) as send:
   with self.assertRaises(ValueError):CLI.dispatch(args)
   send.assert_not_called()
 def test_research_run_uses_topic_scope_and_existing_quota(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,sqlite3,contextlib,subprocess
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan']
  S.consent(self.root,'approve','TEST-ONLY:topic',plan['reservation_units'])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('PLANNING CONSENT DISPATCHED')) as send:
   with self.assertRaisesRegex(ValueError,'Explicit research execution consent'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
   send.assert_not_called()
  S.consent(self.root,V.research_consent_sentence(r['receipt_sha256'],C.sha((self.root/'FRONT/RESEARCH_PLAN.json').read_bytes())),'TEST-ONLY:research',plan['reservation_units']);calls=[]
  def fake(*args,**kwargs):
   calls.append(1)
   with contextlib.closing(sqlite3.connect(self.root/'research.db')) as con:
    con.execute("INSERT INTO runs(created_at,updated_at,status,stage,config_json) VALUES('test','test','completed','done','{}')");con.commit()
   return subprocess.CompletedProcess(args,0,'TEST ONLY','')
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=fake):
   result=CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
  self.assertEqual(result['status'],'completed');self.assertEqual(calls,[1])
  S.consent(self.root,V.research_consent_sentence(r['receipt_sha256'],C.sha((self.root/'FRONT/RESEARCH_PLAN.json').read_bytes())),'TEST-ONLY:research',plan['reservation_units'])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('RETRY DISPATCHED')):
   with self.assertRaisesRegex(ValueError,'already attempted'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
 def test_research_run_rejects_configured_automatic_retries(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,yaml
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();doc=yaml.safe_load(cfg.read_text());doc['runtime']['max_retries']=1;cfg.write_text(yaml.safe_dump(doc))
  plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan'];S.consent(self.root,V.research_consent_sentence(r['receipt_sha256'],C.sha((self.root/'FRONT/RESEARCH_PLAN.json').read_bytes())),'TEST-ONLY:research',plan['reservation_units'])
  with patch.dict('os.environ',{'TEST_ONLY_YOUTUBE_KEY':'NOT_A_REAL_KEY'}),patch('front_research.subprocess.run',side_effect=AssertionError('RETRY POLICY DISPATCHED')) as send:
   with self.assertRaisesRegex(ValueError,'max_retries'):CLI.dispatch(CLI.parser().parse_args(['research','run',str(self.root),'--topic-receipt',r['receipt_sha256']]))
   send.assert_not_called()
 def test_research_run_checks_topic_again_before_dispatch(self):
  import v31_topic as V,front_safety as S,front_cli as CLI,front_research as R
  from unittest.mock import patch
  r=self.accepted();cfg=self.f.research_config();plan=V.research_plan(self.root,r['receipt_sha256'],cfg)['plan'];S.consent(self.root,V.research_consent_sentence(r['receipt_sha256'],C.sha((self.root/'FRONT/RESEARCH_PLAN.json').read_bytes())),'TEST-ONLY:research',plan['reservation_units']);native=R.reservation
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
 def test_listening_export_after_restore_needs_fresh_scoped_consent(self):
  import v31_listening as L,front_safety as S
  self.pending();p=L.prepare(self.root);r=L.confirm(self.root,p['packet_sha256'],'approve','TEST-ONLY:listening');checkpoint=S.create(self.root,'timing')
  dest=self.f.base/'restore-listening';S.restore(checkpoint['zip'],dest)
  with self.assertRaises((ValueError,OSError)):L.export(dest,r['receipt_sha256'],self.f.base/'restored-out')
  S.consent(dest,'approve','TEST-ONLY:fresh',0)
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
