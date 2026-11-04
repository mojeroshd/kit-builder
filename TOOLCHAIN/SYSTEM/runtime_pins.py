"""Read-only package-profile runtime input pins. Never install, fetch or execute tools.
The package manifest/module registry own integrity; this index catches projected
input drift and incomplete domain coverage, not coordinated malicious rewrites.
Existing historical working-recipe commitments are verified, NEVER recalculated.
"""
from pathlib import Path,PurePosixPath
import hashlib,importlib.util,json,re
CATALOG='TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json'
RECIPE='TOOLCHAIN/SYSTEM/config/shared/WORKING_RECIPE.json'
EXCLUDED={CATALOG,'PACK_MANIFEST.json','DISTRIBUTION.json','TOOLCHAIN/BUILD_IDENTITY.json','TOOLCHAIN/REFERENCE_CLOSURE.json','TOOLCHAIN/SYSTEM/source-inventory.json','TOOLCHAIN/SYSTEM/package-membership.json','TOOLCHAIN/SYSTEM/modules.json'}
DOMAINS=('research','audio','render','scenes','common')
H=lambda b:hashlib.sha256(b).hexdigest()
def strict(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('Duplicate runtime pin/control key: '+k)
   d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite runtime pin value')))
def domain(name):
 if any(x in name for x in ('scene_compiler.py','scene-templates.md','motion_tokens.json','/profiles/authored-svg/','/src/scenes/')):return 'scenes'
 if '/research/' in name or '/research_' in name or name.endswith('/research_bridge.py'):return 'research'
 if '/audioflow/' in name or any(x in name for x in ('owner_audio.py','owner_timing.py','audio-workflow','owner-audio','requirements-align')):return 'audio'
 if '/production/' in name or name.endswith(('/runtime_env.py','/runtime_reuse.py','/locked_setup.py','/working_recipe.py','/smoke.cjs','/isolated_launcher.py','/isolated_worker.py','/exact-environment.json','/WORKING_RECIPE_EVIDENCE.json')):return 'render'
 return 'common'
def protected_paths(files):
 d=strict(files[RECIPE]);out={RECIPE}
 if d.get('schema')!='ledger.working-software-recipe.v1' or not isinstance(d.get('bindings'),list):raise ValueError('Unknown native working recipe')
 for row in d['bindings']:
  rel=row.get('canonical');p=PurePosixPath(rel) if isinstance(rel,str) else None
  if p is None or p.is_absolute() or '..' in p.parts or '\u005c' in rel or not re.fullmatch('[0-9a-f]{64}',str(row.get('sha256'))):raise ValueError('Unsafe native working recipe pin')
  name='TOOLCHAIN/'+rel
  if name not in files or H(files[name])!=row['sha256']:raise ValueError('Canonical native recipe mismatch: '+str(row.get('id')))
  out.add(name)
 return out

def build_index(files,profile):
 if profile not in ('canonical','production','maintenance'):raise ValueError('Unknown runtime pin profile')
 protected=protected_paths(files) # old pins survive projection byte-for-byte
 membership=strict(files['TOOLCHAIN/SYSTEM/package-membership.json'])
 names=sorted(n for n in files if n not in EXCLUDED and membership.get(n)=='runtime')
 groups={d:{} for d in DOMAINS}
 for n in names:groups[domain(n)][n]={'sha256':H(files[n]),'bytes':len(files[n])}
 if any(not groups[d] for d in DOMAINS):raise ValueError('Incomplete runtime pin domains')
 return {'schema':'ledger.runtime-input-pins.v1','profile':profile,'scope':'All bundled runtime members except self/cyclic package registry metadata; native manifests cover excluded metadata. No installed dependencies, model, credentials, service access or production acceptance implied.','domains':groups,'native_working_recipe_bindings':len(protected)-1,'external_runtime':'NOT_CHECKED_NOT_BUNDLED: actual installed node_modules, browser, model/cache and live credentials keep their existing consumption-time pins.'}

def verify(root,files=None):
 root=Path(root).resolve()
 if files is None:
  from SYSTEM.profiles import inventory
  files=inventory(root.parent)
 catalog=strict(files[CATALOG]);profile='canonical'
 if 'TOOLCHAIN/BUILD_IDENTITY.json' in files:profile=strict(files['TOOLCHAIN/BUILD_IDENTITY.json'])['profile']
 expected=build_index(files,profile)
 if catalog!=expected:
  errors=[]
  for d in DOMAINS:
   got=catalog.get('domains',{}).get(d,{})
   if not isinstance(got,dict):errors.append(d+': malformed');continue
   actual=expected['domains'][d]
   errors.extend(d+': missing/extra '+n for n in sorted(set(got)^set(actual)))
   errors.extend(d+': changed '+n for n in sorted(set(got)&set(actual)) if got[n]!=actual[n])
  raise ValueError('Runtime input pin mismatch: '+('; '.join(errors[:12]) or 'schema/profile/coverage changed'))
 # Invoke the existing validator, including fixed binding count, exact dependency
 # versions and historical evidence checks, against THIS extraction, no fallback.
 script=root/'SYSTEM/scripts/python/working_recipe.py'
 loader=importlib.util.spec_from_file_location('_package_native_working_recipe',script);module=importlib.util.module_from_spec(loader);loader.loader.exec_module(module)
 recipe=module.validate_sources()
 return {'status':'PASS','profile':profile,'native_working_recipe_bindings':len(recipe['bindings']),'domains':{d:{'status':'PASS','files':len(expected['domains'][d])} for d in DOMAINS},'total_files':sum(len(v) for v in expected['domains'].values()),'external_runtime':expected['external_runtime'],'network_calls':0,'install_or_render':False}
