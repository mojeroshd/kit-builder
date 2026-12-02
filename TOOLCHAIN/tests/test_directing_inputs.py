"""K25: exact directing anchors, quantities, vocabulary and additive export.
All synthetic grants remain test-only. EP2 bytes are read, never repaired.
"""
from pathlib import Path
import copy,hashlib,json,os,shutil,sys,tempfile,unittest,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT)]
from fixture_support import FIXTURES, project_fixture, frozen_ep2_research
import directing_inputs as D
import front_handoff_v2 as H

CATALOG=b'''PLATE CATALOG\nOwner-cleared plates (restrictions and artwork review still apply):
money_banknotes_blank_34 | stack of banknotes | best use: schematic money
Registered but NOT owner-cleared: pending inspection
bld_refinery_oil_34 | oil refinery | best use: oil industry
'''

def fixture():
    text='The company paid twenty dollars for patent rights.'
    shots=[{'shot_id':'S'+str(i),'narration':text,'claim_ids':['C1'],'visual_intent':'amount_reveal'} for i in range(4)]
    words=[{'word':word,'start':i*10+j*.4,'end':i*10+j*.4+.3,'shot_id':s['shot_id'],'matched':True}
           for i,s in enumerate(shots) for j,word in enumerate(text.split())]
    q={'kind':'amount','value':'20','unit':'USD','literal':'20 dollars'}
    claims=[{'claim_id':'C1','text':'The company paid 20 dollars for patent rights.','quantities':[q]}]
    binding={'run_key':'SYNTHETIC_TEST_ONLY','locked_script_sha256':'synthetic','words_sha256':'synthetic'}
    entity={'entity_id':'money','literal':'banknotes','plate':'money_banknotes_blank_34',
            **{k:D.catalog_entries(CATALOG)['money_banknotes_blank_34'][k] for k in ('clearance',)},'description':'stack of banknotes'}
    data={'schema':D.SCHEMA,'word_indexing':D.INDEXING,'run_key':binding['run_key'],'bindings':binding,'entities':[entity],'plate_needs':[],'shots':[]}
    for i,s in enumerate(shots):
        a=text.index('twenty dollars');ar=[a,a+len('twenty dollars')]
        label={'label_id':'L','text':'twenty dollars','source':{'kind':'narration','char_range':ar},
               'anchor':{'text':'twenty dollars','char_range':ar},'word_index_range':D.anchor_range(shots,words,i,*ar)}
        data['shots'].append({'shot_id':s['shot_id'],'board_id':'BOARD_001','labels':[label],
            'entities':[{'label_id':'L',**{k:entity[k] for k in ('entity_id','literal','plate')}}],
            'numbers':[{'label_id':'L','claim_id':'C1','quantity':copy.deepcopy(q)}],'visual_intent':'amount_reveal'})
    return data,shots,words,claims,CATALOG,binding


def install_synthetic_directing(project,ledger):
    """Existing end-to-end fixture now authors its mandatory new output, not a bypass."""
    _,payload,_=H._assemble(project,ledger,include_directing=False)
    payload['directing/PLATE_CATALOG.txt']=CATALOG
    shots=json.loads(payload['timing/shots.json'])['shots'];words=json.loads(payload['timing/words.json'])['words']
    e={'entity_id':'ledger','literal':'banknotes','plate':'money_banknotes_blank_34',
       'description':'stack of banknotes','clearance':D.catalog_entries(CATALOG)['money_banknotes_blank_34']['clearance']}
    rows=[]
    for i,s in enumerate(shots):
        text='public payments';a=s['narration'].index(text);ar=[a,a+len(text)]
        rows.append({'shot_id':s['shot_id'],'board_id':'BOARD_%03d'%(i//4+1),
            'labels':[{'label_id':'L','text':text,'source':{'kind':'narration','char_range':ar},'anchor':{'text':text,'char_range':ar},'word_index_range':D.anchor_range(shots,words,i,*ar)}],
            'entities':[{'label_id':'L',**{k:e[k] for k in ('entity_id','literal','plate')}}],'numbers':[], 'visual_intent':s['visual_intent']})
    binding=D.bundle_bindings(payload)
    data={'schema':D.SCHEMA,'word_indexing':D.INDEXING,'bindings':binding,'run_key':binding['run_key'],'entities':[e],'plate_needs':[],'shots':rows}
    D.validate(data,shots,words,json.loads(payload['claims/ledger.json'])['claims'],CATALOG,binding)
    (project/'DIRECTING_INPUTS.json').write_bytes(H.canonical(data));(project/'PLATE_CATALOG.txt').write_bytes(CATALOG)

class DirectingInputs(unittest.TestCase):
    def setUp(self):
        self.args=fixture();self.data,self.shots,self.words,self.claims,self.cat,self.bind=self.args
    def check(self): return D.validate(*self.args)
    def bad(self,pattern='Directing inputs'):
        with self.assertRaisesRegex(ValueError,pattern):self.check()
    def test_duplicate_keys_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate JSON'):D.decode(b'{"x":1,"x":2}')
    def test_nonfinite_json_rejected(self):
        for raw in [b'{"x":NaN}',b'{"x":1e999}']:
            with self.subTest(raw=raw),self.assertRaisesRegex(ValueError,'nonfinite'):D.decode(raw)
    def test_unknown_numeric_form_fails_closed(self):
        with self.assertRaisesRegex(ValueError,'unclassified numeric'):D.numeric_mentions('$4.5 unknown')
    def test_missing_needs_are_complete_and_unique(self):
        e=self.data['entities'][0];e.update(plate='MISSING',description='Schematic banknotes needed.',clearance='missing; no artwork supplied')
        for row in self.data['shots']:row['entities'][0]['plate']='MISSING'
        self.data['plate_needs']=[{k:e[k] for k in ('entity_id','literal','description')}]
        self.assertEqual(self.check()['missing_plates'],1)
    def test_valid_counts_and_no_mutation(self):
        before=copy.deepcopy(self.args);r=self.check();self.assertEqual((r['shots'],r['boards'],r['labels'],r['missing_plates']),(4,1,4,0));self.assertEqual(r['warnings'],[]);self.assertEqual(before,self.args)
    def test_case_sensitive_substring(self):
        self.data['shots'][0]['labels'][0]['text']='Twenty dollars';self.bad('substring')
    def test_non_substring_label(self):
        self.data['shots'][0]['labels'][0]['text']='twenty euros';self.bad('substring')
    def test_wrong_source_char_range(self):
        self.data['shots'][0]['labels'][0]['source']['char_range']=[0,14];self.bad('substring')
    def test_anchor_not_locked_substring(self):
        self.data['shots'][0]['labels'][0]['anchor']['text']='twenty euros';self.bad('anchor not exact')
    def test_wrong_word_range(self):
        self.data['shots'][0]['labels'][0]['word_index_range']=[0,2];self.bad('word range mismatch')
    def test_bool_word_indices_rejected(self):
        self.data['shots'][0]['labels'][0]['word_index_range']=[True,False];self.bad('invalid word index')
    def test_unmatched_word_rejected(self):
        self.words[3]['matched']=False;self.bad('unmatched')
    def test_missing_match_flag_independently_verified(self):
        del self.words[3]['matched'];self.assertEqual(self.check()['status'],'PASS')
    def test_missing_shot_id_independently_verified(self):
        del self.words[3]['shot_id'];self.assertEqual(self.check()['status'],'PASS')
    def test_wrong_word_shot_rejected(self):
        self.words[3]['shot_id']='S1';self.bad('cross-shot')
    def test_true_flag_cannot_forge_lexical_match(self):
        self.words[3]['word']='thirty';self.bad('independently matched')
    def test_one_word_label_rejected(self):
        self.data['shots'][0]['labels'][0]['text']='twenty';self.bad('2-5 words')
    def test_six_word_label_rejected(self):
        self.data['shots'][0]['labels'][0]['text']='The company paid twenty dollars for';self.bad('2-5 words')
    def test_three_labels_elsewhere_rejected(self):
        self.data['shots'][0]['labels']*=3;self.bad('1-2 labels')
    def test_no_labels_rejected(self):
        self.data['shots'][0]['labels']=[];self.bad('1-2 labels')
    def test_board_size_warns_not_fails(self):
        self.data['shots'][0]['board_id']='BOARD_002';r=self.check();self.assertEqual(len(r['warnings']),1);self.assertIn('1 sentences',r['warnings'][0])
    def test_nonconsecutive_board_reuse_rejected(self):
        self.data['shots'][1]['board_id']='BOARD_002';self.bad('nonconsecutive')
    def test_missing_board_rejected(self):
        del self.data['shots'][0]['board_id'];self.bad('invalid shot fields')
    def test_shot_order_rejected(self):
        self.data['shots'].reverse();self.bad('order/identity')
    def test_missing_shot_rejected(self):
        self.data['shots'].pop();self.bad('every shot')
    def test_none_intent_rejected(self):
        self.shots[0]['visual_intent']='none';self.data['shots'][0]['visual_intent']='none';self.bad('visual_intent')
    def test_changed_intent_rejected(self):
        self.data['shots'][0]['visual_intent']='cause_chain';self.bad('visual_intent')
    def test_inconsistent_entity_mapping_rejected(self):
        self.data['shots'][0]['entities'][0]['plate']='bld_refinery_oil_34';self.bad('inconsistent')
    def test_unknown_plate_rejected(self):
        self.data['entities'][0]['plate']='invented';self.bad('unknown plate')
    def test_pending_plate_cannot_claim_clearance(self):
        e=self.data['entities'][0];e.update(plate='bld_refinery_oil_34',description='oil refinery');self.bad('clearance overstated')
    def test_missing_description_rejected(self):
        self.data['entities'][0].update(plate='MISSING',description='',clearance='missing; no artwork supplied');self.bad('one-line')
    def test_missing_plate_needs_rejected(self):
        self.data['plate_needs']=[{'entity_id':'made_up'}];self.bad('plate_needs')
    def test_missing_entity_links_rejected(self):
        self.data['shots'][0]['entities']=[];self.bad('one entity per label')
    def test_duplicate_canonical_entity_rejected(self):
        self.data['entities']*=2;self.bad('duplicate/invalid entity')
    def test_numbers_without_quantities_rejected(self):
        self.data['shots'][0]['numbers']=[];self.bad('lacks backing quantity')
    def test_unrelated_quantity_rejected(self):
        q=self.data['shots'][0]['numbers'][0]['quantity'];q['literal']='30 dollars';self.claims[0]['quantities'].append(q);self.bad('irrelevant quantity')
    def test_quantity_value_must_be_exact_ledger_value(self):
        self.data['shots'][0]['numbers'][0]['quantity']['value']='200';self.bad('not in ledger')
    def test_null_quantity_value_rejected(self):
        self.data['shots'][0]['numbers'][0]['quantity']['value']=None;self.bad('not in ledger')
    def test_number_wrong_claim_rejected(self):
        self.data['shots'][0]['numbers'][0]['claim_id']='MISSING';self.bad('unknown/unmapped')
    def test_number_claim_not_mapped_to_shot_rejected(self):
        self.shots[0]['claim_ids']=[];self.bad('unknown/unmapped')
    def test_duplicate_quantity_link_rejected(self):
        self.data['shots'][0]['numbers']*=2;self.bad('duplicate number')
    def test_spelled_out_number_scanner(self):
        self.assertTrue(D.numeric_mentions('twenty percent'));self.assertTrue(D.numeric_mentions('one license'));self.assertFalse(D.numeric_mentions('patent rights'))
    def test_wrong_numeric_unit_does_not_pass(self):
        self.assertFalse(D.quantity_covers('twenty percent',{'kind':'amount','literal':'20 dollars'},(0,6,'twenty')))
        self.assertFalse(D.quantity_covers('twenty percent',{'kind':'count','literal':'20'},(0,6,'twenty')))
    def test_numeric_expansions_cannot_borrow_partial_quantity(self):
        for text in ['20% stake','$20 million']:
            q={'kind':'count','literal':'20','value':'20','unit':'shares'}
            self.assertFalse(any(D.quantity_covers(text,q,m) for m in D.numeric_mentions(text)))
    def test_spelled_compound_backed_by_same_quantity(self):
        q={'kind':'count','literal':'21','value':'21','unit':'shares'}
        self.assertTrue(all(D.quantity_covers('twenty one shares',q,m) for m in D.numeric_mentions('twenty one shares')))
    def test_ledger_label_with_spoken_equivalent_anchor(self):
        for row in self.data['shots']:
            l=row['labels'][0];a=self.claims[0]['text'].index('20 dollars');l['text']='20 dollars';l['source']={'kind':'ledger','claim_id':'C1','char_range':[a,a+10]}
        self.assertEqual(self.check()['status'],'PASS')
    def test_ledger_label_without_real_anchor_rejected(self):
        l=self.data['shots'][0]['labels'][0];l['text']='patent rights';a=self.claims[0]['text'].index('patent rights');l['source']={'kind':'ledger','claim_id':'C1','char_range':[a,a+13]};self.bad('spoken anchor differ')
    def test_input_binding_mismatch_rejected(self):
        self.data['bindings']={};self.bad('bindings differ')
    def test_wrong_index_convention_rejected(self):
        self.data['word_indexing']='shot-local';self.bad('indexing')
    def test_punctuation_does_not_require_displaying_comma(self):
        self.words[4]['word']='dollars,';self.assertEqual(self.check()['status'],'PASS')
    def test_compound_timing_entry_uses_global_entry_indices(self):
        self.words[3:5]=[{**self.words[3],'word':'twenty dollars','end':self.words[4]['end']}]
        for i,row in enumerate(self.data['shots']):
            ar=row['labels'][0]['anchor']['char_range'];row['labels'][0]['word_index_range']=D.anchor_range(self.shots,self.words,i,*ar)
        self.assertEqual(self.data['shots'][0]['labels'][0]['word_index_range'],[3,4]);self.assertEqual(self.check()['status'],'PASS')

class EP2Directing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ep=project_fixture('ep2')
        # v2.12 item 2: EP2 predates the episode-state
        # record system; the disposable fixture copy
        # declares that through the stage gate's own
        # legacy path before the handoff is assembled.
        (cls.ep/'legacy-no-record.json').write_text(json.dumps({'episode':'EP2','reason':'Historical fixture episode; predates the episode-state record system.'}))
        pj=json.loads((cls.ep/'PROJECT.json').read_text());cls.ledger=pj['front_handoff_ledger']['file']
        with frozen_ep2_research(cls.ep):
            cls.rs,cls.payload,cls.manifest=H.assemble(cls.ep,cls.ledger)
    def test_all_81_shots_23_boards_163_labels(self):
        r=D.validate_payload(self.payload);self.assertEqual((r['shots'],r['boards'],r['labels'],r['missing_plates']),(81,23,163,2));self.assertEqual(len(r['warnings']),1)
    def test_owner_three_labels_exception_is_exact(self):
        d=json.loads(self.payload['directing_inputs.json']);r=next(r for r in d['shots'] if r['shot_id']=='B1_C5');self.assertEqual([l['text'] for l in r['labels']],D.EP2_THREE)
    def test_every_unmatched_entry_excluded(self):
        d=json.loads(self.payload['directing_inputs.json']);w=json.loads(self.payload['timing/words.json'])['words'];bad={i for i,x in enumerate(w) if x.get('matched') is False};self.assertEqual(len(bad),12);self.assertIn('Sassanese',[w[i]['word'] for i in bad])
        for row in d['shots']:
            self.assertNotEqual(row['visual_intent'],'none')
            for l in row['labels']:self.assertFalse(bad.intersection(range(*l['word_index_range'])))
    def test_style_reference_literal_objects(self):
        d=json.loads(self.payload['directing_inputs.json']);links={l['label_id']:l for r in d['shots'] for l in r['entities']};labels={l['text']:links[l['label_id']]['plate'] for r in d['shots'] for l in r['labels']}
        for text,plate in [('American oil group','bld_refinery_oil_34'),('German chemical company','bld_chemical_works_34'),('IG Farben','bld_chemical_works_34'),('the Jersey group','bld_refinery_oil_34'),('a company called SIG','bld_company_office_34'),('The federal court','obj_judge_gavel_unmarked_34')]:self.assertEqual(labels[text],plate)
    def test_shot_schema_and_locked_assets_unchanged(self):
        # Fixed historical digests; no dependency on a previous workspace path.
        self.assertEqual(H.sha((H.CONTRACT/'shots.schema.json').read_bytes()),'2c97f6412027ecd9df89a7985221d88374a83b4509d19ae17221b48321079344')
        old=FIXTURES/'handoffs/EP2_HANDOFF_PRE_K25.zip'
        with zipfile.ZipFile(old) as z:
            for name in ['script/locked-script.md','script/text-lock.json','audio/narration.wav','timing/words.json','timing/timing.json']:
                self.assertEqual(self.payload[name],z.read(name))
    def test_new_bundle_roundtrip_and_deterministic_zip(self):
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/'a.zip';b=Path(td)/'b.zip';H.write_zip(a,self.payload);H.write_zip(b,self.payload)
            self.assertEqual(H.sha(a.read_bytes()),H.sha(b.read_bytes()));r=H.verify_bundle(a);self.assertEqual(r['directing_inputs']['shots'],81)
    def test_missing_source_blocks_assembly(self):
        from unittest.mock import patch
        original=H.ReadSet.read
        def read(rs,name):
            if name=='DIRECTING_INPUTS.json':raise ValueError('Missing directing source')
            return original(rs,name)
        with frozen_ep2_research(self.ep),patch.object(H.ReadSet,'read',read),self.assertRaisesRegex(ValueError,'Missing directing source'):H.assemble(self.ep,self.ledger)
    def test_invalid_sidecar_blocks_before_publication(self):
        p=dict(self.payload);d=json.loads(p['directing_inputs.json']);d['shots'][0]['labels'][0]['text']='invented words';p['directing_inputs.json']=H.canonical(d)
        with self.assertRaises(ValueError):D.validate_payload(p)
    def test_saved_validation_report_cannot_lie(self):
        p=dict(self.payload);p['directing/validation.json']=H.canonical({'status':'PASS','labels':0})
        m=copy.deepcopy(self.manifest);m['files']['directing/validation.json']={'sha256':H.sha(p['directing/validation.json']),'bytes':len(p['directing/validation.json'])};p['manifest.json']=H.canonical(m)
        with tempfile.TemporaryDirectory() as td:
            archive=Path(td)/'bad.zip';H.write_zip(archive,p)
            with self.assertRaisesRegex(ValueError,'validation report differs'):H.verify_bundle(archive)
    def test_new_bundle_cannot_drop_sidecar(self):
        p={k:v for k,v in self.payload.items() if k not in {'directing_inputs.json','directing/PLATE_CATALOG.txt','directing/validation.json'}}
        m=copy.deepcopy(self.manifest);m['files']={k:v for k,v in m['files'].items() if k in p};p['manifest.json']=H.canonical(m)
        with tempfile.TemporaryDirectory() as td:
            archive=Path(td)/'bad.zip';H.write_zip(archive,p)
            with self.assertRaisesRegex(ValueError,'Missing directing_inputs'):H.verify_bundle(archive)
    def test_historical_pre_k25_bundle_remains_verifiable(self):
        old=FIXTURES/'handoffs/EP2_HANDOFF_PRE_K25.zip';r=H.verify_bundle(old);self.assertEqual(r['shots'],81);self.assertEqual(r['directing_inputs'],'HISTORICAL_PRE_K25_NOT_INCLUDED')
