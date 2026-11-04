"""One explicitly authorized metadata-only topic check; native runner and shared ledger."""
import sys,os,json,csv,datetime,sqlite3
from pathlib import Path
root=Path(__file__).resolve().parents[2]; project=root/'EPISODE_2'; out=project/'research/topic_check_native'; out.mkdir(parents=True,exist_ok=True)
status=out/'RUN_STATUS.json'
if status.exists(): raise SystemExit('STOP: this grant already started; no retry')
sys.path[:0]=[str(root/'test-deps'),str(root/'TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src')]
import requests
from yt_outlier.config import load_config
from yt_outlier.db import Database
from yt_outlier.api import YouTubeAPI
from yt_outlier.quota import quota_usage_date
from yt_outlier.cli import exclusive
from yt_outlier import topic_check as TC
cfg=load_config(str(root/'TOOLCHAIN/SYSTEM/config/research/ku3_discovery.yaml'));cfg['database_path']=str(root/'K_U2_RUN/youtube_outliers.db');cfg['runtime']['max_retries']=0
key=None
for line in Path('/data/.agent-service/files/90b946a2-a24e-49cc-9b7e-450f887fbf5a/.env for YouTube').read_text(encoding='utf-8-sig').splitlines():
 if '=' in line:
  k,v=line.split('=',1)
  if k.strip().removeprefix('export ').strip()=='YOUTUBE_API_KEY':key=v.strip().strip('"\'')
if not key:raise SystemExit('STOP: key not available')
os.environ['YOUTUBE_API_KEY']=key
class SafeSession(requests.Session):
 def get(self,url,**kw):
  kw['params']=dict(kw.get('params') or {});kw['params'].pop('key',None);kw['headers']={**kw.get('headers',{}),'X-Goog-Api-Key':key};kw['allow_redirects']=False
  return super().get(url,**kw)
class GuardedAPI(YouTubeAPI):
 def __init__(self,*args,**kw):super().__init__(*args,**kw);self.units=0;self.day=quota_usage_date()
 def _reserve(self,method,bucket,cost):
  if quota_usage_date()!=self.day or self.units+cost>500:raise RuntimeError('500-unit run cap or quota-day boundary')
  super()._reserve(method,bucket,cost);self.units+=cost
 @staticmethod
 def _isolatable_video_403(exc):return False
status.write_text(json.dumps({'state':'STARTED_NO_RETRY','cap':500,'estimate_max':306,'user_scope':'one topic check, metadata only, no retries'})+'\n')
topics=out/'topics.csv'
with topics.open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['topic','query','match','exclude']);w.writerow(['Standard Oil and IG Farben: patents, cartel agreements and wartime scrutiny','standard oil ig farben cartel world war 2','standard oil|rockefeller; ig farben|farben',''])
t=TC.read_topics(topics); db=Database(cfg['database_path']);session=SafeSession();session.mount('https://',requests.adapters.HTTPAdapter(max_retries=0));api=GuardedAPI(db,cfg,session=session)
try:
 with exclusive(db,cfg):
  result=TC.run(api,cfg,t,{'days':180});TC.write_outputs(result,t,out,{'api_requests':api.stats['api_requests'],'cache_hits':api.stats['cache_hits'],'conservative_units':api.units,'hard_cap':500,'shared_ledger':'K_U2_RUN/youtube_outliers.db','retries':0})
 status.write_text(json.dumps({'state':'COMPLETED','conservative_units':api.units,'api_requests':api.stats['api_requests'],'cache_hits':api.stats['cache_hits'],'verdict':result['summary'][0]['verdict'],'quota_date':api.day,'cap':500},indent=2)+'\n')
 print(status.read_text())
except BaseException as e:
 status.write_text(json.dumps({'state':'STOPPED_NO_RETRY','conservative_units':api.units,'api_requests':api.stats['api_requests'],'error_type':type(e).__name__,'quota_date':api.day,'cap':500},indent=2)+'\n');print(status.read_text());raise SystemExit(2)
finally:
 session.close();os.environ.pop('YOUTUBE_API_KEY',None);key=None
