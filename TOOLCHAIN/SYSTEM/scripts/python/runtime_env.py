"""Opt-in locked runtime for new render hosts. Never upgrades an existing host.
Dependency isolation is NOT a security sandbox or production/media authorization.
"""
import argparse,base64,hashlib,json,os,platform,shutil,shlex,subprocess,sys,tarfile,tempfile,urllib.request,venv
from pathlib import Path
PROFILE='proven-svg-4.0.534'
NODE='24.22.1';PNPM='10.34.7'
DOWNLOADS={
 'node':('https://nodejs.org/dist/v24.22.1/node-v24.22.1-linux-x64.tar.xz','sha256','6c172a9ab6718f7b801fb5a7bd486af2ee5e32758086a04b84fcce2aa77095e6'),
 'pnpm':('https://registry.npmjs.org/pnpm/-/pnpm-10.34.7.tgz','sha512',base64.b64decode('upirxYVTmTM3W1lx9LxtbHOhtLftxKh559EC/lQj0eAjCdZ8YKEfBJVQk6luUhrZw7E4zdZUylvlY/N4s65IvQ==').hex())}
H=lambda b:hashlib.sha256(b).hexdigest()
def canonical_root():
    p=Path(__file__).resolve()
    if p.parent.parts[-3:]==('SYSTEM','scripts','python'):
        r=p.parents[3]
        if (r/'SYSTEM/front_build.py').is_file():return r
    return None

def asset_root():
    root=canonical_root()
    return root/'SYSTEM/assets/production' if root else Path(__file__).resolve().parent/'runtime-assets'

def profile(name=None):
    selected=PROFILE if name is None else name
    if selected not in {PROFILE,'modern-2026-10'}:raise ValueError('Unknown runtime profile; no inferred migration')
    return asset_root()/'runtime-profiles'/selected

def new_host(out):
    from working_recipe import validate_defaults
    validate_defaults(PROFILE,NODE,PNPM,DOWNLOADS)
    p=Path(out).resolve()
    if p.exists():raise ValueError('New host only: never replace an existing project or approval')
    # Combined canonical skeleton, or equivalent registered export assets.
    source=canonical_root()
    if source is None:raise ValueError('Create a new host from the canonical source distribution')
    config=source/'SYSTEM/config/production/EPISODE_SKELETON';runtime=source/'SYSTEM/runtime/production/EPISODE_SKELETON'
    if not config.is_dir():raise ValueError('Create a new host from the canonical source distribution')
    p.mkdir(parents=True);shutil.copytree(runtime,p,dirs_exist_ok=True);shutil.copytree(config,p,dirs_exist_ok=True)
    assets=source/'SYSTEM/assets/production/EPISODE_SKELETON'
    if assets.is_dir():shutil.copytree(assets,p,dirs_exist_ok=True)
    for name in ('package.json','pnpm-lock.yaml'):shutil.copyfile(profile()/name,p/name)
    # Existing skeleton expects this plain output-dimension configuration.
    shutil.copyfile(source/'SYSTEM/config/production/render-output.json',p/'src/data/render-output.json')
    identity={'schema':'ledger.runtime-selection.v1','profile':PROFILE,'node':NODE,'pnpm':PNPM,'python_core':'3.13.15 exact setup; stdlib only',
      'files':{n:H((p/n).read_bytes())for n in ('package.json','pnpm-lock.yaml')},'acceptance':'NONE','exact_setup_required':True,'duration_policy':'adaptive-understanding.v1','research_stage_gate':'owner-transcripts-required.v1','optional_python_extras':'NOT_INSTALLED_NOT_VERIFIED'}
    (p/'runtime-selection.json').write_text(json.dumps(identity,indent=2)+'\n');return identity

def validate_host(host):
    host=Path(host).resolve();d=json.loads((host/'runtime-selection.json').read_text())
    if d.get('schema')!='ledger.runtime-selection.v1' or d.get('profile')not in {PROFILE,'modern-2026-10'} or d.get('node')!=NODE or d.get('pnpm')!=PNPM:raise ValueError('Unknown runtime selection; no implicit upgrade')
    expected={n:H((profile(d['profile'])/n).read_bytes())for n in ('package.json','pnpm-lock.yaml')}
    if d.get('files')!=expected or any((host/n).is_symlink()or H((host/n).read_bytes())!=h for n,h in expected.items()):raise ValueError('Dependency profile/lock changed; propose and test a new profile')
    return d

def archive(cache,name,fetch=False):
    if platform.system()!='Linux' or platform.machine()not in ('x86_64','AMD64'):raise ValueError('Managed runtime currently tested for Linux x86_64 only')
    url,algorithm,digest=DOWNLOADS[name];cache=Path(cache).resolve();cache.mkdir(parents=True,exist_ok=True);blob=cache/(name+'-'+url.rsplit('/',1)[-1]);tree=cache/(name+'-unpacked')
    if not blob.is_file():
        if not fetch:raise ValueError('Runtime not cached; explicit prepare --fetch is required for network access')
        with urllib.request.urlopen(url,timeout=120)as r:raw=r.read(150*1024*1024+1)
        if len(raw)>150*1024*1024 or hashlib.new(algorithm,raw).hexdigest()!=digest:raise ValueError('Downloaded runtime identity mismatch')
        with blob.open('xb')as f:f.write(raw)
    if blob.is_symlink()or hashlib.new(algorithm,blob.read_bytes()).hexdigest()!=digest:raise ValueError('Runtime archive changed')
    with tarfile.open(blob)as tf:
        members=tf.getmembers()
        for m in members:
            path=Path(m.name)
            if path.is_absolute()or '..'in path.parts or m.isdev()or m.isfifo()or m.islnk():raise ValueError('Unsafe runtime archive member')
        if not tree.exists():
            with tempfile.TemporaryDirectory(dir=cache)as td:
                tf.extractall(td,filter='data');os.rename(td,tree)
        # Derive the integrity inventory from the pinned archive, never from a mutable receipt.
        allowed=set()
        for m in members:
            q=tree/m.name;allowed.add(m.name.rstrip('/'))
            for ancestor in Path(m.name).parents:
                if str(ancestor)!='.':
                    allowed.add(ancestor.as_posix())
                    if not (tree/ancestor).is_dir()or (tree/ancestor).is_symlink():raise ValueError('Unsafe implicit runtime directory')
            if m.isfile():
                if q.is_symlink()or not q.is_file()or H(q.read_bytes())!=H(tf.extractfile(m).read()):raise ValueError('Cached runtime file changed: '+m.name)
            elif m.issym():
                if not q.is_symlink()or os.readlink(q)!=m.linkname or not q.resolve().is_relative_to(tree):raise ValueError('Cached runtime link changed')
            elif not q.is_dir()or q.is_symlink():raise ValueError('Cached runtime directory changed')
        if any(x.relative_to(tree).as_posix()not in allowed for x in tree.rglob('*')):raise ValueError('Unexpected cached runtime file')
    return tree/('node-v'+NODE+'-linux-x64' if name=='node'else 'package')

def environment(host,cache,fetch=False):
    validate_host(host)
    if not (3,11)<=sys.version_info[:2]<(3,15):raise ValueError('Core Python requires 3.11–3.14; optional tools use separate venvs')
    n=archive(cache,'node',fetch);p=archive(cache,'pnpm',fetch)
    allowed={'PATH','HOME','TMPDIR','LANG','LC_ALL','TERM','CI','LEDGER_OWNER_STATE','LEDGER_OWNER_STATE_HEAD','LEDGER_MODULE_ACCEPTANCE','LEDGER_AUTH_MODE','LEDGER_MANUAL_SESSION','LEDGER_MANUAL_SESSION_SHA256'}
    env={k:v for k,v in os.environ.items()if k in allowed}
    launchers=Path(cache).resolve()/'launchers';launchers.mkdir(exist_ok=True)
    wrapper=launchers/'pnpm';raw=('#!/bin/sh\nexec '+shlex.quote(str(n/'bin/node'))+' '+shlex.quote(str(p/'bin/pnpm.cjs'))+' \"$@\"\n').encode()
    if wrapper.exists():
        if wrapper.is_symlink()or wrapper.read_bytes()!=raw:raise ValueError('Runtime launcher changed')
    else:
        with wrapper.open('xb')as f:f.write(raw)
        wrapper.chmod(0o700)
    py=Path(cache).resolve()/('core-python-'+platform.python_version())
    if not py.exists():venv.EnvBuilder(with_pip=False).create(py)
    env['PATH']=str(py/'bin')+os.pathsep+str(n/'bin')+os.pathsep+str(launchers)+os.pathsep+env.get('PATH','');env['npm_config_userconfig']='/dev/null';env['npm_config_ignore_scripts']='true'
    # pnpm uses node from the selected PATH; never a host-global Remotion/React.
    command=[str(n/'bin/node'),str(p/'bin/pnpm.cjs')]
    return command,env

def prepare(host,cache,fetch=False):
    host=Path(host).resolve()
    if validate_host(host).get('exact_setup_required'):raise ValueError('New hosts require canonical run.py setup --project PROJECT (reuse first; --fetch only with current installation permission); no manual partial install')
    command,env=environment(host,cache,fetch)
    result=subprocess.run([*command,'install','--frozen-lockfile','--ignore-scripts','--strict-peer-dependencies'],cwd=host,env=env)
    if result.returncode:raise ValueError('Locked dependency installation failed; no retry, no pin relaxation')
    # Core needs no third-party packages. Optional research/ASR/semantic environments
    # stay separate; this command does not install or certify those extras.
    py=Path(cache).resolve()/('core-python-'+platform.python_version())
    if not py.exists():venv.EnvBuilder(with_pip=False).create(py)
    return {'profile':validate_host(host)['profile'],'node':NODE,'pnpm':PNPM,'python':platform.python_version(),'core_venv':str(py),'dependencies':'LOCKED_INSTALL_ONLY','media_acceptance':'NONE'}

def validate_dependencies(host):
    host=Path(host).resolve();d=json.loads((host/'package.json').read_text())
    for name,want in {**d.get('dependencies',{}),**d.get('devDependencies',{})}.items():
        q=host/'node_modules'/name/'package.json'
        if not q.is_file()or not q.resolve().is_relative_to(host/'node_modules')or json.loads(q.read_text()).get('version')!=want:raise ValueError('Local package missing/changed; no global fallback: '+name)

def execute(host,cache,args):
    if not args:raise ValueError('A command is required')
    host=Path(host).resolve()
    if validate_host(host).get('exact_setup_required'):
        from locked_setup import verify_host,clean_env
        workspace,node,pm,browser=verify_host(host,cache)
        if args not in (['tsc','--noEmit'],['remotion','--version']):raise ValueError('Use existing guarded production route; no arbitrary new-host CLI or upgrades')
        return subprocess.call([str(node/'bin/node'),str(pm/'bin/pnpm.cjs'),'exec',*args],cwd=host,env=clean_env(node))
    command,env=environment(host,cache)
    # Install gate: the package manager verifies its lock/importer and store before
    # execution. Do not fall back to a globally installed package if missing.
    validate_dependencies(host)
    return subprocess.call([*command,'exec',*args],cwd=host,env=env)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('new-host');q.add_argument('--out',required=True)
    for name in ('prepare','exec'):
        q=s.add_parser(name);q.add_argument('--host',required=True);q.add_argument('--cache',required=True)
        if name=='prepare':q.add_argument('--fetch',action='store_true')
        else:q.add_argument('args',nargs=argparse.REMAINDER)
    a=p.parse_args(argv)
    try:
        if a.cmd=='new-host':r=new_host(a.out)
        elif a.cmd=='prepare':r=prepare(a.host,a.cache,a.fetch)
        else:return execute(a.host,a.cache,a.args[1:]if a.args[:1]==['--']else a.args)
        print(json.dumps(r,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError)as e:print('BLOCKED: '+str(e));return 2
if __name__=='__main__':raise SystemExit(main())
