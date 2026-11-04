import json, tempfile, unittest
from pathlib import Path
import check as C, parse as P
from check_motion_profile import inspect_profile, PROFILE
from tools.check_motion_hold import compare
ROOT=Path(__file__).resolve().parent
class MotionSystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.plan={'schema_version':'motion-plan-0.1','profile':PROFILE,'status':'READY_FOR_SAMPLE','run_key':'RUN-20261013-test-e1','windows':{'Shot_1_1':{'span_ids':['1.1'],'claim_refs':['CLM-1'],'source_refs':['SRC-1'],'relation':'transfer','expected_inference':'A supported transfer reaches its destination','encoding_risk':'May be mistaken for an exact amount','necessary_text':['Institution'],'motion_intervals':[{'start':0,'end':30}],'holds':[{'start':30,'end':60,'space':'whole-frame'}]}},'sample_approval':{'status':'PENDING'}}
        self.write('meta.json',{'run_key':self.plan['run_key'],'motion_profile':PROFILE})
        self.write('cinema.json',{'windows':{'Shot_1_1':{}}});self.write('spans.json',{'spans':[{'shot_id':'1.1','composition_key':'Shot_1_1'}]});self.save()
    def tearDown(self):self.tmp.cleanup()
    def write(self,name,d):
        p=self.root/'src/data'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d))
    def save(self):self.write('motion-plan.json',self.plan)
    def gate(self):self.save();return inspect_profile(self.root)
    def test_valid_plan_is_config_only(self):
        d=self.gate();self.assertEqual(d['errors'],[]);self.assertFalse(d['publish_ready']);self.assertEqual(d['semantic_quality'],'UNVERIFIED')
    def test_missing_plan_blocks(self):
        (self.root/'src/data/motion-plan.json').unlink();self.assertTrue(inspect_profile(self.root)['errors'])
    def test_draft_blocks(self):self.plan['status']='DRAFT';self.assertTrue(self.gate()['errors'])
    def test_wrong_profile_blocks(self):self.plan['profile']='other';self.assertTrue(self.gate()['errors'])
    def test_wrong_run_key_blocks(self):self.plan['run_key']='RUN-other';self.assertTrue(self.gate()['errors'])
    def test_missing_window_blocks(self):self.plan['windows']={};self.assertTrue(self.gate()['errors'])
    def test_span_ownership_blocks(self):self.plan['windows']['Shot_1_1']['span_ids']=['9.9'];self.assertTrue(self.gate()['errors'])
    def test_placeholder_blocks(self):self.plan['windows']['Shot_1_1']['expected_inference']='REPLACE_X';self.assertTrue(self.gate()['errors'])
    def test_overlap_blocks(self):self.plan['windows']['Shot_1_1']['holds'][0]['start']=29;self.assertTrue(self.gate()['errors'])
    def test_nonfinite_or_bool_interval_blocks(self):self.plan['windows']['Shot_1_1']['motion_intervals'][0]['end']=True;self.assertTrue(self.gate()['errors'])
    def test_missing_sources_blocks(self):self.plan['windows']['Shot_1_1']['source_refs']=[];self.assertTrue(self.gate()['errors'])
    def test_missing_approval_blocks_rollout(self):self.plan['status']='READY_FOR_REVIEW';self.assertTrue(self.gate()['errors'])
    def test_recorded_approval_is_not_authenticated(self):
        # Synthetic fixture is structural only, never a real user/media approval.
        from check_motion_approval import source_baseline
        import hashlib
        p=self.root/'out/sample.bin';p.parent.mkdir();p.write_bytes(b'synthetic artifact fixture')
        self.plan['status']='SAMPLE_APPROVED';self.save()
        self.plan['sample_approval']={'binding_version':'0.2.0','status':'APPROVED','profile':PROFILE,'run_key':self.plan['run_key'],'sample_file':'out/sample.bin','sample_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_baseline_sha256':source_baseline(self.root)['sha256'],'approved_by':'synthetic test record','scope':'sample-only'}
        d=self.gate();self.assertEqual(d['errors'],[]);self.assertEqual(d['approval_authenticity'],'UNVERIFIED')
    def test_exact_hold(self):self.assertTrue(compare([(0,b'abc'),(1,b'abc')])['exact_hold'])
    def test_changed_hold(self):self.assertFalse(compare([(0,b'abc'),(1,b'abd')])['exact_hold'])
    def test_single_frame_not_proof(self):
        with self.assertRaises(ValueError):compare([(0,b'abc')])
    def test_legacy_header_accepted_without_rewrite(self):
        header={'Pipeline Version':P.LEGACY_VERSION,'Run Key':'RUN-20261013-test-e1','Revision':'1','Status':'DRAFT'}
        rep=C.Report();C.check_header('fixture',header,rep);self.assertFalse(any('Pipeline Version' in e for e in rep.errors))
    def test_unknown_header_still_blocked(self):
        rep=C.Report();C.check_header('fixture',{'Pipeline Version':'Pipeline v3.6','Run Key':'RUN-20261013-test-e1','Revision':'1','Status':'DRAFT'},rep);self.assertTrue(any('Pipeline Version' in e for e in rep.errors))
    def test_motion_engine_not_waived(self):
        p=self.root/'src/scenes/Shot_1_1.tsx';p.parent.mkdir(parents=True);p.write_text("import {MotionStage} from '../cinema';\nexport const Shot_1_1 = () => <MotionStage />;\n")
        rep=C.Report();stats={};C.check_shot_files(str(self.root),['Shot_1_1'],rep,stats)
        self.assertEqual(stats['engine_share_pct'],100);self.assertTrue(any('code lines' in e for e in rep.errors))
    def test_adoption_gate_is_integrated(self):
        self.write('meta.json',{'run_key':self.plan['run_key'],'motion_profile':PROFILE})
        self.plan['status']='DRAFT';self.save()
        rep=C.Report();C.check_cinema(str(self.root),rep)
        self.assertTrue(any('motion-profile:' in e for e in rep.errors))
    def test_legacy_export_preserves_version(self):
        self.assertIn('field(P.header_fields(read_text(board_path)), "Pipeline Version") or P.VERSION',Path(C.__file__).read_text())
    def test_profile_suppresses_global_varying_grain(self):
        self.assertIn("!('motion_profile' in episodeMeta)",(ROOT/'EPISODE_SKELETON/src/Episode.tsx').read_text())
    def test_rollout_requires_approval(self):
        self.assertTrue(inspect_profile(self.root,require_approval=True)['errors'])
    def test_legacy_cli_report_and_export_identity(self):
        from test_autonomous_workflow import AutonomousWorkflowTests,NAMES
        fixture=AutonomousWorkflowTests('test_real_cli_chain_finishes_without_tts_and_hashes_match');fixture.setUp()
        try:
            for name in NAMES:
                path=fixture.folder/name;path.write_text(path.read_text().replace(P.VERSION,P.LEGACY_VERSION))
            fixture.gate('text',stamp=True)
            before={name:(fixture.folder/name).read_bytes() for name in NAMES}
            d=fixture.gate('all');self.assertEqual(d['pipeline_version'],P.LEGACY_VERSION);self.assertEqual(d['tool_version'],P.VERSION)
            self.assertEqual(before,{name:(fixture.folder/name).read_bytes() for name in NAMES})
            self.assertFalse(d['publish_ready'])
        finally:fixture.doCleanups()
    def test_skill_mirrors(self):
        for p in (ROOT/'SKILLS/explanatory-motion').iterdir():self.assertEqual(p.read_bytes(),(ROOT.parent/'AI1_Research_Agent/SKILLS_REF/explanatory-motion'/p.name).read_bytes())
if __name__=='__main__':unittest.main()
