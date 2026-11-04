"""Synthetic auxiliary helper tests, NOT actual scene render/hold acceptance."""
import sys,tempfile,unittest,subprocess,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'tools'))
import image_evidence_workbench as w
class WorkbenchTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.r=Path(self.tmp.name)
 def tearDown(self):self.tmp.cleanup()
 def image(self,n='0.png',alpha=255,width=2):
  p=self.r/n;w.png(p,bytes([80,90,100,alpha])*(width*2),width,2);return p
 def test_01_alpha_detected(self):
  d,p=w.difference(bytes([1,2,3,0]),bytes([1,2,3,255]),1,1);self.assertEqual(d['alpha_changed_pixels'],1);self.assertEqual(d['changed_pixels'],1)
 def test_02_invalid_roi(self):
  for r in [[2,0,1,1],[-1,0,1,1],[0,0,0,1],[True,0,1,1]]:
   with self.assertRaises(ValueError):w.roi_valid(r,2,2)
 def test_03_buffer_size(self):
  with self.assertRaises(ValueError):w.difference(b'123',b'123',1,1)
 def test_04_missing_actual_id(self):
  self.image('0.png');self.image('3.png')
  with self.assertRaises(ValueError):w.numbered(self.r,[0,1])
 def test_05_duplicate_id_names(self):
  self.image('1.png');self.image('frame-1.png')
  with self.assertRaises(ValueError):w.numbered(self.r,[1])
 def test_06_repeated_request_id(self):
  with self.assertRaises(ValueError):w.numbered(self.r,[1,1])
 def test_07_id_order_not_index(self):
  self.image('3.png');self.image('0.png');self.assertEqual([i for i,p in w.numbered(self.r,[3,0])],[3,0])
 def test_08_preserves_inputs_and_detects_alpha(self):
  a=self.image('0.png',0);b=self.image('1.png',255);ha=w.sha(a.read_bytes());d=w.generate('diff',self.r/'diff',before=a,after=b);self.assertEqual(d['difference']['alpha_changed_pixels'],4);self.assertEqual(ha,w.sha(a.read_bytes()));self.assertFalse(d['publish_ready']);self.assertEqual(d['hold_validation'],'NOT_PERFORMED');self.assertTrue((self.r/'diff/difference.png').is_file())
 def test_09_dimension_mismatch(self):
  a=self.image();b=self.image('1.png',width=3)
  with self.assertRaises(ValueError):w.generate('diff',self.r/'bad',before=a,after=b)
  self.assertFalse((self.r/'bad').exists())
 def test_10_no_overwrite(self):
  with self.assertRaises(ValueError):w.generate('inventory',self.r,inputs=[self.image()])
 def test_11_symlink_input(self):
  a=self.image();p=self.r/'link.png';p.symlink_to(a)
  with self.assertRaises(ValueError):w.local_png(p)
 def test_12_signature_rejected(self):
  p=self.r/'bad.png';p.write_text('not png')
  with self.assertRaises(ValueError):w.local_png(p)
 def test_13_sheet_native_and_ids(self):
  self.image('0.png');self.image('3.png');d=w.generate('sheet',self.r/'sheet',folder=self.r,ids=[3,0]);self.assertEqual([c['frame_id'] for c in d['cells']],[3,0]);self.assertEqual(d['outputs'][0]['width'],4);self.assertEqual(d['outputs'][0]['height'],2);self.assertEqual(d['kind'],'DERIVATIVE_ONLY_NEVER_HOLD_GATE')
 def test_14_equal_images_not_gate(self):
  a=self.image();b=self.image('1.png');d=w.generate('diff',self.r/'same',before=a,after=b);self.assertEqual(d['difference']['changed_pixels'],0);self.assertNotIn('exact_hold',d);self.assertEqual(d['generation_status'],'COMPLETED_NOT_ACCEPTANCE')
 def test_15_cli_changed_exit_means_generated(self):
  a=self.image(alpha=0);b=self.image('1.png');p=subprocess.run([sys.executable,str(Path(w.__file__)),'diff','--before',str(a),'--after',str(b),'--out',str(self.r/'cli')],capture_output=True,text=True);self.assertEqual(p.returncode,0);self.assertIn('NOT_HOLD',p.stdout)
 def test_16_cli_missing_id_errors(self):
  self.image();p=subprocess.run([sys.executable,str(Path(w.__file__)),'sheet','--frames',str(self.r),'--ids','0','1','--out',str(self.r/'bad')],capture_output=True,text=True);self.assertEqual(p.returncode,1);self.assertFalse((self.r/'bad').exists())
if __name__=='__main__':unittest.main()
