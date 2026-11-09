"""Closed v3.1 handoff verification with synthetic bytes only."""
import json, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'SYSTEM/scripts/python'), str(ROOT / 'tests')]
from front_handoff_verify import verify_bundle
from test_handoff_v3 import candidate as v3_candidate, encode, sha, archive


def candidate():
    files = v3_candidate()
    claim = {'claim_id':'C1', 'text':'A claim', 'source':{'refs':['Source'], 'urls':[], 'capture_files':[], 'capture_sha256':[], 'locator':'Page 1 — exact quote: True words.'}, 'limitations':None, 'quantities':None, 'evidence_status':None, 'scope_basis':None, 'contradictions':None, 'sentence_id':'S1', 'sentence_text':'A test sentence.', 'source_row':2, 'original_fields':{'claim_id':'C1', 'claim':'A claim', 'source_locator':'Page 1 — exact quote: True words.'}, 'shot_ids':['S1']}
    files['timing/words.json'] = encode({'words':[{'word':'A','start':0.1,'end':0.2}], 'alignment_status':'UNVERIFIED', 'estimated':True, 'measured_exact_boundaries':False, 'exact_word_boundaries_verified':False, 'timing_acceptance':'CONFIRMED', 'accepted_precision_limits':['Fixture only']})
    files['evidence/quotes.json'] = encode({'schema':'timeledger.studio-handoff.v3.1.quotes', 'ledger':{'schema':'timeledger.studio-handoff.v2.ledger','claims':[claim]}, 'shots':[{'shot_id':'S1','claim_id':'C1','quote':'True words.','source_title':None,'page':None,'source':claim['source']}]})
    m=json.loads(files['manifest.json']);m['schema']='timeledger.studio-handoff.v3.1';m['expected']['files']=9
    files['manifest.json']=encode(m); rebind(files)
    return files


def rebind(files):
    m=json.loads(files['manifest.json'])
    m['files']={k:{'sha256':sha(v),'bytes':len(v)} for k,v in files.items() if k!='manifest.json'}
    m['bindings'].update({'words_sha256':sha(files['timing/words.json']), 'quotes_sha256':sha(files['evidence/quotes.json'])})
    files['manifest.json']=encode(m)

class HandoffV31(unittest.TestCase):
    def verify(self, files):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fixture.zip';archive(files,p);return verify_bundle(p)
    def test_versioned_cli_routes_to_gated_v31(self):
        # Inspect source only: do not create a project, simulate consent or export.
        import ast, inspect, front_cli, front_handoff_v31_export
        tree=ast.parse(inspect.getsource(front_cli.dispatch))
        handoff=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and isinstance(n.test,ast.Compare) and ast.unparse(n.test)=="a.cmd == 'handoff-v31'")
        imports=[n.module for n in ast.walk(handoff) if isinstance(n,ast.ImportFrom)]
        self.assertIn('front_handoff_v31_export',imports)
        code=inspect.getsource(front_handoff_v31_export.export)
        self.assertIn('front_safety.require_consent(root)',code)
        self.assertIn('require_export_consent(root, bindings)',code)
    def test_fixture_passes(self):
        r=self.verify(candidate());self.assertEqual((r['status'],r['files'],r['shots']),('EXPORTED',9,1))
    def test_missing_words_rejected(self):
        f=candidate();del f['timing/words.json']
        with self.assertRaisesRegex(ValueError,'ZIP membership mismatch'):self.verify(f)
    def test_quote_not_matching_ledger_rejected(self):
        f=candidate();q=json.loads(f['evidence/quotes.json']);q['shots'][0]['quote']='Invented';f['evidence/quotes.json']=encode(q);rebind(f)
        with self.assertRaisesRegex(ValueError,'Quote does not match ledger'):self.verify(f)
    def test_excluded_post_audio_word_rejected(self):
        f=candidate();w=json.loads(f['timing/words.json']);w['words'].append({'word':'excluded','start':1.01,'end':1.02});f['timing/words.json']=encode(w);rebind(f)
        with self.assertRaisesRegex(ValueError,'post-audio word'):self.verify(f)
    def test_unknown_file_rejected(self):
        f=candidate();f['unknown.txt']=b'x'
        with self.assertRaisesRegex(ValueError,'ZIP membership mismatch'):self.verify(f)
    def test_missing_quote_requires_gap(self):
        f=candidate();q=json.loads(f['evidence/quotes.json']); c=q['ledger']['claims'][0]
        c['source']['locator']='Page 1';c['original_fields']['source_locator']='Page 1'
        q['shots'][0].update({'quote':None,'source':c['source']});f['evidence/quotes.json']=encode(q);rebind(f)
        with self.assertRaisesRegex(ValueError,'Missing quotation gap'):self.verify(f)
        g={'claim_id':'C1','field':'evidence.quote.S1','reason':'No exact quotation recorded in source ledger'}
        gaps=json.loads(f['GAPS.json']);gaps['gaps'].append(g);f['GAPS.json']=encode(gaps)
        m=json.loads(f['manifest.json']);m['gaps']=[g];m['expected']['gaps']=1;f['manifest.json']=encode(m);rebind(f)
        self.assertEqual(self.verify(f)['status'],'EXPORTED_WITH_GAPS')
    def test_prepare_projects_accepted_words_and_ledger(self):
        from unittest.mock import patch
        from front_handoff_v31_export import prepare
        f=candidate();q=json.loads(f['evidence/quotes.json']);w=json.loads(f['timing/words.json'])
        report={'in_audio_words':w['words'],'excluded_after_audio':[{'word':'excluded','start':1.01,'end':1.02}], 'measured_exact_boundaries':False}
        raw=encode(report)
        class ReadSet:
            def obj(self, rel):
                return {'evidence':{'audio/ALIGNMENT_V3.json':sha(raw)}} if rel=='STATE.json' else report
            def read(self, rel):return raw
            def recheck(self):pass
        source=dict(f)
        source['handoff/projected-words.json']=encode({'words':w['words']})
        source['claims/ledger.json']=encode(q['ledger'])
        source['episode.json']=encode({'timing_precision':{'estimated':True,'alignment_status':'UNVERIFIED'}})
        source['evidence/timing-confirmation.json']=encode({'status':'CONFIRMED','exact_word_boundaries_verified':False,'accepted_precision_limits':['Fixture only']})
        with patch('v3_word_assembly.assemble',return_value=(ReadSet(),source,{'gaps':[]})):
            _, files, bindings = prepare('synthetic-not-a-project')
        self.assertEqual(json.loads(files['timing/words.json'])['words'],report['in_audio_words'])
        self.assertEqual(bindings['words_sha256'],sha(files['timing/words.json']))
        self.assertEqual(bindings['quotes_sha256'],sha(files['evidence/quotes.json']))
        self.assertEqual(self.verify(files)['status'],'EXPORTED')

    def test_projected_word_and_disclosed_gap_survive_verifier(self):
        from unittest.mock import patch
        from front_handoff_v31_export import prepare
        from v3_word_assembly import project_bounded_word_starts
        f=candidate();q=json.loads(f['evidence/quotes.json'])
        original=[{'word':'first','start':.2,'end':.4},{'word':'second','start':.15,'end':.6}]
        projected,gaps=project_bounded_word_starts(original,30)
        report={'in_audio_words':original,'excluded_after_audio':[], 'measured_exact_boundaries':False}
        raw=encode(report)
        class ReadSet:
            def obj(self, rel):return {'evidence':{'audio/ALIGNMENT_V3.json':sha(raw)}} if rel=='STATE.json' else report
            def read(self, rel):return raw
            def recheck(self):pass
        source=dict(f)
        source['handoff/projected-words.json']=encode({'words':projected})
        source['claims/ledger.json']=encode(q['ledger'])
        source['episode.json']=encode({'timing_precision':{'estimated':True,'alignment_status':'UNVERIFIED'}})
        source['evidence/timing-confirmation.json']=encode({'status':'CONFIRMED','exact_word_boundaries_verified':False,'accepted_precision_limits':['Fixture only']})
        with patch('v3_word_assembly.assemble',return_value=(ReadSet(),source,{'gaps':gaps})):
            _,files,_=prepare('synthetic-not-a-project')
        saved=json.loads(files['timing/words.json']); saved_gaps=json.loads(files['GAPS.json'])['gaps']
        self.assertEqual(saved['words'],projected);self.assertEqual(saved_gaps,gaps)
        self.assertIn(gaps[0]['reason'],saved['accepted_precision_limits'])
        self.assertEqual(self.verify(files)['status'],'EXPORTED_WITH_GAPS')
        self.assertEqual(report['in_audio_words'],original)

if __name__=='__main__':unittest.main()
