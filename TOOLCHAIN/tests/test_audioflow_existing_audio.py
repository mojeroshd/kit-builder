"""Offline integration controls: synthetic PCM/emissions; NO model import or execution.

Actual FFmpeg audio decoding/resampling is tested. Worker launch is replaced only by
unittest mocks (no production fixture provider). Synthetic artifacts live in tempdirs.
"""
import copy, importlib.util, io, json, math, shutil, socket, sys, tempfile, unittest, wave
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))
from audioflow import core as c, ctc_audio as a, cli


def wav(samples,rate=24000,channels=1):
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setnchannels(channels);w.setsampwidth(2);w.setframerate(rate)
        # Deliberately nonconstant PCM makes sample-clock equality test meaningful.
        w.writeframes(b''.join(((i%101)-50).to_bytes(2,'little',signed=True)*channels for i in range(samples)))
    return out.getvalue()


def emissions(text='RED BALL',missing=False):
    labels=a.LABELS;ids=[0]*3
    for ch in text.replace(' ','|'):ids += [labels.index(ch)]*2+[0]
    ids += [0]*(49-len(ids));assert len(ids)==49
    if missing:ids=[0]*49
    logp=[]
    for token in ids:
        row=[math.log(.01/(len(labels)-1))]*len(labels);row[token]=math.log(.99);logp.append(row)
    return {'log_probs':logp,'labels':labels,'input_samples':16000,'sample_rate_hz':16000,
            'stride_samples':320,'receptive_field_samples':400}


class ExistingAudio(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for name in ['socket.socket.connect','socket.socket.connect_ex','socket.create_connection']:
            m=patch(name,side_effect=AssertionError('Offline network prohibited'));m.start();self.addCleanup(m.stop)
        self.python=self.root/'env/bin/python';self.python.parent.mkdir(parents=True);self.python.write_text('SYNTHETIC_NOT_EXECUTABLE')
        (self.python.parent.parent/'pyvenv.cfg').write_text('SYNTHETIC_ENV_NO_MODEL')
        lib=self.root/'env/lib/python3.13/site-packages/torchaudio/lib/fake.so';lib.parent.mkdir(parents=True);lib.write_bytes(b'NOT_A_LIBRARY')
        self.actual={'python':'3.13.14','executable':str(self.python),'packages':{'torch':'2.6.0+cpu','torchaudio':'2.6.0+cpu'}}
        c.atomic_json(self.root/'environment.json',{'python_executable':str(self.python),'packages':self.actual['packages'],
                      'shared_libraries':[{'filename':'fake.so','sha256':c.file_sha(lib)}]})
        (self.root/'master.wav').write_bytes(wav(48000));(self.root/'source.txt').write_text('Red ball.')
        (self.root/'model.pth').write_bytes(b'SYNTHETIC_NO_CHECKPOINT')
        self.cfg={'schema_version':a.SCHEMA,'files':{'master':'master.wav','source':'source.txt','checkpoint':'model.pth','environment':'environment.json'},
                  'source_selection':{'format':'text'},'output_directory':'review','python_executable':str(self.python),'python_version':'3.13.14',
                  'decoding':{'sample_rate_hz':24000,'channels':1,'decoded_master_samples':48000,'start_sample':6000,'end_sample':30000,
                              'ffmpeg_executable':shutil.which('ffmpeg'),'ffprobe_executable':shutil.which('ffprobe')},
                  'alignment':{'bundle':'WAV2VEC2_ASR_BASE_960H','language':'en','torch_version':'2.6.0+cpu','torchaudio_version':'2.6.0+cpu',
                               'sample_rate_hz':16000,'maximum_excerpt_seconds':2,'maximum_frames':100,'maximum_target_tokens':100,
                               'worker_timeout_seconds':30,'threads':1,'transcript_transform':'upper_sentence_periods',
                               'boundaries':{'start':'unknown','end':'unknown'}},'phrases':[{'id':'whole','quote':'Red ball.'}]}
        self.cfg['expected_sha256']={k:c.file_sha(self.root/v) for k,v in self.cfg['files'].items()}
        self.request=self.root/'request.json';self.save()
        original=a.command
        def cmd(args,timeout):
            if args[0]==str(self.python):
                self.assertEqual(args[1:4],['-I','-B','-c'])
                self.assertNotIn('import torch',args[-1]);return type('Result',(),{'stdout':json.dumps(self.actual).encode(),'stderr':b''})()
            return original(args,timeout)
        m=patch.object(a,'command',side_effect=cmd);m.start();self.addCleanup(m.stop)
    def save(self):c.atomic_json(self.request,self.cfg)
    def prepare(self):self.save();return a.prepare_existing_audio(self.request)
    def fake_worker(self,python,worker,jobpath,out,timeout):
        self.calls+=1;job=c.read_json(jobpath)
        c.atomic_json(out/'acoustic_emissions.json',self.emission)
        (out/'acoustic_emissions.pt').write_bytes(b'SYNTHETIC_TEST_ONLY_NOT_TENSOR')
        c.atomic_json(out/'worker.result.json',{'status':'SUCCESS','acoustic_forward_calls':1,
                      'model_identity':{'bundle':job['bundle'],'checkpoint_sha256':job['bindings']['checkpoint']['sha256'],
                                        'torch':job['torch_version'],'torchaudio':job['torchaudio_version']},
                      'worker_sha256':c.file_sha(worker),'job_sha256':c.file_sha(jobpath)})
    def execute(self,text='RED BALL',missing=False):
        p=self.prepare();self.calls=0;self.emission=emissions(text,missing)
        with patch.object(a,'_launch_worker',side_effect=self.fake_worker):
            r=a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
        self.assertEqual(self.calls,1);return r
    def blocked(self):
        self.save()
        with self.assertRaises(c.Blocked):a.prepare_existing_audio(self.request)
    def test_prepare_no_worker_or_model(self):
        with patch.object(a,'_launch_worker',side_effect=AssertionError('No worker in preparation')):p=self.prepare()
        self.assertIn('WAITING',p['status']);self.assertNotIn('torch',sys.modules)
    def test_pcm_sample_indices_exact(self):
        self.prepare()
        with wave.open(str(self.root/'master.wav'),'rb') as w:w.setpos(6000);expected=w.readframes(24000)
        with wave.open(str(self.root/'review/listening.wav'),'rb') as w:self.assertEqual(w.readframes(w.getnframes()),expected)
    def test_analytical_duration_not_stretched(self):
        self.prepare()
        with wave.open(str(self.root/'review/analytical.wav'),'rb') as w:self.assertEqual((w.getframerate(),w.getnframes()),(16000,16000))
    def test_source_and_master_unchanged(self):
        self.prepare();self.assertEqual({k:c.file_sha(self.root/v) for k,v in self.cfg['files'].items()},self.cfg['expected_sha256'])
    def test_plan_binds_worker_and_tools(self):
        p=self.prepare();d=c.read_json(p['prepared_plan']);self.assertEqual(d['binding']['module_sha256']['ctc_worker.py'],c.file_sha(Path(a.__file__).with_name('ctc_worker.py')))
        self.assertEqual(d['binding']['tools']['ffmpeg_executable']['sha256'],c.file_sha(shutil.which('ffmpeg')))
        self.assertEqual(d['maximum_acoustic_forward_calls'],1);self.assertFalse(d['model_loaded_during_preparation'])
    def test_preserve_exact_selected_transcript(self):
        self.prepare();self.assertEqual((self.root/'review/transcript.txt').read_bytes(),(self.root/'source.txt').read_bytes())
    def test_existing_output_never_overwritten(self):
        self.prepare()
        with self.assertRaises(c.Blocked):a.prepare_existing_audio(self.request)
    def test_mismatched_master_stops(self):(self.root/'master.wav').write_bytes(b'changed');self.blocked()
    def test_mismatched_source_stops(self):(self.root/'source.txt').write_text('Changed.');self.blocked()
    def test_mismatched_checkpoint_stops(self):(self.root/'model.pth').write_bytes(b'changed');self.blocked()
    def test_changed_environment_distribution(self):self.actual['packages']['new']='1';self.blocked()
    def test_changed_compiled_library(self):next(self.root.glob('env/lib/**/fake.so')).write_bytes(b'changed');self.blocked()
    def test_python_version_not_substituted(self):self.cfg['python_version']='3.12';self.blocked()
    def test_model_not_substituted(self):self.cfg['alignment']['bundle']='OTHER';self.blocked()
    def test_language_not_substituted(self):self.cfg['alignment']['language']='fa';self.blocked()
    def test_pin_not_substituted(self):self.cfg['alignment']['torch_version']='2.7.0';self.blocked()
    def test_stereo_not_silently_mixed(self):self.cfg['decoding']['channels']=2;self.blocked()
    def test_negative_start(self):self.cfg['decoding']['start_sample']=-1;self.blocked()
    def test_float_zero_not_integer(self):self.cfg['decoding']['start_sample']=0.0;self.blocked()
    def test_bool_not_sample(self):self.cfg['decoding']['start_sample']=False;self.blocked()
    def test_empty_interval(self):self.cfg['decoding']['end_sample']=6000;self.blocked()
    def test_past_master_end(self):self.cfg['decoding']['end_sample']=48001;self.blocked()
    def test_scope_limit(self):self.cfg['alignment']['maximum_excerpt_seconds']=.5;self.blocked()
    def test_unrecognized_boundary(self):self.cfg['alignment']['boundaries']['start']='guessed';self.blocked()
    def test_unsupported_numeric_transcript(self):
        (self.root/'source.txt').write_text('1.4');self.cfg['expected_sha256']['source']=c.file_sha(self.root/'source.txt');self.blocked()
    def test_phrase_not_literal(self):self.cfg['phrases'][0]['quote']='Missing.';self.blocked()
    def test_traversal_blocked(self):self.cfg['output_directory']='../outside';self.blocked()
    def test_selected_spans_generic(self):
        path=self.root/'selected.json';c.atomic_json(path,{'spans':[{'key':'x','speech':'Red ball.'},{'key':'y','speech':'Other.'}]})
        self.assertEqual(a.selected_text(path,{'format':'spans_json','id_key':'key','text_key':'speech','ids':['x']}),'Red ball.')
    def test_duplicate_source_selection_blocked(self):
        path=self.root/'s.json';c.atomic_json(path,[{'id':'x','text':'A'},{'id':'x','text':'B'}])
        with self.assertRaises(c.Blocked):a.selected_text(path,{'format':'spans_json','id_key':'id','text_key':'text','ids':['x']})
    def test_wrong_consent_no_launch(self):
        p=self.prepare()
        with patch.object(a,'_launch_worker',side_effect=AssertionError('No launch')):
            with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],'wrong')
        self.assertFalse((self.root/'review/execution.started.lock').exists())
    def test_stale_derivative_no_launch(self):
        p=self.prepare();(self.root/'review/analytical.wav').write_bytes(b'changed')
        with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
    def test_stale_request(self):
        p=self.prepare();self.cfg['alignment']['threads']=2;self.save()
        with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
    def test_modified_plan_hash_blocked(self):
        p=self.prepare();d=c.read_json(p['prepared_plan']);d['maximum_acoustic_forward_calls']=2;c.atomic_json(p['prepared_plan'],d)
        with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
    def test_integration_uses_existing_adapter_candidates_unverified(self):
        self.cfg['alignment']['boundaries']={'start':'complete','end':'complete'};r=self.execute()
        words=c.read_json(self.root/'review/words.proposed.diagnostic.json')
        self.assertTrue(all(w['assessment']=='CANDIDATE_UNVERIFIED' for w in words));self.assertFalse(r['normal_audioflow_timing_installed'])
        self.assertFalse(r['production_ready']);self.assertFalse(r['publish_ready']);self.assertEqual(r['alignment_status'],'UNVERIFIED')
    def test_unknown_edges_remain_unresolved(self):
        self.execute();ws=c.read_json(self.root/'review/words.proposed.diagnostic.json');self.assertTrue(all(w['candidate_interval'] is None for w in ws))
        self.assertIsNone(c.read_json(self.root/'review/phrases.proposed.json')['phrases'][0]['candidate_interval'])
    def test_incorrect_text_never_accepted_by_forced_path(self):
        self.cfg['alignment']['boundaries']={'start':'complete','end':'complete'}
        self.execute('RED BELL');ws=c.read_json(self.root/'review/words.proposed.diagnostic.json');self.assertIsNone(ws[-1]['candidate_interval'])
        self.assertIn('NOT_SUPPORTED_BY_SAME_EMISSION_GREEDY_SEQUENCE',ws[-1]['issues'])
    def test_missing_speech_unresolved(self):
        self.cfg['alignment']['boundaries']={'start':'complete','end':'complete'}
        self.execute(missing=True);ws=c.read_json(self.root/'review/words.proposed.diagnostic.json');self.assertTrue(all(w['candidate_interval'] is None for w in ws))
        self.assertTrue(all('NOT_SUPPORTED_BY_SAME_EMISSION_GREEDY_SEQUENCE' in w['issues'] for w in ws))
    def test_truncated_word_unresolved(self):
        self.cfg['alignment']['boundaries']['end']='incomplete';self.execute('RED BA');ws=c.read_json(self.root/'review/words.proposed.diagnostic.json');self.assertIsNone(ws[-1]['candidate_interval'])
    def test_mapping_offset_added_once_not_video_frames(self):
        result=self.execute();ws=c.read_json(self.root/'review/words.proposed.diagnostic.json')
        for w in ws:
            q=w['raw_forced_interval'];self.assertAlmostEqual(q['master_start_s']-q['local_start_s'],.25)
            self.assertIsInstance(q['acoustic_start_frame'],int)
        self.assertIsNone(c.read_json(result['diagnostic']['report'])['clock']['derived_video_frame_indices'])
    def test_no_automatic_retry(self):
        r=self.execute();p=c.read_json(self.root/'review/prepared.plan.json')
        with patch.object(a,'_launch_worker',side_effect=AssertionError('No rerun')):
            with self.assertRaises(c.Blocked):a.execute_prepared(self.root/'review/prepared.plan.json',p['consent_sha256'])
    def test_failure_is_terminal(self):
        p=self.prepare()
        with patch.object(a,'_launch_worker',side_effect=c.Blocked('SYNTHETIC_FAILURE')) as m:
            for _ in range(2):
                with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
        self.assertEqual(m.call_count,1)
    def test_invalid_lattice_not_repaired(self):
        p=self.prepare();self.calls=0;self.emission=emissions();self.emission['stride_samples']=0
        with patch.object(a,'_launch_worker',side_effect=self.fake_worker):
            with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
        self.assertTrue((self.root/'review/acoustic_emissions.json').exists());self.assertFalse((self.root/'review/operation.result.json').exists())
    def test_nonfinite_emissions_not_repaired(self):
        p=self.prepare();self.calls=0;self.emission=emissions();self.emission['log_probs'][0][0]=1.0
        with patch.object(a,'_launch_worker',side_effect=self.fake_worker):
            with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
    def test_provenance_preserves_emissions_and_job_hashes(self):
        self.execute();obs=c.read_json(self.root/'review/observations.json')
        self.assertEqual(obs['provenance']['original_emissions_json_sha256'],c.file_sha(self.root/'review/acoustic_emissions.json'))
        self.assertEqual(obs['provenance']['worker_job_sha256'],c.file_sha(self.root/'review/worker.job.json'))
        self.assertFalse((self.root/'.audioflow').exists())
    def test_actual_launcher_is_isolated_and_bounded(self):
        out=self.root/'launch';out.mkdir()
        with patch.object(a.subprocess,'run',return_value=type('Result',(),{'returncode':0})()) as call:
            a._launch_worker(str(self.python),Path('worker.py'),Path('job.json'),out,17)
        self.assertEqual(call.call_args.args[0],[str(self.python),'-I','-B','worker.py','job.json'])
        self.assertEqual(call.call_args.kwargs['timeout'],17)
    def test_worker_changed_input_stops_before_torch_import(self):
        spec=importlib.util.spec_from_file_location('test_only_acoustic_worker',Path(a.__file__).with_name('ctc_worker.py'))
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        out=self.root/'worker_negative';out.mkdir();job=self.root/'worker_negative.json'
        c.atomic_json(job,{'output_directory':str(out),'bindings':{'wrong':{'path':str(self.root/'master.wav'),'sha256':'wrong'}}})
        with patch('sys.stderr',new=io.StringIO()):self.assertEqual(mod.main(job),1)
        self.assertNotIn('torch',sys.modules);self.assertEqual(c.read_json(out/'worker.failure.json')['acoustic_forward_calls'],0)
    def test_changed_worker_identity_never_installed(self):
        p=self.prepare();self.calls=0;self.emission=emissions()
        def wrong(*args):
            self.fake_worker(*args);result=self.root/'review/worker.result.json';v=c.read_json(result);v['worker_sha256']='wrong';c.atomic_json(result,v)
        with patch.object(a,'_launch_worker',side_effect=wrong):
            with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],p['consent_sha256'])
        self.assertFalse((self.root/'review/observations.json').exists())
    def test_forged_current_code_binding_rejected(self):
        p=self.prepare();v=c.read_json(p['prepared_plan']);v['binding']['module_sha256']['ctc_audio.py']='wrong'
        v.pop('consent_sha256');v['consent_sha256']=c.fingerprint(v);c.atomic_json(p['prepared_plan'],v)
        with self.assertRaises(c.Blocked):a.execute_prepared(p['prepared_plan'],v['consent_sha256'])
    def test_opt_in_cli_prepare(self):
        with patch.object(a,'prepare_existing_audio',return_value={'status':'SYNTHETIC'}) as m,patch('sys.stdout',new=io.StringIO()):
            self.assertEqual(cli.main(['ctc-audio-prepare','--request','fixture']),0);m.assert_called_once_with('fixture')
    def test_opt_in_cli_run(self):
        with patch.object(a,'execute_prepared',return_value={'status':'SYNTHETIC'}) as m,patch('sys.stdout',new=io.StringIO()):
            self.assertEqual(cli.main(['ctc-audio-run','--prepared-plan','fixture','--confirm-plan','hash']),0);m.assert_called_once_with('fixture','hash')



class ReviewAxes(unittest.TestCase):
    def setUp(self):
        from audioflow import ctc_review_axes
        self.a=ctc_review_axes
        self.fixture=ROOT.parent/'tests/fixtures/ctc_review_axes'
        self.report=c.read_json(self.fixture/'saved_report.json')
        self.annotations,_=self.a.load_annotations(self.fixture/'annotations.json',c.file_sha(self.fixture/'saved_report.json'))
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for name in ['socket.socket.connect','socket.socket.connect_ex','socket.create_connection']:
            m=patch(name,side_effect=AssertionError('Offline only'));m.start();self.addCleanup(m.stop)
    def view(self):return self.a.separate_axes(self.report,self.annotations)
    def test_unknown_does_not_mean_clipped(self):
        w=self.view()['words'][0]
        self.assertTrue(w['boundary_review']['unknown_edge_review_required'])
        self.assertFalse(w['boundary_review']['clipping_established_by_this_axis'])
        self.assertEqual(w['lexical_comparison']['status'],'EXACT_GREEDY_SPELLING_MATCH')
        self.assertEqual(w['acoustic_alignment_quality']['status'],'UNCALIBRATED_NOT_REVIEWED')
    def test_unknown_paying_and_acoustic_warning_are_independent(self):
        w=self.view()['words'][-1]
        self.assertTrue(w['boundary_review']['unknown_edge_review_required'])
        self.assertEqual(w['lexical_comparison']['status'],'EXACT_GREEDY_SPELLING_MATCH')
        self.assertEqual(w['acoustic_alignment_quality']['status'],'RETAINED_WARNING_REVIEW_REQUIRED')
        self.assertEqual(w['acoustic_alignment_quality']['warnings'][0]['evidence'],self.annotations[1]['evidence'])
    def test_complete_declaration_is_not_authenticated_review(self):
        self.report['boundaries']={'start':'complete','end':'complete'}
        w=self.view()['words'][0]
        self.assertFalse(w['boundary_review']['reviewed']);self.assertFalse(w['boundary_review']['review_evidence_applied'])
        self.assertIsNone(w['reviewed_interval']);self.assertFalse(w['production_consumer_eligible'])
    def test_incomplete_declaration_is_distinct_from_unknown(self):
        self.report['boundaries']['start']='incomplete';w=self.view()['words'][0]
        self.assertTrue(w['boundary_review']['declared_incomplete'])
        self.assertFalse(w['boundary_review']['unknown_edge_review_required'])
        self.assertFalse(w['boundary_review']['clipping_established_by_this_axis'])
    def test_interior_word_not_subject_to_cut_boundary_claim(self):
        w=self.view()['words'][10]
        self.assertEqual(w['boundary_review']['status'],'NOT_AN_EXCERPT_EDGE')
        self.assertEqual(w['boundary_review']['edge_declarations'],[])
    def test_spelling_difference_does_not_prove_wrong_speech_or_boundary(self):
        q=self.view()['words'][10]['lexical_comparison']
        self.assertEqual(q['status'],'GREEDY_SPELLING_DISAGREEMENT')
        self.assertEqual(q['disagreement_segment']['greedy_words'],['PAIR'])
        self.assertFalse(q['incorrect_speech_established']);self.assertFalse(q['boundary_invalidity_established'])
        self.assertEqual(q['pronunciation_relation'],'NOT_ASSESSED')
    def test_spelling_does_not_control_acoustic_geometry(self):
        w=self.view()['words'][10]
        self.assertEqual(w['acoustic_alignment_quality']['interval_geometry'],'VALID_STRIDE_GRID_ENVELOPE')
        self.assertIsNotNone(w['diagnostic_interval']);self.assertIsNone(w['legacy_assessment']['candidate_interval'])
    def test_legacy_decisions_unchanged(self):
        for old,new in zip(self.report['words'],self.view()['words']):
            self.assertEqual(new['legacy_assessment'],{k:old[k] for k in ['assessment','candidate_interval','issues']})
    def test_all_reviewed_and_production_intervals_remain_null(self):
        for w in self.view()['words']:
            self.assertIsNone(w['reviewed_interval']);self.assertIsNone(w['production_consumable_interval'])
            self.assertFalse(w['production_consumer_eligible'])
    def test_invalid_zero_interval_preserved_not_repaired(self):
        raw=self.report['words'][0]['raw_forced_interval'];raw['local_end_s']=raw['local_start_s']
        w=self.view()['words'][0];self.assertEqual(w['raw_forced_interval'],raw);self.assertIsNone(w['diagnostic_interval'])
        self.assertEqual(w['acoustic_alignment_quality']['status'],'INVALID_GEOMETRY')
    def test_negative_interval_is_not_repaired(self):
        self.report['words'][0]['raw_forced_interval']['local_start_s']=-1
        self.assertIsNone(self.view()['words'][0]['diagnostic_interval'])
    def test_wrong_offset_invalid_not_added_twice(self):
        self.report['words'][0]['raw_forced_interval']['master_start_s']+=937.3
        self.assertIsNone(self.view()['words'][0]['diagnostic_interval'])
    def test_fractional_acoustic_frame_invalid(self):
        self.report['words'][0]['raw_forced_interval']['acoustic_start_frame']=29.5
        self.assertIsNone(self.view()['words'][0]['diagnostic_interval'])
    def test_nonfinite_score_blocked(self):
        self.report['words'][0]['minimum_probability']=float('nan')
        with self.assertRaises(c.Blocked):self.view()
    def test_zero_score_does_not_invent_universal_threshold(self):
        self.report['words'][0]['minimum_probability']=0
        q=self.view()['words'][0]['acoustic_alignment_quality']
        self.assertEqual(q['scores']['minimum_probability'],0);self.assertIsNone(q['universal_confidence_threshold'])
        self.assertFalse(q['boundary_accuracy_verified'])
    def test_high_score_not_verification(self):
        for key in self.a.SCORES:self.report['words'][0][key]=0 if key=='mean_log_probability' else 1
        w=self.view()['words'][0];self.assertIsNone(w['reviewed_interval']);self.assertEqual(w['alignment_status'],'UNVERIFIED')
    def test_forced_or_greedy_equality_not_review_acceptance(self):
        r=self.view();self.assertFalse(r['review_acceptance_supported']);self.assertFalse(r['word_boundaries_verified'])
        self.assertFalse(r['full_transcript_verified']);self.assertFalse(r['production_ready']);self.assertFalse(r['publish_ready'])
    def test_inconsistent_saved_spelling_flag_blocks(self):
        self.report['strict_greedy_target_equal']=True
        with self.assertRaises(c.Blocked):self.view()
    def test_repeated_ownership_stays_ambiguous_separately(self):
        self.report['words'][1]['issues'].append('REPEATED_WORD_OWNERSHIP_AMBIGUOUS')
        w=self.view()['words'][1]
        self.assertEqual(w['lexical_comparison']['status'],'EXACT_GREEDY_SPELLING_MATCH')
        self.assertEqual(w['occurrence_ownership']['status'],'AMBIGUOUS');self.assertIsNone(w['reviewed_interval'])
    def test_changing_boundary_does_not_erase_acoustic_warning(self):
        before=self.view()['words'][-1]['acoustic_alignment_quality']
        self.report['boundaries']['end']='complete'
        self.assertEqual(self.view()['words'][-1]['acoustic_alignment_quality'],before)
    def test_lexical_note_not_reclassified_as_acoustic_warning(self):
        w=self.view()['words'][10]
        self.assertTrue(w['lexical_comparison']['retained_annotations']);self.assertEqual(w['acoustic_alignment_quality']['warnings'],[])
    def test_annotation_requires_explicit_supported_axis(self):
        self.annotations[0]['axis']='accepted'
        with self.assertRaises(c.Blocked):self.view()
    def test_annotation_wrong_word_blocks(self):
        self.annotations[0]['word']='OTHER'
        with self.assertRaises(c.Blocked):self.view()
    def test_annotation_ambiguous_or_boolean_index_blocks(self):
        self.annotations[0]['word_index']=True
        with self.assertRaises(c.Blocked):self.view()
    def test_annotation_identity_checked(self):
        import shutil
        shutil.copytree(self.fixture,self.root/'fixture');(self.root/'fixture/retained_notes.json').write_text('{}')
        with self.assertRaises(c.Blocked):self.a.load_annotations(self.root/'fixture/annotations.json',c.file_sha(self.fixture/'saved_report.json'))
    def test_retained_note_cannot_move_to_another_valid_word(self):
        import shutil
        shutil.copytree(self.fixture,self.root/'fixture')
        path=self.root/'fixture/annotations.json';doc=c.read_json(path)
        doc['annotations'][0].update(word_index=13,word='PAYING');c.atomic_json(path,doc)
        with self.assertRaises(c.Blocked):self.a.load_annotations(path,c.file_sha(self.fixture/'saved_report.json'))
    def test_retained_warning_wrong_record_not_silently_used(self):
        import shutil
        shutil.copytree(self.fixture,self.root/'fixture')
        path=self.root/'fixture/annotations.json';doc=c.read_json(path)
        doc['annotations'][1]['evidence_path']=['additional_diagnostic_anomalies',0];c.atomic_json(path,doc)
        with self.assertRaises(c.Blocked):self.a.load_annotations(path,c.file_sha(self.fixture/'saved_report.json'))
    def test_annotation_report_binding_checked(self):
        with self.assertRaises(c.Blocked):self.a.load_annotations(self.fixture/'annotations.json','wrong')
    def test_missing_or_ambiguous_evidence_path_blocks(self):
        with self.assertRaises(c.Blocked):self.a.resolve_evidence({'notes':[]},['notes',0])
    def test_no_alias_or_pronunciation_guess(self):
        for w in self.view()['words']:
            self.assertFalse(w['lexical_comparison']['alias_or_normalization_applied'])
            self.assertEqual(w['lexical_comparison']['pronunciation_relation'],'NOT_ASSESSED')
    def test_raw_report_path_scores_intervals_untouched(self):
        before=c.fingerprint(self.report);self.view();self.assertEqual(c.fingerprint(self.report),before)
        for old,new in zip(self.report['words'],self.view()['words']):self.assertEqual(old['raw_forced_interval'],new['raw_forced_interval'])
    def test_task_does_not_change_unknown_to_complete(self):
        before=copy.deepcopy(self.report['boundaries']);tasks=self.a.listening_tasks(self.report,'hash')
        self.assertEqual(self.report['boundaries'],before)
        for task in tasks['tasks']:
            self.assertEqual(task['current_declaration'],'unknown');self.assertFalse(task['boundary_declaration_changed'])
            self.assertEqual(task['task_status'],'PENDING_HUMAN_LISTENING_REVIEW');self.assertFalse(task['exact_word_times_verified'])
    def test_task_records_reviewer_audio_mapping_scope(self):
        tasks=self.a.listening_tasks(self.report,'hash',{'sha256':'audio'})
        self.assertEqual(tasks['review_results'],[])
        for task in tasks['tasks']:
            self.assertIn('reviewer identity and role',task['evidence_to_record'])
            self.assertEqual(task['master_excerpt_range_s'],[937.3,942.9]);self.assertEqual(task['local_excerpt_range_s'],[0,5.6])
    def test_saved_view_never_calls_model_or_ctc(self):
        from audioflow import ctc_review
        with patch.object(a,'_launch_worker',side_effect=AssertionError('No model')),patch.object(ctc_review,'viterbi',side_effect=AssertionError('No CTC recompute')):
            result=self.a.write_review_axes(self.fixture/'saved_report.json',self.root/'view',self.fixture/'annotations.json')
        self.assertEqual(result['model_inference_passes'],0);self.assertNotIn('torch',sys.modules)
    def test_output_must_be_new(self):
        (self.root/'view').mkdir()
        with self.assertRaises(c.Blocked):self.a.write_review_axes(self.fixture/'saved_report.json',self.root/'view')
    def test_listening_audio_hash_required_and_checked(self):
        p=self.root/'listen.wav';p.write_bytes(wav(134400))
        with self.assertRaises(c.Blocked):self.a.write_review_axes(self.fixture/'saved_report.json',self.root/'view',listening_audio=p,listening_sha256='wrong')
    def test_listening_audio_bound_without_listening_claim(self):
        p=self.root/'listen.wav';p.write_bytes(wav(134400))
        result=self.a.write_review_axes(self.fixture/'saved_report.json',self.root/'view',listening_audio=p,listening_sha256=c.file_sha(p))
        tasks=c.read_json(result['listening_tasks']);self.assertEqual(tasks['tasks'][0]['audio_binding']['sha256'],c.file_sha(p))
        self.assertEqual(tasks['review_results'],[])
    def test_opt_in_cli_saved_view(self):
        with patch.object(self.a,'write_review_axes',return_value={'status':'SYNTHETIC'}) as m,patch('sys.stdout',new=io.StringIO()):
            self.assertEqual(cli.main(['ctc-status-view','--report','report','--output','out']),0)
        m.assert_called_once_with('report','out',None,None,None)
    def test_clock_unchanged_no_video_indices(self):
        r=self.view();self.assertEqual(r['clock'],self.report['clock']);self.assertIsNone(r['clock']['derived_video_frame_indices'])
    def test_boundary_annotation_is_data_not_approval(self):
        self.annotations.append({'axis':'boundary_review','word_index':0,'word':'A','evidence':{'claimed_complete':True,'PASS':True}})
        w=self.view()['words'][0]
        self.assertEqual(w['boundary_review']['edge_declarations'][0]['declared_status'],'unknown')
        self.assertFalse(w['boundary_review']['reviewed']);self.assertIsNone(w['reviewed_interval'])
    def test_homophone_claim_does_not_auto_accept(self):
        self.annotations[0]['evidence']['claimed_homophone']=True
        w=self.view()['words'][10]
        self.assertEqual(w['lexical_comparison']['pronunciation_relation'],'NOT_ASSESSED')
        self.assertIsNone(w['legacy_assessment']['candidate_interval']);self.assertIsNone(w['production_consumable_interval'])
    def test_implementation_not_tied_to_specific_words(self):
        self.report['words'][10]['word']='WRITER'
        self.report['same_emission_greedy_text']=self.report['same_emission_greedy_text'].replace('PAIR','RIDER')
        view=self.a.separate_axes(self.report)
        self.assertEqual(view['words'][10]['lexical_comparison']['source_word'],'WRITER')
        self.assertEqual(view['words'][10]['lexical_comparison']['disagreement_segment']['greedy_words'],['RIDER'])


if __name__=='__main__':unittest.main(verbosity=2)
