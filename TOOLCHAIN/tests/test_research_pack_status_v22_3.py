"""Bound-ZIP status regression. Synthetic filesystem fixtures, not episode acceptance.
Actual canonical CLI and both extracted standalone role ZIPs; no validation mocks.
"""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,unittest,zipfile
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R),str(R/'tests'),str(R/'SYSTEM/scripts/python')]
from SYSTEM import manager as M
import research_stage as S
import test_owner_subtitle_stop_v16 as fixtures
class ResearchPackStatus(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.OwnerSubtitleStop('test_ready_requires_bound_actual_quote_and_all_selected_videos');self.f.setUp();self.addCleanup(self.f.doCleanups)
  self.root=self.f.root
 def bind(self,mode='ready',extra=None):
  if mode=='ready':self.f.ready()
  else:self.f.select()
  files={'Episode_Research_Brief_synthetic_E1.md':(self.root/'brief.md').read_bytes()}
  for p in (self.root/'evidence').rglob('*'):
   if p.is_file():files[p.relative_to(self.root).as_posix()]=p.read_bytes()
  if extra:files.update(extra)
  pack=self.root/'bound.zip'
  with zipfile.ZipFile(pack,'w') as z:
   for n,b in files.items():z.writestr(n,b)
  # Test only the status consumer's actual bound-ZIP input, not full pack authorization.
  (self.root/'OFFLINE_AUTHORING.json').unlink()
  (self.root/'PROJECT.json').write_text(json.dumps({'research_pack':{'file':'bound.zip','sha256':S.H(pack.read_bytes())}}))
  return pack
 def cli(self,script):
  r=subprocess.run([sys.executable,'-B',str(script),'status',str(self.root)],cwd=self.root,capture_output=True,text=True,timeout=60)
  self.assertNotIn('Traceback',r.stderr);return r,json.loads(r.stdout)
 def test_actual_canonical_frontdoor_bound_pack(self):
  self.bind();r=subprocess.run([sys.executable,'-B',str(R/'run.py'),'research','status',str(self.root)],cwd=self.root,capture_output=True,text=True,timeout=60)
  self.assertEqual(r.returncode,0,r.stderr+r.stdout);d=json.loads(r.stdout);self.assertTrue(d['ready_for_research_review']);self.assertFalse(d['research_complete']);self.assertFalse(d['production_authorized'])
 def test_actual_both_role_zip_extractions(self):
  self.bind()
  with tempfile.TemporaryDirectory() as td:
   for a,role in [('ai1','AI1_Research_Agent'),('ai2','AI2_Pipeline_Agent')]:
    p=Path(td)/(a+'.zip');M.export_agent(a,p,R)
    dest=Path(td)/a
    with zipfile.ZipFile(p) as z:z.extractall(dest)
    r,d=self.cli(dest/role/'research_stage.py');self.assertEqual(r.returncode,0,r.stderr);self.assertTrue(d['ready_for_research_review']);self.assertFalse(d['production_authorized'])
 def test_missing_owner_transcript_still_stops(self):
  self.bind('missing');d=S.project_status(self.root);self.assertEqual(d['status'],'WAITING_OWNER_TRANSCRIPTS');self.assertEqual(d['owner_request'][0]['video_id'],self.f.video_id);self.assertFalse(d['production_authorized'])
 def test_changed_bound_zip_is_refused(self):
  p=self.bind();p.write_bytes(p.read_bytes()+b'changed');d=S.project_status(self.root);self.assertEqual(d['status'],'BLOCKED_INVALID_RESEARCH_EVIDENCE');self.assertIn('Changed research evidence',d['reason'])
 def test_unsafe_archive_path_is_refused(self):
  self.bind(extra={'../escape.txt':b'SYNTHETIC'});self.assertEqual(S.project_status(self.root)['status'],'BLOCKED_INVALID_RESEARCH_EVIDENCE')
 def test_case_colliding_members_are_refused(self):
  self.bind(extra={'DUP.txt':b'A','dup.txt':b'B'});self.assertEqual(S.project_status(self.root)['status'],'BLOCKED_INVALID_RESEARCH_EVIDENCE')
 def test_readonly_preserves_project_and_unknown(self):
  self.bind();(self.root/'usage.json').write_text('{"historical_usage":"UNKNOWN","lifetime":null}')
  before={p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*') if p.is_file()}
  S.project_status(self.root)
  after={p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*') if p.is_file()}
  self.assertEqual(before,after)
if __name__=='__main__':unittest.main(verbosity=2)
