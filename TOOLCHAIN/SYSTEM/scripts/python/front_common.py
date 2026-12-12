"""Front-half filesystem/identity primitives. No provider, render or approval logic."""
from pathlib import Path
import hashlib,json,os,re,tempfile,math
POLICY='timeledger.front.v31'
ROOT=next((p for p in Path(__file__).resolve().parents if (p/'SYSTEM/front_build.py').is_file()),Path(__file__).resolve().parents[3])
def require(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(d):return (json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def decode(raw):
 require(len(raw)<=16_000_000,'JSON exceeds 16 MB')
 def pairs(rows):
  d={}
  for k,v in rows:
   require(k not in d,'Duplicate JSON key: '+k);d[k]=v
  return d
 def finite(s):
  value=float(s);require(math.isfinite(value),"Nonfinite JSON number");return value
 return json.loads(raw,parse_float=finite,object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError('Nonfinite JSON: '+s)))
def safe(root,rel,exists=True):
 root=Path(root).absolute();require(isinstance(rel,str) and rel and '\\' not in rel and not Path(rel).is_absolute() and all(x not in ('','.','..') for x in rel.split('/')),'Unsafe relative path')
 p=root/rel;require(p.resolve().is_relative_to(root.resolve()) and not any(q.is_symlink() for q in (p,*p.parents)),'Linked/escaping path')
 if exists:require(p.is_file(),'Missing file: '+rel)
 return p
def load(p):
 p=Path(p);require(not any(x.is_symlink() for x in (p,*p.parents)) and p.is_file(),'Unsafe/missing file: '+str(p));return decode(p.read_bytes())
def atomic(p,raw):
 p=Path(p);require(not any(x.is_symlink() for x in (p,*p.parents)),'Linked output');p.parent.mkdir(parents=True,exist_ok=True)
 fd,n=tempfile.mkstemp(prefix='.front-',dir=p.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
  os.replace(n,p)
 finally:
  if os.path.exists(n):os.unlink(n)
def publish_dir(target,files):
 """Immutable multi-file transaction: same bytes NOOP; conflict no writes."""
 from front_handoff import no_replace_rename
 target=Path(target).absolute();require(not any(p.is_symlink() for p in (target,*target.parents)),'Linked output')
 if target.exists():
  actual={p.relative_to(target).as_posix():p.read_bytes() for p in target.rglob('*') if p.is_file()}
  require(not any(p.is_symlink() for p in target.rglob('*')) and actual==files,'Output conflict; use a new revision, never overwrite')
  return 'NOOP'
 import shutil
 target.parent.mkdir(parents=True,exist_ok=True);temp=Path(tempfile.mkdtemp(prefix='.front-uncommitted-',dir=target.parent))
 try:
  for name,raw in files.items():atomic(safe(temp,name,False),raw)
  no_replace_rename(temp,target)
 finally:
  if temp.exists():shutil.rmtree(temp)
 return 'CREATED'
def project(root):
 d=load(safe(root,'PROJECT.json'));require(d.get('front_policy')==POLICY,'Not an active front project; legacy artifacts remain read-only. Use front init for NEW episodes.');return d
def identity(root,rels):return {n:sha(safe(root,n).read_bytes()) for n in sorted(set(rels))}
def tokens(text):return re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",text)
