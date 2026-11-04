import datetime as dt,sqlite3,sys,tempfile,unittest
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from front_ku2 import SEEDS
from front_ku2_simple import Client,Stopped
class Response:
 def __init__(self,status=200,items=None):self.status_code=status;self.items=items if items is not None else [{'id':x[1]} for x in SEEDS]
 def json(self):return {'items':self.items}
class Fake:
 def __init__(self,status=200):self.status=status;self.calls=[]
 def get(self,url,**kw):self.calls.append((url,kw['params'],kw['allow_redirects']));return Response(self.status)
class TestSimple(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=self.tmp.name+'/x.db';c=sqlite3.connect(self.p);c.execute('CREATE TABLE quota_usage(api_profile TEXT,usage_date TEXT,bucket TEXT,endpoint TEXT,estimated_units INTEGER,actual_units INTEGER,request_count INTEGER,PRIMARY KEY(api_profile,usage_date,bucket,endpoint))');c.commit();c.close();self.fake=Fake();self.client=Client(self.p,'dummy-test',self.fake);self.client.start()
 def seed(self):return self.client.request('channels.list',{'id':','.join(x[1] for x in SEEDS),'part':'snippet'},seed=True)
 def units(self):
  c=sqlite3.connect(self.p);n=c.execute('SELECT units FROM ku2_simple_run').fetchone()[0];s=c.execute('SELECT COALESCE(SUM(actual_units),0) FROM quota_usage').fetchone()[0];c.close();self.assertEqual(n,s);return n
 def test_seed_sends_exact_ids_and_records_response(self):
  with self.assertRaises(Stopped):self.client.request('channels.list',{'id':''},seed=True)
  with self.assertRaises(Stopped):self.client.request('search.list',{})
  data=self.seed();self.assertEqual(self.fake.calls[0][1]['id'],','.join(x[1] for x in SEEDS));self.assertEqual(len(data['items']),5);self.assertFalse(self.fake.calls[0][2]);self.assertEqual(self.units(),1)
 def test_cap_and_cost(self):
  self.seed();c=sqlite3.connect(self.p);c.execute('UPDATE ku2_simple_run SET units=2801');c.execute('UPDATE quota_usage SET actual_units=2801,estimated_units=2801');c.commit();c.close()
  with self.assertRaises(Stopped):self.client.request('search.list',{})
  self.assertEqual(self.units(),2801);self.assertEqual(len(self.fake.calls),1)
 def test_error_is_counted_and_no_retry(self):
  self.fake.status=403
  with self.assertRaises(Stopped):self.seed()
  self.assertEqual(self.units(),1);self.assertEqual(len(self.fake.calls),1)
  with self.assertRaises(Stopped):self.seed()
 def test_native_shared_limit(self):
  self.seed();c=sqlite3.connect(self.p);c.execute("UPDATE quota_usage SET actual_units=5863 WHERE endpoint='channels.list'");c.commit();c.close()
  with self.assertRaises(Stopped):self.client.request('videos.list',{})
  self.assertEqual(len(self.fake.calls),1)
 def test_unsupported_endpoint(self):
  with self.assertRaises(Stopped):self.client.request('captions.list',{})
  self.assertEqual(len(self.fake.calls),0)
if __name__=='__main__':unittest.main(verbosity=2)
