"""Behavioral regression tests for independent audit F01-F06. No approval/render claim."""
import copy,hashlib,json,subprocess,tempfile,unittest,zlib,struct,shutil
from pathlib import Path
from check_motion_profile import inspect_profile
from check_motion_approval import source_baseline
from check_direction_contract import inspect_direction
from check_motion_timeline import inspect_timeline
from tools.check_motion_hold import inspect
ROOT=Path(__file__).parent
class Fixture(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.data=self.root/'src/data';self.data.mkdir(parents=True)
  self.meta={'fps':30,'motion_profile':'explanatory-dark-gold@0.1.0','motion_direction_version':'0.2.0','run_key':'RUN-20261013-audit-e1'}
  self.w=copy.deepcopy(json.loads((ROOT/'SKILLS/explanatory-motion/direction-window.example.json').read_text())['window_extension'])
  self.w.update({'span_ids':['1.1'],'relation':'transfer','expected_inference':'Receipt reaches Treasury.','encoding_risk':'Not automatically earmarked.','claim_refs':['CLM-12'],'source_refs':['SRC-1'],'necessary_text':['Treasury'],'motion_intervals':[{'start':0,'end':90}],'holds':[{'start':90,'end':180,'space':'whole-frame'}]})
  self.plan={'schema_version':'motion-plan-0.1','profile':self.meta['motion_profile'],'direction_version':'0.2.0','status':'READY_FOR_SAMPLE','run_key':self.meta['run_key'],'windows':{'Shot_1_1':self.w},'sample_approval':{'status':'PENDING'}}
  self.put('spans.json',{'spans':[{'shot_id':'1.1','composition_key':'Shot_1_1'}]});self.put('cinema.json',{'windows':{'Shot_1_1':{'transition_in':'cut'}}});self.timing(6);self.save()
 def tearDown(self):self.tmp.cleanup()
 def put(self,n,x):(self.data/n).write_text(json.dumps(x))
 def save(self):self.put('meta.json',self.meta);self.put('motion-plan.json',self.plan)
 def timing(self,d,fps=30,measured=False):
  x={'fps':fps,'estimated':not measured,'run_key':self.meta['run_key'],'audio':{'file':'audio/narration.wav','duration_seconds':d},'spans':[{'shot_id':'1.1','start_seconds':0,'end_seconds':d}]};self.put('timing.json' if measured else 'timing.estimated.json',x)
 def gate(self,rollout=False):self.save();return inspect_profile(self.root,require_approval=rollout)
 def approved(self,scope='full-rollout'):
  media=self.root/'out/sample.bin';media.parent.mkdir(exist_ok=True);media.write_bytes(b'synthetic fixture only')
  self.plan['status']='SAMPLE_APPROVED';self.save()
  self.plan['sample_approval']={'binding_version':'0.2.0','status':'APPROVED','profile':self.meta['motion_profile'],'run_key':self.meta['run_key'],'sample_file':'out/sample.bin','sample_sha256':hashlib.sha256(media.read_bytes()).hexdigest(),'source_baseline_sha256':source_baseline(self.root)['sha256'],'scope':scope,'approved_by':'synthetic test fixture'};self.save()
class ApprovalRepairs(Fixture):
 def test_matching_full_scope_structural_only(self):
  self.approved();d=self.gate(True);self.assertEqual(d['errors'],[]);self.assertFalse(d['publish_ready']);self.assertEqual(d['approval_authenticity'],'UNVERIFIED')
 def test_sample_only_blocks_rollout(self):self.approved('sample-only');self.assertTrue(any('sample-only' in x for x in self.gate(True)['errors']))
 def test_sample_only_valid_for_sample(self):self.approved('sample-only');self.assertEqual(self.gate()['errors'],[])
 def test_missing_sample_blocks(self):self.approved();(self.root/'out/sample.bin').unlink();self.assertTrue(self.gate(True)['errors'])
 def test_sample_bytes_change_blocks(self):self.approved();(self.root/'out/sample.bin').write_bytes(b'different');self.assertTrue(self.gate(True)['errors'])
 def test_source_edit_blocks(self):
  p=self.root/'src/scene.tsx';p.write_text('STYLE_A');self.approved();p.write_text('STYLE_B');self.assertTrue(any('baseline mismatch' in x for x in self.gate(True)['errors']))
 def test_new_source_blocks(self):self.approved();(self.root/'src/new.tsx').write_text('x');self.assertTrue(self.gate(True)['errors'])
 def test_removed_source_blocks(self):
  p=self.root/'src/scene.tsx';p.write_text('x');self.approved();p.unlink();self.assertTrue(self.gate(True)['errors'])
 def test_locked_data_change_blocks(self):self.approved();self.meta['width']=1280;self.assertTrue(self.gate(True)['errors'])
 def test_plan_edit_blocks(self):self.approved();self.w['encoding_risk']='Changed interpretation';self.assertTrue(self.gate(True)['errors'])
 def test_public_asset_edit_blocks(self):
  p=self.root/'public/asset.svg';p.parent.mkdir();p.write_text('a');self.approved();p.write_text('b');self.assertTrue(self.gate(True)['errors'])
 def test_status_transition_no_recursive_hash(self):self.approved();self.plan['status']='READY_FOR_REVIEW';self.assertEqual(self.gate(True)['errors'],[])
 def test_unknown_scope_blocks(self):self.approved('sample only');self.assertTrue(self.gate(True)['errors'])
 def test_legacy_unbound_blocks(self):self.approved();self.plan['sample_approval'].pop('binding_version');self.assertTrue(self.gate(True)['errors'])
 def test_sample_traversal_blocks(self):self.approved();self.plan['sample_approval']['sample_file']='../outside.mp4';self.assertTrue(self.gate(True)['errors'])
 def test_run_key_mismatch_blocks(self):self.approved();self.plan['sample_approval']['run_key']='RUN-other';self.assertTrue(self.gate(True)['errors'])
class RoutingRepairs(Fixture):
 def test_plan_only_unknown_blocks(self):self.meta.pop('motion_direction_version');self.plan['direction_version']='99.0.0';d=self.gate();self.assertTrue(d['errors']);self.assertIsNotNone(d['direction_contract'])
 def test_null_declaration_blocks(self):self.meta.pop('motion_direction_version');self.plan['direction_version']=None;self.assertTrue(self.gate()['errors'])
 def test_plan_only_known_blocks(self):self.meta.pop('motion_direction_version');self.assertTrue(self.gate()['errors'])
 def test_meta_only_blocks(self):self.plan.pop('direction_version');self.assertTrue(self.gate()['errors'])
 def test_mismatch_blocks(self):self.plan['direction_version']='0.1.0';self.assertTrue(self.gate()['errors'])
 def test_both_absent_legacy(self):self.meta.pop('motion_direction_version');self.plan.pop('direction_version');(self.data/'timing.estimated.json').unlink();d=self.gate();self.assertEqual(d['errors'],[]);self.assertIsNone(d['direction_contract'])
 def test_both_matching_valid(self):self.assertEqual(self.gate()['errors'],[])
class TimelineRepairs(Fixture):
 def test_short_real_window_blocks(self):self.timing(1);self.assertTrue(any('runtime 30' in x for x in self.gate()['errors']))
 def test_missing_timing_blocks(self):(self.data/'timing.estimated.json').unlink();self.assertTrue(self.gate()['errors'])
 def test_fps_mismatch_blocks(self):self.timing(6,24);self.assertTrue(self.gate()['errors'])
 def test_measured_replaces_estimate(self):self.timing(1,measured=True);self.assertTrue(self.gate()['errors'])
 def test_valid_measured_timing(self):self.timing(6,measured=True);self.assertEqual(self.gate()['errors'],[])
 def test_wrong_clock_blocks(self):self.w['clock']='scene-local';self.assertTrue(self.gate()['errors'])
 def test_direct_direction_cannot_skip_timeline(self):self.timing(1);self.save();self.assertTrue(inspect_direction(self.root)['errors'])
 def test_nonfinite_timing_blocks(self):self.timing(float('nan'));self.assertTrue(self.gate()['errors'])
 def test_order_mismatch_blocks(self):self.put('timing.estimated.json',{'fps':30,'audio':{'duration_seconds':6},'spans':[{'shot_id':'other','start_seconds':0,'end_seconds':6}]});self.assertTrue(self.gate()['errors'])
 def test_js_rounding_at_half_frame(self):
  # Deliberately timeline-only: 1.5 frames rounds up to 2, unlike Python bankers' rounding.
  self.timing(1.5/30);self.w.update({'local_duration_frames':2,'motion_intervals':[],'attention':[],'holds':[{'start':0,'end':2}]});self.save();d=inspect_timeline(self.root,self.meta,self.plan);self.assertEqual(d['errors'],[]);self.assertEqual(d['windows']['Shot_1_1']['duration'],2)
 def two(self):
  self.put('spans.json',{'spans':[{'shot_id':'1.1','composition_key':'Shot_1_1'},{'shot_id':'1.2','composition_key':'Shot_1_2'}]});self.put('timing.estimated.json',{'fps':30,'estimated':True,'audio':{'duration_seconds':12},'spans':[{'shot_id':'1.1','start_seconds':0,'end_seconds':6},{'shot_id':'1.2','start_seconds':6,'end_seconds':12}]});self.put('cinema.json',{'windows':{'Shot_1_1':{'transition_in':'cut'},'Shot_1_2':{'transition_in':'blur-dissolve'}}});self.plan['windows']['Shot_1_2']=copy.deepcopy(self.w);self.save()
 def test_outgoing_transition_hold_blocks(self):self.two();d=inspect_timeline(self.root,self.meta,self.plan);self.assertTrue(any('transition lead/tail' in x for x in d['errors']))
 def test_incoming_transition_hold_blocks(self):
  self.two();self.plan['windows']['Shot_1_1']['holds']=[{'start':90,'end':171}];self.plan['windows']['Shot_1_2']['holds']=[{'start':0,'end':20}];self.assertTrue(inspect_timeline(self.root,self.meta,self.plan)['errors'])
 def test_safe_hold_boundaries_pass(self):
  self.two();self.plan['windows']['Shot_1_1']['holds']=[{'start':90,'end':171}];self.plan['windows']['Shot_1_2']['holds']=[{'start':9,'end':180}];self.assertEqual(inspect_timeline(self.root,self.meta,self.plan)['errors'],[])
 def test_transition_constants_match_runtime(self):
  from check_motion_timeline import TRANSITIONS
  import re
  text=(ROOT/'EPISODE_SKELETON/src/cinema/direction.ts').read_text().split('DEFAULT_TRANSITION_FRAMES')[1].split('};')[0]
  self.assertEqual({k:int(v) for k,v in re.findall(r"'([^']+)':\s*(\d+)",text)},TRANSITIONS)

def png(path,w=16,h=16,alpha=255):
 # Standard-library PNG fixture encoder avoids adding Pillow as a toolchain dependency.
 def chunk(t,d):return struct.pack('!I',len(d))+t+d+struct.pack('!I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\0'+bytes([255,0,0,alpha])*w for _ in range(h))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
class HoldRepairs(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);png(self.root/'frame-000000.png');png(self.root/'frame-000001.png')
 def tearDown(self):self.tmp.cleanup()
 def test_equal_rgba(self):d=inspect(self.root,0,2);self.assertTrue(d['exact_hold']);self.assertTrue(d['alpha_compared'])
 def test_alpha_change(self):png(self.root/'frame-000001.png',alpha=0);self.assertEqual(inspect(self.root,0,2)['result'],'CHANGE_DETECTED')
 def test_missing_frame_not_renumbered(self):(self.root/'frame-000001.png').rename(self.root/'frame-000003.png');self.assertRaises(ValueError,inspect,self.root,0,2)
 def test_numeric_not_lexical_order(self):
  for p in self.root.glob('*.png'):p.unlink()
  png(self.root/'frame-9.png');png(self.root/'frame-10.png');d=inspect(self.root,9,11);self.assertEqual(d['frame_files'],{'9':'frame-9.png','10':'frame-10.png'})
 def test_explicit_capture_offset(self):d=inspect(self.root,100,102,frame_offset=100);self.assertEqual(d['interval'],[100,102])
 def test_offset_not_guessed(self):self.assertRaises(ValueError,inspect,self.root,100,102)
 def test_duplicate_ids(self):png(self.root/'frame-1.png');self.assertRaises(ValueError,inspect,self.root,0,2)
 def test_ambiguous_filename(self):png(self.root/'random.png');self.assertRaises(ValueError,inspect,self.root,0,2)
 def test_source_resolution_change(self):png(self.root/'frame-000001.png',w=18);self.assertRaises(ValueError,inspect,self.root,0,2)
 def test_roi_outside_right(self):self.assertRaises(ValueError,inspect,self.root,0,2,[100,0,4,4])
 def test_roi_outside_bottom(self):self.assertRaises(ValueError,inspect,self.root,0,2,[0,100,4,4])
 def test_roi_too_large(self):self.assertRaises(ValueError,inspect,self.root,0,2,[0,0,17,16])
 def test_roi_negative(self):self.assertRaises(ValueError,inspect,self.root,0,2,[-1,0,4,4])
 def test_roi_noninteger(self):self.assertRaises(ValueError,inspect,self.root,0,2,[0,0,4.5,4])
 def test_roi_edge_valid(self):self.assertTrue(inspect(self.root,0,2,[12,12,4,4])['exact_hold'])
 def test_roi_odd_pixel_exact(self):d=inspect(self.root,0,2,[1,1,3,3]);self.assertEqual(d['compared_dimensions'],[3,3]);self.assertTrue(d['exact_hold'])
 def video(self):
  p=self.root/'hold.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=black:s=16x16:r=30:d=0.2','-c:v','libx264','-threads','1',str(p)],check=True);return p
 def test_video_valid(self):self.assertTrue(inspect(self.video(),0,2)['exact_hold'])
 def test_video_roi_invalid(self):self.assertRaises(ValueError,inspect,self.video(),0,2,[100,100,4,4])
 def test_video_missing_frames(self):self.assertRaises(ValueError,inspect,self.video(),0,50)
 def test_cli_missing_error(self):
  (self.root/'frame-000001.png').unlink();out=self.root/'report.json';d=subprocess.run(['python',str(ROOT/'tools/check_motion_hold.py'),str(self.root),'--start','0','--end','2','--out',str(out)],capture_output=True);self.assertNotEqual(d.returncode,0);self.assertEqual(json.loads(out.read_text())['result'],'ERROR')
if __name__=='__main__':unittest.main()
