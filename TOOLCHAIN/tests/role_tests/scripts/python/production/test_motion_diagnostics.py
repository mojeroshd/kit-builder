import json,subprocess,tempfile,unittest
from pathlib import Path
from tools.motion_diagnostics import capture,compare,event_frames,probe,signature
class MotionDiagnosticTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.media=Path(cls.tmp.name)
  for name,color,size in [('a','black','32x16'),('b','white','32x16'),('c','black','16x16')]:
   subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={color}:s={size}:r=6:d=1','-c:v','libx264','-qp','18','-g','1','-pix_fmt','yuv420p','-threads','1',str(cls.media/(name+'.mp4'))],check=True)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def setUp(self):self.tmp2=tempfile.TemporaryDirectory();self.root=Path(self.tmp2.name)
 def tearDown(self):self.tmp2.cleanup()
 def snap(self):return capture(self.media/'a.mp4',self.root/'ref',[0,2,5],onion=[0,2,5])
 def test_capture_real_media(self):
  r=self.snap();self.assertEqual(r['approval']['status'],'UNAPPROVED');self.assertFalse(r['publish_ready']);self.assertTrue((self.root/'ref/strip.png').exists());self.assertTrue((self.root/'ref/onion.png').exists())
 def test_same_media_match_not_approval(self):self.snap();r=compare(self.root/'ref',self.media/'a.mp4',self.root/'diff');self.assertEqual(r['result'],'PIXEL_MATCH');self.assertEqual(r['reference_status'],'UNAPPROVED');self.assertFalse(r['publish_ready'])
 def test_actual_change_and_diff_image(self):self.snap();r=compare(self.root/'ref',self.media/'b.mp4',self.root/'diff');self.assertEqual(r['result'],'CHANGE_DETECTED');self.assertGreater(r['frames'][0]['changed_pixels'],0);self.assertTrue((self.root/'diff/diff-000000.png').exists())
 def test_geometry_mismatch(self):self.snap();self.assertRaises(ValueError,compare,self.root/'ref',self.media/'c.mp4',self.root/'diff')
 def test_duplicate_frames(self):self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[0,0])
 def test_boolean_frame(self):self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[True])
 def test_out_of_range(self):self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[6])
 def test_empty_capture(self):self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[])
 def test_no_overwrite(self):self.snap();self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[0])
 def test_compare_no_overwrite(self):self.snap();compare(self.root/'ref',self.media/'a.mp4',self.root/'diff');self.assertRaises(ValueError,compare,self.root/'ref',self.media/'a.mp4',self.root/'diff')
 def test_onion_subset(self):self.assertRaises(ValueError,capture,self.media/'a.mp4',self.root/'ref',[0],onion=[0,2])
 def test_snapshot_hash_tamper(self):self.snap();(self.root/'ref/frame-000000.png').write_bytes(b'bad');self.assertRaises(ValueError,compare,self.root/'ref',self.media/'a.mp4',self.root/'diff')
 def test_manifest_hash_tamper(self):
  self.snap();p=self.root/'ref/snapshot.json';r=json.loads(p.read_text());r['video']['width']=88;p.write_text(json.dumps(r));self.assertRaises(ValueError,compare,self.root/'ref',self.media/'a.mp4',self.root/'diff')
 def test_path_traversal_even_with_resigned_manifest(self):
  self.snap();p=self.root/'ref/snapshot.json';r=json.loads(p.read_text());r['frames'][0]['file']='../x.png';r['reference_set_sha256']=signature(r);p.write_text(json.dumps(r));self.assertRaises(ValueError,compare,self.root/'ref',self.media/'a.mp4',self.root/'diff')
 def test_unbound_claimed_approval_blocks(self):
  self.snap();p=self.root/'ref/snapshot.json';r=json.loads(p.read_text());r['approval']={'status':'APPROVED','approved_by':'tester','scope':'Frames'};p.write_text(json.dumps(r));self.assertRaises(ValueError,compare,self.root/'ref',self.media/'a.mp4',self.root/'diff')
 def test_bound_claimed_approval_stays_unverified(self):
  self.snap();p=self.root/'ref/snapshot.json';r=json.loads(p.read_text());r['approval']={'status':'APPROVED','approved_by':'test-only','scope':'synthetic frame pixels only','reference_set_sha256':r['reference_set_sha256']};p.write_text(json.dumps(r));q=compare(self.root/'ref',self.media/'a.mp4',self.root/'diff');self.assertEqual(q['approval_authenticity'],'UNVERIFIED');self.assertFalse(q['publish_ready'])
 def test_boundary_dense_sampling(self):
  info=probe(self.media/'a.mp4');plan={'windows':{'X':{'local_duration_frames':6,'presentation_events':[{'start':2,'end':4}],'reveal_plan':[{'first_visible_frame':1,'fully_visible_frame':2}]}}};self.assertEqual(event_frames(plan,'X',0,info),[0,1,2,3,4,5])
 def test_boundary_window_bounds(self):self.assertRaises(ValueError,event_frames,{'windows':{'X':{'local_duration_frames':7}}},'X',0,probe(self.media/'a.mp4'))
 def test_unknown_window(self):self.assertRaises(ValueError,event_frames,{'windows':{}},'X',0,probe(self.media/'a.mp4'))
 def test_offset_boolean(self):self.assertRaises(ValueError,event_frames,{'windows':{}},'X',True,probe(self.media/'a.mp4'))
if __name__=='__main__':unittest.main()
