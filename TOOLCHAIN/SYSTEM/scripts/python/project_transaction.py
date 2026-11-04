"""Preflighted bounded filesystem transaction; conflicts never mutate the project."""
from pathlib import Path
import contextlib,hashlib,json,os,shutil,tempfile
from scene_compiler import local
H=lambda b:hashlib.sha256(b).hexdigest()
def inventory(root,exclude=()):
 root=Path(root);out={}
 for p in sorted(root.rglob('*')):
  if p.is_symlink():raise ValueError('Symlink prohibited: '+str(p))
  if p.is_file() and p.relative_to(root).as_posix() not in exclude:out[p.relative_to(root).as_posix()]=H(p.read_bytes())
 return out
def apply(root,changes,expected=None):
 root=Path(root).resolve();before={};created=[]
 for rel,raw in changes.items():
  p=local(root,rel)
  if p.exists() and not p.is_file():raise ValueError('Transaction destination not a regular file')
  before[rel]=p.read_bytes() if p.exists() else None
  if expected is not None and expected.get(rel)!=(H(before[rel]) if before[rel] is not None else None):raise ValueError('Concurrent transaction input changed: '+rel)
 changed={r:b for r,b in changes.items() if before[r]!=b}
 if not changed:return {'status':'NOOP','written':[]}
 with tempfile.TemporaryDirectory(prefix='ledger-txn-',dir=root.parent) as td:
  stage=Path(td);journal={'root':str(root),'before':{r:H(b) if b is not None else None for r,b in before.items()},'state':'PREPARED'}
  (stage/'journal.json').write_text(json.dumps(journal))
  for i,(r,b) in enumerate(changed.items()):(stage/str(i)).write_bytes(b)
  lock=root.parent/('.'+root.name+'.operation.lock')
  with lock.open('x') as handle:
   handle.write(str(os.getpid()));handle.flush();os.fsync(handle.fileno())
  try:
   for r,b in before.items():
    p=local(root,r)
    if (p.read_bytes() if p.exists() else None)!=b:raise ValueError('Concurrent project modification: '+r)
   done=[]
   try:
    for i,(r,b) in enumerate(changed.items()):
     p=local(root,r);missing=[a for a in [p.parent,*p.parent.parents] if a.is_relative_to(root) and not a.exists()]
     p.parent.mkdir(parents=True,exist_ok=True);created.extend(reversed(missing));os.replace(stage/str(i),p);done.append(r)
     if p.read_bytes()!=b:raise ValueError('Post-copy hash mismatch: '+r)
   except BaseException:
    for r in reversed(done):
     p=local(root,r)
     if before[r] is None:p.unlink()
     else:p.write_bytes(before[r])
    for p in reversed(created):
     if p.exists() and not any(p.iterdir()):p.rmdir()
    raise
  finally:lock.unlink()
 return {'status':'COMMITTED','written':list(changed)}
