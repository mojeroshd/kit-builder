"""Real Kreuger contract, failure atomicity, schema and deterministic export tests.
No owner approvals are minted; original accepted evidence is copied read-only.
"""
from pathlib import Path
import copy,hashlib,io,json,os,shutil,subprocess,sys,tempfile,unittest,zipfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT)]
import front_handoff as H
from handoff_contract import validate
from fixture_support import project_fixture
GOLDEN=Path(os.environ['TIMELEDGER_GOLDEN_PROJECT']) if 'TIMELEDGER_GOLDEN_PROJECT' in os.environ else project_fixture('kreuger')
LEDGER='Episode_Claim_Ledger_KREUGER_R3.csv'

class HandoffV1(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
  cls.base=Path(cls.tmp.name)
  # v2.12 item 2: the golden Kreuger project predates the
  # episode-state record system; declare that through the
  # stage gate's own legacy path before assembling. Only
  # the disposable fixture copy gains the marker — an
  # env-provided real project is never written to.
  if 'TIMELEDGER_GOLDEN_PROJECT' not in os.environ:
   (GOLDEN/'legacy-no-record.json').write_text(json.dumps({'episode':'kreuger','reason':'Historical golden fixture project; predates the episode-state record system.'}))
  cls.rs,cls.payload,cls.manifest=H.assemble(GOLDEN,LEDGER)
  cls.source=cls.base/'source';cls.source.mkdir()
  for name in cls.rs.files:
   p=cls.source/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(GOLDEN/name,p)
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.p=self.root/'project';shutil.copytree(self.source,self.p,copy_function=os.link)
  # The per-test copy carries the same legacy declaration
  # as the golden fixture it was copied from (see
  # setUpClass); without it the stage gate refuses before
  # the behaviour each test targets is reached.
  (self.p/'legacy-no-record.json').write_text(json.dumps({'episode':'kreuger','reason':'Historical golden fixture project; predates the episode-state record system.'}))
  self.out=self.root/'out'
 def replace(self,name,raw):
  p=self.p/name;t=p.with_name(p.name+'.new');t.write_bytes(raw);os.replace(t,p)
 def change_json(self,name,fn):
  value=json.loads((self.p/name).read_text());fn(value);self.replace(name,H.canonical(value))
 def export(self):return H.export(self.p,self.out,LEDGER)
 def inventory(self):return {str(p.relative_to(self.p)):H.sha(p.read_bytes()) for p in self.p.rglob('*') if p.is_file()}
 def test_real_24_shots_clock_master_and_legacy_tuple(self):
  r=self.export();self.assertEqual(r['shots'],24);self.assertEqual(r['clock']['total_frames'],15744)
  self.assertEqual(r['master_sha256'],H.LEGACY['master_sha256']);self.assertTrue(self.manifest['episode']['kreuger_legacy_exception'])
 def test_project_not_modified(self):
  before=self.inventory();self.export();self.assertEqual(before,self.inventory())
 def test_repeat_noop_and_same_bytes(self):
  a=self.export();raw=Path(a['archive']).read_bytes();b=self.export()
  self.assertEqual(b['action'],'NOOP');self.assertEqual(raw,Path(b['archive']).read_bytes())
 def test_different_output_directory_identical_zip(self):
  a=self.export();b=H.export(self.p,self.root/'other',LEDGER);self.assertEqual(a['zip_sha256'],b['zip_sha256'])
 def test_mtime_and_absolute_location_do_not_change_archive(self):
  r=self.export();os.utime(self.p/LEDGER,(1234,1234));r2=H.export(self.p,self.root/'elsewhere',LEDGER)
  self.assertEqual(r['zip_sha256'],r2['zip_sha256'])
 def test_every_member_hashed_and_external_checksums_cover_manifest(self):
  r=self.export();d=Path(r['directory'])
  with zipfile.ZipFile(r['archive']) as z:
   m=json.loads(z.read('manifest.json'));self.assertEqual(set(z.namelist()),set(m['files'])|{'manifest.json'})
   for n,meta in m['files'].items():self.assertEqual(H.sha(z.read(n)),meta['sha256'])
   self.assertEqual(H.sha(z.read('manifest.json')),r['manifest_sha256'])
  self.assertIn(r['zip_sha256'],(d/'CHECKSUMS.sha256').read_text());self.assertIn(r['manifest_sha256'],(d/'CHECKSUMS.sha256').read_text())
 def test_no_render_code_env_or_runtime_in_bundle(self):
  r=self.export()
  with zipfile.ZipFile(r['archive']) as z:
   self.assertFalse(any(n.endswith(('.tsx','.py','.js','.cjs','.env')) or 'node_modules' in n for n in z.namelist()))
 def test_raw_script_audio_timing_words_byte_exact(self):
  r=self.export()
  with zipfile.ZipFile(r['archive']) as z:
   for dest,source in [('script/locked-script.md','01_SCRIPT.md'),('script/text-lock.json','01_SCRIPT.text-lock.json'),('audio/narration.wav','audio/owner/narration_master.wav'),('timing/timing.json','04_REMOTION_EPISODE/src/data/timing.json'),('timing/words.json','04_REMOTION_EPISODE/src/data/words.json')]:self.assertEqual(z.read(dest),(self.p/source).read_bytes())
 def test_all_gaps_visible_in_manifest_readme_and_json(self):
  r=self.export()
  with zipfile.ZipFile(r['archive']) as z:
   m=json.loads(z.read('manifest.json'));g=json.loads(z.read('GAPS.json'))['gaps'];self.assertEqual(g,m['gaps'])
   readme=z.read('README.md').decode()
   for gap in g:self.assertIn(gap['reason'],readme);self.assertIn(gap['field'],readme)
 def test_missing_quantities_not_inferred(self):
  self.assertTrue(all(c['quantities'] is None for c in json.loads(self.payload['claims/ledger.json'])['claims']))
  self.assertEqual(sum(g['field']=='quantities' for g in self.manifest['gaps']),129)
 def test_missing_source_limitations_export_as_gaps(self):
  raw=b'claim_id,claim,source_refs,limitations\nC_TEST,A source sentence,,\n'
  self.replace(LEDGER,raw);r=self.export()
  with zipfile.ZipFile(r['archive']) as z:
   gaps=json.loads(z.read('manifest.json'))['gaps'];self.assertTrue({'source','source.urls','source.locator','limitations','quantities'}<={g['field'] for g in gaps})
 def test_explicit_empty_quantities_differs_from_missing(self):
  gaps=[];claims=H.unpack_ledger(b'claim_id,claim,quantities_json\nC,Text,[]\n',gaps)
  self.assertEqual(claims[0]['quantities'],[]);self.assertNotIn('quantities',[g['field'] for g in gaps])
 def test_explicit_structured_quantity_preserved(self):
  import csv
  b=io.StringIO();w=csv.DictWriter(b,fieldnames=['claim_id','claim','quantities_json']);w.writeheader()
  q=[{'kind':'amount','value':'125000000','unit':'USD','literal':'125 million dollars'}]
  w.writerow({'claim_id':'C','claim':'Text','quantities_json':json.dumps(q)})
  self.assertEqual(H.unpack_ledger(b.getvalue().encode(),[])[0]['quantities'],q)
 def test_duplicate_claim_rejected(self):
  self.replace(LEDGER,b'claim_id,claim\nC,a\nC,b\n')
  with self.assertRaisesRegex(ValueError,'duplicate claim_id'):self.export()
 def test_ledger_ambiguity_needs_explicit_selection(self):
  q=self.p/'Episode_Claim_Ledger_OTHER.csv';q.write_text('claim_id,claim\nX,Text\n')
  with self.assertRaisesRegex(ValueError,'--ledger'):H.export(self.p,self.out)
 def test_changed_script_rejected_without_output(self):
  self.replace('01_SCRIPT.md',(self.p/'01_SCRIPT.md').read_bytes()+b'\nchanged')
  with self.assertRaises(ValueError):self.export()
  self.assertFalse(self.out.exists())
 def test_changed_master_rejected(self):
  self.replace('audio/owner/narration_master.wav',b'invalid')
  with self.assertRaises(ValueError):self.export()
 def test_changed_lock_rejected(self):
  self.replace('01_SCRIPT.text-lock.json',b'{}')
  with self.assertRaises(ValueError):self.export()
 def test_missing_audit_rejected(self):
  (self.p/'reviews/CHECKPOINT_B_OWNER_HUMAN_R3.json').unlink()
  with self.assertRaises(ValueError):self.export()
 def test_timing_not_accepted_rejected(self):
  self.change_json('STATE.json',lambda d:d.update(state='LISTENING_REVIEW_PENDING'))
  with self.assertRaisesRegex(ValueError,'Accepted timing'):self.export()
 def test_edited_state_seal_rejected(self):
  self.change_json('STATE.json',lambda d:d.update(seal='0'*64))
  with self.assertRaisesRegex(ValueError,'seal'):self.export()
 def test_word_timestamp_change_rejected(self):
  self.replace('04_REMOTION_EPISODE/src/data/words.json',b'{"words":[]}')
  with self.assertRaises(ValueError):self.export()
 def test_owner_timing_mismatch_rejected(self):
  self.change_json('audio/owner/timing.json',lambda d:d['shots'][0].update(end_frame=675))
  with self.assertRaises(ValueError):self.export()
 def test_symlink_input_refused(self):
  q=self.p/LEDGER;q.unlink();q.symlink_to(self.source/LEDGER)
  with self.assertRaisesRegex(ValueError,'Symlink'):self.export()
 def test_path_traversal_refused(self):
  with self.assertRaisesRegex(ValueError,'Unsafe'):H.export(self.p,self.out,'../ledger.csv')
 def test_output_inside_project_refused(self):
  with self.assertRaisesRegex(ValueError,'outside'):H.export(self.p,self.p/'out',LEDGER)
 def test_symlink_output_refused(self):
  self.out.symlink_to(self.root/'elsewhere',target_is_directory=True)
  with self.assertRaisesRegex(ValueError,'Linked output'):self.export()
 def test_changed_input_before_commit_no_publication(self):
  before=self.inventory()
  with self.assertRaisesRegex(ValueError,'Input changed'):
   H.export(self.p,self.out,LEDGER,before_commit=lambda:self.replace(LEDGER,b'changed'))
  self.assertEqual(list(self.out.iterdir()),[])
  self.assertEqual(set(before),set(self.inventory()))
 def test_existing_corrupt_output_never_overwritten(self):
  a=self.export();p=Path(a['archive']);p.write_bytes(b'corrupt')
  with self.assertRaisesRegex(ValueError,'Conflicting'):self.export()
  self.assertEqual(p.read_bytes(),b'corrupt')
 def test_atomic_rename_never_clobbers_empty_directory(self):
  source=self.root/'staging';source.mkdir();(source/'x').write_text('x');target=self.root/'existing';target.mkdir()
  with self.assertRaises(OSError):H.no_replace_rename(source,target)
  self.assertTrue(source.exists());self.assertEqual(list(target.iterdir()),[])
 def test_partial_from_killed_export_is_not_accepted(self):
  self.out.mkdir();partial=self.out/'.old.partial-interrupted';partial.mkdir();(partial/'bad.zip').write_bytes(b'partial')
  r=self.export();self.assertEqual(r['action'],'CREATED');self.assertEqual((partial/'bad.zip').read_bytes(),b'partial')
 def test_verify_detects_payload_corruption(self):
  r=self.export();p=self.root/'bad.zip'
  with zipfile.ZipFile(r['archive']) as old,zipfile.ZipFile(p,'w') as new:
   for n in old.namelist():new.writestr(n,b'bad' if n=='audio/narration.wav' else old.read(n))
  with self.assertRaisesRegex(ValueError,'hash mismatch'):H.verify_bundle(p)
 def test_verify_detects_unknown_member(self):
  r=self.export()
  with zipfile.ZipFile(r['archive'],'a') as z:z.writestr('unlisted.txt','not allowed')
  with self.assertRaisesRegex(ValueError,'membership'):H.verify_bundle(r['archive'])
 def test_schemas_validate_every_document_and_reject_extra_fields(self):
  for member,schema in [('manifest.json','manifest'),('claims/ledger.json','ledger'),('episode.json','episode'),('timing/shots.json','shots')]:
   value=json.loads(self.payload[member]);definition=json.loads((H.CONTRACT/(schema+'.schema.json')).read_bytes())
   self.assertTrue(validate(value,definition));value['UNKNOWN_FIELD']=True
   with self.assertRaises(ValueError):validate(value,definition)
 def test_json_duplicates_and_nonfinite_refused(self):
  for raw in [b'{"a":1,"a":2}',b'{"a":NaN}',b'{"a":1e999}']:
   with self.assertRaises(ValueError):H.decode(raw)
 def test_schema_unknown_vocabulary_fails_closed(self):
  with self.assertRaises(ValueError):validate({}, {'unimplementedRule':True})
 def test_actual_cli_export_and_verify(self):
  args=[sys.executable,'-B',str(ROOT/'run.py'),'handoff']
  r=subprocess.run(args+['export','--project',str(self.p),'--out',str(self.out),'--ledger',LEDGER],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stderr);result=json.loads(r.stdout)
  v=subprocess.run(args+['verify',result['archive']],capture_output=True,text=True)
  self.assertEqual(v.returncode,0,v.stderr);self.assertEqual(json.loads(v.stdout)['zip_sha256'],result['zip_sha256'])
 def test_cli_failure_has_error_and_exit_code(self):
  r=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),'handoff','export','--project',str(self.root/'missing'),'--out',str(self.out)],capture_output=True,text=True)
  self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stderr)['exit_code'],2);self.assertTrue(json.loads(r.stderr)['error'])

 def test_frozen_v1_schema_and_readme_lock(self):
  lock=json.loads((H.CONTRACT/'CONTRACT_SHA256.json').read_text())
  self.assertEqual(lock['schema'],H.SCHEMA)
  for name,digest in lock['files'].items():self.assertEqual(H.sha((H.CONTRACT/name).read_bytes()),digest,name)
 def test_reset_relocated_project_reproduces_same_archive(self):
  first=self.export();restored=self.root/'after-reset'/'restored-project'
  shutil.copytree(self.p,restored)
  second=H.export(restored,self.root/'after-reset'/'handoff',LEDGER)
  self.assertEqual(first['zip_sha256'],second['zip_sha256'])

if __name__=='__main__':unittest.main(verbosity=2)
