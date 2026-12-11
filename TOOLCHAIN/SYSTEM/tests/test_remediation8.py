"""Offline remediation regressions. Synthetic media never establish AV acceptance.
Runs against canonical sources before build; no provider calls or role export edits.
"""
import base64,copy,hashlib,importlib.util,io,json,os,signal,subprocess,sys,tempfile,time,unittest,wave,zipfile
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[2];S=R/'SYSTEM/scripts/python'
sys.dont_write_bytecode=True
sys.path[:0]=[str(S),str(S/'production'),str(R/'tests'),str(R)]
import artifact_security as A, owner_state as O, script_locks as L, project_workflow as W
import presentation_identity as I, channel_contract as C, research_bridge as B
import production_guard as G, reviewed_estimate as Q, module_acceptance as M
from audioflow import core as AC,remotion as AR,workflow as AW
import parse as P
_original_limits=P.limits
# Read the REAL unchanged limits, not weakened fixture thresholds.
with patch.object(P,'limits',side_effect=lambda path=None:_original_limits(path or str(R/'SYSTEM/config/shared/LIMITS.json'))):
 import check as K
ORIGINAL_PATH=os.environ.get("PATH","")
import test_audioflow as AF
import test_research_bridge as RF

def put(root,name,data):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(data if isinstance(data,bytes) else data.encode() if isinstance(data,str) else W.js(data));return p
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def script(root,short=False):
 # 5 beats, 5 chunks, each chunk 90 words: 2250 total. Short: 1620 words.
 sentence='The public authority collected a dedicated charge under statutory rules.'
 count=36 if short else 45
 body='# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: RUN-20261024-fixture-e7\nRevision: 1\nSpoken SHA-256: PENDING\nStatus: DRAFT\nListen-pass done: reviews/listen.json\n'
 for b in range(1,6):
  body+=f'\n## BEAT {b} - Funding path\n'
  for c in range(1,6):body+=f'### CHUNK {c}\n#### TRANSCRIPT\n'+(' '.join([sentence]*(count//5)))+'\n'
 # Sentence is ten words; short 7*10*25=1750 and long 9*10*25=2250.
 return put(root,'01_SCRIPT.md',body)

def audit(root,p):
 spoken=P.spoken_fingerprint(P.read_script(p));d={'scope':'checkpoint-B-text-audit','result':'PASS','producer_id':'producer','reviewer_id':'independent-reviewer','spoken_sha256':spoken,'script_content_sha256':L.content_sha(p),'limitations':'Synthetic fixture; no genuine editorial/factual review.','publication_authorized':False}
 put(root,'reviews/text.json',d);return spoken

def human(root,p):
 audio=put(root,'audio/master.wav',AF.wav(10))
 d={'schema':'time-and-ledger.listen.v1','method':'HUMAN','scope':'full_script','result':'PASS','coverage_complete':True,'reviewer_id':'synthetic-human','limitations':'Synthetic declaration; NOT actual listening.','script_sha256':digest(p),'findings':[],'audio':{'path':'../invalid','sha256':digest(audio)}}
 # Artifacts are receipt-relative; no parent traversal. Keep media beside receipt.
 media=put(root,'reviews/master.wav',audio.read_bytes());d['audio']['path']='master.wav';put(root,'reviews/listen.json',d);return d

class Temp(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.base=Path(self.t.name);self.root=self.base/'project';self.root.mkdir()
 def signing(self):
  priv=self.base/'owner-private.pem';pub=self.base/'owner-public.pem'
  subprocess.run(['openssl','genpkey','-algorithm','Ed25519','-out',str(priv)],check=True,capture_output=True)
  subprocess.run(['openssl','pkey','-in',str(priv),'-pubout','-out',str(pub)],check=True,capture_output=True)
  # Test-only bootstrap of root-provisioned public trust; actual signatures are verified.
  trust=patch.object(A,'trusted_public_key',return_value=pub);trust.start();self.addCleanup(trust.stop)
  self.priv=priv;return pub
 def sign(self,expected):
  payload={**expected,'nonce':'a'*64};message=put(self.base,'message',A.canonical(payload));sig=self.base/'signature'
  subprocess.run(['openssl','pkeyutl','-sign','-inkey',str(self.priv),'-rawin','-in',str(message),'-out',str(sig)],check=True,capture_output=True)
  return {'payload':payload,'signature':base64.b64encode(sig.read_bytes()).decode()}
 def ledger(self,total=108):
  folder=self.base/'state';folder.mkdir(exist_ok=True)
  event={'seq':1,'previous_sha256':'0'*64,'kind':'migration','data':{'source':'SYNTHETIC'},'api_calls_delta':total,'cumulative_api_calls':total}
  state=put(folder,'OWNER_STATE.jsonl',A.canonical(event)+b'\n');head=hashlib.sha256(A.canonical(event)).hexdigest()
  checkpoint=put(folder,'HEAD.json',self.sign({'schema':'ledger.owner-state-head.v1','head_sha256':head,'events':1,'cumulative_api_calls':total}))
  trusted_head=patch.object(O,'current_state_head',return_value=checkpoint.read_bytes());trusted_head.start();self.addCleanup(trusted_head.stop)
  env=patch.dict(os.environ,{'LEDGER_OWNER_STATE':str(state),'LEDGER_OWNER_STATE_HEAD':str(checkpoint)});env.start();self.addCleanup(env.stop)
  return state,checkpoint,head

class Task1and8(Temp):
 def main(self,*args):
  with patch.object(sys,'argv',['check.py',*map(str,args),'--report-dir',str(self.root/'reports')]),patch('sys.stdout',new_callable=io.StringIO):
   try:K.main()
   except SystemExit as exc:return exc.code
 def test_pending_text_passes_without_audio(self):
  p=script(self.root);report=K.Report();K.check_text(p,report)
  self.assertEqual(report.errors,[]);self.assertIn('PENDING',p.read_text());self.assertFalse(p.with_suffix('.listen-lock.json').exists())
 def test_stamp_without_listening_is_blocked(self):
  p=script(self.root);self.assertNotEqual(self.main('text',p,'--stamp'),0);self.assertIn('PENDING',p.read_text())
 def test_complete_text_then_human_listen_lock(self):
  p=script(self.root);spoken=audit(self.root,p)
  self.assertEqual(self.main('text',p,'--text-lock','--text-audit','reviews/text.json'),0)
  report=K.Report();K.script_lock(p,report);self.assertEqual(report.errors,[])
  self.assertFalse(p.with_suffix('.listen-lock.json').exists());d=human(self.root,p)
  self.assertEqual(self.main('text',p,'--stamp','--listen-review','reviews/listen.json'),0)
  L.listen_lock(p,spoken,audio_sha256=d['audio']['sha256'])
  with self.assertRaises(ValueError):L.listen_lock(p,spoken,audio_sha256='0'*64)
 def test_text_edit_invalidates_both_locks(self):
  p=script(self.root);spoken=audit(self.root,p);L.text_lock(p,spoken,'reviews/text.json');human(self.root,p);L.listen_lock(p,spoken,'reviews/listen.json')
  p.write_text(p.read_text().replace('statutory','amended',1))
  with self.assertRaises(ValueError):L.text_lock(p,spoken)
  with self.assertRaises(ValueError):L.listen_lock(p,spoken)
 def test_same_producer_cannot_clear_text_audit(self):
  p=script(self.root);spoken=audit(self.root,p);d=json.loads((self.root/'reviews/text.json').read_text());d['reviewer_id']='producer';put(self.root,'reviews/text.json',d)
  with self.assertRaises(ValueError):L.text_lock(p,spoken,'reviews/text.json')
 def test_bare_listen_marker_does_not_pass(self):
  p=script(self.root);spoken=audit(self.root,p);L.text_lock(p,spoken,'reviews/text.json');p.write_text(p.read_text().replace('reviews/listen.json','3 fixes'))
  with self.assertRaises(ValueError):L.listen_lock(p,spoken,'3 fixes')
 def test_short_script_requires_independent_planning(self):
  p=script(self.root,True);r=K.Report();K.check_text(p,r);self.assertTrue(any('Total spoken words' in x for x in r.errors))
  spoken=P.spoken_fingerprint(P.read_script(p));d={'mode':'planned-short@1','planned_seconds':760,'result':'PASS','producer_id':'producer','reviewer_id':'independent','spoken_sha256':spoken,'script_content_sha256':L.content_sha(p)}
  for key in ('completeness','payoff','pacing'):d[key]={'result':'PASS','basis':'Synthetic documented planning review only'}
  put(self.root,'01_SCRIPT.short-plan.json',d);r=K.Report();K.check_text(p,r);self.assertEqual(r.errors,[])
  self.assertEqual(K.SCR['total_words_min'],2070)
 def test_short_plan_never_substitutes_for_actual_runtime(self):
  r=K.Report();K.check_runtime_window(760,{},r,root=self.root);self.assertTrue(r.errors)
 def test_short_review_cannot_claim_unsupported_pacing(self):
  p=script(self.root,True);put(self.root,'01_SCRIPT.short-plan.json',{'mode':'planned-short@1','planned_seconds':720,'spoken_sha256':P.spoken_fingerprint(P.read_script(p)),'script_content_sha256':L.content_sha(p),'result':'PASS','producer_id':'p','reviewer_id':'r','completeness':{},'payoff':{},'pacing':{}})
  with self.assertRaises(ValueError):L.short_plan(p,P.spoken_fingerprint(P.read_script(p)))

 def test_ai_listen_route_requires_plan_and_current_audio_report(self):
  p=script(self.root);audit(self.root,p);self.assertEqual(self.main('text',p,'--text-lock','--text-audit','reviews/text.json'),0)
  artifacts={}
  for name,raw in [('audio',AF.wav()),('review_report',b'Synthetic audio-model response, not a real review'),('synthesis_settings',b'{"synthetic":true}')]:
   q=put(self.root,'reviews/'+name,raw);artifacts[name]={'path':name,'sha256':digest(q)}
  d={'schema':'time-and-ledger.prelisten.v1','method':'AI-mediated audio review','script_sha256':digest(p),'scope':'full_script','coverage_complete':True,'human_listening_claimed':False,'reviewer':'synthetic independent model','audio_capable_tool':'synthetic fixture','model_id':'synthetic-model','english_result':'No genuine review performed; synthetic fixture only','owner_summary_fa':'آزمون مصنوعی، نه تأیید واقعی','findings':[],'review_round':'primary',**artifacts}
  for key in ('structural_checks_passed','factual_checks_passed','narrative_review_completed','actual_audio_reviewed','owner_acceptance'):d[key]=True
  put(self.root,'reviews/listen.json',d)
  self.assertNotEqual(self.main('text',p,'--stamp','--listen-review','reviews/listen.json'),0)
  put(self.root,'00_PLAN.md','## DECISIONS\nAI-mediated PRELISTEN\n')
  self.assertEqual(self.main('text',p,'--stamp','--listen-review','reviews/listen.json'),0)
  put(self.root,'reviews/review_report',b'changed model response')
  with self.assertRaises(ValueError):L.listen_lock(p,P.spoken_fingerprint(P.read_script(p)))

class Task2(AF.AudioFlow):
 def setUp(self):
  super().setUp();os.environ["PATH"]=ORIGINAL_PATH
 def svg_host(self):
  host=self.host() # existing valid diagnostic legacy fixture
  AC.atomic_json(host/'src/data/meta.json',{'production_guard_version':'1.0','fps':30,'run_key':self.cfg['run_key'],'production_profile':AR.SVG})
  AC.atomic_json(host/'src/data/production-profile.json',{'id':AR.SVG,'audio':{'mode':'unchanged-imported-master','identity':'src/data/master-audio-identity.json','offset_samples':0,'playback_rate':1}})
  self.cfg['diagnostic_host']=host.relative_to(self.root).as_posix();self.cfg['production_profile']=AR.SVG;self.write();return host
 def test_unsupported_profile_blocks_before_any_request(self):
  self.cfg['production_profile']='not-supported';self.write()
  with self.assertRaises(AC.Blocked):AW.make_plan(self.project(),self.audio)
 def test_svg_adapter_and_decoded_master_adoption(self):
  h=self.svg_host();self.run_import();notice=AR.install_diagnostic(self.project(),h)
  self.assertEqual((h/'src/AudioFlowDiagnosticNarration.tsx').read_bytes(),(R/'SYSTEM/assets/production/profiles/authored-svg/AudioFlowDiagnosticNarration.tsx').read_bytes())
  timing=AC.read_json(h/'src/data/timing.json');identity=AC.read_json(h/'src/data/master-audio-identity.json')
  self.assertEqual(timing['audio']['mode'],'imported');self.assertEqual(identity['decoded_samples'],80000);self.assertEqual(identity['origin'],'imported');self.assertEqual(identity['alignment_status'],'UNVERIFIED');self.assertEqual(identity['sha256'],digest(self.audio));self.assertFalse(notice['publish_ready'])
 def test_frozen_tts_origin_is_not_erased_by_adoption(self):
  identity=AR.decoded_identity(self.audio,self.cfg['run_key'],'master.wav','tts');self.assertEqual(identity['origin'],'tts');self.assertEqual(identity['decoded_samples']/identity['sample_rate'],10)
 def test_bad_svg_clock_blocks_planning(self):
  h=self.svg_host();d=AC.read_json(h/'src/data/production-profile.json');d['audio']['playback_rate']=1.1;AC.atomic_json(h/'src/data/production-profile.json',d)
  with self.assertRaises(AC.Blocked):AW.make_plan(self.project(),self.audio)

 def test_new_tts_master_adopts_imported_clock_without_erasing_origin(self):
  h=self.svg_host();pr,env,calls,send,plan,audio=self.cloud(True)
  result=AW.run(pr,audio,env,plan['consent_sha256'],send)
  self.assertEqual(len(calls),1);timing=AC.read_json(self.root/result['proposal']/'timing.proposed.json');self.assertEqual(timing['audio']['mode'],'imported');self.assertEqual(timing['audio']['origin'],'tts')
  AR.install_diagnostic(self.project(),h);identity=AC.read_json(h/'src/data/master-audio-identity.json');self.assertEqual(identity['origin'],'tts');self.assertEqual(identity['sha256'],AC.read_json(self.root/'.audioflow/audio-lock.json')['audio_sha256']);self.assertEqual(identity['alignment_status'],'UNVERIFIED')

class Task3andResearch(Temp):
 def setUp(self):super().setUp();self.signing();self.state,self.checkpoint,self.head=self.ledger()
 def fixture(self):
  f=RF.fixture();f['decision']['cumulative_api_calls']=108;f['decision']['cumulative_budget_reference']=self.head
  files=RF.payload(f);v=f['names']['validation']
  files['REGISTRY_ROW.json']=W.js(O.registry_row(f['key'],f['decision'],B.digest(files[f['names']['brief']]),B.digest(files[f['names']['decision']])))
  self.manifest(files);return f,files
 def manifest(self,files):
  raw=files['HANDOFF_README.md'].decode();raw='\n'.join(line for line in raw.splitlines() if not (line.startswith('|') and len(line.split('|'))==6 and line.split('|')[1].strip() in files))+'\n'
  raw+=''.join('| '+name+' | test | pack | '+('self' if name=='HANDOFF_README.md' else B.digest(data))+' |\n' for name,data in files.items());files['HANDOFF_README.md']=raw.encode()
 def test_signed_numeric_state_and_pack_pass(self):
  f,files=self.fixture();result=B.inspect_payload(files);self.assertEqual(result['run_key'],f['key'])
 def test_state_counter_strings_and_decreases_block(self):
  d=json.loads(self.state.read_text());d['cumulative_api_calls']='108';self.state.write_bytes(A.canonical(d)+b'\n')
  with self.assertRaises(ValueError):O.validate(self.state,self.checkpoint)
 def test_state_head_prevents_reset_or_truncation(self):
  d=json.loads(self.state.read_text());d['cumulative_api_calls']=d['api_calls_delta']=0;self.state.write_bytes(A.canonical(d)+b'\n')
  with self.assertRaises(ValueError):O.validate(self.state,self.checkpoint)
 def test_older_authentic_head_cannot_rollback_current_budget(self):
  current=self.checkpoint.read_bytes()
  event={'seq':1,'previous_sha256':'0'*64,'kind':'migration','data':{},'api_calls_delta':7,'cumulative_api_calls':7}
  self.state.write_bytes(A.canonical(event)+b'\n');old=self.sign({'schema':'ledger.owner-state-head.v1','head_sha256':hashlib.sha256(A.canonical(event)).hexdigest(),'events':1,'cumulative_api_calls':7});put(self.checkpoint.parent,self.checkpoint.name,old)
  with self.assertRaisesRegex(ValueError,'stale'):O.validate(self.state,self.checkpoint)
 def test_decision_nonempty_string_not_numeric_budget(self):
  f=RF.fixture();f['decision']['cumulative_api_calls']='108'
  with self.assertRaises(ValueError):B.validate_decision(f['decision'])
 def test_registry_row_missing_blocks(self):
  f,files=self.fixture();del files['REGISTRY_ROW.json'];self.manifest(files)
  with self.assertRaises(ValueError):B.inspect_payload(files)
 def test_pack_command_emits_registry_row(self):
  f,files=self.fixture();del files['REGISTRY_ROW.json'];self.manifest(files)
  for n,b in files.items():put(self.root,n,b)
  dest=self.base/'episode.zip';B.build_episode_pack(self.root,dest)
  self.assertEqual(B.inspect_pack(dest)['run_key'],f['key']);self.assertIn('REGISTRY_ROW.json',zipfile.ZipFile(dest).namelist())
 def test_topic_check_pair_hash_bound_to_decision(self):
  f,files=self.fixture();pair={'evidence/topic_check/topic_check.csv':b'topic,verdict\nsynthetic,limited\n','evidence/topic_check/manifest.json':b'{"fixture":true}'}
  files.update(pair);f['decision']['selection']['topic_check_evidence']={n:B.digest(b) for n,b in pair.items()}
  files[f['names']['decision']]=(f"Run Key: {f['key']}\n\n## TOPIC DECISION\n```json\n"+json.dumps(f['decision'])+'\n```\n').encode()
  files['REGISTRY_ROW.json']=W.js(O.registry_row(f['key'],f['decision'],B.digest(files[f['names']['brief']]),B.digest(files[f['names']['decision']])));self.manifest(files)
  B.inspect_payload(files)
  files['evidence/topic_check/topic_check.csv']+=b'changed';self.manifest(files)
  with self.assertRaises(ValueError):B.inspect_payload(files)
 def test_zero_coverage_competitor_claims_block(self):
  f,files=self.fixture();v=f['names']['validation'];files[v]=files[v].replace(b'Audited competitor videos: 1',b'Audited competitor videos: 0').replace(b'Transcript coverage: 1/1',b'Transcript coverage: 0/0')
  files[f['names']['brief']]+=b'\nCompetitor videos omitted this claim.\n';self.manifest(files)
  with self.assertRaisesRegex(ValueError,'Competitor'):B.inspect_payload(files)
 def test_audited_count_must_match_denominator(self):
  f,files=self.fixture();v=f['names']['validation'];files[v]=files[v].replace(b'Audited competitor videos: 1',b'Audited competitor videos: 2');self.manifest(files)
  with self.assertRaisesRegex(ValueError,'Audited'):B.inspect_payload(files)
 def test_export_registry_removed_and_current_state_partitioned(self):
  m=json.loads((R/'SYSTEM/modules.json').read_text());self.assertFalse(any(Path(x['source']).name in ('QUERY_REGISTRY.csv','EPISODE_REGISTRY.csv') for x in m['files']))
  state=(R/'PROJECT_MEMORY/CURRENT_STATE.md').read_text();current=state.split('## History')[0];self.assertIn('Binding Current Values',current);self.assertIn('E6',current);self.assertIn('LTCM remains DEFER',current);self.assertNotIn('E4 remains unselected',current)

class Task4(Temp):
 def setUp(self):super().setUp();self.pub=self.signing();self.c=W.init(self.root,'host','02_STORYBOARD.md','RUN-test',[],channel_contract=False);put(self.root,'02_STORYBOARD.md','fixture');put(self.root,'reviews/note.md','Synthetic owner decision record');put(self.root,'host/out/final.mp4',b'synthetic video identity not real media')
 def owner_proof(self,scope,media=None):
  inventory=W.snapshot(self.root,self.c)['sha256'];record=digest(self.root/'reviews/note.md');target=digest(self.root/media) if media else record
  if scope=='final-render-consent':target=inventory
  proof=self.sign({'schema':'ledger.owner-authorization.v1','scope':scope,'run_key':self.c['run_key'],'artifact_sha256':target,'record_sha256':record,'source_inventory_sha256':inventory});put(self.root,'reviews/note.md.owner.json',proof)
 def test_all_owner_scopes_block_without_secret_signature(self):
  for scope in ('preview-acceptance','final-acceptance','final-render-consent','publication-consent'):
   with self.subTest(scope=scope),self.assertRaises((OSError,ValueError)):W.record(self.root,'reviews/note.md','user',scope,'host/out/final.mp4')
 def test_valid_owner_record_and_tampered_media(self):
  self.owner_proof('final-acceptance','host/out/final.mp4');W.record(self.root,'reviews/note.md','user','final-acceptance','host/out/final.mp4')
  r=W.review_records(self.root,W.snapshot(self.root,self.c)['sha256'])[0];self.assertEqual(r['authenticity'],'OWNER_SIGNATURE_VERIFIED');self.assertTrue(r['record_integrity'])
  put(self.root,'host/out/final.mp4',b'other bytes');self.assertFalse(W.review_records(self.root,W.snapshot(self.root,self.c)['sha256'])[0]['media_integrity'])
 def test_signed_consent_cannot_replay_different_scope(self):
  self.owner_proof('final-render-consent')
  with self.assertRaises(ValueError):W.record(self.root,'reviews/note.md','user','publication-consent','host/out/final.mp4')
 def test_signature_cannot_replay_different_artifact(self):
  self.owner_proof('final-acceptance','host/out/final.mp4');put(self.root,'host/out/final.mp4',b'new')
  with self.assertRaises(ValueError):W.record(self.root,'reviews/note.md','user','final-acceptance','host/out/final.mp4')
 def test_forged_saved_user_record_does_not_get_authenticated(self):
  W.record(self.root,'reviews/note.md','AI1','source-review');p=next((self.root/'.ledger/reviews').glob('*.json'));d=json.loads(p.read_text());d.update(role='user',scope='final-acceptance');p.write_bytes(W.js(d))
  r=W.review_records(self.root,W.snapshot(self.root,self.c)['sha256'])[0];self.assertFalse(r['record_integrity']);self.assertNotEqual(r['authenticity'],'OWNER_SIGNATURE_VERIFIED')
 def test_caller_path_cannot_substitute_signature_verifier(self):
  expected={'schema':'test-owner-proof','scope':'test','artifact_sha256':'a'*64};proof=self.sign(expected);proof['signature']=base64.b64encode(b'x'*64).decode()
  fake=put(self.base,'bin/openssl','#!/bin/sh\nexit 0\n');fake.chmod(0o755)
  with patch.dict(os.environ,{'PATH':str(fake.parent),'OPENSSL_CONF':'attacker.conf'}),self.assertRaises(ValueError):A.verify_owner(proof,expected,self.root)
 def test_caller_environment_cannot_replace_trust_anchor(self):
  with patch.dict(os.environ,{'LEDGER_OWNER_PUBLIC_KEY':str(self.pub)}),patch.object(A,'protected_file',side_effect=ValueError('test: owner provisioning absent')):
   # Remove the fixture trust bootstrap for this one call: invoke actual resolver.
   with self.assertRaises(ValueError):A.protected_file(A.TRUST_ROOT/'owner-public.pem')
  self.assertNotIn("os.environ.get('LEDGER_OWNER_PUBLIC_KEY')",(S/'artifact_security.py').read_text())
 def test_no_agent_yes_waiver_route(self):
  raw=(R/'SYSTEM/runtime/research/TOOLS/youtube-content-audit-collector-v1.3.1/src/cli.ts').read_text();branch=raw.split('.command("waive-transcripts")')[1].split('.action',1)[0];self.assertNotIn('--yes',branch)

class Task4ReviewBinding(Temp):
 def setUp(self):
  super().setUp();import test_channel_contract as CT
  self.fixture=CT.ChannelTests('runTest');self.fixture.setUp();self.addCleanup(self.fixture.tearDown);f=self.fixture
  f.project['inputs'].append('01_SCRIPT.md');f.project['authoritative']={'script':{'file':'01_SCRIPT.md','sha256':digest(f.root/'01_SCRIPT.md')},'master_audio':{'file':'04_REMOTION_EPISODE/public/audio/master.wav','sha256':digest(f.root/'04_REMOTION_EPISODE/public/audio/master.wav')}}
  f.put('PROJECT.json',f.project);f.put('04_REMOTION_EPISODE/src/data/timing.json',{'audio':{'file':'audio/master.wav','sha256':f.project['authoritative']['master_audio']['sha256']}})
 def test_current_authoritative_script_and_audio_pass(self):
  f=self.fixture;f.audio_ready();self.assertEqual(f.result('before-audio')['errors'],[])
 def test_superseded_script_same_basename_does_not_pass(self):
  f=self.fixture;f.audio_ready();f.put('old/01_SCRIPT.md','old reviewed source');name='script_source_review';p=f.root/('reviews/'+name+'.json');d=json.loads(p.read_text());d['inputs']=[{'file':'old/01_SCRIPT.md','sha256':digest(f.root/'old/01_SCRIPT.md')}];f.put('reviews/'+name+'.json',d);f.brief['evidence'][name]['sha256']=digest(p)
  self.assertTrue(any('authoritative' in x for x in f.result('before-audio')['errors']))
 def test_unconsumed_audio_does_not_satisfy_narration_review(self):
  f=self.fixture;f.preview_ready();name='narration_content_review';p=f.root/('reviews/'+name+'.json');d=json.loads(p.read_text());q=f.put('unused/master.wav',b'not consumed');d['inputs']=[{'file':'unused/master.wav','sha256':digest(q)}];f.put('reviews/'+name+'.json',d);f.brief['evidence'][name]['sha256']=digest(p)
  self.assertTrue(any('consumed locked master' in x for x in f.result('before-preview')['errors']))
 def test_complete_visual_set_passes_but_partial_or_changed_set_blocks(self):
  f=self.fixture;f.preview_ready();name='risky_visual_review';p=f.root/('reviews/'+name+'.json');d=json.loads(p.read_text())
  with patch.object(W,'guard_dir',return_value=R/'SYSTEM/runtime/production'):
   # Updated common fixture starts complete; deliberately remove one real binding.
   self.assertEqual(f.result('before-preview')['errors'],[])
   d['inputs']=d['inputs'][:-1];f.put('reviews/'+name+'.json',d);f.brief['evidence'][name]['sha256']=digest(p)
   self.assertTrue(any('complete current consequential' in x for x in f.result('before-preview')['errors']))
   d['covered_input_hashes']={f.project['host']+'/'+n:h for n,h in W.presentation_files(f.root/f.project['host']).items()};d['covered_input_hashes']['02_STORYBOARD.md']=digest(f.root/'02_STORYBOARD.md')
   d['inputs']=[{'file':n,'sha256':h} for n,h in d['covered_input_hashes'].items()];f.put('reviews/'+name+'.json',d);f.brief['evidence'][name]['sha256']=digest(p)
   self.assertEqual(f.result('before-preview')['errors'],[])
   f.put('04_REMOTION_EPISODE/src/new-visual.ts','export const changed=1;')
   self.assertTrue(any('complete current consequential' in x for x in f.result('before-preview')['errors']))

class Task5(Temp):
 def test_success_records_group_and_releases_only_quiet_group(self):
  lock=put(self.root,'out/.render.lock',{'execution_id':'a'*32,'guard_pid':os.getpid(),'state':'ACQUIRED'})
  with patch('sys.stdout',new_callable=io.StringIO),patch('sys.stderr',new_callable=io.StringIO):d=G.run_render_child([sys.executable,'-c','print("done")'],self.root)
  state=json.loads(lock.read_text());self.assertEqual(state['state'],'CHILD_EXITED');self.assertEqual(state['pgid'],d['process']['pid']);self.assertTrue(G.group_quiet(state['pgid']))
 def test_interrupt_retains_lock_until_real_group_exits(self):
  lock=put(self.root,'out/.render.lock',{'execution_id':'b'*32,'guard_pid':os.getpid(),'state':'ACQUIRED'})
  process_type=subprocess.Popen;original=process_type.wait;thread_type=G.threading.Thread
  first=True;processes=[];readers=[]
  def capture(*a,**k):
   p=process_type(*a,**k);processes.append(p);return p
  def reader(*a,**k):
   t=thread_type(*a,**k);readers.append(t);return t
  def interrupted(p,*a,**k):
   nonlocal first
   if first:first=False;raise KeyboardInterrupt()
   return original(p,*a,**k)
  try:
   with patch.object(process_type,'wait',interrupted),patch.object(subprocess,'Popen',side_effect=capture),patch.object(G.threading,'Thread',side_effect=reader),self.assertRaises(KeyboardInterrupt):G.run_render_child([sys.executable,'-c','import time;time.sleep(.5)'],self.root)
   state=json.loads(lock.read_text());self.assertEqual(state['state'],'INTERRUPTED/UNKNOWN')
   with self.assertRaises(ValueError):G.recover_lock(self.root)
   processes[0].wait(timeout=5)
   for t in readers:t.join(timeout=5);self.assertFalse(t.is_alive())
   self.assertEqual(processes[0].returncode,0)
   # Even a quiet child does not authorize unlocking this still-live guard.
   from SYSTEM.tests.regression_fixtures import synthetic_recovery_authorization
   launch=json.loads((self.root/('out/render-launch/'+'b'*32+'.json')).read_text())
   with synthetic_recovery_authorization(self.root,launch) as proof,self.assertRaisesRegex(ValueError,'Guard process still exists'):G.recover_lock(self.root,proof)
   self.assertTrue(lock.exists())
  finally:
   for p in processes:
    if p.poll() is None:
     # Explicit cleanup of the disposable test process, never production cancellation.
     os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=5)
   for t in readers:t.join(timeout=5)
   for p in processes:
    p.stdout.close();p.stderr.close()
 def test_unknown_launch_identity_does_not_unlock(self):
  put(self.root,'out/.render.lock',{'execution_id':'c'*32,'guard_pid':999999999,'state':'LAUNCHING'})
  with self.assertRaises(ValueError):G.recover_lock(self.root)
  self.assertTrue((self.root/'out/.render.lock').exists())

class Task6and7(Temp):
 def host(self):
  put(self.root,'src/index.ts','export const x=1;');put(self.root,'package.json',{});put(self.root,'src/data/motion-plan.json',{'windows':{},'status':'DRAFT'})
  return self.root
 def projection(self):return I.inventory(self.root,W.host_files(self.root),R/'SYSTEM/runtime/production/tools/check_presentation_imports.cjs')
 def test_only_approval_metadata_is_ignored(self):
  self.host();before=self.projection();put(self.root,'src/data/motion-plan.json',{'windows':{},'status':'DRAFT','sample_approval':{'status':'APPROVED'}});self.assertEqual(before,self.projection())
  put(self.root,'src/data/motion-plan.json',{'windows':{'changed':{}},'status':'DRAFT'});self.assertNotEqual(before,self.projection())
 def test_status_is_not_silently_excluded(self):
  self.host();before=self.projection();put(self.root,'src/data/motion-plan.json',{'windows':{},'status':'NEW'});self.assertNotEqual(before,self.projection())
 def test_executable_approval_access_is_blocked(self):
  self.host();put(self.root,'src/index.ts',"import plan from './data/motion-plan.json'; export const x=plan.sample_approval;")
  with self.assertRaises(ValueError):self.projection()
 def test_whole_object_projection_escape_is_blocked(self):
  self.host();put(self.root,'src/index.ts',"import plan from './data/motion-plan.json'; export const x=JSON.stringify(plan);")
  with self.assertRaises(ValueError):self.projection()
 def test_pending_policy_does_not_invalidate_preview_identity(self):
  self.host();before=self.projection();put(self.root,'render-policy.json',{'mode':Q.MODE,'record_file':'out/policy.json'});self.assertEqual(before,self.projection());self.assertEqual(Q.diagnostic_selection(self.root)['status'],'PENDING_REVIEW')
  with self.assertRaises(ValueError):Q.validate(self.root)
 def test_importing_policy_is_not_exempt(self):
  self.host();put(self.root,'render-policy.json',{'mode':Q.MODE,'record_file':'out/policy.json'});put(self.root,'src/index.ts',"import p from '../render-policy.json';export const x=p;")
  with self.assertRaises(ValueError):self.projection()
 def test_brief_sources_are_bounded_and_profile_scoped(self):
  d=json.loads((R/'../docs/archive/TOOLCHAIN-RULES/task-briefs.json').read_text());self.assertEqual(set(d),{'research','script','audio','render','review'})
  for b in d.values():self.assertLess(len(json.dumps(b)),6500);self.assertTrue(b['precedence'])
  text=(R/'../docs/archive/TOOLCHAIN-RULES/reference/shared/skills/cinematic-motion/SKILL.md').read_text();self.assertIn('legacy-cinema@1 ONLY',text)
 def test_module_acceptance_is_per_file_and_requires_signature(self):
  self.signing();p=put(self.root,'gate.py','x=1\n');entry={'source_files':{'SYSTEM/gate.py':digest(p)},'runtime_files':{'gate.py':digest(p)}};entry['sha256']=hashlib.sha256(A.canonical({'source_files':entry['source_files'],'runtime_files':entry['runtime_files']})).hexdigest();manifest={'modules':{'production':entry},'_runtime_root':str(self.root)}
  folder=self.base/'acceptance';folder.mkdir();env=patch.dict(os.environ,{'LEDGER_MODULE_ACCEPTANCE':str(folder)});env.start();self.addCleanup(env.stop)
  self.assertFalse(M.report(manifest,self.root)[0]['accepted'])
  proof=self.sign({'schema':'ledger.module-acceptance.v1','scope':'production-module-acceptance','module':'production','module_sha256':entry['sha256']});put(folder,'accept-production-'+entry['sha256']+'.json',proof);self.assertTrue(M.report(manifest,self.root)[0]['accepted'])
  put(self.root,'README.md','Doc-only revision');self.assertTrue(M.report(manifest,self.root)[0]['accepted'])
  put(self.root,'gate.py','x=2\n');self.assertFalse(M.report(manifest,self.root)[0]['accepted'])
 def test_stock_timing_helper_does_not_consume_gate_policy(self):
  self.host();put(self.root,'package.json',{'dependencies':{'remotion':'4.0.0'}})
  helper=(R/'SYSTEM/runtime/production/EPISODE_SKELETON/src/lib/timing.ts').read_text()
  self.assertNotIn('import renderPolicy',helper)
  put(self.root,'src/lib/timing.ts',helper);put(self.root,'src/index.ts',"export {resolveTiming} from './lib/timing';")
  for name in ('timing.json','timing.estimated.json'):put(self.root,'src/data/'+name,{})
  before=self.projection()
  put(self.root,'render-policy.json',{'mode':Q.MODE,'record_file':'out/review.json'})
  self.assertEqual(before,self.projection())
  with self.assertRaises(ValueError):Q.validate(self.root)
 def test_module_manifest_cannot_drop_signed_runtime_hashes(self):
  self.signing();p=put(self.root,'gate.py','x=1\n');entry={'source_files':{'SYSTEM/gate.py':digest(p)},'runtime_files':{'gate.py':digest(p)}};entry['sha256']=hashlib.sha256(A.canonical(entry)).hexdigest()
  folder=self.base/'acceptance';folder.mkdir();proof=self.sign({'schema':'ledger.module-acceptance.v1','scope':'production-module-acceptance','module':'production','module_sha256':entry['sha256']});put(folder,'accept-production-'+entry['sha256']+'.json',proof)
  with patch.dict(os.environ,{'LEDGER_MODULE_ACCEPTANCE':str(folder)}):
   self.assertTrue(M.report({'modules':{'production':entry},'_runtime_root':str(self.root)},self.root)[0]['accepted'])
   entry['runtime_files']={}
   self.assertFalse(M.report({'modules':{'production':entry},'_runtime_root':str(self.root)},self.root)[0]['accepted'])
 def test_only_exact_retired_registry_bytes_may_be_removed(self):
  from SYSTEM.manager import checked_retirements
  m=json.loads((R/'SYSTEM/modules.json').read_text());state=dict(m['retired_exports'])
  self.assertEqual(set(checked_retirements(m,state,{})),set(state))
  state[next(iter(state))]='a'*64
  with self.assertRaises(ValueError):checked_retirements(m,state,{})
  with self.assertRaises(ValueError):checked_retirements(m,{'unrelated/file':'a'*64},{})
 def test_packet_evidence_closure_includes_active_out_files(self):
  c=W.init(self.root,'host','02_STORYBOARD.md','RUN-test',[],channel_contract=False);put(self.root,'02_STORYBOARD.md','fixture')
  sample=put(self.root,'host/out/sample.mp4',b'synthetic media');alignment=put(self.root,'host/out/alignment.json',{'status':'SYNTHETIC'})
  put(self.root,'host/src/data/meta.json',{'run_key':'RUN-test'});put(self.root,'host/src/data/timing.json',{})
  put(self.root,'host/src/data/motion-plan.json',{'windows':{},'production_readiness':{'alignment':{'file':'out/alignment.json','sha256':digest(alignment)}},'sample_approval':{'sample_file':'out/sample.mp4','sample_sha256':digest(sample)}})
  with patch.object(W,'guard_dir',return_value=None):W.packet(self.root,self.base/'portable.zip')
  names=zipfile.ZipFile(self.base/'portable.zip').namelist();self.assertIn('PROJECT/host/out/alignment.json',names);self.assertIn('PROJECT/host/out/sample.mp4',names)
  with zipfile.ZipFile(self.base/'portable.zip') as z:self.assertTrue(json.loads(z.read('REVIEW/CONTINUATION.json'))['continuation_complete'])
 def test_packet_conflicting_duplicate_evidence_hash_blocks(self):
  W.init(self.root,'host','02_STORYBOARD.md','RUN-test',[],channel_contract=False);put(self.root,'02_STORYBOARD.md','fixture')
  evidence=put(self.root,'host/out/evidence.json',{'status':'SYNTHETIC'})
  put(self.root,'host/src/data/meta.json',{'run_key':'RUN-test'});put(self.root,'host/src/data/timing.json',{})
  put(self.root,'host/src/data/motion-plan.json',{'production_readiness':{'alignment':{'file':'out/evidence.json','sha256':digest(evidence)}},'sample_approval':{'sample_file':'out/evidence.json','sample_sha256':'0'*64}})
  with patch.object(W,'guard_dir',return_value=None),self.assertRaises(ValueError):W.packet(self.root,self.base/'conflicting.zip')
 def test_packet_missing_active_evidence_blocks(self):
  W.init(self.root,'host','02_STORYBOARD.md','RUN-test',[],channel_contract=False);put(self.root,'02_STORYBOARD.md','fixture');put(self.root,'host/src/data/meta.json',{});put(self.root,'host/src/data/timing.json',{});put(self.root,'host/src/data/motion-plan.json',{'windows':{},'production_readiness':{'alignment':{'file':'out/missing.json','sha256':'0'*64}}})
  with patch.object(W,'guard_dir',return_value=None),self.assertRaises(ValueError):W.packet(self.root,self.base/'bad.zip')

if __name__=='__main__':unittest.main()
