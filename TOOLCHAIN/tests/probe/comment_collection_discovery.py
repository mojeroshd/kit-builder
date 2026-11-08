"""Offline comment-route fixture. No network or real consent/provider data.
Run: python3 -B TOOLCHAIN/tests/probe/comment_collection_discovery.py
"""
import os, shutil, socket, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def deny(*args, **kwargs): raise RuntimeError('Fixture forbids networking')
socket.socket.connect = socket.socket.connect_ex = socket.create_connection = socket.getaddrinfo = deny
sys.path.insert(0, str(ROOT / 'SYSTEM/scripts/python'))
from front_research import tool
source, _ = tool()
os.environ['YOUTUBE_API_KEY'] = 'fixture-only'

class Response:
 def __init__(self, status=200, data=None):
  self.status_code=status; self.content=b'{}'; self.text='fixture error'; self.headers={}
  self.data=data if data is not None else {'items':[]}
 def json(self): return self.data
class Session:
 def __init__(self, responses): self.responses=list(responses); self.calls=[]
 def get(self,*args,**kwargs):
  self.calls.append((args,kwargs)); return self.responses.pop(0)

class CommentsFixture(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(prefix='comments-fixture-');cls.scratch=Path(cls.temp.name)/'tool';shutil.copytree(source,cls.scratch)
  sys.path.insert(0,str(cls.scratch/'src'))
  from yt_outlier.api import YouTubeAPI, YouTubeAPIError, QuotaBudgetExceeded
  from yt_outlier.db import Database
  from yt_outlier.quota import SAFE_QUOTA_COSTS
  cls.API=YouTubeAPI;cls.Error=YouTubeAPIError;cls.Quota=QuotaBudgetExceeded;cls.Database=Database;cls.costs=SAFE_QUOTA_COSTS
 @classmethod
 def tearDownClass(cls): cls.temp.cleanup()
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='comment-db-');self.addCleanup(self.tmp.cleanup)
  self.db=self.Database(self.tmp.name+'/q.db');self.db.init()
  self.cfg={'api_profile':'fixture','quota':{'search_daily_limit':100,'search_safety_reserve':5,'general_daily_limit':10000,'general_daily_budget':1,'general_safety_reserve':1000,'costs':{k:v for k,v in self.costs.items() if k!='commentThreads.list'}},'cache':{'search_ttl_hours':1,'metadata_ttl_hours':1,'channel_ttl_hours':1,'playlist_ttl_hours':1,'captions_ttl_hours':1},'runtime':{'max_retries':0,'backoff_base_seconds':0,'request_timeout_seconds':1}}
 def statuses(self):
  with self.db.connect() as con:return [tuple(row) for row in con.execute('SELECT endpoint,http_status FROM provider_http_status ORDER BY id')]
 def test_comment_success_accounted_status_and_budget_stop(self):
  sess=Session([Response()]);api=self.API(self.db,self.cfg,sess)
  params={'part':'snippet','videoId':'fixture0001','maxResults':100,'order':'relevance'}
  self.assertEqual(api.request('commentThreads',params,use_cache=False),{'items':[]})
  with self.assertRaises(self.Quota):api.request('commentThreads',params,use_cache=False)
  self.assertEqual(len(sess.calls),1); self.assertEqual(self.statuses(),[('commentThreads.list',200)])
  self.assertFalse(sess.calls[0][1]['allow_redirects']);self.assertIn('User-Agent',sess.calls[0][1]['headers'])
  with self.db.connect() as con:self.assertEqual(tuple(con.execute("SELECT actual_units,request_count FROM quota_usage WHERE endpoint='commentThreads.list'").fetchone()),(1,1))
 def test_comment_server_quota_status_and_message(self):
  msg='Fixture daily quota exceeded';sess=Session([Response(403,{'error':{'message':msg,'errors':[{'reason':'quotaExceeded'}]}})])
  api=self.API(self.db,self.cfg,sess)
  with self.assertRaisesRegex(self.Quota,msg):api.request('commentThreads',{'part':'snippet','videoId':'fixture0001'},use_cache=False)
  with self.assertRaises(self.Quota):api.request('commentThreads',{'part':'snippet','videoId':'fixture0001'},use_cache=False)
  self.assertEqual(len(sess.calls),1);self.assertEqual(self.statuses(),[('commentThreads.list',403)])
 def test_other_endpoint_failure_status_is_also_recorded(self):
  sess=Session([Response(400,{'error':{'message':'fixture bad request'}})]);api=self.API(self.db,self.cfg,sess)
  with self.assertRaises(self.Error):api.request('videos',{'part':'snippet','id':'fixture0001'},use_cache=False)
  self.assertEqual(self.statuses(),[('videos.list',400)])
if __name__=='__main__':unittest.main(verbosity=2)
