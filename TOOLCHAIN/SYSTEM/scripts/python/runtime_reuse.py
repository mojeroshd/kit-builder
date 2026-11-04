"""Reuse owned exact runtime files; no provider, global-tool adoption or implicit install.
Registry entries are locations, NOT authority or proof. Startup discovery is read-only.
"""
from pathlib import Path
import json,os,shutil,tempfile
import locked_setup as L
import runtime_env as E
BASE=Path(__file__).resolve().parent
MAX=1_000_000
BINDING='runtime-reuse.json'
def context():
 p=L.ROOT/'SYSTEM/config/shared/execution-context.json' if L.ROOT else BASE/'execution-context.json'
 return control(p)
def control(path):
 p=L.plain(path)
 if not p.is_file() or p.stat().st_size>MAX:raise ValueError('Missing/oversized runtime control')
 d=json.loads(p.read_text())
 if not isinstance(d,dict):raise ValueError('Invalid runtime control')
 return d
def dependency_record(workspace):
 p=L.plain(Path(workspace)/'DEPENDENCIES.json')
 if not p.is_file() or p.stat().st_size>32*1024*1024:raise ValueError('Invalid dependency inventory size')
 d=json.loads(p.read_text())
 if not isinstance(d,dict):raise ValueError('Invalid dependency inventory')
 return d
def store():return L.plain(L.WORKSPACE_ANCHOR)/'TimeLedgerRuntime'
def slot():return store()/L.H(L.CONFIG)
def registry():
 p=store()/'index.json'
 if not p.exists() and not p.is_symlink():return {'schema':'ledger.runtime-locations.v1','entries':[]}
 d=control(p)
 if set(d)!={'schema','entries'} or d['schema']!='ledger.runtime-locations.v1' or not isinstance(d['entries'],list) or len(d['entries'])>32:raise ValueError('Invalid runtime location registry; preserve it')
 for x in d['entries']:
  if not isinstance(x,dict) or set(x)!={'contract_sha256','workspace'} or not isinstance(x['workspace'],str) or not isinstance(x['contract_sha256'],str) or len(x['contract_sha256'])!=64:raise ValueError('Invalid runtime location entry; preserve it')
 return d
def discover(project=None):
 """Bounded fixed-control reads only; no binaries/imports/downloads/writes."""
 candidates=[];errors=[];seen=set();visited=0
 def add(path,origin):
  try:
   w=L.plain(path)
   if str(w) in seen:return
   seen.add(str(w))
   p=w/'READY.json'
   if not p.exists() and not p.is_symlink():return
   d=control(p)
   if d.get('status')=='EXACT_RUNTIME_SMOKE_PASSED' and d.get('contract_sha256')==L.H(L.CONFIG):candidates.append({'workspace':str(w),'origin':origin,'state':'METADATA_ONLY_REVERIFY_REQUIRED'})
  except (OSError,ValueError,RuntimeError):
   if origin!='bounded legacy scan':errors.append('Invalid runtime location/control at '+str(path))
 try:
  reg=registry()
  if project is not None:
   h=L.plain(L.plain(project)/'04_REMOTION_EPISODE')
   if (h/BINDING).exists() or (h/BINDING).is_symlink():add(control(h/BINDING)['source_workspace'],'project binding')
   elif (h/'exact-setup.json').exists() or (h/'exact-setup.json').is_symlink():add(control(h/'exact-setup.json')['workspace'],'project legacy binding')
  for x in reg['entries']:
   if x['contract_sha256']==L.H(L.CONFIG):add(x['workspace'],'local registry')
  add(slot(),'fixed shared slot')
  # Legacy v14 locations: at most 256 real directories, at depth <=2 below /data.
  root=L.plain(L.WORKSPACE_ANCHOR)
  skip={'node_modules','__pycache__','public','src','SYSTEM','TOOLCHAIN'}
  for first in sorted(root.iterdir()):
   if visited>=256:break
   if first.name.startswith('.') or first.name in skip or first.is_symlink() or not first.is_dir():continue
   visited+=1;add(first,'bounded legacy scan')
   try:children=sorted(first.iterdir())
   except OSError:continue
   for second in children:
    if visited>=256:break
    if second.name.startswith('.') or second.name in skip or second.is_symlink() or not second.is_dir():continue
    visited+=1;add(second,'bounded legacy scan')
 except (OSError,ValueError,KeyError,RuntimeError):errors.append('Runtime registry/project binding/workspace root invalid; no fallback install')
 return {'status':'BLOCKED_INVALID_LOCATOR' if errors else 'CANDIDATE_FOUND' if candidates else 'NO_ACCESSIBLE_OWNED_RUNTIME','candidates':candidates,'errors':errors,'visited_directories':visited,'verification':'READ_ONLY_LOCATION_METADATA_NOT_RUNTIME_READINESS','cross_chat_filesystem_access':'NOT_ASSUMED','install_authorized':False,'network_calls':0,'writes':0,'automatic_install':False,'declared_execution_context':context()}

def verify_source(workspace):
 """Must already be complete. Missing files never cause re-extraction or repair."""
 w=L.plain(workspace)
 if (w/'host'/BINDING).exists():raise ValueError('Chained reused environments refused')
 for p in [w/'READY.json',w/'DEPENDENCIES.json',w/'smoke/result.json',w/'host/exact-setup.json',w/'host/node_modules',w/'runtime/node-unpacked',w/'runtime/pnpm-unpacked',w/'runtime/browser']:
  if not p.exists():raise ValueError('Owned runtime incomplete; no automatic repair/reinstall')
 for name,(url,alg,digest) in E.DOWNLOADS.items():
  if not (w/'runtime'/(name+'-'+url.rsplit('/',1)[-1])).is_file():raise ValueError('Owned runtime archive absent; no download')
 if not (w/'runtime/chrome-linux64.zip').is_file():raise ValueError('Owned browser archive absent; no download')
 observed=L.verify_host(w/'host')
 if observed[0]!=w:raise ValueError('Owned source binding changed')
 return observed

def register(workspace):
 w,*_=verify_source(workspace);entry={'contract_sha256':L.H(L.CONFIG),'workspace':str(w)}
 d=registry()
 if entry in d['entries']:return {'status':'LOCATION_ALREADY_REGISTERED','writes':0}
 if len(d['entries'])>=32:raise ValueError('Runtime registry full; no silent record deletion')
 folder=L.plain(store());folder.mkdir(exist_ok=True,parents=True);lock=folder/'index.lock'
 fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
 try:
  d=registry()
  if entry not in d['entries']:
   if len(d['entries'])>=32:raise ValueError('Runtime registry full')
   d['entries'].append(entry);fd,tmp=tempfile.mkstemp(prefix='.index-',dir=folder)
   try:
    with os.fdopen(fd,'w')as f:json.dump(d,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,folder/'index.json')
   finally:
    if os.path.exists(tmp):os.unlink(tmp)
 finally:lock.unlink()
 return {'status':'LOCATION_REGISTERED_NOT_PERMISSION','writes':1}

def verify_binding(host,cache=None):
 host=L.plain(host);E.validate_host(host)
 if (host/'RUNTIME_PREPARE_FAILED.json').exists() or (host/'RUNTIME_PREPARE_FAILED.json').is_symlink():raise ValueError('Failed runtime attach retained; no automatic retry')
 d=control(host/BINDING)
 if set(d)!={'schema','contract_sha256','source_workspace','source_inventory_sha256','host','authority'} or d['schema']!='ledger.runtime-reuse.v1' or d['authority']!='NONE' or d['contract_sha256']!=L.H(L.CONFIG) or L.plain(d['host'])!=host:raise ValueError('Invalid reuse binding; no fallback')
 w,node,pm,br=verify_source(d['source_workspace'])
 if cache is not None and L.plain(cache)!=w/'runtime':raise ValueError('Reuse cache binding mismatch')
 if L.H(w/'DEPENDENCIES.json')!=d['source_inventory_sha256']:raise ValueError('Source dependency identity changed')
 if L.dependency_inventory(host)!=dependency_record(w):raise ValueError('Reused project dependency bytes changed')
 return w,node,pm,br

def attach(project,workspace):
 project=L.plain(project);w,*_=verify_source(workspace);host=L.plain(project/'04_REMOTION_EPISODE')
 if not project.is_dir():raise ValueError('Existing project directory required; assistant chooses it, not a user JSON task')
 if L.ROOT and project.is_relative_to(L.ROOT.parent):raise ValueError('Project must be outside starter')
 if host.exists():
  if (host/BINDING).exists() or (host/BINDING).is_symlink():verify_binding(host);return {'status':'REUSE_BINDING_REVERIFIED','host':str(host),'new_installs':0,'new_downloads':0,'new_renders':0,'writes':0}
  E.validate_host(host)
  if (host/'node_modules').exists() or (host/'node_modules').is_symlink() or (host/'exact-setup.json').exists():raise ValueError('Existing host/dependencies retained; no overwrite or implicit migration')
  if (host/'RUNTIME_PREPARE_STARTED.json').exists():raise ValueError('Interrupted runtime attach retained; no automatic retry')
 else:E.new_host(host)
 L.write(host/'RUNTIME_PREPARE_STARTED.json',{'schema':'ledger.runtime-attach-observation.v1','source_workspace':str(w),'authority':'NONE'})
 try:
  source=w/'host/node_modules'
  expected=dependency_record(w)
  if any(os.path.isabs(d['link']) for d in expected.values() if 'link'in d):raise ValueError('Absolute dependency links cannot be copied safely; no altered dependency graph')
  # Private byte copies (not shared writable hardlinks). No src, props, audio,
  # account, provider attempts or owner permissions are ever taken from source host.
  shutil.copytree(source,host/'node_modules',symlinks=True,copy_function=shutil.copy2)
  if L.dependency_inventory(host)!=expected:raise ValueError('Copied installed dependency bytes differ')
  L.write(host/BINDING,{'schema':'ledger.runtime-reuse.v1','contract_sha256':L.H(L.CONFIG),'source_workspace':str(w),'source_inventory_sha256':L.H(w/'DEPENDENCIES.json'),'host':str(host),'authority':'NONE'})
  verify_binding(host)
 except BaseException as exc:
  L.write(host/'RUNTIME_PREPARE_FAILED.json',{'reason':str(exc),'automatic_retry':False,'authority':'NONE'});raise
 return {'status':'EXACT_RUNTIME_REUSED_NEW_PROJECT_HOST','host':str(host),'runtime_workspace':str(w),'new_installs':0,'new_downloads':0,'new_renders':0,'dependencies':'PRIVATE_BYTE_IDENTICAL_COPY_OF_INSTALLED_FILES','episode_or_provider_authority_created':False}

def ensure(project,fetch=False):
 if L.ROOT is None:raise ValueError('Use canonical run.py setup --project PROJECT')
 project=L.plain(project);host=L.plain(project/'04_REMOTION_EPISODE')
 if L.ROOT and project.is_relative_to(L.ROOT.parent):raise ValueError('Project must be outside starter')
 if not project.is_dir():raise ValueError('Project directory missing')
 if (host/BINDING).exists() or (host/BINDING).is_symlink():
  verify_binding(host);return {'status':'REUSE_BINDING_REVERIFIED','host':str(host),'new_installs':0,'new_downloads':0,'new_renders':0,'writes':0}
 if (host/'exact-setup.json').exists() or (host/'exact-setup.json').is_symlink():
  w,*_=L.verify_host(host);register(w);return {'status':'EXISTING_LEGACY_HOST_REVERIFIED','host':str(host),'new_installs':0,'new_downloads':0,'new_renders':0}
 if host.exists():
  E.validate_host(host)
  if (host/'node_modules').exists() or (host/'RUNTIME_PREPARE_STARTED.json').exists():raise ValueError('Existing/partial host retained; no duplicate install or overwrite')
 found=discover(project)
 if found['errors']:raise ValueError('Invalid runtime location metadata; preserve it, no fallback installation')
 if found['candidates']:
  selected=found['candidates'][0]['workspace'];verify_source(selected);register(selected);return attach(project,selected)
 target=slot()
 if target.exists():raise ValueError('Shared runtime slot partial/incompatible; preserve it, no automatic retry')
 if not fetch:return {'status':'INSTALL_PERMISSION_REQUIRED_NO_RUNTIME_VISIBLE','reason':'No accessible owned exact environment found; hardware/context need not be supplied again','next':'Same command with --fetch ONLY after actual installation permission','new_installs':0,'new_downloads':0,'new_renders':0,'writes':0}
 L.setup(target,True);register(target);return attach(project,target)
