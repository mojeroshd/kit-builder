"""Offline-only K-U2 primitives; no real owner, key, API or network."""
import sys,sqlite3,unittest
from pathlib import Path
from datetime import datetime,timezone,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
import front_ku2 as K
NOW=datetime(2026,11,2,tzinfo=timezone.utc)
def v(id,age=100,views=100,duration=600,channel='C'):
 return {'video_id':id,'channel_id':channel,'duration_seconds':duration,'views':views,'published_at':(NOW-timedelta(days=age)).isoformat()}
class KU2(unittest.TestCase):
 def setUp(self):
  self.c=sqlite3.connect(':memory:',isolation_level=None)
  self.c.execute('CREATE TABLE ku2_budget(run_id TEXT PRIMARY KEY,budget INTEGER,spent INTEGER,seed_verified INTEGER,status TEXT)')
  self.c.execute('CREATE TABLE ku2_attempts(run_id TEXT,endpoint TEXT,phase TEXT,units INTEGER)')
  self.c.execute("INSERT INTO ku2_budget VALUES('t',2900,0,0,'RUNNING')")
 def tearDown(self):self.c.close()
 def test_estimate(self):self.assertEqual(K.estimate()['estimated_total'],2144)
 def test_seeds_not_returned(self):
  ids=[x[1] for x in K.SEEDS];d=K.seed_result(ids,[{'id':x} for x in ids[:4]]);self.assertEqual(d['not_returned'],ids[4:])
 def test_seeds_invalid_response(self):
  with self.assertRaises(K.GuardError):K.seed_result([x[1] for x in K.SEEDS],[{'id':'fabricated'}])
 def test_pre_search_requires_seed(self):
  with self.assertRaises(K.GuardError):K.reserve(self.c,'t','search.list','search')
  self.assertEqual(K.reserve(self.c,'t','channels.list','seed'),1)
 def test_unauthorized_endpoint_and_phase(self):
  for endpoint,phase in [('captions.list','seed'),('search.list','seed'),('videos.list','seed')]:
   with self.subTest(endpoint=endpoint),self.assertRaises(K.GuardError):K.reserve(self.c,'t',endpoint,phase)
 def test_cap_counts_failed_attempts(self):
  self.c.execute("UPDATE ku2_budget SET spent=2800,seed_verified=1")
  self.assertEqual(K.reserve(self.c,'t','search.list','search'),2900)
  with self.assertRaises(K.GuardError):K.reserve(self.c,'t','videos.list','baseline')
  self.assertEqual(self.c.execute('select sum(units) from ku2_attempts').fetchone()[0],100)
 def test_atomic_no_partial_write_on_block(self):
  self.c.execute("UPDATE ku2_budget SET spent=2850,seed_verified=1")
  with self.assertRaises(K.GuardError):K.reserve(self.c,'t','search.list','search')
  self.assertEqual(self.c.execute('select spent from ku2_budget').fetchone()[0],2850)
  self.assertEqual(self.c.execute('select count(*) from ku2_attempts').fetchone()[0],0)
 def test_lifetime_run_cap_not_reset_at_midnight(self):
  self.c.execute("UPDATE ku2_budget SET spent=2900,seed_verified=1")
  with self.assertRaises(K.GuardError):K.reserve(self.c,'t','channels.list','enrichment')
 def test_candidate_outlier(self):
  x=K.median_comparison(v('target',views=300),[v('v%d'%i) for i in range(12)],NOW.isoformat(),False)
  self.assertEqual(x['sample_size'],12);self.assertEqual(x['baseline_median_views'],100);self.assertEqual(x['ratio'],3);self.assertTrue(x['outlier'])
 def test_not_enough_baseline_is_unknown(self):
  x=K.median_comparison(v('target',views=999),[v('v%d'%i) for i in range(9)],NOW.isoformat(),True)
  self.assertIsNone(x['ratio']);self.assertIsNone(x['outlier']);self.assertTrue(x['scan_truncated'])
 def test_zero_median_unknown(self):
  x=K.median_comparison(v('target',views=999),[v('v%d'%i,views=0) for i in range(10)],NOW.isoformat(),False);self.assertIsNone(x['ratio'])
 def test_other_channel_bad_age_live_excluded(self):
  samples=[v('v%d'%i) for i in range(10)]+[v('other',channel='D'),v('old',age=201),{**v('live'),'live':True}]
  self.assertEqual(K.median_comparison(v('target'),samples,NOW.isoformat(),False)['sample_size'],10)
 def test_duplicate_baseline_fails(self):
  with self.assertRaises(K.GuardError):K.median_comparison(v('target'),[v('dup'),v('dup')],NOW.isoformat(),False)
 def test_closest_age_limit_and_determinism(self):
  rows=[v('v%02d'%i,age=100+i) for i in range(25)];a=K.median_comparison(v('target'),rows,NOW.isoformat(),True);b=K.median_comparison(v('target'),list(reversed(rows)),NOW.isoformat(),True);self.assertEqual(a,b);self.assertEqual(a['sample_size'],20)
 def test_strong_needs_independent_checked_channels(self):
  w={'channel_id':'A','outlier':True,'topic_verified':True,'us_connection_verified':True}
  self.assertEqual(K.demand_label([w,w]),'MEDIUM');self.assertEqual(K.demand_label([w,{**w,'channel_id':'B'}]),'STRONG');self.assertEqual(K.demand_label([{**w,'us_connection_verified':False}]),'THIN')
 def test_invalid_target_does_not_produce_ratio(self):
  with self.assertRaises(K.GuardError):K.median_comparison(v('target',age=2),[],NOW.isoformat(),False)
if __name__=='__main__':unittest.main()
