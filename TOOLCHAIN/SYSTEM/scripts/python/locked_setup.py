"""One exact setup; no fallback, upgrade, script execution or automatic retry.
Local receipts are observations, never signatures/production/provider authority.
"""
from pathlib import Path
import argparse,hashlib,json,os,platform,shutil,stat,subprocess,sys,tempfile,urllib.request,zipfile
import runtime_env as E
BASE=Path(__file__).resolve().parent
ROOT=E.canonical_root()
CONFIG=ROOT/'SYSTEM/config/shared/exact-environment.json' if ROOT else BASE/'exact-environment.json'
# Platform-defined workspace root only; never an arbitrary caller-supplied link.
WORKSPACE_ANCHOR=Path('/data')
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def contract():
 from working_recipe import validate_sources
 validate_sources()
 return json.loads(CONFIG.read_text())
def write(p,d):
 with Path(p).open('x') as f:json.dump(d,f,indent=2);f.write('\n')
def plain(path):
 p=Path(path).absolute()
 if '..' in p.parts:raise ValueError('Parent traversal setup path refused')
 anchor=WORKSPACE_ANCHOR.absolute()
 if p.is_relative_to(anchor) and anchor.is_symlink():
  # /data is the platform-owned workspace name. Resolve ONLY this prefix;
  # resolving the entire supplied path first would hide unsafe child links.
  try:base=anchor.resolve(strict=True)
  except (OSError,RuntimeError) as exc:raise ValueError('Invalid platform workspace alias') from exc
  if not base.is_dir() or base==Path(base.anchor):raise ValueError('Invalid platform workspace target')
  p=base/p.relative_to(anchor)
 if any(a.is_symlink() for a in [p,*p.parents]):raise ValueError('Symlink setup path refused')
 return p.resolve()
def base_check():
 c=contract();p=c['platform']
 if platform.system()!=p['system'] or platform.machine()!=p['machine'] or platform.python_version()!=p['python']:raise ValueError('Unsupported base platform/Python; no version substitution')
 if os.getuid()!=1000:raise ValueError('Supported uid1000 required; never elevate privileges automatically')
 status=Path('/proc/self/status').read_text()
 caps=int(next(x.split(':',1)[1].strip() for x in status.splitlines() if x.startswith('CapEff:')),16)
 if any(not caps & (1<<bit) for bit in [8,12,18,21]):raise ValueError('Namespace setup capabilities absent; no isolation downgrade')
 distro=platform.freedesktop_os_release()
 if distro.get('ID')!=p['os_id'] or distro.get('VERSION_ID')!=p['os_version']:raise ValueError('Unsupported OS; no guessed compatibility')
 for name,d in c['system_tools'].items():
  if not Path(d['path']).is_file() or H(d['path'])!=d['sha256']:raise ValueError('Base '+name+' identity mismatch; do not install an alternative')
 u=Path('/usr/bin/unshare')
 if not u.is_file():raise ValueError('Required unshare unavailable; no security fallback')
 result=subprocess.run([str(u),'--version'],capture_output=True,text=True,timeout=10)
 if result.returncode or result.stdout.strip()!='unshare from util-linux '+p['unshare_version']:raise ValueError('Unsupported unshare version')
 return {'platform':p,'system_tool_hashes':{k:v['sha256'] for k,v in c['system_tools'].items()},'isolation':'NOT_YET_TESTED'}
def browser(cache,fetch=False):
 c=contract()['downloads']['browser'];cache=plain(cache);cache.mkdir(parents=True,exist_ok=True);blob=cache/'chrome-linux64.zip';tree=cache/'browser'
 if not blob.exists():
  if not fetch:raise ValueError('Pinned browser missing; explicit --fetch required')
  try:
   with urllib.request.urlopen(c['url'],timeout=120) as response,blob.open('xb') as f:
    total=0
    while b:=response.read(1024*1024):
     total+=len(b)
     if total>c['bytes']:raise ValueError('Unexpected browser archive size')
     f.write(b)
  except BaseException:raise # Preserve partial bytes; never silently retry.
 if blob.is_symlink() or blob.stat().st_size!=c['bytes'] or H(blob)!=c['digest']:raise ValueError('Pinned browser archive mismatch; preserve evidence, no retry')
 with zipfile.ZipFile(blob) as z:
  expected=set()
  for i in z.infolist():
   p=Path(i.filename)
   if p.is_absolute() or '..' in p.parts or '\\' in i.filename or stat.S_ISLNK(i.external_attr>>16):raise ValueError('Unsafe browser archive')
   expected.add(i.filename.rstrip('/'))
   expected.update(a.as_posix() for a in p.parents if str(a)!='.')
  if len(z.namelist())!=len(set(z.namelist())):raise ValueError('Duplicate browser archive member')
  if not tree.exists():
   with tempfile.TemporaryDirectory(dir=cache) as td:
    z.extractall(td)
    for i in z.infolist():
     if i.external_attr>>16 & 0o111:(Path(td)/i.filename).chmod(0o755)
    os.rename(td,tree)
  actual={p.relative_to(tree).as_posix() for p in tree.rglob('*')}
  if actual!=expected:raise ValueError('Browser tree set changed')
  for i in z.infolist():
   p=tree/i.filename
   if p.is_symlink() or (not i.is_dir() and (not p.is_file() or H(p)!=hashlib.sha256(z.read(i)).hexdigest())):raise ValueError('Browser tree changed')
 return tree/'chrome-linux64'
def clean_env(node):
 return {'PATH':str(node/'bin')+':/usr/bin:/bin','HOME':'/tmp','TMPDIR':'/tmp','LANG':'C.UTF-8','CI':'true','npm_config_userconfig':'/dev/null','npm_config_ignore_scripts':'true','npm_config_registry':'https://registry.npmjs.org/','npm_config_fetch_retries':'0','NO_UPDATE_NOTIFIER':'1','PNPM_DISABLE_SELF_UPDATE_CHECK':'true'}
def dependency_inventory(host):
 E.validate_dependencies(host);root=Path(host)/'node_modules';out={}
 if root.is_symlink() or not root.is_dir():raise ValueError('Owned local dependencies required')
 for p in sorted(root.rglob('*')):
  rel=p.relative_to(root).as_posix()
  if p.is_symlink():
   if not p.resolve().is_relative_to(root.resolve()):raise ValueError('External dependency symlink')
   out[rel]={'link':os.readlink(p)}
  elif p.is_file():out[rel]={'sha256':H(p),'bytes':p.stat().st_size}
 return out
def verify_host(host,cache=None):
 host=plain(host);E.validate_host(host)
 if (host/'runtime-reuse.json').exists():
  from runtime_reuse import verify_binding
  return verify_binding(host,cache)
 p=host/'exact-setup.json'
 if p.is_symlink() or not p.is_file():raise ValueError('Exact setup absent; run canonical setup, no raw/global fallback')
 d=json.loads(p.read_text());workspace=plain(d['workspace']);cache=plain(cache or workspace/'runtime')
 if host!=workspace/'host' or cache!=workspace/'runtime' or d['contract_sha256']!=H(CONFIG):raise ValueError('Setup binding/contract changed')
 base_check()
 receipt=json.loads((workspace/'READY.json').read_text())
 if receipt.get('status')!='EXACT_RUNTIME_SMOKE_PASSED' or receipt.get('contract_sha256')!=H(CONFIG):raise ValueError('Setup not ready; no fallback')
 node=E.archive(cache,'node');pm=E.archive(cache,'pnpm');br=browser(cache)
 inventory=dependency_inventory(host)
 if H(workspace/'DEPENDENCIES.json')!=receipt['dependency_inventory_sha256'] or inventory!=json.loads((workspace/'DEPENDENCIES.json').read_text()):raise ValueError('Installed dependency bytes changed')
 if H(workspace/'smoke/result.json')!=receipt['smoke_result_sha256']:raise ValueError('Smoke evidence changed')
 return workspace,node,pm,br

def isolated_command(host,cache,command,output,config_path):
 """No shell, network or host secrets; exact CLI only, OS namespace prerequisite."""
 host=plain(host);cache=plain(cache);output=plain(output);config_path=plain(config_path)
 if not output.is_dir():raise ValueError('Existing explicit output required')
 node=E.archive(cache,'node');br=browser(cache)
 spec={'host':str(host),'dependencies':str(host/'node_modules'),'node':str(node),'browser':str(br),'output':str(output),'worker':str(BASE/'isolated_worker.py'),'command':command}
 write(config_path,spec)
 return ['/usr/bin/unshare','--keep-caps','--mount','--pid','--fork','--kill-child=SIGKILL','--net','--mount-proc',sys.executable,'-I','-S',str(BASE/'isolated_launcher.py'),str(config_path)]
def setup(workspace,fetch=False):
 if ROOT is None:raise ValueError('Use canonical kit run.py setup; do not reconstruct a standalone installer')
 base=base_check();w=plain(workspace)
 if w.is_relative_to(ROOT.parent):raise ValueError('Workspace must be outside starter')
 if w.exists():
  if (w/'READY.json').is_file():verify_host(w/'host');return {'status':'VERIFIED_EXISTING_EXACT_SETUP','workspace':str(w),'new_downloads':0,'new_installs':0}
  raise ValueError('Partial/existing workspace retained. Inspect failure; no automatic retry or overwrite')
 w.mkdir(parents=True);write(w/'STARTED.json',{'contract_sha256':H(CONFIG),'base':base,'network_authorized':bool(fetch),'automatic_retries':0})
 try:
  host=w/'host';cache=w/'runtime';E.new_host(host)
  node=E.archive(cache,'node',fetch);pm=E.archive(cache,'pnpm',fetch);browser(cache,fetch)
  env=clean_env(node)
  for cmd,want in [([str(node/'bin/node'),'--version'],'v'+E.NODE),([str(node/'bin/node'),str(pm/'bin/pnpm.cjs'),'--version'],E.PNPM)]:
   p=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=30)
   if p.returncode or p.stdout.strip()!=want:raise ValueError('Exact executable version mismatch')
  install=[str(node/'bin/node'),str(pm/'bin/pnpm.cjs'),'install','--frozen-lockfile','--ignore-scripts','--strict-peer-dependencies','--store-dir',str(w/'store'),'--registry=https://registry.npmjs.org/','--fetch-retries=0']
  if not fetch:install.append('--offline')
  with (w/'install.log').open('x') as log:p=subprocess.run(install,cwd=host,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600)
  if p.returncode:raise ValueError('Exact frozen install failed; inspect install.log; no retry/alternative')
  E.validate_host(host)
  write(w/'DEPENDENCIES.json',dependency_inventory(host));write(host/'exact-setup.json',{'workspace':str(w),'contract_sha256':H(CONFIG),'authority':'NONE'})
  smoke=w/'smoke';smoke.mkdir();cmd=['/runtime/bin/node','/worker/smoke.cjs']
  args=isolated_command(host,cache,cmd,smoke,w/'smoke-dispatch.json')
  with (w/'smoke.log').open('x') as log:p=subprocess.run(args,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'},stdout=log,stderr=subprocess.STDOUT,timeout=240)
  if p.returncode:raise ValueError('Isolated smoke failed; inspect smoke.log; no raw --no-sandbox fallback')
  result=json.loads((smoke/'result.json').read_text())
  if result.get('status')!='PASS' or result.get('frames')!=30:raise ValueError('Real smoke evidence incomplete')
  receipt={'status':'EXACT_RUNTIME_SMOKE_PASSED','contract_sha256':H(CONFIG),'dependency_inventory_sha256':H(w/'DEPENDENCIES.json'),'smoke_result_sha256':H(smoke/'result.json'),'versions':contract()['versions'],'workload':result,'acceptance':'SETUP_OBSERVATION_ONLY_NOT_EPISODE_OR_INDEPENDENT_ACCEPTANCE','provider_calls':0}
  write(w/'READY.json',receipt);return receipt
 except BaseException as exc:
  write(w/'FAILED.json',{'status':'BLOCKED_NO_FALLBACK','reason':str(exc),'automatic_retries':0,'partial_workspace_preserved':True});raise

def dispatch(host,command,owner_host=None):
 """Hook used by EXISTING guarded render after its authorization checks."""
 if command[:4]!=['pnpm','exec','remotion','render']:raise ValueError('Exact guarded render command required')
 owner=Path(owner_host or host);w,node,pm,br=verify_host(owner)
 args=list(command[4:]);output=owner/'out'
 # Existing guard controls temporary output; map it to the sole RW directory.
 if len(args)<3:raise ValueError('Missing canonical render output')
 target=(Path(host)/args[2]).resolve() if not Path(args[2]).is_absolute() else Path(args[2]).resolve()
 if target.parent!=output.resolve():raise ValueError('Render output escapes owner host/out')
 args[2]='/output/'+target.name
 args+=['--browser-executable=/browser/chrome','--chrome-mode=chrome-for-testing','--enable-multiprocess-on-linux','--concurrency=2']
 cli=json.loads((owner/'node_modules/@remotion/cli/package.json').read_text())['bin']['remotion']
 command=['/runtime/bin/node','/deps/@remotion/cli/'+cli,*['render',*args]]
 spec=output/('exact-dispatch-'+target.stem+'.json')
 # Diagnostic copy can contain a link to original node_modules; use owner deps.
 launch=isolated_command(host,w/'runtime',command,output,spec)
 data=json.loads(spec.read_text());data['dependencies']=str(owner/'node_modules');spec.write_text(json.dumps(data,indent=2))
 return launch

def main(argv=None):
 from working_recipe import validate_sources
 try:validate_sources()
 except (ValueError,OSError,KeyError,TypeError) as exc:
  print(json.dumps({'status':'BLOCKED_RECIPE_DRIFT','reason':str(exc),'automatic_fallback':False,'install_or_execution_started':False}));return 2
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace');p.add_argument('--project');p.add_argument('--fetch',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args(argv)
 try:
  if a.project and a.workspace:raise ValueError('Choose project reuse or explicit legacy workspace, not both')
  if a.project:
   from runtime_reuse import ensure
   if a.verify:
    verify_host(Path(a.project)/'04_REMOTION_EPISODE');r={'status':'EXACT_PROJECT_RUNTIME_REVERIFIED','writes':0,'new_downloads':0,'new_installs':0,'new_renders':0}
   else:r=ensure(a.project,a.fetch)
  elif not a.workspace:
   from runtime_reuse import discover
   if a.fetch:raise ValueError('Project required before any installation')
   r=discover()
  elif a.verify:
   verify_host(Path(a.workspace)/'host');r={'status':'VERIFIED_EXACT_SETUP','approval_created':False}
  else:
   r=setup(a.workspace,a.fetch)
   from runtime_reuse import register
   register(a.workspace)
  print(json.dumps(r,indent=2));return 2 if r.get('status','').startswith(('BLOCKED','INSTALL_PERMISSION_REQUIRED')) else 0
 except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:print(json.dumps({'status':'BLOCKED_NO_FALLBACK','reason':str(exc),'automatic_retries':0}));return 2
if __name__=='__main__':sys.exit(main())
