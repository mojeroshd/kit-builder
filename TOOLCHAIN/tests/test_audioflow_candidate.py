"""Offline candidate tests. No model imports/inference, installs, downloads or renders."""
import copy, hashlib, io, itertools, json, math, socket, sys, tempfile, unittest, wave
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))
from audioflow import core as c, comparison as n, ctc_review as t, workflow as w, cli


def wav(frames=8000,rate=8000):
    b=io.BytesIO()
    with wave.open(b,'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate);out.writeframes(b'\0\0'*frames)
    return b.getvalue()


def words(texts):
    return [{'word':s,'start':i*.5,'end':i*.5+.4} for i,s in enumerate(texts)]


def synth(text):
    labels=list('-|ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    ids=[0,0]
    for ch in text.replace(' ','|'):
        ids.extend([labels.index(ch)]*3+[0]*2)
    ids.extend([0]*3)
    probs=[]
    for token in ids:
        row=[math.log(.01/(len(labels)-1))]*len(labels);row[token]=math.log(.99);probs.append(row)
    return {'schema_version':'audioflow.ctc-observations.v1','labels':labels,'blank_id':0,'word_separator':'|',
            'log_probs':probs,'sample_rate_hz':8000,'input_samples':len(ids)*80,
            'stride_samples':80,'receptive_field_samples':80,'master_offset_s':12.25,'decoded_master_duration_s':20.0,
            'model_identity':{'kind':'SYNTHETIC_NO_MODEL'},'provenance':{'kind':'SYNTHETIC_NEGATIVE_CONTROL'}}


def review(observed,target,start='complete',end='complete'):
    o=synth(observed);ws,txt=t._target(target,'identity_words','|')
    return t.review_observations(o,ws,[o['labels'].index(ch) for ch in txt],{'start':start,'end':end})


class Offline(unittest.TestCase):
    def setUp(self):
        for name in ['socket.socket.connect','socket.socket.connect_ex','socket.create_connection']:
            guard=patch(name,side_effect=AssertionError('Offline tests cannot access network'));guard.start();self.addCleanup(guard.stop)


class Decimal(Offline):
    def align(self,source,tokens,aliases=None):
        return c.align_exact([{'shot_id':'s','narration':source}],words(tokens),20,aliases or {},30,comparison_mode=n.MODE)
    def blocked(self,source,tokens):
        with self.assertRaises(c.Blocked):self.align(source,tokens)
    def test_split_decimal(self):self.align('$1.4 billion',['$1','.4','billion'])
    def test_split_comma_preserved(self):self.align('$1,400',['$1',',400'])
    def test_no_locale_conversion(self):self.blocked('1,4',['1.4'])
    def test_different_decimal(self):self.blocked('1.4',['1','.5'])
    def test_decimal_vs_integer(self):self.blocked('1.4',['14'])
    def test_integer_vs_decimal(self):self.blocked('14',['1','.4'])
    def test_digits_not_concatenated(self):self.blocked('14',['1','4'])
    def test_source_numbers_not_concatenated(self):self.blocked('1 4',['14'])
    def test_separate_numbers_match(self):self.align('1 4',['1','4'])
    def test_currency_not_dropped(self):self.blocked('$1.4',['1','.4'])
    def test_currency_type_distinct(self):self.blocked('$1.4',['€1','.4'])
    def test_currency_fragment(self):self.align('$1.4',['$','1','.4'])
    def test_percent_not_dropped(self):self.blocked('1.4%',['1','.4'])
    def test_ratio_not_integer(self):self.blocked('50/50',['5050'])
    def test_ratio_not_separate_numbers(self):self.blocked('50/50',['50','50'])
    def test_ratio_colon_preserved(self):self.blocked('50:50',['5050'])
    def test_ratio_dash_preserved(self):self.align('50-50',['50-50'])
    def test_ratio_numerator_distinct(self):self.blocked('50/50',['40/50'])
    def test_range_not_hyphenless(self):self.blocked('1946–1955',['19461955'])
    def test_negative_distinct(self):self.blocked('-1.4',['1','.4'])
    def test_plus_distinct(self):self.blocked('+1.4',['1','.4'])
    def test_trailing_marker_ambiguous(self):self.blocked('1.4',['1.','4'])
    def test_punctuation_token_not_erased(self):self.blocked('1.4',['1','.','4'])
    def test_no_source_edit(self):
        rows=[{'shot_id':'s','narration':'$1.4'}];ws=words(['$1','.4']);saved=copy.deepcopy((rows,ws))
        r=n.comparison_record(rows,ws,{})
        self.assertTrue(r['exact_equal']);self.assertEqual((rows,ws),saved)
        self.assertEqual(r['original_observations'],ws);self.assertEqual(r['heard_token_indices'],[0,0,0,1,1,1])
    def test_cue_maps_both_original_tokens(self):
        timed,cues=self.align('$1.4',['$1','.4'])
        self.assertEqual(cues[0]['spoken_anchor_seconds'],0);self.assertEqual(cues[0]['spoken_end_seconds'],.9)
        self.assertEqual(cues[0]['anchor_status'],'UNVERIFIED')
    def test_zero_interval_not_repaired(self):
        ws=words(['1','.4']);ws[1]['end']=ws[1]['start'];original=copy.deepcopy(ws)
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'s','narration':'1.4'}],ws,10,{},30,comparison_mode=n.MODE)
        self.assertEqual(ws,original)
    def test_negative_interval(self):
        ws=words(['1.4']);ws[0]['start']=-1
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'s','narration':'1.4'}],ws,10,{},30,comparison_mode=n.MODE)
    def test_nan_interval(self):
        ws=words(['1.4']);ws[0]['start']=float('nan')
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'s','narration':'1.4'}],ws,10,{},30,comparison_mode=n.MODE)
    def test_cross_span_token_blocks(self):
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'a','narration':'sun'},{'shot_id':'b','narration':'light'}],words(['sunlight']),10,{},30,comparison_mode=n.MODE)
    def test_explicit_alias_preserved(self):self.align('1.4',['one','point','four'],{'1.4':'one point four'})
    def test_unicode_digits(self):self.align('۱.۴',['۱','.۴'])
    def test_precision_not_silently_changed(self):self.blocked('1.40',['1','.4'])
    def test_default_still_legacy(self):
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'s','narration':'$1.4'}],words(['$1','.4']),10,{},30)
    def test_unsupported_mode(self):
        with self.assertRaises(c.Blocked):c.align_exact([{'shot_id':'s','narration':'a'}],words(['a']),10,{},30,comparison_mode='guess')


class CTC(Offline):
    def test_supported_is_candidate_only(self):
        r=review('RED BALL','RED BALL');self.assertTrue(r['strict_greedy_target_equal'])
        self.assertTrue(all(w['assessment']=='CANDIDATE_UNVERIFIED' for w in r['words']))
        self.assertFalse(r['word_boundaries_verified']);self.assertFalse(r['production_ready']);self.assertFalse(r['publish_ready'])
    def test_truncated_word(self):
        r=review('RED BA','RED BALL',end='incomplete');last=r['words'][-1]
        self.assertIsNone(last['candidate_interval']);self.assertIn('INCOMPLETE_OR_UNKNOWN_END_BOUNDARY',last['issues'])
    def test_incorrect_supplied_text(self):
        r=review('RED BALL','RED BELL');self.assertIsNone(r['words'][-1]['candidate_interval'])
    def test_missing_word(self):
        r=review('RED','RED BALL');self.assertIsNone(r['words'][-1]['candidate_interval'])
    def test_missing_speech(self):
        o=synth('RED BALL');labels=o['labels']
        o['log_probs']=[[math.log(.99)]+[math.log(.01/(len(labels)-1))]*(len(labels)-1) for _ in o['log_probs']]
        r=t.review_observations(o,['RED','BALL'],[labels.index(x) for x in 'RED|BALL'],{'start':'complete','end':'complete'})
        self.assertEqual(r['same_emission_greedy_text'],'');self.assertTrue(all(w['candidate_interval'] is None for w in r['words']))
    def test_unknown_edges_never_assumed_complete(self):
        r=review('RED BALL','RED BALL',start='unknown',end='unknown')
        self.assertTrue(all(w['candidate_interval'] is None for w in r['words']))
    def test_start_partial(self):self.assertIsNone(review('RED BALL','RED BALL',start='incomplete')['words'][0]['candidate_interval'])
    def test_repeated_words_ambiguous(self):
        r=review('RED RED','RED RED');self.assertTrue(all(w['candidate_interval'] is None for w in r['words']))
    def test_no_confidence_threshold(self):self.assertIsNone(review('RED BALL','RED BALL')['confidence_threshold'])
    def test_offset_once(self):
        for w in review('RED BALL','RED BALL')['words']:
            q=w['raw_forced_interval'];self.assertAlmostEqual(q['master_start_s']-q['local_start_s'],12.25)
    def test_no_video_indices(self):self.assertIsNone(review('RED BALL','RED BALL')['clock']['derived_video_frame_indices'])
    def test_positive_raw_intervals_no_padding(self):
        for w in review('RED BALL','RED BALL')['words']:
            q=w['raw_forced_interval'];self.assertGreater(q['acoustic_end_frame_exclusive'],q['acoustic_start_frame'])
    def test_viterbi_matches_exhaustive_ctc(self):
        # Independent exhaustive oracle, including repeated characters requiring blank.
        for target in [[1],[1,1],[1,2]]:
            probs=[[math.log(.5),math.log(.3),math.log(.2)], [math.log(.2),math.log(.5),math.log(.3)],
                   [math.log(.4),math.log(.2),math.log(.4)], [math.log(.2),math.log(.3),math.log(.5)]]
            candidates=[]
            for path in itertools.product(range(3),repeat=4):
                collapse=[x for i,x in enumerate(path) if x!=0 and (i==0 or x!=path[i-1])]
                if collapse==target:candidates.append(sum(row[x] for row,x in zip(probs,path)))
            _,scores=t.viterbi(probs,target,0);self.assertAlmostEqual(sum(scores),max(candidates))
    def test_retained_real_edge_remains_unresolved(self):
        o=json.loads((ROOT/'tests/fixtures/audioflow_candidate/retained_7_28.json').read_text())
        txt=(ROOT/'tests/fixtures/audioflow_candidate/retained_7_28.transcript.txt').read_text()
        ws,ct=t._target(txt,'upper_sentence_periods','|');before=c.fingerprint(o)
        r=t.review_observations(o,ws,[o['labels'].index(x) for x in ct],{'start':'incomplete','end':'incomplete'})
        self.assertIsNone(r['words'][-1]['candidate_interval']);self.assertFalse(r['strict_greedy_target_equal'])
        self.assertEqual(r['words'][-1]['word'],'BORROWING');self.assertLess(r['words'][-1]['mean_probability'],.2)
        # .2 is only a descriptive regression check of this fixture, never adapter policy.
        self.assertTrue(all(w['assessment']!='VERIFIED' for w in r['words'][7:17]));self.assertEqual(c.fingerprint(o),before)


class Plans(Offline):
    def setUp(self):
        super().setUp();self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.obs=synth('RED BALL');self.audio=self.root/'excerpt.wav';self.audio.write_bytes(wav(self.obs['input_samples']))
        self.master=self.root/'master.wav';self.master.write_bytes(wav(160000))
        self.obs.update(master_sha256=c.file_sha(self.master),excerpt_sha256=c.file_sha(self.audio))
        (self.root/'source.txt').write_text('Full locked source, distinct from bounded target.')
        (self.root/'target.txt').write_text('RED BALL\n')
        self.request={'schema_version':'audioflow.ctc-request.v1','master_file':'master.wav','excerpt_file':'excerpt.wav',
                      'source_file':'source.txt','transcript_file':'target.txt','observations_file':'observations.json',
                      'master_offset_s':12.25,'maximum_excerpt_seconds':10,'maximum_frames':500,'maximum_target_tokens':200,
                      'transcript_transform':'identity_words','boundaries':{'start':'complete','end':'complete'},'output_directory':'diagnostics'}
        self.path=self.root/'request.json';self.save()
    def save(self):c.atomic_json(self.root/'observations.json',self.obs);c.atomic_json(self.path,self.request)
    def plan(self):self.save();return t.make_ctc_plan(self.path)
    def run_review(self):return t.run_ctc_review(self.path,self.plan()['consent_sha256'])
    def test_plan_read_only(self):self.plan();self.assertFalse((self.root/'diagnostics').exists())
    def test_plan_binds_adapter_source(self):
        p=self.plan();self.assertEqual(p['adapter_source_sha256'],c.file_sha(Path(t.__file__)))
    def test_embedded_observation_secrets_blocked(self):
        self.obs['provenance']['api_key']='FAKE_TEST_ONLY'
        with self.assertRaises(c.Blocked):self.plan()
    def test_plan_no_inference(self):self.assertEqual(self.plan()['acoustic_inference_passes'],0)
    def test_no_requests(self):self.assertEqual(self.plan()['external_requests'],[])
    def test_current_consent_required(self):
        self.plan()
        with self.assertRaises(c.Blocked):t.run_ctc_review(self.path,'stale')
    def test_stale_source_consent(self):
        p=self.plan();(self.root/'source.txt').write_text('Changed')
        with self.assertRaises(c.Blocked):t.run_ctc_review(self.path,p['consent_sha256'])
    def test_stale_observation_consent(self):
        p=self.plan();o=copy.deepcopy(self.obs);o['model_identity']['changed']='yes';c.atomic_json(self.root/'observations.json',o)
        with self.assertRaises(c.Blocked):t.run_ctc_review(self.path,p['consent_sha256'])
    def test_master_identity_mismatch(self):
        self.master.write_bytes(wav(60000))
        with self.assertRaises(c.Blocked):self.plan()
    def test_excerpt_identity_mismatch(self):
        self.audio.write_bytes(wav(60000))
        with self.assertRaises(c.Blocked):self.plan()
    def test_outside_master_clock(self):
        self.obs['decoded_master_duration_s']=12.3
        with self.assertRaises(c.Blocked):self.plan()
    def test_offset_binding_mismatch(self):
        self.request['master_offset_s']=24.5
        with self.assertRaises(c.Blocked):self.plan()
    def test_missing_boundary_declaration(self):
        del self.request['boundaries']
        with self.assertRaises(c.Blocked):self.plan()
    def test_no_default_boundaries(self):
        self.request['boundaries']['end']='assumed'
        with self.assertRaises(c.Blocked):self.plan()
    def test_invalid_lattice(self):
        self.obs['input_samples']+=1
        with self.assertRaises(c.Blocked):self.plan()
    def test_invalid_scores(self):
        self.obs['log_probs'][0][0]=.1
        with self.assertRaises(c.Blocked):self.plan()
    def test_non_normalized_scores(self):
        self.obs['log_probs'][0]=[-5]*len(self.obs['labels'])
        with self.assertRaises(c.Blocked):self.plan()
    def test_unsupported_character(self):
        (self.root/'target.txt').write_text('RED ?')
        with self.assertRaises(c.Blocked):self.plan()
    def test_numeric_period_transform_blocked(self):
        (self.root/'target.txt').write_text('1.4');self.request['transcript_transform']='upper_sentence_periods'
        with self.assertRaises(c.Blocked):self.plan()
    def test_frame_scope_limit(self):
        self.request['maximum_frames']=1
        with self.assertRaises(c.Blocked):self.plan()
    def test_excerpt_scope_limit(self):
        self.request['maximum_excerpt_seconds']=.01
        with self.assertRaises(c.Blocked):self.plan()
    def test_path_escape(self):
        self.request['source_file']='../source.txt'
        with self.assertRaises(c.Blocked):self.plan()
    def test_output_cannot_contain_inputs(self):
        self.request['output_directory']='.'
        with self.assertRaises(c.Blocked):self.plan()
    def test_result_not_installable(self):
        result=self.run_review();doc=c.read_json(result['report'])
        self.assertEqual(doc['schema_version'],'audioflow.ctc-diagnostic.v1');self.assertFalse((self.root/'.audioflow/latest.json').exists())
        self.assertFalse(doc['production_ready']);self.assertFalse(doc['publish_ready'])
    def test_no_overwrite(self):
        self.run_review()
        with self.assertRaises(c.Blocked):self.run_review()
    def test_observations_preserved(self):
        self.plan();before=(self.root/'observations.json').read_bytes();self.run_review();self.assertEqual((self.root/'observations.json').read_bytes(),before)
    def test_cli_plan(self):
        with patch('builtins.print'):self.assertEqual(cli.main(['ctc-plan','--request',str(self.path)]),0)
    def test_existing_workflow_does_not_accept_ctc_provider(self):
        cfg={'schema_version':'audioflow.project.v1','project_id':'x','language':'en','fps':30,'spans_file':'spans.json','alignment':{'provider':'retained_emission_ctc_v1'}}
        c.atomic_json(self.root/'spans.json',[{'shot_id':'s','narration':'RED BALL'}]);c.atomic_json(self.root/'project.json',cfg)
        with self.assertRaises(c.Blocked):c.load_project(self.root/'project.json')


class NumericWorkflow(Offline):
    def test_opt_in_workflow_provenance_and_default(self):
        from audioflow import remotion as rem
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);cli.initialize(root);(root/'input.wav').write_bytes(wav(80000))
            cfg=c.read_json(root/'audio.project.json');cfg['comparison_mode']=n.MODE
            c.atomic_json(root/'audio.project.json',cfg);c.atomic_json(root/'spans.json',[{'shot_id':'s','narration':'$1.4'}])
            raw=words(['$1','.4']);c.atomic_json(root/'words.bound.json',{'audio_sha256':c.file_sha(root/'input.wav'),'words':raw})
            pr=c.load_project(root/'audio.project.json');plan=w.make_plan(pr,root/'input.wav')
            result=w.run(pr,root/'input.wav',confirm=plan['consent_sha256'])
            record=c.read_json(root/result['proposal']/'comparison.proposed.json')
            self.assertEqual(record['original_observations'],raw);self.assertTrue(record['exact_equal'])
            self.assertFalse(result['production_ready']);self.assertFalse(result['publish_ready'])
            record['boundary_joins']=[];c.atomic_json(root/result['proposal']/'comparison.proposed.json',record)
            (root/'missing-host/src/data').mkdir(parents=True);c.atomic_json(root/'missing-host/src/data/meta.json',{'production_profile':'legacy-cinema@1'})
            before={p.relative_to(root/'missing-host').as_posix():p.read_bytes() for p in (root/'missing-host').rglob('*') if p.is_file()}
            with self.assertRaisesRegex(c.Blocked,'comparison provenance'):
                rem.install_diagnostic(pr,root/'missing-host')
            self.assertEqual(before,{p.relative_to(root/'missing-host').as_posix():p.read_bytes() for p in (root/'missing-host').rglob('*') if p.is_file()})
            cfg.pop('comparison_mode');c.atomic_json(root/'audio.project.json',cfg);new=c.load_project(root/'audio.project.json')
            self.assertNotEqual(w.make_plan(new,root/'input.wav')['consent_sha256'],plan['consent_sha256'])


class FinancialSignRegression(Offline):
    """Financial sign finding only; original test cases remain untouched."""
    def align(self, source, tokens):
        return c.align_exact([{'shot_id':'s','narration':source}],words(tokens),30,{},30,comparison_mode=n.MODE)
    def reject(self, source, tokens):
        with self.assertRaises(c.Blocked):self.align(source,tokens)
    def directions(self, sign):
        for currency in '$€£¥':
            for amount in [sign+currency+'1.4',currency+sign+'1.4']:
                for tokenization in [[currency+'1.4'],[currency+'1','.4'],[currency,'1','.4']]:
                    with self.subTest(source=amount,tokens=tokenization):self.reject(amount,tokenization)
                for tokenization in [[amount],[amount[:-2],'.4']]:
                    with self.subTest(source=currency+'1.4',tokens=tokenization):self.reject(currency+'1.4',tokenization)
    def test_ascii_negative_positive_both_directions(self):self.directions('-')
    def test_unicode_negative_positive_both_directions(self):self.directions('−')
    def test_matching_negative_unsplit_keeps_sign(self):
        for sign in ['-','−']:
            for currency in '$€£¥':
                for amount in [sign+currency+'1.4',currency+sign+'1.4']:
                    with self.subTest(amount=amount):self.align(amount,[amount])
    def test_matching_negative_decimal_split(self):
        for sign in ['-','−']:
            for currency in '$€£¥':
                for prefix in [sign+currency,currency+sign]:
                    with self.subTest(prefix=prefix):self.align(prefix+'1.4',[prefix+'1','.4'])
    def test_matching_signed_currency_fragment_split(self):
        for sign in ['-','−']:
            for currency in '$€£¥':
                for prefix in [sign+currency,currency+sign]:
                    with self.subTest(prefix=prefix):self.align(prefix+'1.4',[prefix,'1','.4'])
                with self.subTest(sign=sign,currency=currency):self.align(currency+sign+'1.4',[currency,sign+'1','.4'])
    def test_isolated_sign_tokens_rejected_not_dropped(self):
        for sign in ['-','−']:
            for tokens in [[sign,'$1','.4'],['$',sign,'1','.4']]:
                with self.subTest(tokens=tokens):self.reject('$1.4',tokens)
    def test_ambiguous_currency_sign_runs_rejected(self):
        for amount in ['--$1.4','−-$1.4','-$-1.4','$--1.4','$-+1.4','$$1.4','−€−1.4']:
            with self.subTest(amount=amount):
                self.reject(amount,[amount])
                self.reject('$1.4',[amount])
    def test_spaced_currency_prefix_rejected_explicitly(self):
        for amount in ['- $1.4','-$ 1.4','$ -1.4','$- 1.4','− €1.4','€ −1.4','$ 1.4']:
            with self.subTest(amount=amount):
                with self.assertRaisesRegex(c.Blocked,'currency sign prefix'):self.align(amount,[amount])
    def test_explicit_plus_not_erased(self):
        for amount in ['+$1.4','$+1.4','+€1.4','€+1.4']:
            currency='$' if '$' in amount else '€'
            with self.subTest(amount=amount):
                self.reject(amount,[currency+'1','.4']);self.reject(currency+'1.4',[amount])
    def test_positive_decimal_original_provenance(self):
        raw=words(['$1','.4']);saved=copy.deepcopy(raw);rows=[{'shot_id':'s','narration':'$1.4'}]
        record=n.comparison_record(rows,raw,{})
        self.assertTrue(record['exact_equal']);self.assertEqual(raw,saved)
        self.assertEqual(record['original_observations'],saved)
        self.assertEqual(record['heard_token_indices'],[0,0,0,1,1,1])
        self.assertEqual(record['comparison_aliases'],{})
        self.assertEqual(record['source_stream'],'\x1e$1.4\x1f')
    def test_negative_decimal_original_provenance(self):
        raw=words(['-$1','.4']);saved=copy.deepcopy(raw);rows=[{'shot_id':'s','narration':'-$1.4'}]
        record=n.comparison_record(rows,raw,{})
        self.assertTrue(record['exact_equal']);self.assertEqual(raw,saved)
        self.assertEqual(record['heard_token_indices'],[0,0,0,0,1,1,1])
        self.assertEqual(record['source_origins'][1],(0,0,1))
        self.assertEqual(record['source_stream'],'\x1e-$1.4\x1f')
    def test_nonfinancial_hyphen_behavior_unchanged(self):
        self.align('state-federal',['state','federal'])
    def test_default_and_explicit_legacy_unchanged(self):
        rows=[{'shot_id':'s','narration':'$1.4'}];raw=words(['$1.4'])
        self.assertEqual(c.align_exact(rows,raw,10,{},30),c.align_exact(rows,raw,10,{},30,comparison_mode='legacy'))


class SignedCueRegression(unittest.TestCase):
    """C04-AI1-01: test source -> cue and persisted proposal, not comparison only."""
    def forms(self):
        return [form for currency in '$€£¥' for sign in ['-', '−']
                for form in [sign+currency+'1.4', currency+sign+'1.4']]
    def test_all_signed_currency_forms_preserved(self):
        for mode in ['legacy', 'token_decimal_v1']:
            for amount in self.forms():
                with self.subTest(mode=mode,amount=amount):
                    raw=[{'word':amount,'start':1,'end':2}];saved=copy.deepcopy(raw)
                    timing,cues=c.align_exact([{'shot_id':'s','narration':amount}],raw,3,{},30,comparison_mode=mode)
                    self.assertEqual(raw,saved)
                    self.assertEqual(cues[0]['display'],amount)
                    self.assertEqual(cues[0]['spoken_quote'],amount)
                    self.assertEqual((cues[0]['start_frame'],cues[0]['end_frame']),(30,60))
                    self.assertEqual(cues[0]['anchor_status'],'UNVERIFIED')
    def test_persisted_import_cues_preserve_all_sign_forms(self):
        for amount in self.forms():
            with self.subTest(amount=amount), tempfile.TemporaryDirectory() as td:
                root=Path(td);master=root/'input.wav';master.write_bytes(wav(24000))
                config={'schema_version':'audioflow.project.v1','project_id':'sign-test','run_key':'offline',
                    'language':'en','fps':30,'spans_file':'spans.json','workspace':'.audioflow',
                    'alignment':{'provider':'words_import','words_file':'words.json'},'comparison_mode':'token_decimal_v1'}
                c.atomic_json(root/'project.json',config)
                c.atomic_json(root/'spans.json',{'spans':[{'shot_id':'s','narration':amount}]})
                c.atomic_json(root/'words.json',{'audio_sha256':c.file_sha(master),'words':[{'word':amount,'start':1,'end':2}]})
                project=c.load_project(root/'project.json');plan=w.make_plan(project,master)
                result=w.run(project,master,confirm=plan['consent_sha256'])
                cue=c.read_json(root/result['proposal']/'cues.proposed.json')['cues'][0]
                comparison=c.read_json(root/result['proposal']/'comparison.proposed.json')
                self.assertEqual((cue['display'],cue['spoken_quote']),(amount,amount))
                self.assertTrue(comparison['exact_equal'])
                self.assertFalse(result['production_ready']);self.assertFalse(result['publish_ready'])
    def test_split_decimal_keeps_signed_quote_display_and_word_mapping(self):
        rows=[{'shot_id':'s','narration':'-$1.4'}]
        raw=words(['-$1','.4']);saved=copy.deepcopy(raw)
        _,cues=c.align_exact(rows,raw,10,{},30,comparison_mode='token_decimal_v1')
        self.assertEqual(raw,saved);self.assertEqual(cues[0]['display'],'-$1.4')
        self.assertEqual(cues[0]['spoken_quote'],'-$1.4')
        self.assertEqual(cues[0]['spoken_end_seconds'],raw[1]['end'])
    def test_unsupported_prefixes_fail_without_unsigned_substring(self):
        for amount in ['--$1.4','$--1.4','$$1.4','-$-1.4','$ -1.4','−−1.4']:
            with self.subTest(amount=amount),self.assertRaises(c.Blocked):
                c.align_exact([{'shot_id':'s','narration':amount}],[{'word':amount,'start':1,'end':2}],3,{},30)
    def test_ordinary_positive_date_range_and_percent_cues_unchanged(self):
        for amount in ['$1.4','1951','50-50','2%','1.5¢']:
            _,cues=c.align_exact([{'shot_id':'s','narration':amount}],[{'word':amount,'start':1,'end':2}],3,{},30)
            self.assertEqual(cues[0]['display'],amount)
    def test_signed_bare_and_percent_quantities_preserved(self):
        for amount in ['-1.4','−1.4','-2%','+1.4']:
            _,cues=c.align_exact([{'shot_id':'s','narration':amount}],[{'word':amount,'start':1,'end':2}],3,{},30)
            self.assertEqual(cues[0]['display'],amount)
    def test_comparison_still_rejects_opposite_sign(self):
        for source,heard in [('−$1.4','$1.4'),('$-1.4','$1.4'),('$1.4','-$1.4')]:
            with self.subTest(source=source),self.assertRaises(c.Blocked):
                c.align_exact([{'shot_id':'s','narration':source}],[{'word':heard,'start':1,'end':2}],3,{},30,comparison_mode='token_decimal_v1')

if __name__=='__main__':unittest.main(verbosity=2)
