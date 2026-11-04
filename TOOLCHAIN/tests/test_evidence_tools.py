import unittest, tempfile, json, hashlib, sys, zipfile, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))
import evidence_tools as e

class EvidenceTests(unittest.TestCase):
 def test_age_extrapolation(self):
  r=e.diagnostics({'age_rows':[{'id':'a','target_age_days':14,'baseline_age_days':[60,360]}]})['age_rows'][0]
  self.assertFalse(r['bracketed']);self.assertEqual(r['outside_days'],46);self.assertTrue(r['manual_review'])
 def test_age_missing_not_zero(self):self.assertEqual(e.diagnostics({'age_rows':[{}]})['age_rows'][0]['state'],'INSUFFICIENT')
 def test_age_bracketed(self):self.assertTrue(e.diagnostics({'age_rows':[{'target_age_days':60,'baseline_age_days':[60,360]}]})['age_rows'][0]['bracketed'])
 def test_nan_bool_age_invalid(self):
  for v in [float('nan'),True,-1]:self.assertEqual(e.diagnostics({'age_rows':[{'target_age_days':v,'baseline_age_days':[1]}]})['age_rows'][0]['state'],'INSUFFICIENT')
 def test_reconciled_filters(self):
  r=e.diagnostics({'sequential_filters':{'input_ids':['a','b'],'stages':[{'name':'numeric','retained_ids':['a'],'excluded_reasons':{'b':'MISSING_METADATA'}}]}})['filter_accounting'];self.assertEqual(r['final_ids'],['a']);self.assertEqual(r['stages'][0]['excluded'],1)
 def test_filters_reject_overlap_growth(self):
  with self.assertRaises(ValueError):e.diagnostics({'sequential_filters':{'input_ids':['a'],'stages':[{'name':'bad','retained_ids':['b'],'excluded_reasons':{}}]}})
 def test_filters_require_all_reasons(self):
  with self.assertRaises(ValueError):e.diagnostics({'sequential_filters':{'input_ids':['a'],'stages':[{'name':'bad','retained_ids':[],'excluded_reasons':{}}]}})
 def test_budget_no_request(self):
  r=e.diagnostics({'request_plan':[{'endpoint':'search.list','max_calls':20,'units_per_call':100}]})['request_plan'];self.assertEqual(r['configured_max_units'],2000);self.assertEqual(r['actual_requests'],0);self.assertEqual(r['remaining_cloud_quota'],'UNKNOWN')
 def test_budget_invalid(self):
  with self.assertRaises(ValueError):e.diagnostics({'request_plan':[{'endpoint':'x','max_calls':True,'units_per_call':1}]})
 def test_review_filter_before_recurrence(self):
  r=e.review_summary('video_id,query,review_status,topic_relevance,editorial_origin_id\na,q1,approved,relevant,o\na,q2,rejected,relevant,o\na,q1,approved,relevant,o\nb,q3,approved,irrelevant,\n');self.assertEqual(r['approved_rows'],2);self.assertEqual(r['videos']['a']['approved_query_recurrence'],1);self.assertEqual(r['approved_unique_videos'],1)
 def test_review_missing_status(self):
  with self.assertRaises(ValueError):e.review_summary('video_id,query\na,q\n')
 def test_unknown_origin_not_independent(self):
  r=e.review_summary('video_id,query,review_status\na,q,approved\nb,q,approved\n');self.assertEqual(r['unknown_origin_videos'],2);self.assertEqual(r['known_origin_count'],0)
 def test_origin_conflict(self):
  with self.assertRaises(ValueError):e.review_summary('video_id,query,review_status,editorial_origin_id\na,q,approved,x\na,r,approved,y\n')
 def pair(self,**kw):
  x={'id':'a','before':{'provider':'p','observed_at':'2026-01-01T00:00:00Z','views':10},'after':{'provider':'p','observed_at':'2026-01-03T00:00:00Z','views':14}};x['after'].update(kw);return e.diagnostics({'snapshot_pairs':[x]})['snapshot_pairs'][0]
 def test_growth(self):self.assertEqual(self.pair()['views_per_day_between_observations'],2)
 def test_zero_valid(self):self.assertEqual(self.pair(views=10)['state'],'ZERO')
 def test_revision_not_negative_growth(self):self.assertEqual(self.pair(views=5)['reason'],'COUNTER_REVISION')
 def test_provider_mismatch(self):self.assertEqual(self.pair(provider='other')['reason'],'PROVIDER_MISMATCH')
 def test_nonpositive_interval(self):self.assertEqual(self.pair(observed_at='2026-01-01T00:00:00Z')['reason'],'NONPOSITIVE_INTERVAL')
 def test_timezone_required(self):self.assertEqual(self.pair(observed_at='2026-01-03T00:00:00')['reason'],'TIMEZONE_REQUIRED')
 def fixtures(self,root):
  spec={'contracts':{}}
  for n in e.CONTRACTS:(root/n).write_text('test');spec['contracts'][n]=e.digest(root/n)
  return spec
 def test_preflight_pack(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);s=self.fixtures(root);self.assertEqual(e.preflight(root,s)['network_calls'],0);e.make_pack(root,s,root/'out.zip')
   with zipfile.ZipFile(root/'out.zip') as z:self.assertEqual(len(z.namelist()),5)
 def test_mismatch_no_write(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);s=self.fixtures(r);(r/e.CONTRACTS[0]).write_text('changed')
   with self.assertRaises(ValueError):e.make_pack(r,s,r/'out.zip')
   self.assertFalse((r/'out.zip').exists())
 def test_missing_contract(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);s=self.fixtures(r);(r/e.CONTRACTS[0]).unlink()
   with self.assertRaises(ValueError):e.preflight(r,s)
 def test_unsafe_private_paths(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);(r/'cookie.txt').write_text('notreal')
   for p in ['../x','/tmp/x','cookie.txt','a\\b']:
    with self.assertRaises(ValueError):e.safe_file(r,p)
 def test_symlink(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);(r/'a').write_text('test');(r/'b').symlink_to(r/'a')
   with self.assertRaises(ValueError):e.safe_file(r,'b')
 def test_caption_duplicate_mapping_and_missing(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);(r/'a.srt').write_text('1\n00:00:00,000 --> 00:00:01,000\nhello\n');s={'tracks':[{'video_id':v,'path':'a.srt'} for v in ['aaaaaaaaaaa','bbbbbbbbbbb']], 'requested_video_ids':['ccccccccccc']};o=e.caption_receipt(r,s);self.assertEqual(o['tracks'][0]['structural_timing'],'PASS');self.assertEqual(len(o['identical_payload_different_ids']),1);self.assertEqual(o['missing_requests'][0]['preferred_filename'],'ccccccccccc.en.srt');self.assertEqual(o['tracks'][0]['speech_completeness'],'UNKNOWN')
 def test_invalid_cue(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);(r/'a.vtt').write_text('WEBVTT\n\n00:01.000 --> 00:00.000\nx\n');o=e.caption_receipt(r,{'tracks':[{'video_id':'aaaaaaaaaaa','path':'a.vtt'}]});self.assertEqual(o['tracks'][0]['structural_timing'],'FAIL')
 def test_cli_no_write_failure(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);(r/'in.json').write_text('{}');self.assertEqual(e.main(['preflight',str(r/'in.json'),'--root',str(r),'--out',str(r/'out.json')]),2);self.assertFalse((r/'out.json').exists())
 def test_cli_rejects_common_private_and_cache_paths(self):
  paths=['.docker/config.json','nested/.docker/config.json','.DOCKER/config.json','.boto','nested/.boto','.s3cfg','nested/.s3cfg','.ssh/id_rsa','.SSH/config','.npmrc','nested/.npmrc','.pypirc','.netrc','.aws/config','.azure/profile','__pycache__/example.pyc','.pytest_cache/results','.mypy_cache/results','.ruff_cache/results','.npm/cache','.gnupg/private-keys-v1.d/example','id_ed25519','key.p12','key.pfx','key.ppk','example.pyc']
  for name in paths:
   with self.subTest(path=name), tempfile.TemporaryDirectory() as td:
    r=Path(td);s=self.fixtures(r);f=r/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text('SYNTHETIC ONLY');s['artifacts']=[name];(r/'spec.json').write_text(json.dumps(s))
    proc=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/evidence_tools.py'),'pack',str(r/'spec.json'),'--root',str(r),'--out',str(r/'out.zip')],capture_output=True,text=True)
    self.assertEqual(proc.returncode,2,proc.stdout+proc.stderr);self.assertFalse((r/'out.zip').exists())
 def test_pack_allows_normal_reviewed_evidence(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);s=self.fixtures(r);(r/'evidence.txt').write_bytes(b'reviewed synthetic evidence');s['artifacts']=['evidence.txt'];e.make_pack(r,s,r/'out.zip')
   with zipfile.ZipFile(r/'out.zip') as z:self.assertEqual(z.read('evidence.txt'),b'reviewed synthetic evidence')
 def test_snapshot_bad_timestamp_types_and_values(self):
  for side in ['before','after']:
   for value in [None,0,True,[],{},'', 'not-a-date']:
    with self.subTest(side=side,value=value):
     row={'before':{'provider':'p','observed_at':'2026-01-01T00:00:00Z','views':0},'after':{'provider':'p','observed_at':'2026-01-03T00:00:00Z','views':1}};row[side]['observed_at']=value
     out=e.diagnostics({'snapshot_pairs':[row]})['snapshot_pairs'][0];self.assertEqual((out['state'],out['reason']),('INSUFFICIENT','INVALID_TIMESTAMP'))
 def test_snapshot_invalid_pair_shapes_do_not_abort_batch(self):
  good={'id':'valid','before':{'provider':'p','observed_at':'2026-01-01T00:00:00Z','views':0},'after':{'provider':'p','observed_at':'2026-01-03T00:00:00Z','views':0}}
  invalid=[None,[],1,'row',{}, {'before':None,'after':{}},{'before':{},'after':[]},{'before':{},'after':0}]
  out=e.diagnostics({'snapshot_pairs':[good,*invalid,good]})['snapshot_pairs'];self.assertEqual(out[0]['state'],'ZERO');self.assertEqual(out[-1]['state'],'ZERO')
  for row in out[1:-1]:self.assertEqual((row['state'],row['reason']),('INSUFFICIENT','INVALID_PAIR'))
 def test_snapshot_missing_timestamp_reason(self):
  out=e.diagnostics({'snapshot_pairs':[{'before':{'provider':'p'},'after':{'provider':'p'}}]})['snapshot_pairs'][0];self.assertEqual(out['reason'],'INVALID_TIMESTAMP')
 def test_snapshot_collection_requires_list(self):
  for value in [None,{},'pairs',1]:
   with self.subTest(value=value), self.assertRaisesRegex(ValueError,'snapshot_pairs must be a list'):e.diagnostics({'snapshot_pairs':value})
 def test_cli_null_timestamp_reasoned_output(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);row={'before':{'provider':'p','observed_at':'2026-01-01T00:00:00Z','views':0},'after':{'provider':'p','observed_at':None,'views':1}};(r/'in.json').write_text(json.dumps({'snapshot_pairs':[row]}))
   proc=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/evidence_tools.py'),'diagnostics',str(r/'in.json'),'--out',str(r/'out.json')],capture_output=True,text=True)
   self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual(json.loads((r/'out.json').read_text())['snapshot_pairs'][0]['reason'],'INVALID_TIMESTAMP')
 def test_no_network_import(self):
  import ast
  t=ast.parse((ROOT/'SYSTEM/scripts/python/evidence_tools.py').read_text());imports=[n.module for n in ast.walk(t) if isinstance(n,ast.ImportFrom)]+[x.name for n in ast.walk(t) if isinstance(n,ast.Import) for x in n.names];self.assertFalse(set(imports)&{'requests','urllib.request','http.client','socket','subprocess'})

 def test_new_sensitive_locations_actual_pack_cli(self):
  names=['nested/prod.env','nested/PrOd.EnV','tokens/auth.json','nested/TOKENS/auth.json','cookies/session.json','nested/CoOkIeS/session.json','private-keys/id.txt','nested/Private_Keys/id.txt','token/session.json','cookie/auth.json']
  for name in names:
   with self.subTest(name=name),tempfile.TemporaryDirectory() as td:
    root=Path(td);spec=self.fixtures(root);p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('SYNTHETIC ONLY');spec['artifacts']=[name];(root/'spec.json').write_text(json.dumps(spec))
    result=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/evidence_tools.py'),'pack',str(root/'spec.json'),'--root',str(root),'--out',str(root/'out.zip')],capture_output=True,text=True)
    self.assertEqual(result.returncode,2,result.stdout+result.stderr);self.assertFalse((root/'out.zip').exists())
 def test_evidence_pack_portable_alias_collision_refusal(self):
  names=['./START_PROMPT.md','nested//a.txt','start_prompt.md','nested/CON.txt','nested/a.txt.','nested/a.txt ','nested/cafe\u0301.txt']
  for name in names:
   with self.subTest(name=name),tempfile.TemporaryDirectory() as td:
    root=Path(td);spec=self.fixtures(root);p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():p.write_text('SYNTHETIC')
    spec['artifacts']=[name]
    with self.assertRaises(ValueError):e.make_pack(root,spec,root/'out.zip')
    self.assertFalse((root/'out.zip').exists())
 def test_regular_unicode_path_permitted(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);spec=self.fixtures(root);(root/'café.txt').write_text('ordinary evidence');spec['artifacts']=['café.txt'];e.make_pack(root,spec,root/'out.zip')
   with zipfile.ZipFile(root/'out.zip') as z:self.assertEqual(z.read('café.txt'),b'ordinary evidence')
 def test_windows_console_device_stems_actual_cli(self):
  cases=json.loads((ROOT/'tests/windows-member-cases.json').read_text())['reserved']
  for name in cases:
   with self.subTest(name=name),tempfile.TemporaryDirectory() as td:
    r=Path(td);spec=self.fixtures(r);f=r/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text('SYNTHETIC DEVICE WITNESS');spec['artifacts']=[name];(r/'spec.json').write_text(json.dumps(spec))
    result=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/evidence_tools.py'),'pack',str(r/'spec.json'),'--root',str(r),'--out',str(r/'out.zip')],capture_output=True,text=True)
    self.assertEqual(result.returncode,2,result.stdout+result.stderr);self.assertNotIn('Traceback',result.stderr);self.assertFalse((r/'out.zip').exists());self.assertFalse(list(r.glob('*.tmp')))
if __name__=='__main__':unittest.main()
