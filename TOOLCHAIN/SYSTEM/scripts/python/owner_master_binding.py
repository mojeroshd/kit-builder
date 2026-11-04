"""One owner-audio master contract. No timing repair, alignment, or approval."""
from pathlib import Path
import hashlib,json,subprocess
from current_consent import read
REL='src/data/owner-master-binding.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def safe(root,rel):
 from scene_compiler import local
 return local(root,rel)
def decoded(master):
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels','-of','json',str(master)]))['streams'][0]
 rate,channels=int(info['sample_rate']),int(info['channels'])
 with __import__('tempfile').TemporaryFile() as error:
  p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(master),'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','-'],stdout=subprocess.PIPE,stderr=error)
  n=0
  while b:=p.stdout.read(1048576):n+=len(b)
  code=p.wait();error.seek(0);message=error.read()
 if code or message.strip() or n%(channels*2):raise ValueError('Complete unchanged master decode failed')
 return {'sample_rate':rate,'channels':channels,'decoded_samples':n//(2*channels)}
def produce(project,host):
 project=Path(project).resolve();host=Path(host).resolve();t=read(safe(host,'src/data/timing.json'));preview=read(safe(host,'src/data/timing.estimated.json'));receipt=read(safe(project,'audio/AUDIO_INTAKE_RECEIPT.json'))
 file=t['audio']['file'];master=safe(host,'public/'+file);h=sha(master)
 if t['audio'].get('mode') not in ('master','imported') or t['audio'].get('sha256',h)!=h:raise ValueError('Owner timing master contract mismatch')
 if receipt['master']['sha256']!=h or sha(safe(project,'audio/owner/narration_master.wav'))!=h:raise ValueError('Original accepted master mismatch')
 if (project/'OWNER_AUDIO/narration_master.wav').exists() and sha(safe(project,'OWNER_AUDIO/narration_master.wav'))!=h:raise ValueError('Original package master mismatch')
 if preview['audio']!=t['audio'] or preview['spans']!=t['spans']:raise ValueError('Preview and owner clock differ')
 d=decoded(master)
 if abs(t['audio']['duration_seconds']-d['decoded_samples']/d['sample_rate'])>1e-9:raise ValueError('Exact decoded duration differs; timing cannot be repaired')
 export=read(safe(project,'AUDIO_HANDOFF/NARRATION_EXPORT.json'));from audioflow.owner_audio import _verify_text_lock
 script=safe(project,export['script_file']);_verify_text_lock(script)
 if sha(script)!=export['script_sha256']:raise ValueError('Locked script/export mismatch')
 refs=['audio/AUDIO_INTAKE_RECEIPT.json','AUDIO_HANDOFF/NARRATION_EXPORT.json','OWNER_AUDIO/timing.json','OWNER_AUDIO/words.json',export['script_file']]
 return {'schema':'ledger.owner-master-binding.v1','run_key':read(project/'PROJECT.json')['run_key'],'stored_timing_run_key':t.get('run_key'),'project_id':read(project/'PROJECT.json')['authorization_origin']['project_id'],'file':file,'sha256':h,**d,'timing_sha256':sha(safe(host,'src/data/timing.json')),'preview_sha256':sha(safe(host,'src/data/timing.estimated.json')),'project_refs':{n:sha(safe(project,n)) for n in refs},'alignment_status':t.get('alignment_status'),'production_ready':False}
def validate(host,timing=None,decode=False):
 host=Path(host).resolve();b=read(safe(host,REL));t=read(safe(host,'src/data/timing.json'));preview=read(safe(host,'src/data/timing.estimated.json'))
 if b.get('schema')!='ledger.owner-master-binding.v1' or b.get('production_ready') is not False:raise ValueError('Invalid canonical owner master binding')
 for n,key in [('src/data/timing.json','timing_sha256'),('src/data/timing.estimated.json','preview_sha256')]:
  if sha(safe(host,n))!=b[key]:raise ValueError('Owner clock changed: '+n)
 if t['audio']!=preview['audio'] or t['spans']!=preview['spans'] or t.get('run_key')!=b['stored_timing_run_key'] or t['audio']['file']!=b['file'] or t['audio'].get('sha256',b['sha256'])!=b['sha256'] or t['audio'].get('mode') not in ('master','imported'):raise ValueError('Bound timing identity differs')
 if timing is not None and timing not in (t,preview):raise ValueError('Unbound selected clock')
 if sha(safe(host,'public/'+b['file']))!=b['sha256']:raise ValueError('Original master changed')
 if any(type(b.get(k))is not int or b[k]<=0 for k in ['sample_rate','channels','decoded_samples']):raise ValueError('Invalid sample clock')
 if abs(t['audio']['duration_seconds']-b['decoded_samples']/b['sample_rate'])>1e-9:raise ValueError('Exact sample clock mismatch')
 project=host.parent
 c=read(safe(project,'PROJECT.json'))
 if c['run_key']!=b['run_key'] or c['authorization_origin']['project_id']!=b['project_id'] or b['stored_timing_run_key'] not in (None,b['run_key']):raise ValueError('Bound project/clock identity mismatch')
 for n,h in b['project_refs'].items():
  if sha(safe(project,n))!=h:raise ValueError('Owner binding provenance changed: '+n)
 if decode:
  actual=decoded(safe(host,'public/'+b['file']))
  if any(actual[k]!=b[k] for k in ['sample_rate','channels','decoded_samples']):raise ValueError('Actual decoded master differs')
 return b

def effective_timing(host,timing):
 """Verified in-memory identity view; stored timing bytes are never edited."""
 if (Path(host)/REL).exists():
  b=validate(host,timing)
  return {**timing,'run_key':b['run_key']}
 return timing
