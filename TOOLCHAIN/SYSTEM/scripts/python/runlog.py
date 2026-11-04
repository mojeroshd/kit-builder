"""Code-appended lightweight telemetry, not acceptance/authentication or cost inference.
Read-only status commands stay read-only. A row's accepted/rejected is command outcome,
NOT audio/video/publication approval. Unknown host usage is recorded as 'unknown'.
"""
from pathlib import Path
import contextlib,datetime,fcntl,hashlib,json,math,os,sys,uuid
SCHEMA='ledger.runlog.v1'

def usage():
 def numeric(name):
  try:
   value=float(os.environ[name]);return value if math.isfinite(value) and value>=0 else 'unknown'
  except (KeyError,ValueError):return 'unknown'
 tokens='unknown'
 raw=os.environ.get('LEDGER_TOKEN_USAGE_JSON')
 if raw:
  try:
   d=json.loads(raw)
   if isinstance(d,dict) and d and all(k in ('input_tokens','output_tokens','total_tokens') and isinstance(v,int) and not isinstance(v,bool) and v>=0 for k,v in d.items()):tokens=d
  except ValueError:pass
 elif 'LEDGER_TOKENS_USED' in os.environ:
  n=numeric('LEDGER_TOKENS_USED');tokens=int(n) if isinstance(n,(int,float)) and n==int(n) else 'unknown'
 return {'external_cost_usd':numeric('LEDGER_EXTERNAL_COST_USD'),'tokens':tokens,'usage_source':'host_environment' if tokens!='unknown' or numeric('LEDGER_EXTERNAL_COST_USD')!='unknown' else 'not_reported'}

def rows(project):
 p=Path(project)/'runlog.jsonl'
 if not p.is_file():return []
 if p.is_symlink():raise ValueError('RUNLOG_UNSAFE: symlink; preserve and repair')
 try:return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
 except ValueError:raise ValueError('RUNLOG_CORRUPT: preserve original; repair telemetry only, do not repeat the action') from None

class RestoreConflict(ValueError):
 """Restore preflight rejection: no project writes, including failure telemetry."""

@contextlib.contextmanager
def project_lock(project):
 # Lock the existing directory inode, not a newly created lock file. Append and
 # restore use the same lock order, so atomic runlog replacement cannot lose a
 # waiting canonical writer on the old file inode.
 fd=os.open(project,os.O_RDONLY|getattr(os,'O_DIRECTORY',0)|getattr(os,'O_NOFOLLOW',0))
 try:
  fcntl.flock(fd,fcntl.LOCK_EX);yield
 finally:
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)

def step_entry(existing,stage,decision,retry_reason=None,step_id=None,detail=None):
 sid=step_id or os.environ.get('LEDGER_RUNLOG_STEP_ID') or uuid.uuid4().hex
 attempt=1+sum(r.get('stage')==stage for r in existing)
 return {'schema':SCHEMA,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step_id':sid,'stage':stage,'attempt':attempt,
         'retry_reason':retry_reason or os.environ.get('LEDGER_RETRY_REASON') or ('initial' if attempt==1 else 'not supplied'),
         'accepted_rejected':decision,'outcome_scope':'command/state observation only; not media approval','detail':detail,**usage()}

def append_step(project,stage,decision,retry_reason=None,step_id=None,detail=None):
 project=Path(project).resolve()
 if not project.is_dir():raise ValueError('Runlog requires the actual existing project directory')
 if decision not in ('accepted','rejected','unknown'):raise ValueError('Runlog decision must be accepted/rejected/unknown')
 with project_lock(project):
  p=project/'runlog.jsonl';flags=os.O_RDWR|os.O_CREAT|os.O_APPEND|getattr(os,'O_NOFOLLOW',0)
  fd=os.open(p,flags,0o600)
  with os.fdopen(fd,'a+',encoding='utf-8') as f:
   fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
   try:existing=[json.loads(s) for s in f if s.strip()]
   except ValueError:raise ValueError('RUNLOG_CORRUPT: action/state retained; repair telemetry, do not rerun the action') from None
   sid=step_id or os.environ.get('LEDGER_RUNLOG_STEP_ID') or uuid.uuid4().hex
   same=next((r for r in existing if r.get('step_id')==sid),None)
   if same:return same
   entry=step_entry(existing,stage,decision,retry_reason,sid,detail)
   raw=json.dumps(entry,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n'
   f.seek(0,2);f.write(raw);f.flush();os.fsync(f.fileno());return entry

def restore_records(raw):
 """Verify native unchained v1 records; retain each original record's bytes.
 No hash-chain format exists in v1. Unknown schemas/extra integrity fields are
 unverifiable, not silently flattened or rehashed as a guessed chain.
 """
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 expected={'schema','at','step_id','stage','attempt','retry_reason','accepted_rejected','outcome_scope','detail','external_cost_usd','tokens','usage_source'}
 result=[];seen={}
 try:
  for line in raw.splitlines(keepends=True):
   if not line.strip():continue
   row=json.loads(line,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
   if not isinstance(row,dict) or set(row)!=expected or row['schema']!=SCHEMA:raise ValueError('unsupported/unverifiable runlog schema or chain fields')
   if not isinstance(row['step_id'],str) or not row['step_id'] or not isinstance(row['stage'],str) or not isinstance(row['at'],str) or type(row['attempt'])is not int or row['attempt']<1 or row['accepted_rejected'] not in ('accepted','rejected','unknown'):raise ValueError('invalid native record identity/outcome')
   digest=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
   sid=row['step_id']
   if sid in seen and seen[sid]!=digest:raise ValueError('same identity has different content: '+sid)
   seen[sid]=digest;result.append((sid,digest,row,line))
 except (ValueError,TypeError,UnicodeError) as exc:raise RestoreConflict('RESTORE REFUSED: runlog conflict/unverifiable integrity: '+str(exc)) from exc
 return result

def merge_restore_log(checkpoint_raw,existing_raw,checkpoint_sha256):
 cp=restore_records(checkpoint_raw);current=restore_records(existing_raw)
 records=[];lines=[];seen={};extra=0
 for origin,items in [('checkpoint',cp),('existing',current)]:
  for sid,digest,row,line in items:
   if sid in seen:
    if seen[sid]!=digest:raise RestoreConflict('RESTORE REFUSED: runlog identity/content conflict: '+sid)
    continue
   seen[sid]=digest;records.append(row);lines.append(line if line.endswith((b'\n',b'\r')) else line+b'\n')
   if origin=='existing':extra+=1
 audit=step_entry(records,'checkpoint restore','accepted',detail={'checkpoint_sha256':checkpoint_sha256,'merged_record_count':extra,'checkpoint_record_count':len({x[0] for x in cp}),'total_records_before_restore_record':len(records),'merge_policy':'checkpoint order, then existing-only order; native unchained v1, original record bytes preserved'})
 if audit['step_id'] in seen:raise RestoreConflict('RESTORE REFUSED: restore audit step identity already exists')
 lines.append((json.dumps(audit,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode())
 return b''.join(lines),audit['detail']

def infer_project(argv):
 if not argv:return None
 def after(flag):return argv[argv.index(flag)+1] if flag in argv and argv.index(flag)+1<len(argv) else None
 explicit=after('--project') or (after('--into') if argv[:2]==['checkpoint','restore'] else None)
 if explicit:
  p=Path(explicit).resolve();return p.parent if p.suffix=='.json' else p
 cmd=argv[0];op=argv[1] if len(argv)>1 else ''
 idx=2 if cmd in ('state','checkpoint','project','research','channel') else 2 if cmd=='audio' and op.startswith('owner-') else 3 if cmd=='workflow' and op=='do' else 2 if cmd=='workflow' else None
 if idx is not None and len(argv)>idx and not argv[idx].startswith('-'):return Path(argv[idx]).resolve()
 host=after('--host') or (argv[1] if cmd=='render' and len(argv)>1 else argv[2] if cmd=='publish' and len(argv)>2 else None)
 if host:
  p=Path(host).resolve()
  for base in (p,*p.parents):
   if (base/'PROJECT.json').is_file():return base
 env=os.environ.get('LEDGER_PROJECT_DIR');return Path(env).resolve() if env else None

def read_only(argv):
 if not argv or any(x in ('-h','--help') for x in argv):return True
 if argv[0] in ('build','check','test','legacy-test','package','export','where','diff','resume','quiet'):return True
 op=argv[1] if len(argv)>1 else ''
 return op in ('status','show','check','inspect','health','verify','start','list','latest','alignment-ready','resume-local','history','audit-clock','doctor')

def frontdoor(callback,argv=None):
 argv=list(sys.argv[1:] if argv is None else argv)
 if read_only(argv):return callback()
 project=infer_project(argv)
 if project is None:return callback()
 if project.is_dir():rows(project)  # Fail before action when existing telemetry is corrupt.
 previous=os.environ.get('LEDGER_RUNLOG_STEP_ID');sid=previous or uuid.uuid4().hex;os.environ['LEDGER_RUNLOG_STEP_ID']=sid
 stage=' '.join(argv[:2]);code=None;interrupted=False;restore_conflict=False
 try:
  try:code=callback();return code
  except RestoreConflict as exc:
   if argv[:2]!=['checkpoint','restore']:interrupted=True;raise
   restore_conflict=True;code=1;print(str(exc));return code
  except BaseException:interrupted=True;raise
  finally:
   if project.is_dir() and not restore_conflict:
    if not any(r.get('step_id')==sid for r in rows(project)):
     append_step(project,stage,'unknown' if interrupted else 'accepted' if code in (0,None) else 'rejected',step_id=sid)
 finally:
  if previous is None:os.environ.pop('LEDGER_RUNLOG_STEP_ID',None)
  else:os.environ['LEDGER_RUNLOG_STEP_ID']=previous
