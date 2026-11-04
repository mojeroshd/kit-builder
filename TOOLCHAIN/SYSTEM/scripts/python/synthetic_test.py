"""Canonical-only fixed synthetic test; cooperative local scope, NOT owner authentication.
No install, provider, publication, episode, manual session or historical accounting route.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,struct,subprocess,time
import locked_setup as L
import runtime_reuse as R
BASE=Path(__file__).resolve().parent
LABEL='COOPERATIVE_CURRENT_CHAT_INTENT_NOT_AUTHENTICATED'
ACTION='fixed-synthetic-av-20s'
TTL=1800
H=lambda b:hashlib.sha256(b).hexdigest()
ENTRY="""import React from 'react';
import {AbsoluteFill,Audio,Composition,registerRoot,staticFile,useCurrentFrame} from 'remotion';
const Scene=()=>{const f=useCurrentFrame();const x=200+(f/599)*1520;return <AbsoluteFill style={{background:'#08090b',color:'#f1efe7',fontFamily:'Arial',alignItems:'center',justifyContent:'center'}}>
<div style={{position:'absolute',top:110,fontSize:56,fontWeight:700}}>SYNTHETIC LOCAL TEST — NOT AN EPISODE</div>
<svg width={1920} height={1080}><line x1={200} x2={1720} y1={540} y2={540} stroke='#aaa' strokeWidth={4}/><circle cx={x} cy={540} r={70} fill='#d9b96b'/><rect x={200} y={740} width={1520*f/599} height={10} fill='#d9b96b'/></svg>
<div style={{position:'absolute',bottom:130,fontSize:38}}>20 seconds · generated shapes and tones · no provider</div>
<Audio src={staticFile('synthetic.wav')}/></AbsoluteFill>};
const Root=()=> <Composition id="SyntheticLocal20" component={Scene} durationInFrames={600} fps={30} width={1920} height={1080}/>;registerRoot(Root);
"""
def canonical(d):return json.dumps(d,sort_keys=True,separators=(',',':')).encode()
def load(p):
 if p.is_symlink() or not p.is_file() or p.stat().st_size>65536:raise ValueError('Invalid local scope/control')
 def pairs(xs):
  d={}
  for k,v in xs:
   if k in d:raise ValueError('Duplicate field')
   d[k]=v
  return d
 return json.loads(p.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite field')))
def emit(p,d):
 with p.open('xb') as f:f.write(canonical(d)+b'\n')
def project_path(value):
 p=L.plain(value);anchor=L.plain(L.WORKSPACE_ANCHOR)
 if p==anchor or not p.is_relative_to(anchor) or (L.ROOT and p.is_relative_to(L.ROOT.parent)):raise ValueError('Fresh test project must be outside kit and inside workspace')
 return p
def fixture():
 rate=24000;pcm=bytearray()
 for i in range(rate*20):
  phase=(i/rate)%5;env=max(0,min(1,phase/.015,(.18-phase)/.015))
  pcm+=struct.pack('<h',round(1200*env*math.sin(2*math.pi*440*i/rate)))
 wav=b'RIFF'+struct.pack('<I',36+len(pcm))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,rate,rate*2,2,16)+b'data'+struct.pack('<I',len(pcm))+pcm
 return {'entry.tsx':ENTRY.encode(),'public/synthetic.wav':bytes(wav)}
def identity(files):return H(canonical({n:H(b) for n,b in sorted(files.items())}))
def prepare(project,intent_ref):
 p=project_path(project)
 if not isinstance(intent_ref,str) or not intent_ref.startswith('current-chat:') or not 14<len(intent_ref)<501:raise ValueError('Current chat intent reference required; not an old session or approval proof')
 if p.exists():raise ValueError('Fresh absent project required; existing or empty old project refused')
 if not p.parent.is_dir():raise ValueError('Existing workspace parent required')
 files=fixture();now=int(time.time())
 scope={'schema':'ledger.synthetic-cooperative-test.v1','label':LABEL,'project':str(p),'action':ACTION,'intent_reference':intent_ref,'issued_at':now,'expires_at':now+TTL,'runner_sha256':L.H(Path(__file__)),'fixture_sha256':identity(files),'seconds':20,'frames':600,'fps':30,'width':1920,'height':1080,'provider_scope':False,'network_scope':False,'installation_scope':False,'publication_scope':False,'episode_scope':False}
 p.mkdir(mode=0o700);f=p/'fixture';f.mkdir()
 for n,b in files.items():q=f/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 emit(p/'test-scope.json',scope)
 return {'status':'SYNTHETIC_SCOPE_RECORDED_NOT_AUTHENTICATED','project':str(p),'scope_sha256':L.H(p/'test-scope.json'),'label':LABEL,'expires_at':scope['expires_at'],'render_started':False,'owner_approval_created':False}
def validate(project,expected,intent_ref):
 p=project_path(project)
 if not p.is_dir():raise ValueError('Missing fresh synthetic project')
 if (p/'attempt.json').exists() or (p/'attempt.json').is_symlink():raise ValueError('Scope already attempted; no replay or automatic retry')
 if {q.name for q in p.iterdir()}!={'fixture','test-scope.json'}:raise ValueError('Non-fixture or historical project inputs refused')
 if not isinstance(expected,str) or len(expected)!=64 or L.H(p/'test-scope.json')!=expected:raise ValueError('Changed scope/project/action binding')
 s=load(p/'test-scope.json');files=fixture();now=int(time.time())
 keys={'schema','label','project','action','intent_reference','issued_at','expires_at','runner_sha256','fixture_sha256','seconds','frames','fps','width','height','provider_scope','network_scope','installation_scope','publication_scope','episode_scope'}
 if set(s)!=keys or s['schema']!='ledger.synthetic-cooperative-test.v1' or s['label']!=LABEL or s['project']!=str(p) or s['action']!=ACTION or s['intent_reference']!=intent_ref:raise ValueError('Only this current fresh-project fixed synthetic scope is accepted')
 if any(s[k] is not False for k in ['provider_scope','network_scope','installation_scope','publication_scope','episode_scope']):raise ValueError('Scope escalation refused')
 if any(type(s[k])is not int for k in ['issued_at','expires_at','seconds','frames','fps','width','height']):raise ValueError('Invalid numeric scope')
 if s['issued_at']>now or s['expires_at']<=now or s['expires_at']-s['issued_at']!=TTL:raise ValueError('Expired or invalid test scope')
 if [s[k] for k in ['seconds','frames','fps','width','height']]!=[20,600,30,1920,1080] or s['runner_sha256']!=L.H(Path(__file__)) or s['fixture_sha256']!=identity(files):raise ValueError('Fixed fixture or runner changed')
 f=p/'fixture'
 if f.is_symlink() or any(q.is_symlink() for q in f.rglob('*')):raise ValueError('Linked input refused')
 actual={str(q.relative_to(f)) for q in f.rglob('*') if q.is_file()}
 if actual!=set(files) or any((f/n).read_bytes()!=b for n,b in files.items()):raise ValueError('Real/changed/extra fixture inputs refused')
 return p,s

def media_checks(output):
 probe=json.loads(subprocess.run(['/usr/local/bin/ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(output/'synthetic-test.mp4')],check=True,capture_output=True,text=True,timeout=120).stdout)
 vs=[s for s in probe['streams'] if s['codec_type']=='video'];au=[s for s in probe['streams'] if s['codec_type']=='audio']
 if len(vs)!=1 or len(au)!=1:raise ValueError('Expected one video and one synthetic audio track')
 v,a=vs[0],au[0]
 if (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))!=('h264',1920,1080,'30/1',600) or abs(float(v['duration'])-20)>.05 or a['codec_name']!='aac' or abs(float(a['duration'])-20)>.1:raise ValueError('Synthetic encoded media contract mismatch')
 subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',str(output/'synthetic-test.mp4'),'-f','null','-'],check=True,capture_output=True,timeout=180)
 for second in [0,10,19]:subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-ss',str(second),'-i',str(output/'synthetic-test.mp4'),'-frames:v','1',str(output/('frame-'+str(second)+'.png'))],check=True,capture_output=True,timeout=60)
 return {'frames':600,'seconds':20,'width':1920,'height':1080,'video_codec':'h264','audio_codec':'aac','full_decode_exit':0,'visual_listening_review':'NOT_PERFORMED'}
def render(p,workspace):
 # Existing exact verification and unchanged namespace boundary, not production guard fallback.
 w,node,pm,br=R.verify_source(workspace);host=p/'fixture'
 for n in ['package.json','pnpm-lock.yaml']:shutil.copyfile(w/'host'/n,host/n)
 shutil.copytree(w/'host/node_modules',host/'node_modules',symlinks=True,copy_function=shutil.copy2)
 if L.dependency_inventory(host)!=R.dependency_record(w):raise ValueError('Dependency copy differs')
 out=p/'out';out.mkdir();cli=json.loads((host/'node_modules/@remotion/cli/package.json').read_bytes())['bin']['remotion']
 cmd=['/runtime/bin/node','/deps/@remotion/cli/'+cli,'render','entry.tsx','SyntheticLocal20','/output/synthetic-test.mp4','--codec=h264','--audio-codec=aac','--pixel-format=yuv420p','--crf=20','--browser-executable=/browser/chrome','--chrome-mode=chrome-for-testing','--enable-multiprocess-on-linux','--concurrency=2']
 scope=load(p/'test-scope.json');attempt=load(p/'attempt.json')
 if L.H(p/'test-scope.json')!=attempt['scope_sha256'] or scope['expires_at']<=int(time.time()):raise ValueError('Scope changed/expired before dispatch')
 if any((host/n).read_bytes()!=b for n,b in fixture().items()):raise ValueError('Fixed inputs changed before dispatch')
 args=L.isolated_command(host,w/'runtime',cmd,out,p/'dispatch.json')
 with (p/'render.log').open('x') as log:subprocess.run(args,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'},stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
 if 'BOUNDARY_PASS_PRIVATE_PID_PROC_ZERO_CAPS_NO_NEW_PRIVS_READONLY_NO_EXTERNAL_ROUTE' not in (p/'render.log').read_text():raise ValueError('Actual isolation marker absent')
 checks=media_checks(out)
 return {'status':'SYNTHETIC_CANDIDATE_CREATED_NOT_REVIEWED','media':str(out/'synthetic-test.mp4'),'sha256':L.H(out/'synthetic-test.mp4'),'checks':checks,'owner_approval_created':False,'episode_acceptance':False,'production_authority':False,'label':LABEL,'provider_calls_this_test':0,'historical_usage':'NOT_READ_OR_CHANGED'}
def run(project,expected,intent_ref):
 p,s=validate(project,expected,intent_ref)
 # Exclusive single-use observation, not a signature/owner receipt or usage baseline.
 emit(p/'attempt.json',{'scope_sha256':expected,'started_at':int(time.time()),'label':LABEL,'automatic_retry':False,'historical_usage':'NOT_READ_OR_CHANGED'})
 try:
  found=R.discover()
  if found['errors']:result={'status':'BLOCKED_RUNTIME_LOCATOR','errors':found['errors'],'render_started':False}
  elif not found['candidates']:result={'status':'BLOCKED_RUNTIME_NOT_AVAILABLE','reason':'No accessible owned exact runtime. Install/download was not authorized; no global alternative used.','render_started':False}
  else:result=render(p,found['candidates'][0]['workspace'])
 except Exception as exc:
  result={'status':'BLOCKED_TEST_ATTEMPT','reason':str(exc),'automatic_retry':False,'render_success_not_established':True}
 result.update(label=LABEL,owner_approval_created=False,episode_acceptance=False,production_authority=False,install_download_performed=False,historical_usage='NOT_READ_OR_CHANGED')
 emit(p/'result.json',result);return result

def main(argv=None):
 a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='command',required=True)
 for name in ['prepare','run']:
  q=sub.add_parser(name);q.add_argument('--project',required=True);q.add_argument('--intent-ref',required=True)
  if name=='run':q.add_argument('--scope-sha256',required=True)
 q=sub.add_parser('speech',help='Existing local text/audio through shared production ASR and timing core; no editorial authority')
 q.add_argument('--project',required=True);q.add_argument('--spans',required=True);q.add_argument('--audio',required=True)
 q.add_argument('--model');q.add_argument('--intent-ref',required=True)
 v=a.parse_args(argv)
 try:
  if v.command=='speech':
   from audioflow.technical import run as speech_run
   r=speech_run(v.project,v.spans,v.audio,v.model,v.intent_ref)
  else:r=prepare(v.project,v.intent_ref) if v.command=='prepare' else run(v.project,v.scope_sha256,v.intent_ref)
 except (OSError,ValueError,KeyError,TypeError) as exc:r={'status':'BLOCKED_SYNTHETIC_CONTRACT','reason':str(exc),'owner_approval_created':False,'episode_acceptance':False,'automatic_retry':False}
 print(json.dumps(r,indent=2));return 2 if r['status'].startswith('BLOCKED') else 0
if __name__=='__main__':raise SystemExit(main())
