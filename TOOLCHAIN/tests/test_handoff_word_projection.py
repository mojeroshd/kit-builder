"""Owner-scoped v3.1 handoff projection: synthetic and real timestamp pairs."""
import copy, math, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'SYSTEM/scripts/python'))

# Adjacent pairs from the retained E1 alignment evidence, never provider calls.
PAIRS = [
    ('per',81.409996,81.649994,'contract.',81.21,83.09),
    ('not',87.21,87.35,'describe',87.09,87.85),
    ('more',138.53,138.65,'distant',138.51,139.13),
    ('tell',151.59999,151.79999,'us',151.31999,152.04),
    ('continued',157.01999,157.51999,'to',157.0,157.78),
    ('the',201.54,201.64,'paying',201.5,201.92),
    ('the',218.95,219.13,'original',218.75,219.53),
    ('thing',235.77,235.95,'as',235.47,236.21),
    ('mean',253.83,254.17,'the',253.73,254.45),
    ('losses',280.33002,280.79,'or',280.29,281.23),
]

class Projection(unittest.TestCase):
    def test_all_ten_real_pairs_are_projected_only_in_copies(self):
        from v3_word_assembly import project_bounded_word_starts
        for prev, a, b, word, c, d in PAIRS:
            with self.subTest(word=word, start=c):
                original=[{'word':prev,'start':a,'end':b},{'word':word,'start':c,'end':d}]
                saved=copy.deepcopy(original)
                projected,gaps=project_bounded_word_starts(original,30)
                self.assertEqual(original,saved)
                self.assertEqual(projected[0],original[0])
                self.assertEqual(projected[1]['start'],math.floor(b*30+.5)/30)
                self.assertEqual(projected[1]['end'],d)
                self.assertEqual(projected[1]['word'],word)
                self.assertEqual(len(gaps),1)
                self.assertIn(word,gaps[0]['reason'])
                self.assertIn(str(c),gaps[0]['reason'])
                self.assertEqual(gaps[0]['field'],'timing.words.1.start')
    def test_above_bound_is_rejected(self):
        from v3_word_assembly import project_bounded_word_starts
        with self.assertRaisesRegex(ValueError,'beyond'):
            project_bounded_word_starts([{'word':'a','start':2,'end':2.1},{'word':'b','start':2-1/3-.000001,'end':2.4}],30)
    def test_at_bound_is_allowed(self):
        from v3_word_assembly import project_bounded_word_starts
        result,gaps=project_bounded_word_starts([{'word':'a','start':2,'end':2.1},{'word':'b','start':2-1/3,'end':2.4}],30)
        self.assertEqual(result[1]['start'],2.1);self.assertEqual(len(gaps),1)
    def test_adjustment_must_remain_before_own_end(self):
        from v3_word_assembly import project_bounded_word_starts
        with self.assertRaisesRegex(ValueError,'end'):
            project_bounded_word_starts([{'word':'a','start':2,'end':2.2},{'word':'b','start':1.9,'end':2.2}],30)
    def test_cascading_new_reversal_is_rejected(self):
        from v3_word_assembly import project_bounded_word_starts
        with self.assertRaisesRegex(ValueError,'non-monotonic'):
            project_bounded_word_starts([{'word':'a','start':2,'end':2.3},{'word':'b','start':1.9,'end':2.5},{'word':'c','start':2.2,'end':2.6}],30)
    def test_grant_is_bound_to_epoch_project_inputs_and_actual_reply(self):
        import hashlib
        from v3_word_assembly import require_word_adjustment_grant
        digest=lambda b:hashlib.sha256(b).hexdigest()
        raw=b'alignment'; master=b'master'; epoch=b'epoch'; approval=b'TEST ONLY owner reply'
        grant={'schema':'timeledger.handoff-word-adjustment.v1','project_id':'TEST-PROJECT','run_key':'TEST-RUN',
               'epoch_sha256':digest(epoch),'alignment_sha256':digest(raw),'master_sha256':digest(master),
               'fps':30,'approval_file':'test-approval.txt','approval_sha256':digest(approval),'intent_ref':'TEST-ONLY:fixture'}
        class RS:
            def __init__(self,g):self.g=g
            def obj(self,path):return self.g if path.startswith('.front-runtime/') else {'authorization_origin':{'project_id':'TEST-PROJECT'},'run_key':'TEST-RUN'}
            def read(self,path):return epoch if path.endswith('EPOCH.json') else approval
        require_word_adjustment_grant(RS(grant),raw,master,30)
        for field in ('project_id','run_key','epoch_sha256','alignment_sha256','master_sha256','approval_sha256'):
            bad=dict(grant);bad[field]='tampered'
            with self.subTest(field=field),self.assertRaises(ValueError):require_word_adjustment_grant(RS(bad),raw,master,30)
        with self.assertRaises(ValueError):require_word_adjustment_grant(RS(grant),raw,master,24)
        bad=dict(grant);bad['intent_ref']=''
        with self.assertRaises(ValueError):require_word_adjustment_grant(RS(bad),raw,master,30)
    def test_monotonic_overlap_is_never_adjusted(self):
        from v3_word_assembly import project_bounded_word_starts
        w=[{'word':'a','start':1,'end':1.5},{'word':'b','start':1.1,'end':1.6}]
        out,gaps=project_bounded_word_starts(w,30);self.assertEqual(out,w);self.assertEqual(gaps,[])

if __name__ == '__main__': unittest.main()
