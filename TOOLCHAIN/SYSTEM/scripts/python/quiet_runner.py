"""Quiet wrapper of the EXISTING run.py, with input-bound no-evidence retry stop.
Not a new execution engine, privilege boundary, render permission or retry grant.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,subprocess,sys
EXCLUDED_READING=['QUALITY/','historical evidence','tests/ and fixtures','vendor code and node_modules/','generated role-tree duplicates','media files']
MEDIA={'.wav','.mp3','.mp4','.mov','.webm','.mkv','.jpg','.png','.jpeg','.woff','.woff2'}
SKIP={'.work','.build','node_modules','.git','__pycache__','.cache','.runtime','runtime','logs','render-logs','recovery','.audioflow'}

def logs():
 from workflow_state import kit_workspace
 p=Path(os.environ.get('LEDGER_LOG_DIR',str(kit_workspace()/'TimeLedger_LOGS')));p.mkdir(parents=True,exist_ok=True);return p

def inputs(root,evidence=(),ignored=()):
 """Fingerprint real input bytes; ignore output/accounting changes, never their guards."""
 root=Path(root).resolve();h=hashlib.sha256()
 if root.is_dir():
  for p in sorted(root.rglob('*')):
   if not p.is_file() or p.is_symlink():continue
   rel=p.relative_to(root)
   if any(x in SKIP for x in rel.parts) or rel.parts[0] in ('out','.ledger') or p.name in ('STATE.json','runlog.jsonl','CHECKPOINT_STATUS.json') or p.name in ignored or p.suffix.lower()=='.log' or (p.name in ('ALIGNMENT_REPORT.json','AUDIO_INTAKE_REPORT.json') and 'OWNER_AUDIO' not in rel.parts):continue
   h.update(rel.as_posix().encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
 for ref in evidence:
  p=Path(ref).resolve()
  if not p.is_file() or p.is_symlink():raise ValueError('Missing/unsafe new evidence: '+str(ref))
  h.update(str(p).encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
 return h.hexdigest()

def error_excerpt(path):
 with Path(path).open('rb') as f:
  f.seek(0,2);size=f.tell();f.seek(max(0,size-12000));text=f.read().decode('utf-8','replace')
 lines=[s.strip() for s in text.splitlines() if s.strip()]
 useful=[s for s in lines if re.search(r'error|fail|block|exception|reason|denied|missing',s,re.I)]
 s=(useful[-1] if useful else lines[-1] if lines else 'no diagnostics')
 s=re.sub(r'(?i)(bearer\s+|(?:api[_ -]?key|token|password)\s*[=:]\s*)[^\s,;]+',r'\1[REDACTED]',s)
 return re.sub(r'\s+',' ',s)[:240]

def execute(command,root,entry,project=None,evidence=(),retry_reason=None):
 command=list(command)
 if command and command[0] in ('python','python3',sys.executable):command.pop(0)
 if command and Path(command[0]).name=='run.py':command.pop(0)
 if not command or command[0]=='quiet':raise ValueError('Use quiet -- <existing run.py command>; nested quiet is not allowed')
 root=Path(root).resolve();scope=Path(project).resolve() if project else root
 ignored={'AUDIO_INTAKE_RECEIPT.json','LISTENING_CHECKPOINTS.json'} if command[:2]==['audio','owner-align'] else set()
 inp=inputs(scope,evidence,ignored)
 # Bind the wrapper's toolkit source too, so actual code repair is new evidence.
 engine=inputs(root) if scope!=root else inp
 key=hashlib.sha256(json.dumps([str(scope),command,inp,engine],sort_keys=True).encode()).hexdigest()
 recovery=logs()/'recovery';recovery.mkdir(exist_ok=True);record=recovery/(key+'.json')
 if record.exists():
  prior=json.loads(record.read_text())
  if prior.get('returncode')!=0:
   if project and Path(project).is_dir():
    import runlog
    runlog.append_step(project,' '.join(command[:2]),'rejected',retry_reason=retry_reason,detail={'bounded_recovery':'STOP_SAME_INPUTS_NO_NEW_EVIDENCE'})
   print('STOP: same command and inputs already failed/unknown; no new evidence. Repair only the related error files. log: '+prior['log']);return 3
 stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');log=logs()/('quiet-'+stamp+'.log')
 d={'command':command,'input_sha256':inp,'engine_sha256':engine,'retry_reason':retry_reason,'log':str(log),'returncode':None,'status':'STARTED_UNKNOWN_UNTIL_EXIT'}
 # Exclusive attempt observation. Never automatically relaunch an interrupted wrapper.
 if record.exists():record.unlink() # Only a previously successful identical command reaches here.
 with record.open('x') as f:json.dump(d,f)
 try:
  with log.open('w') as f:code=subprocess.call([sys.executable,'-B',str(entry),*command],cwd=root,stdout=f,stderr=subprocess.STDOUT)
 except BaseException:
  print('STOP: command interrupted/unknown; preserve native receipts, no automatic retry. log: '+str(log));raise
 d.update(returncode=code,status='ACCEPTED_COMMAND_EXIT' if code==0 else 'REJECTED_COMMAND_EXIT');record.write_text(json.dumps(d,indent=2)+'\n')
 print(('PASS' if code==0 else 'FAIL')+': '+' '.join(command[:2])+(' | '+error_excerpt(log) if code else '')+' | log: '+str(log))
 return code

def main(argv=None,root=None,entry=None):
 argv=list(sys.argv[1:] if argv is None else argv)
 if '--' not in argv:print('BLOCKED: quiet requires -- before an existing run.py command');return 2
 i=argv.index('--');ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project');ap.add_argument('--evidence',action='append',default=[]);ap.add_argument('--retry-reason');a=ap.parse_args(argv[:i])
 root=Path(root or Path.cwd());entry=Path(entry or root/'run.py')
 try:return execute(argv[i+1:],root,entry,a.project,a.evidence,a.retry_reason)
 except (ValueError,OSError) as e:print('BLOCKED: '+str(e));return 2
if __name__=='__main__':raise SystemExit(main())
