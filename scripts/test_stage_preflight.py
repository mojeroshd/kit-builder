#!/usr/bin/env python3
"""Offline regressions: gate routing, preflight traps and immutable plan binding."""
import contextlib, copy, hashlib, io, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'TOOLCHAIN/SYSTEM/scripts/python'),str(ROOT/'TOOLCHAIN/tests')]
import stage_preflight as P, prepare_authored_draft as B, front_test_runner as F
import front_common as C, front_text as T, front_safety as S, adaptive_duration as D, script_locks as L
import test_front_milestone2 as M

class Preflight(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'project';self.root.mkdir();(self.root/'FRONT').mkdir();(self.root/'PROJECT.json').write_bytes(C.encode({'authorization_origin':{'project_id':'fixture'},'run_key':'fixture'}))
 def plan(self):
  x={'schema':'timeledger.comments-plan.v2','project_id':'fixture','output':'research/output','retries':0};x['consent_sha256']=C.sha(C.encode(x));(self.root/'FRONT/COMMENTS_PLAN.json').write_bytes(C.encode(x));return x
 def test_routing_includes_all_recent_lessons(self):
  self.assertEqual(set(range(304,327)) | {364, 365, 366},set().union(*(set(v) for v in P.LESSONS.values())))
  for gate in range(1,6):
   r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stage_preflight.py'),'--gate',str(gate)],capture_output=True,text=True,timeout=1)
   self.assertEqual(r.returncode,0,r.stderr);self.assertIn('nor intercepts',r.stdout)
 def test_stations_are_the_primary_spelling(self):
  # Batch 4: --station names the production-line stations;
  # --gate remains a legacy alias for old records only.
  for station in P.STATIONS:
   r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stage_preflight.py'),'--station',station],capture_output=True,text=True,timeout=5)
   self.assertEqual(r.returncode,0,r.stderr)
   self.assertIn('Station '+station,r.stdout)
  self.assertEqual(P.resolve_station(type('A',(),{'station':'render'})()),'full_render')
  self.assertEqual(P.resolve_station(type('A',(),{'gate':4})()),'scene_sample')
  for flags in (['--station','text_lock','--gate','2'],['--station','bogus'],[]):
   r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stage_preflight.py'),*flags],capture_output=True,text=True)
   self.assertEqual(r.returncode,2,(flags,r.stdout,r.stderr))
 def test_future_lessons_route_to_relevant_or_all_gates(self):
  self.assertEqual(P.future_routes({'stage':'main-agent'}),set(range(1,6)))
  self.assertEqual(P.future_routes({'stage':'main-agent,script'}),set(range(1,6)))
  self.assertEqual(P.future_routes({'stage':'advisor'}),set(range(1,6)))
  self.assertEqual(P.future_routes({'stage':'research,transcript'}),{1})
  self.assertEqual(P.future_routes({'stage':'studio,graphics'}),{4})
  self.assertEqual(P.future_routes({'stage':'phase1,mystery'}),set(range(1,6)))
  self.assertEqual(P.future_routes({'stage':'research,restore'}),set(range(1,6)))
  source=P.JOURNAL.read_text();fake=Path(self.tmp.name)/'journal.jsonl'
  row={'id':'L327','stage':'mystery','symptom':'synthetic new problem','tested_remedy':'synthetic new remedy'}
  fake.write_text(source+json.dumps(row)+'\n')
  args=type('A',(),{'gate':5,'check_tests':False,'project':None,'confirm_plan':None,'release_target':None,'run_key':None,'project_id':None,'review_ready':False})()
  output=io.StringIO()
  with patch.object(P,'JOURNAL',fake),contextlib.redirect_stdout(output):P.run(args)
  self.assertIn('L327: synthetic new problem Remedy: synthetic new remedy',output.getvalue())
 def test_nested_plan_confirm_is_distinct_from_outer_file_hash(self):
  x=self.plan();path=self.root/'FRONT/COMMENTS_PLAN.json';outer=hashlib.sha256(path.read_bytes()).hexdigest()
  with contextlib.redirect_stdout(io.StringIO()):
   P.check_comment(self.root,x['consent_sha256'])
   with self.assertRaisesRegex(ValueError,'Wrong --confirm-plan'):P.check_comment(self.root,outer)
 def test_tamper_prior_attempt_and_existing_output_block(self):
  x=self.plan(); path=self.root/'FRONT/COMMENTS_PLAN.json'; bad=dict(x,retries=1);path.write_bytes(C.encode(bad))
  with self.assertRaisesRegex(ValueError,'changed comments plan'):P.check_comment(self.root,x['consent_sha256'])
  path.write_bytes(C.encode(x)); (self.root/'FRONT/COMMENT_ATTEMPTS.json').write_bytes(C.encode({'attempts':[{'plan_sha256':x['consent_sha256']}]}))
  with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'already attempted'):P.check_comment(self.root,x['consent_sha256'])
  (self.root/'FRONT/COMMENT_ATTEMPTS.json').unlink(); (self.root/'research/output').mkdir(parents=True)
  with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'output already exists'):P.check_comment(self.root,x['consent_sha256'])
 def test_target_identity_and_bad_environment_fail_closed(self):
  for flags in (['--gate','1','--project',str(self.root),'--run-key','other'],['--gate','4','--release-target','abc123'],['--gate','1','--confirm-plan','a'*64]):
   r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stage_preflight.py'),*flags],capture_output=True,text=True);self.assertEqual(r.returncode,2,(flags,r.stdout,r.stderr))
  with patch.dict(os.environ,{'PYTHONUSERBASE':str(self.root/'absent')}),self.assertRaisesRegex(ValueError,'directory missing'):
   P.run(type('A',(),{'gate':1,'check_tests':False,'project':None,'confirm_plan':None,'release_target':None,'run_key':None,'project_id':None,'review_ready':False})())
 def test_untracked_failure_log_blocks_with_safe_remedy(self):
  repo=Path(self.tmp.name)/'repo';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
  log=repo/'FRONT_FAILURES.jsonl';log.write_text('preserve evidence')
  with patch.object(P,'ROOT',repo),self.assertRaisesRegex(ValueError,'FRONT_FAILURES.jsonl.*move.*outside.*test_rules_docs'):
   P.check_test_environment(False)
  self.assertEqual(log.read_text(),'preserve evidence')
  subprocess.run(['git','-C',str(repo),'add','FRONT_FAILURES.jsonl'],check=True)
  with patch.object(P,'ROOT',repo):P.check_test_environment(False)
 def test_missing_and_broken_test_dependencies_fail_closed(self):
  repo=Path(self.tmp.name)/'repo';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
  with patch.object(P,'ROOT',repo),patch.object(P.subprocess,'run',return_value=subprocess.CompletedProcess([],1,'','missing pytest')):
   with self.assertRaisesRegex(ValueError,'Test dependencies missing'):P.check_test_environment(True)
  (repo/'test-deps').symlink_to(repo/'absent',target_is_directory=True)
  with patch.object(P,'ROOT',repo),self.assertRaisesRegex(ValueError,'broken test-deps'):
   P.check_test_environment(True)
 def test_runner_probe_really_blocks_missing_isolated_packages(self):
  repo=Path(self.tmp.name)/'isolated';repo.mkdir();(repo/'TOOLCHAIN').mkdir();(repo/'test-deps').mkdir()
  wrapper=repo/'python-no-site';wrapper.write_text('#!/bin/sh\nexec "'+sys.executable+'" -S "$@"\n');wrapper.chmod(0o755)
  with patch.object(P,'ROOT',repo),patch.object(P.sys,'executable',str(wrapper)),self.assertRaisesRegex(ValueError,'Test dependencies missing'):
   P.check_test_environment(True)
 def test_runner_probe_uses_clean_subprocess_path(self):
  repo=Path(self.tmp.name)/'repo';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
  deps=repo/'test-deps';deps.mkdir();calls=[]
  def fake(cmd,**kwargs):
   calls.append((cmd,kwargs));return subprocess.CompletedProcess(cmd,0,'OK','')
  scratch=Path(self.tmp.name)/'probe-scratch';scratch.mkdir()
  with patch.object(P,'ROOT',repo),patch.dict(os.environ,{'PYTHONPATH':'inherited-marker','PYTHONUSERBASE':'/outside','XDG_CACHE_HOME':'/outside','SAMPLE_API_KEY':'secret'}),patch.object(P.tempfile,'TemporaryDirectory',return_value=contextlib.nullcontext(str(scratch))),patch.object(P.subprocess,'run',side_effect=fake),contextlib.redirect_stdout(io.StringIO()):
   P.check_test_environment(True)
   expected=F.child_test_environment(repo/'TOOLCHAIN',scratch)
  env=calls[-1][1]['env'];self.assertEqual(env,expected);self.assertIn(str(deps),env['PYTHONPATH']);self.assertNotIn('inherited-marker',env['PYTHONPATH']);self.assertNotIn('SAMPLE_API_KEY',env);self.assertIn('pytest',calls[-1][0][-1])
 def test_preflight_and_runner_share_isolated_child_environment(self):
  self.assertIs(P.child_test_environment,F.child_test_environment)
  scratch=Path(self.tmp.name)/'child';scratch.mkdir()
  parent={'PATH':os.environ.get('PATH',''),'PYTHONPATH':'poison','PYTHONUSERBASE':'/outside','XDG_CACHE_HOME':'/outside','YOUTUBE_COOKIE':'secret','SERVICE_API_KEY':'secret','SERVICE_ACCESS_TOKEN':'secret','GH_TOKEN':'secret','SERVICE_PASSWORD':'secret'}
  env=P.child_test_environment(ROOT/'TOOLCHAIN',scratch,parent)
  self.assertEqual(env,F.child_test_environment(ROOT/'TOOLCHAIN',scratch,parent))
  self.assertNotIn('poison',env['PYTHONPATH']);self.assertNotIn('SERVICE_API_KEY',env);self.assertNotIn('SERVICE_ACCESS_TOKEN',env);self.assertNotIn('YOUTUBE_COOKIE',env);self.assertNotIn('GH_TOKEN',env);self.assertNotIn('SERVICE_PASSWORD',env)
  self.assertTrue(Path(env['PYTHONUSERBASE']).is_relative_to(scratch));self.assertTrue(Path(env['XDG_CACHE_HOME']).is_relative_to(scratch))
  self.assertTrue(Path(env['TMPDIR']).is_relative_to(scratch));self.assertTrue(Path(env['TMPDIR']).is_dir())
  probe=subprocess.run([sys.executable,'-B','-c',"import socket; socket.create_connection(('example.com',80))"],env=env,capture_output=True,text=True,timeout=5)
  self.assertNotEqual(probe.returncode,0);self.assertIn('forbid network',probe.stderr)
 def test_symlink_project_refused(self):
  link=self.root.parent/'link';link.symlink_to(self.root,target_is_directory=True)
  r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/stage_preflight.py'),'--gate','1','--project',str(link)],capture_output=True,text=True);self.assertEqual(r.returncode,2)
 def packet_args(self,**kw):
  base={'gate':2,'check_tests':False,'project':None,'confirm_plan':None,'release_target':None,'run_key':None,'project_id':None,'review_ready':True,'packet':None}
  base.update(kw);return type('A',(),base)()
 def make_packet(self,name='packet',bind=True,waiver=False):
  pkt=Path(self.tmp.name)/name;(pkt/'transcripts').mkdir(parents=True)
  f=pkt/'transcripts'/'abc123.en.srt';f.write_text('1\n00:00:00,000 --> 00:00:01,000\nhello\n')
  if waiver:(pkt/'comparison-waiver.md').write_text('Comparison waived by owner decision dated 2026-11-19.')
  elif bind:(pkt/'comparison.md').write_text('Comparison record. Transcript abc123 SHA-256 '+hashlib.sha256(f.read_bytes()).hexdigest())
  else:(pkt/'comparison.md').write_text('Comparison record without any transcript binding.')
  return pkt
 def test_packet_review_ready_passes_with_bound_comparison_or_waiver(self):
  with contextlib.redirect_stdout(io.StringIO()):
   P.run(self.packet_args(packet=str(self.make_packet())))
   P.run(self.packet_args(packet=str(self.make_packet('packet-waiver',waiver=True))))
 def test_packet_review_ready_blocks_unbound_or_missing_comparison(self):
  with self.assertRaisesRegex(ValueError,'does not bind'):
   with contextlib.redirect_stdout(io.StringIO()):P.run(self.packet_args(packet=str(self.make_packet('packet-unbound',bind=False))))
  empty=Path(self.tmp.name)/'packet-empty';empty.mkdir()
  with self.assertRaisesRegex(ValueError,'No competitor comparison record'):
   with contextlib.redirect_stdout(io.StringIO()):P.run(self.packet_args(packet=str(empty)))
 def test_packet_without_review_ready_runs_state_only_at_any_gate(self):
  # 2026-12-05: --packet alone no longer refuses outside Gate 2.
  # It runs the gate-independent episode-state report and says
  # the comparison guard did NOT run — proven here with a packet
  # carrying NO comparison record at all, which the Gate 2 guard
  # would refuse (see the missing-comparison test above).
  bare=Path(self.tmp.name)/'packet-bare';bare.mkdir()
  for gate in (1,3,4,5):
   out=io.StringIO()
   with contextlib.redirect_stdout(out):P.run(self.packet_args(packet=str(bare),gate=gate,review_ready=False))
   self.assertIn('competitor-comparison guard NOT',out.getvalue())
   self.assertIn('no episode-state.json',out.getvalue())
 def test_packet_review_ready_outside_text_station_still_refused(self):
  with self.assertRaisesRegex(ValueError,'--packet with --review-ready requires the text station'):
   with contextlib.redirect_stdout(io.StringIO()):P.run(self.packet_args(packet=str(self.make_packet('packet-gate')),gate=4,review_ready=True))

class AuthoredPlan(unittest.TestCase):
 def setUp(self):
  self.f=M.FrontM2('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups);self.f.ledger();S.consent(self.f.root,'TEST ONLY','TEST ONLY',0)
  spec=M.draft_spec();T.draft(self.f.root,self.f.file('old.json',spec));self.original=(self.f.root/'FRONT/draft-r1/spec.json').read_bytes()
  spec['revision']='r2';self.spec=spec;self.specfile=self.f.file('new.json',spec)
  raw,_,_=T.render(spec,C.project(self.f.root)['run_key']);s=self.f.base/'script.md';s.write_bytes(raw);parsed=D.parser().read_script(s);P0=D.parser()
  rows=[{'beat_id':b['id'],'spoken_words':sum(P0.count_words(ch['text']) for ch in b['chunks']),'question':'Fixture question','new_understanding':'Fixture understanding','loss_if_removed':'Fixture loss','nonoverlap_hold_seconds':0,'hold_purpose':''} for b in parsed.beats]
  n=sum(r['spoken_words'] for r in rows)/138*60
  self.plan={'schema':D.SCHEMA,'policy':D.POLICY,'script_content_sha256':L.content_sha(s),'spoken_sha256':P0.spoken_fingerprint(parsed),'audience_promise':'Fixture promise','causal_answer':'Fixture answer','evidence_boundary':'Fixture only','runtime_reason':'Fixture only','scope_split_decision':'Fixture only','limitations':'Fixture only','position':'shorter' if n<540 else 'longer' if n>600 else 'reference','pacing':{'wpm_min':138,'wpm_max':138,'basis':'Fixture assumption','time_stretch':False,'padding':False},'sections':rows,'ending_seconds':0,'ending_purpose':'','editorial_checks':{'compression_loss':'Fixture','redundancy_removed':'Fixture','visual_vs_spoken':'Fixture'}}
 def make(self,plan=None,spec=None):
  return B.prepare(self.f.root,self.f.file('new.json',spec or self.spec),self.f.file('plan.json',plan or self.plan))
 def test_payer_and_placeholder_policy_is_one_shared_pure_seam(self):
  self.assertIs(P.validate_authored_policy,B.validate_authored_policy)
  rows=[{'sentence_id':'s','text':'Taxpayers paid the bill.'}]
  good={'sections':[{'new_understanding':'specific insight','loss_if_removed':'specific loss'}]}
  self.assertEqual(P.validate_authored_policy(rows,'s',good),None)
  for badrows,badplan in [([{'sentence_id':'s','text':'Markets moved.'}],good),(rows,{'sections':[{'new_understanding':P.PLACEHOLDERS[0]}]}),(rows,{}),(rows,{'sections':'invalid'})]:
   for validate in (P.validate_authored_policy,B.validate_authored_policy):
    with self.assertRaises(ValueError):validate(badrows,'s',badplan)
 def test_authored_binding_is_new_and_has_no_approval(self):
  with patch.object(B.R,'require_research',return_value={'synthetic':True}),patch.object(B,'validate_authored_policy',wraps=B.validate_authored_policy) as prepare_policy:
   r=self.make();prepare_policy.assert_called_once()
  self.assertEqual(r['directory'],'FRONT/draft-r2');self.assertEqual(self.original,(self.f.root/'FRONT/draft-r1/spec.json').read_bytes());c=C.project(self.f.root);T.current(self.f.root)
  with patch.object(P,'validate_authored_policy',wraps=P.validate_authored_policy) as preflight_policy,contextlib.redirect_stdout(io.StringIO()):
   P.check_draft(self.f.root,c);preflight_policy.assert_called_once()
  self.assertNotIn('front_review',c);self.assertFalse((self.f.root/'FRONT/draft-r2/script.text-lock.json').exists());self.assertEqual(C.load(self.f.root/'FRONT/draft-r2/OWNER_REVIEW_PACKET.json')['bindings']['duration_plan_sha256'],c['front_draft']['duration_plan_sha256'])
  with patch.object(B.R,'require_research',return_value={'synthetic':True}),self.assertRaisesRegex(ValueError,'never overwrite'):self.make()
 def test_review_ready_rejects_missing_or_stale_v31_shots(self):
  import v31_gate_receipts as V
  with patch.object(B.R,'require_research',return_value={'synthetic':True}):self.make()
  c=C.project(self.f.root);c['front_gate_model']='v31';C.atomic(self.f.root/'PROJECT.json',C.encode(c));(self.f.root/'DRAFT_SCRIPT_v2.md').write_text('synthetic visual')
  packet_path=self.f.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json';packet=C.load(packet_path)
  shots={'schema':'synthetic','shots':[]};numbers={'schema':'synthetic','sentences':[]}
  with patch.object(V,'_shot_content',return_value=shots),patch.object(V,'number_readings',return_value=numbers),contextlib.redirect_stdout(io.StringIO()):
   with self.assertRaisesRegex(ValueError,'Missing or stale'):P.check_draft(self.f.root,c,True)
   packet.update(v31_shots=shots,v31_shots_sha256=C.sha(C.encode(shots)),v31_visual_draft_sha256=C.sha((self.f.root/'DRAFT_SCRIPT_v2.md').read_bytes()),v31_number_readings=numbers,v31_review_epoch_sha256=C.sha((self.f.root/'.front-runtime/EPOCH.json').read_bytes()),v31_actions=['text-lock','free-tier-synthesis','free-tier-asr']);C.atomic(packet_path,C.encode(packet))
   P.check_draft(self.f.root,c,True)
   packet['v31_review_epoch_sha256']='0'*64;C.atomic(packet_path,C.encode(packet))
   with self.assertRaisesRegex(ValueError,'Missing or stale'):P.check_draft(self.f.root,c,True)
 def test_unresolved_spoken_number_blocks_review(self):
  import audioflow.spoken as spoken
  with patch.object(B.R,'require_research',return_value={'synthetic':True}):self.make()
  with patch.object(spoken,'convert',return_value={'unknown':['unresolved']}),contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'Unresolved spoken-number'):
   P.check_draft(self.f.root,C.project(self.f.root))
 def test_stale_plan_and_placeholder_fail_without_revision(self):
  for key,value in [('script_content_sha256','0'*64),('new_understanding',P.PLACEHOLDERS[0])]:
   d=copy.deepcopy(self.plan)
   if key=='new_understanding':d['sections'][0][key]=value
   else:d[key]=value
   with patch.object(B.R,'require_research',return_value={'synthetic':True}),self.assertRaises(ValueError):self.make(plan=d)
   self.assertFalse((self.f.root/'FRONT/draft-r2').exists())
 def test_wrong_payer_fails(self):
  bad=copy.deepcopy(self.spec);bad['beats'][0]['chunks'][0][0]['text']='The asset was fragile while liquidity remained limited.'
  with patch.object(B.R,'require_research',return_value={'synthetic':True}),self.assertRaisesRegex(ValueError,'Payer pointer'):self.make(spec=bad)
 def test_active_native_placeholder_detected(self):
  with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'placeholders'):P.check_draft(self.f.root,C.project(self.f.root))

class PacketComparisonSourceTypes(unittest.TestCase):
 # Programme item (j): preserved competitor material carries a
 # recorded source type; the comparison guard refuses to call a
 # description a transcript and refuses an untyped item as
 # INCOMPLETE. Fixtures model the sealed packets' real shapes.
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'packet';(self.root/'transcripts').mkdir(parents=True)
 def preserve(self,name,body=b'preserved body'):
  p=self.root/'transcripts'/name;p.write_bytes(body);return hashlib.sha256(body).hexdigest()
 def comparison(self,hashes,prose):
  (self.root/'comparison.md').write_text('# Competitor comparison\n\n'+prose+'\n\n'+'\n'.join(hashes)+'\n')
 def manifest(self,items):
  (self.root/'transcripts'/'manifest.json').write_text(json.dumps({'schema':'timeledger.preserved-material.v1','items':items}))
 def run_guard(self):
  out=io.StringIO()
  with contextlib.redirect_stdout(out):P.check_packet_comparison(self.root)
  return out.getvalue()
 def test_e13_shape_descriptions_pass_as_typed(self):
  h1=self.preserve('c1-old-ledger-description.txt',b'description one');h2=self.preserve('c2-declassified-description.txt',b'description two')
  # The sealed E13 record's own binding shape: each hash on its
  # own line, followed by the preserved path — the hash's
  # trailing digits are not a transcript count.
  (self.root/'comparison.md').write_text('# Competitor comparison\n\nCompetitor transcripts were attempted by agent retrieval and were NOT retrievable. The comparison rests on the full public descriptions preserved below.\n\n'+h1+'  transcripts/c1-old-ledger-description.txt\n'+h2+'  transcripts/c2-declassified-description.txt\n')
  out=self.run_guard();self.assertIn('binds 0 transcript(s), 2 description(s)',out)
 def test_manifest_typed_descriptions_pass(self):
  h1=self.preserve('rival-a.txt',b'desc a');self.manifest([{'file':'rival-a.txt','sha256':h1,'type':'description','origin':'youtube','method':'api','retrieved':'2026-12-05'}])
  self.comparison([h1],'The comparison rests on the preserved description; no transcript was retrieved.')
  out=self.run_guard();self.assertIn('binds 0 transcript(s), 1 description(s)',out)
 def test_manifest_typed_txt_transcript_passes_as_transcript(self):
  h1=self.preserve('rival-b.txt',b'00:00 host: welcome back');self.manifest([{'file':'rival-b.txt','sha256':h1,'type':'transcript','origin':'youtube','method':'owner-supplied','retrieved':'2026-12-05'}])
  self.comparison([h1],'One transcript was retrieved and is bound below.')
  out=self.run_guard();self.assertIn('binds 1 transcript(s), 0 description(s)',out)
 def test_comparison_claiming_transcripts_over_descriptions_fails(self):
  h1=self.preserve('c1-rival-description.txt',b'desc');self.comparison([h1],'Two transcripts were retrieved and bound for this comparison.')
  with self.assertRaisesRegex(ValueError,'not a transcript'):self.run_guard()
 def test_numeric_claim_above_typed_count_fails(self):
  h1=self.preserve('real.en.srt',b'1\n00:00:01,000 --> 00:00:02,000\nhello\n');h2=self.preserve('c1-rival-description.txt',b'desc')
  self.comparison([h1,h2],'Three transcripts inform this comparison.')
  with self.assertRaisesRegex(ValueError,'claims 3 competitor'):self.run_guard()
 def test_untyped_preserved_item_is_incomplete(self):
  h1=self.preserve('rival.txt',b'untyped body');self.comparison([h1],'The comparison rests on the preserved material.')
  with self.assertRaisesRegex(ValueError,'no recorded source type \\(INCOMPLETE\\)'):self.run_guard()
 def test_manifest_name_conflict_fails(self):
  h1=self.preserve('c1-rival-description.txt',b'desc');self.manifest([{'file':'c1-rival-description.txt','sha256':h1,'type':'transcript'}])
  self.comparison([h1],'The comparison rests on the preserved material.')
  with self.assertRaisesRegex(ValueError,'type conflict'):self.run_guard()
 def test_stale_manifest_binding_fails(self):
  self.preserve('c1-rival-description.txt',b'changed body');self.manifest([{'file':'c1-rival-description.txt','sha256':'0'*64,'type':'description'}])
  self.comparison(['0'*64],'The comparison rests on the preserved material.')
  with self.assertRaisesRegex(ValueError,'binding is stale'):self.run_guard()
 def test_manifest_entry_for_missing_file_fails(self):
  h1=self.preserve('c1-rival-description.txt',b'desc');self.manifest([{'file':'c1-rival-description.txt','sha256':h1,'type':'description'},{'file':'ghost-description.txt','sha256':'1'*64,'type':'description'}])
  self.comparison([h1],'The comparison rests on the preserved material.')
  with self.assertRaisesRegex(ValueError,'not preserved in transcripts/'):self.run_guard()
 def test_manifest_with_bad_type_fails(self):
  h1=self.preserve('c1-rival-description.txt',b'desc');self.manifest([{'file':'c1-rival-description.txt','sha256':h1,'type':'verbatim'}])
  self.comparison([h1],'The comparison rests on the preserved material.')
  with self.assertRaisesRegex(ValueError,'no valid source type'):self.run_guard()
if __name__=='__main__':unittest.main()
