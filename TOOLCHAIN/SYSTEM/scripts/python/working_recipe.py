"""Known-working software recipe: checked source bindings, not execution consent.
Stdlib/read-only validation. No install, fetch, subprocess, renderer, account/session
activation, signature creation, fallback, privilege or version selection here.
"""
from pathlib import Path
import argparse,hashlib,json,re,sys
BASE=Path(__file__).resolve().parent
def canonical_root(base):
 # parent chaining saturates at root; shallow standalone exports are valid.
 candidate=base.parent.parent.parent
 return candidate if (candidate/'SYSTEM/front_build.py').is_file() else None
ROOT=canonical_root(BASE)
CONFIG=ROOT/'SYSTEM/config/shared/WORKING_RECIPE.json' if ROOT else BASE/'WORKING_RECIPE.json'
MAX=4_000_000
H=lambda b:hashlib.sha256(b).hexdigest()

def strict(raw):
 def pairs(items):
  out={}
  for k,v in items:
   if k in out:raise ValueError('Duplicate recipe/control JSON key')
   out[k]=v
  return out
 def bad(_):raise ValueError('Nonfinite control number')
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)

def safe(base,name):
 p=Path(name)
 if not isinstance(name,str) or not name or p.is_absolute() or '..' in p.parts or '\\' in name:raise ValueError('Invalid recipe source path')
 base=Path(base).resolve();q=base/p
 if not q.resolve().is_relative_to(base):raise ValueError('Recipe source escapes root')
 if any(x.is_symlink() for x in (q,*q.parents) if x.is_relative_to(base)):raise ValueError('Linked recipe source')
 if not q.is_file() or q.stat().st_size>MAX:raise ValueError('Missing/oversized recipe source: '+name)
 return q

def validate_sources():
 # Root/role inventories and existing native module gates authenticate release bytes.
 # This layer prevents accidental drift, not a malicious coordinated rewrite.
 config_base=ROOT if ROOT else BASE
 config_rel='SYSTEM/config/shared/WORKING_RECIPE.json' if ROOT else 'WORKING_RECIPE.json'
 recipe=strict(safe(config_base,config_rel).read_bytes())
 if recipe.get('schema')!='ledger.working-software-recipe.v1' or recipe.get('default_profile')!='proven-svg-4.0.534' or recipe.get('automatic_fallback') is not False or recipe.get('automatic_retries')!=0:raise ValueError('Unknown/default-drifted recipe; no guessed replacement')
 bindings=recipe.get('bindings')
 if not isinstance(bindings,list) or not bindings:raise ValueError('Missing recipe bindings')
 by_id={};used=set();blobs={}
 for row in bindings:
  if not isinstance(row,dict) or set(row)!={'id','canonical','export','sha256'} or row['id'] in by_id:raise ValueError('Invalid/duplicate recipe binding')
  if not isinstance(row['sha256'],str) or not re.fullmatch('[0-9a-f]{64}',row['sha256']):raise ValueError('Invalid recipe digest')
  rel=row['canonical'] if ROOT else row['export']
  if rel in used:raise ValueError('Duplicate recipe source')
  used.add(rel);raw=safe(config_base,rel).read_bytes()
  if H(raw)!=row['sha256']:raise ValueError('Pinned recipe input changed: '+row['id']+'; stop, do not try another version')
  by_id[row['id']]=row;blobs[row['id']]=raw
 required={'exact-environment','package','lock','runtime-env','locked-setup','runtime-reuse','smoke','launcher','worker','historical-install-evidence'}
 if set(by_id)!=required:raise ValueError('Incomplete/extra recipe bindings')
 env=strict(blobs['exact-environment']);package=strict(blobs['package']);evidence=strict(blobs['historical-install-evidence'])
 if env.get('profile')!=recipe['default_profile'] or env.get('fallback') is not False:raise ValueError('Exact setup/profile drift')
 if recipe.get('versions')!=env.get('versions'):raise ValueError('Displayed versions differ from executable contract')
 deps=package.get('dependencies',{})|package.get('devDependencies',{})
 if not deps or any(not isinstance(v,str) or not re.fullmatch(r'\d+\.\d+\.\d+',v) for v in deps.values()):raise ValueError('Direct dependencies must be exact versions, never latest/ranges')
 for name,version in {'remotion':env['versions']['remotion'],'@remotion/cli':env['versions']['remotion'],'react':env['versions']['react'],'react-dom':env['versions']['react'],'typescript':env['versions']['typescript']}.items():
  if deps.get(name)!=version:raise ValueError('Executable package pin disagrees: '+name)
 receipt=evidence.get('receipt',{});work=receipt.get('workload',{})
 if receipt.get('status')!='EXACT_RUNTIME_SMOKE_PASSED' or receipt.get('contract_sha256')!=H(blobs['exact-environment']) or receipt.get('versions')!=env['versions']:raise ValueError('Historical evidence does not bind this exact setup')
 if work.get('status')!='PASS' or work.get('frames')!=30 or work.get('width')!=1920 or work.get('height')!=1080 or work.get('full_decode_exit')!=0 or work.get('provider_calls')!=0:raise ValueError('Historical installation workload evidence incomplete')
 return recipe

def validate_defaults(profile,node,pnpm,downloads):
 d=validate_sources();env=strict(safe(ROOT if ROOT else BASE,'SYSTEM/config/shared/exact-environment.json' if ROOT else 'exact-environment.json').read_bytes())
 if (profile,node,pnpm)!=(d['default_profile'],d['versions']['node'],d['versions']['pnpm']):raise ValueError('Runtime defaults differ from proven recipe; no substitute')
 for name in ('node','pnpm'):
  x=env['downloads'][name]
  if downloads.get(name)!=(x['url'],x['algorithm'],x['digest']):raise ValueError('Runtime download identity differs from recipe')
 return d

def describe(project=None):
 d=validate_sources()
 return {'schema':'ledger.working-recipe-report.v1','status':'PINNED_RECIPE_SOURCE_CHECK_PASS',
 'default_profile':d['default_profile'],'versions':d['versions'],'recipe_sha256':H(CONFIG.read_bytes()),
 'bindings_checked':len(d['bindings']),'historical_evidence':'ACTUAL_CLEAN_INSTALL_AND_30_FRAME_AV_SMOKE; HISTORICAL_NOT_CURRENT_RUNTIME',
 'installation_sequence':d['installation_sequence'],'render_route':d['render_route'],
 'lessons':d['lessons'],'not_default_or_not_proven':d['not_default_or_not_proven'],
 'project_argument_supplied':project is not None,'current_installed_runtime':'NOT_INSPECTED_USE_EXISTING_SETUP_VERIFY',
 'current_native_workload':'NOT_RUN','independent_quality_acceptance':'NOT_RUN',
 'installation_permission_created':False,'episode_authorization_created':False,'external_calls':0,'writes':0,
 'production_authorization':'UNCHANGED; version recipe cannot satisfy or remove authority gates'}

def main(argv=None):
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('action',choices=['show','check']);ap.add_argument('--project');a=ap.parse_args(argv)
 try:print(json.dumps(describe(a.project),ensure_ascii=False,indent=2));return 0
 except (ValueError,OSError,KeyError,TypeError) as e:print(json.dumps({'status':'BLOCKED_RECIPE_DRIFT','reason':str(e),'automatic_fallback':False,'install_or_execution_started':False},ensure_ascii=False));return 2
if __name__=='__main__':sys.exit(main())
