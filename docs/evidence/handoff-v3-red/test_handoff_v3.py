"""Versioned handoff validation regression. No real project or asset catalog."""
import hashlib, io, json, sys, tempfile, unittest, wave, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'SYSTEM/scripts/python'))
from front_handoff_verify import verify_bundle

def encode(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, indent=2)+'\n').encode()
def sha(v):
    return hashlib.sha256(v).hexdigest()

def candidate():
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(b'\0\0'*24000)
    shots={'schema':'timeledger.studio-handoff.v3.shots','shots':[{'shot_id':'S1','narration':'A test sentence.','visual_intent':'document_quote','start_frame':0,'end_frame':30}]}
    timing={'schema':'timeledger.studio-handoff.v3.timing','fps':30,'spans':[{'shot_id':'S1','start_frame':0,'end_frame':30}]}
    files={'script/locked-script.md':b'A test sentence.\n','audio/narration.wav':b.getvalue(),'timing/timing.json':encode(timing),'timing/shots.json':encode(shots),'GAPS.json':encode({'schema':'timeledger.studio-handoff.v3.gaps','gaps':[]})}
    sidecar={'schema':'timeledger.directing-inputs.v2','bindings':{'script_sha256':sha(files['script/locked-script.md']),'master_sha256':sha(files['audio/narration.wav']),'timing_sha256':sha(files['timing/timing.json']),'shots_sha256':sha(files['timing/shots.json'])},'shots':[{'shot_id':'S1','narration':'A test sentence.','visual_intent':'document_quote'}]}
    files['directing_inputs.json']=encode(sidecar)
    manifest={'schema':'timeledger.studio-handoff.v3','schema_version':3,'expected':{'files':len(files)+1,'shots':1,'gaps':0},'gaps':[],'files':{k:{'sha256':sha(v),'bytes':len(v)} for k,v in files.items()}}
    files['manifest.json']=encode(manifest)
    return files

class HandoffV3(unittest.TestCase):
    def test_v3_without_catalog_is_accepted(self):
        files=candidate()
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'v3.zip'
            with zipfile.ZipFile(path,'w') as z:
                for name,raw in sorted(files.items()): z.writestr(name,raw)
            result=verify_bundle(path)
            self.assertEqual((result['schema'],result['shots'],result['gap_count']),('timeledger.studio-handoff.v3',1,0))
