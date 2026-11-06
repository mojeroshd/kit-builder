"""Minimal v3 handoff: synthetic bytes only, no project export."""
import hashlib, io, json, subprocess, sys, tempfile, unittest, wave, zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))
try:
    from front_handoff_verify import verify_bundle
except ModuleNotFoundError as exc:
    if exc.name != 'front_handoff_verify': raise
    from front_handoff_v2 import verify_bundle  # pre-wiring red check

def encode(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def candidate():
    audio=io.BytesIO()
    with wave.open(audio,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(b'\0\0'*24000)
    shots={'schema':'timeledger.studio-handoff.v3.shots','shots':[{'shot_id':'S1','narration':'A test sentence.','visual_intent':'document_quote','start_frame':0,'end_frame':30}]}
    timing={'schema':'timeledger.studio-handoff.v3.timing','fps':30,'spans':[{'shot_id':'S1','start_frame':0,'end_frame':30}]}
    files={'script/locked-script.md':b'A test sentence.\n','audio/narration.wav':audio.getvalue(),'timing/timing.json':encode(timing),'timing/shots.json':encode(shots),'GAPS.json':encode({'schema':'timeledger.studio-handoff.v3.gaps','gaps':[]})}
    bindings={'script_sha256':sha(files['script/locked-script.md']),'master_sha256':sha(files['audio/narration.wav']),'timing_sha256':sha(files['timing/timing.json']),'shots_sha256':sha(files['timing/shots.json'])}
    files['directing_inputs.json']=encode({'schema':'timeledger.directing-inputs.v2','bindings':bindings,'shots':[{'shot_id':'S1','narration':'A test sentence.','visual_intent':'document_quote'}]})
    files['manifest.json']=encode({'schema':'timeledger.studio-handoff.v3','schema_version':3,'expected':{'files':7,'shots':1,'gaps':0},'gaps':[],'files':{k:{'sha256':sha(v),'bytes':len(v)} for k,v in files.items()},'bindings':{**bindings,'directing_inputs_sha256':sha(files['directing_inputs.json'])}})
    return files

def rebinding(files):
    m=json.loads(files['manifest.json']); side=json.loads(files['directing_inputs.json'])
    binds={key:sha(files[name]) for key,name in [('script_sha256','script/locked-script.md'),('master_sha256','audio/narration.wav'),('timing_sha256','timing/timing.json'),('shots_sha256','timing/shots.json')]}
    side['bindings']=binds; files['directing_inputs.json']=encode(side)
    m['bindings']={**binds,'directing_inputs_sha256':sha(files['directing_inputs.json'])}
    m['files']={k:{'sha256':sha(v),'bytes':len(v)} for k,v in files.items() if k!='manifest.json'}
    files['manifest.json']=encode(m)

def archive(files,path):
    with zipfile.ZipFile(path,'w') as z:
        for n,b in sorted(files.items()):z.writestr(n,b)

class HandoffV3(unittest.TestCase):
    def verify(self,files):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'v3.zip'; archive(files,p); return verify_bundle(p)
    def test_v3_without_catalog_is_accepted(self):
        r=self.verify(candidate());self.assertEqual((r['status'],r['files'],r['shots'],r['gap_count']),('EXPORTED',7,1,0));self.assertEqual(r['directing_inputs']['status'],'PASS');self.assertEqual(len(r['zip_sha256']),64)
    def test_unknown_version_rejected(self):
        f=candidate();m=json.loads(f['manifest.json']);m['schema_version']=99;f['manifest.json']=encode(m)
        with self.assertRaises(ValueError):self.verify(f)
    def test_extra_member_rejected(self):
        f=candidate();f['extra.txt']=b'x'
        with self.assertRaises(ValueError):self.verify(f)
    def test_hash_mismatch_rejected(self):
        f=candidate();f['script/locked-script.md']=b'changed\n'
        with self.assertRaises(ValueError):self.verify(f)
    def test_plate_catalogue_rejected(self):
        f=candidate();f['directing/PLATE_CATALOG.txt']=b'plates';rebinding(f)
        with self.assertRaises(ValueError):self.verify(f)
    def test_missing_visual_intent_rejected(self):
        f=candidate();s=json.loads(f['timing/shots.json']);del s['shots'][0]['visual_intent'];f['timing/shots.json']=encode(s);rebinding(f)
        with self.assertRaises(ValueError):self.verify(f)
    def test_mismatched_sidecar_intent_rejected(self):
        f=candidate();s=json.loads(f['directing_inputs.json']);s['shots'][0]['visual_intent']='other';f['directing_inputs.json']=encode(s);rebinding(f)
        with self.assertRaises(ValueError):self.verify(f)
    def test_missing_manifest_gap_entry_rejected(self):
        f=candidate();m=json.loads(f['manifest.json']);del m['files']['GAPS.json'];f['manifest.json']=encode(m)
        with self.assertRaises(ValueError):self.verify(f)
    def test_manifest_coverage_is_independent_of_schema(self):
        import front_handoff_v3
        f=candidate();m=json.loads(f['manifest.json']);del m['files']['GAPS.json'];f['manifest.json']=encode(m)
        validate=front_handoff_v3.validate
        def isolate_manifest(value,schema,*args):
            if schema.get('$id','').endswith(':manifest'): return True
            return validate(value,schema,*args)
        with patch('front_handoff_v3.validate',side_effect=isolate_manifest):
            with self.assertRaises(ValueError):self.verify(f)
    def test_wrong_expected_count_rejected(self):
        f=candidate();m=json.loads(f['manifest.json']);m['expected']['shots']=2;f['manifest.json']=encode(m)
        with self.assertRaises(ValueError):self.verify(f)
    def test_none_intent_rejected(self):
        f=candidate();s=json.loads(f['timing/shots.json']);s['shots'][0]['visual_intent']='none';f['timing/shots.json']=encode(s);d=json.loads(f['directing_inputs.json']);d['shots'][0]['visual_intent']='none';f['directing_inputs.json']=encode(d);rebinding(f)
        with self.assertRaises(ValueError):self.verify(f)
    def test_duplicate_json_key_rejected(self):
        f=candidate();f['manifest.json']=f['manifest.json'].replace(b'{',b'{"schema_version":3,',1)
        with self.assertRaises(ValueError):self.verify(f)
    def test_consumer_cli_prints_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'v3.zip';archive(candidate(),p)
            r=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/front_handoff_verify.py'),'verify',str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['files'],7)
    def test_v2_dispatch_delegates_without_changing_verifier(self):
        import front_handoff_verify
        f=candidate();f['manifest.json']=encode({'schema':'timeledger.studio-handoff.v2','schema_version':2})
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'v2.zip';archive(f,p)
            with patch('front_handoff_v2.verify_bundle',return_value={'status':'EXPORTED','files':7,'shots':1,'gap_count':0,'directing_inputs':{'status':'PASS'},'zip_sha256':'x'}) as mock:
                front_handoff_verify.verify_bundle(p);mock.assert_called_once_with(p)
if __name__=='__main__':unittest.main()
