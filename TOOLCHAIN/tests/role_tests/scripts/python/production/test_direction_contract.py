import copy,csv,json,shutil,subprocess,tempfile,unittest
from pathlib import Path
from check_direction_contract import inspect_direction
from check_motion_profile import inspect_profile,PROFILE
from tools.prepare_comprehension_test import prepare
ROOT=Path(__file__).resolve().parent
class DirectionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.media_tmp=tempfile.TemporaryDirectory();cls.media=Path(cls.media_tmp.name)
        for name,color in [('a','black'),('b','white')]:
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={color}:s=32x32:r=30:d=1','-c:v','libx264','-pix_fmt','yuv420p','-threads','1',str(cls.media/(name+'.mp4'))],check=True)
    @classmethod
    def tearDownClass(cls):cls.media_tmp.cleanup()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.meta={'run_key':'RUN-20261013-test-e1','motion_profile':PROFILE,'motion_direction_version':'0.2.0','fps':30}
        self.w=copy.deepcopy(json.loads((ROOT/'SKILLS/explanatory-motion/direction-window.example.json').read_text())['window_extension'])
        self.w.update({'span_ids':['1.1'],'relation':'transfer','expected_inference':'Receipt reaches Treasury.','encoding_risk':'Not automatically earmarked.','claim_refs':['CLM-12'],'source_refs':['SRC-1'],'necessary_text':['Treasury'],'motion_intervals':[{'start':0,'end':90}],'holds':[{'start':90,'end':180,'space':'whole-frame'}]})
        self.plan={'schema_version':'motion-plan-0.1','profile':PROFILE,'direction_version':'0.2.0','status':'READY_FOR_SAMPLE','run_key':self.meta['run_key'],'windows':{'Shot_1_1':self.w},'sample_approval':{'status':'PENDING'}}
        self.put('timing.estimated.json',{'estimated':True,'fps':30,'audio':{'duration_seconds':6},'spans':[{'shot_id':'1.1','start_seconds':0,'end_seconds':6}]});self.put('meta.json',self.meta);self.put('spans.json',{'spans':[{'shot_id':'1.1','composition_key':'Shot_1_1'}]});self.put('cinema.json',{'windows':{'Shot_1_1':{'transition_in':'cut'}}});self.save()
        (self.root/'out').mkdir();shutil.copyfile(self.media/'a.mp4',self.root/'out/a.mp4');shutil.copyfile(self.media/'b.mp4',self.root/'out/b.mp4')
    def tearDown(self):self.temp.cleanup()
    def put(self,name,data):
        p=self.root/'src/data'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data))
    def save(self):self.put('motion-plan.json',self.plan)
    def gate(self):self.save();return inspect_direction(self.root)
    def bad(self):self.assertTrue(self.gate()['errors'])
    def pair(self):
        self.plan['comprehension_pairs']=[{'window':'Shot_1_1','changed_decisions':['boundary visibility'],'variants':[{'media_file':'out/a.mp4','locked_payload_sha256':'a'*64},{'media_file':'out/b.mp4','locked_payload_sha256':'a'*64}]}];self.save()
    def test_valid_is_intent_only(self):
        d=self.gate();self.assertEqual(d['errors'],[]);self.assertFalse(d['publish_ready']);self.assertEqual(d['human_comprehension'],'UNVERIFIED')
    def test_unknown_verb(self):self.w['verb']['id']='magic';self.bad()
    def test_relation_mismatch(self):self.w['relation']='comparison';self.bad()
    def test_state_placeholder(self):self.w['verb']['after']='REPLACE_X';self.bad()
    def test_minimum_referents(self):self.w['entities']=self.w['entities'][:1];self.bad()
    def test_duplicate_entity(self):self.w['entities'].append(self.w['entities'][0]);self.bad()
    def test_unknown_identity(self):self.w['verb']['identity_tracks'][0]['entity_id']='missing';self.bad()
    def test_empty_identity_cues(self):self.w['verb']['identity_tracks'][0]['cues']=[];self.bad()
    def test_unsupported_claim_ref(self):self.w['verb']['supported_by']=['CLM-99'];self.bad()
    def test_missing_invariant(self):self.w['verb']['invariants']=[];self.bad()
    def test_missing_bad_inference(self):self.w['verb']['unsupported_inferences']=[];self.bad()
    def test_attention_gap(self):self.w['attention'][1]['start']=31;self.bad()
    def test_attention_overlap(self):self.w['attention'][1]['start']=29;self.bad()
    def test_duration_boolean(self):self.w['local_duration_frames']=True;self.bad()
    def test_unknown_focus(self):self.w['attention'][0]['focus']='missing';self.bad()
    def test_justified_tracking_allowed(self):self.assertEqual(self.gate()['errors'],[])
    def test_no_secondary_reason(self):self.w['attention'][1]['supporting_cues'][0]['reason']='';self.bad()
    def test_duplicate_cue_channel(self):self.w['attention'][1]['supporting_cues'][0]['channel']='object';self.bad()
    def test_final_read_required(self):self.w['attention'][-1]['phase']='change';self.bad()
    def test_out_of_range_hold(self):self.w['holds'][0]['end']=181;self.bad()
    def test_predicted_not_observed(self):self.w['misreading_test']['status']='NOT_RUN';self.assertEqual(self.gate()['errors'],[])
    def test_recorded_without_evidence(self):self.w['misreading_test']['status']='RECORDED';self.bad()
    def test_recorded_not_auto_accepted(self):
        self.w['misreading_test'].update({'status':'RECORDED','human_evidence_refs':['actual-response-file.csv']});d=self.gate();self.assertEqual(d['errors'],[]);self.assertTrue(d['warnings']);self.assertEqual(d['human_comprehension'],'UNVERIFIED')
    def test_unrun_with_evidence_is_inconsistent(self):self.w['misreading_test']['human_evidence_refs']=['x'];self.bad()
    def test_malformed_fields_block_not_crash(self):
        self.w['attention'][0]['primary_cue']={};self.w['attention'][1]['phase']=[];self.w['holds']='oops';self.bad()
    def test_focus_group_allowed(self):self.w['focus_groups']={'pair':['receipt','treasury']};self.w['attention'][-1]['focus']='pair';self.assertEqual(self.gate()['errors'],[])
    def test_invalid_focus_group(self):self.w['focus_groups']={'pair':['missing']};self.bad()
    def test_integrated_gate(self):
        self.w['verb']['id']='bad';self.save();self.assertTrue(any(e.startswith('direction:') for e in inspect_profile(self.root)['errors']))
    def test_legacy_optout_unchanged(self):
        self.meta.pop('motion_direction_version');self.put('meta.json',self.meta);self.plan.pop('direction_version');self.w.pop('verb');self.save();d=inspect_profile(self.root);self.assertEqual(d['errors'],[]);self.assertIsNone(d['direction_contract'])
    def test_kit_neutral_and_empty_responses(self):
        self.pair();out=self.root/'kit';d=prepare(self.root,out);self.assertEqual(d['human_responses_count'],0);self.assertEqual(d['status'],'PREPARED_NOT_RUN');self.assertFalse(d['publish_ready'])
        viewer=(out/'viewer/VIEWER_PROMPT.md').read_text();self.assertNotIn(self.w['misreading_test']['wrong_inference'],viewer);self.assertNotIn(self.w['misreading_test']['expected_takeaway'],viewer)
        with (out/'viewer/RESPONSES.template.csv').open() as f:rows=list(csv.reader(f))
        self.assertEqual(len(rows),1)
        self.assertTrue((out/'reviewer/KEY.json').exists());self.assertFalse((out/'viewer/KEY.json').exists())
    def test_direction_version_mismatch(self):self.plan['direction_version']='0.1.0';self.bad()
    def test_kit_base_contract_failure_blocks(self):
        self.pair();self.plan['run_key']='RUN-other';self.save()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_requires_real_pairs(self):
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_different_payloads_blocked(self):
        self.pair();self.plan['comprehension_pairs'][0]['variants'][1]['locked_payload_sha256']='b'*64;self.save()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_more_than_one_changed_decision_blocked(self):
        self.pair();self.plan['comprehension_pairs'][0]['changed_decisions'].append('timing');self.save()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_identical_media_blocked(self):
        self.pair();self.plan['comprehension_pairs'][0]['variants'][1]['media_file']='out/a.mp4';self.save()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_traversal_blocked(self):
        self.pair();self.plan['comprehension_pairs'][0]['variants'][1]['media_file']='../escape.mp4';self.save()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
    def test_kit_no_overwrite(self):
        self.pair();out=self.root/'kit';prepare(self.root,out)
        with self.assertRaises(ValueError):prepare(self.root,out)
    def test_kit_duration_confound_blocked(self):
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=white:s=32x32:r=30:d=2','-c:v','libx264','-threads','1',str(self.root/'out/b.mp4')],check=True);self.pair()
        with self.assertRaises(ValueError):prepare(self.root,self.root/'kit')
if __name__=='__main__':unittest.main()
