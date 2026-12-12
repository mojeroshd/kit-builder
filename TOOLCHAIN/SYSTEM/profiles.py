"""One canonical source → deterministic production/maintenance projections.
No direct production edits. No execution grants, installed runtime or active episode.
"""
from pathlib import Path,PurePosixPath
import hashlib,json,zipfile,stat,os,tempfile,re
SKIP={'.work','.build','__pycache__','.git','node_modules','.venv','.pytest_cache'}
def sha(b):return hashlib.sha256(b).hexdigest()
def js(d):return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode()
def inventory(kit):
 from SYSTEM.distribution import registered_source_closure
 from SYSTEM.scripts.python.checkpoint_safety import private,screen_json
 kit=Path(kit);names=json.loads((kit/'TOOLCHAIN/SYSTEM/source-inventory.json').read_text());out={}
 if not isinstance(names,list) or len(names)!=len(set(names)):raise ValueError('Invalid reviewed inventory')
 for n in names:
  p=PurePosixPath(n)
  if p.is_absolute() or '..' in p.parts or '\\' in n or n=='PACK_MANIFEST.json' or any(x in SKIP for x in p.parts):raise ValueError('Unsafe reviewed source: '+n)
  # Historical root inputs retain their original package-member names while
  # their byte-identical source copies live in the repository archive.
  archived={'CHANNEL_CONCEPT_EN.txt':'TOOLCHAIN/SYSTEM/rules-live/CHANNEL_CONCEPT_EN.txt',
            'START.md':'TOOLCHAIN/SYSTEM/rules-live/START.md','START_HERE_FA.md':'TOOLCHAIN/SYSTEM/rules-live/START_HERE_FA.md'}
  q=kit/n
  if not q.exists() and not q.is_symlink() and n in archived:q=kit/archived[n]
  if not q.is_file() or any(x.is_symlink() for x in [q,*q.parents] if x.is_relative_to(kit)):raise ValueError('Missing/unsafe reviewed source: '+n)
  if private(n) and not n.endswith('/.env.example'):raise ValueError('Private file in source: '+n)
  if n.endswith('/.env.example') and sha(q.read_bytes())!={'TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-content-audit-collector-v1.3.1/.env.example': '86144d701921c6c005c25302757f9884c664ab0b0832880da19cf998691e9d20', 'TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/.env.example': '71b5b36527cfc9bbd7884eb61d62824c1538b8512efb6d56592e434d32aca62d'}.get(n):raise ValueError('Changed placeholder credential template: '+n)
  b=q.read_bytes()
  if p.suffix=='.json':screen_json(json.loads(b),n)
  out[n]=b
 for p in kit.rglob('*'):
  rel=p.relative_to(kit);n=rel.as_posix()
  if any(x in SKIP for x in rel.parts) or n=='PACK_MANIFEST.json':continue
  if p.is_symlink():raise ValueError('Symlink in source: '+n)
  if p.is_file() and (rel.parts[0]=='TOOLCHAIN' or len(rel.parts)==1) and n not in out:raise ValueError('Unregistered source: '+n)
 registered_source_closure(out)
 for n in ['TOOLCHAIN/PROJECT.json','TOOLCHAIN/OFFLINE_AUTHORING.json','TOOLCHAIN/OWNER_STATE.jsonl']:
  if n in out:raise ValueError('Active project in clean source')
 return out

GENERATED={'TOOLCHAIN/BUILD_IDENTITY.json','TOOLCHAIN/REFERENCE_CLOSURE.json'}
METADATA=('DISTRIBUTION.json','TOOLCHAIN/SYSTEM/modules.json','TOOLCHAIN/SYSTEM/source-inventory.json','TOOLCHAIN/SYSTEM/package-membership.json','TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json')
def canonical_inputs(files):
 """Undo only exact maintenance projection metadata. Production is not a source tree."""
 files=dict(files)
 if 'TOOLCHAIN/BUILD_IDENTITY.json' in files:
  stamp=json.loads(files['TOOLCHAIN/BUILD_IDENTITY.json'])
  if stamp.get('profile')!='maintenance':raise ValueError('Canonical maintenance source required; never edit/repackage production as source')
  for n,text in stamp.get('canonical_metadata',{}).items():
   if n not in METADATA or not isinstance(text,str):raise ValueError('Invalid canonical projection metadata')
   raw=text.encode()
   if sha(raw)!=stamp.get('canonical_file_hashes',{}).get(n):raise ValueError('Canonical metadata integrity mismatch')
   if sha(files[n])==stamp.get('projected_metadata_sha256',{}).get(n):files[n]=raw
  # Generated package files are not newly authored canonical inputs.
  for n in sorted(GENERATED):files.pop(n,None)
  n='TOOLCHAIN/SYSTEM/source-inventory.json';files[n]=js([x for x in json.loads(files[n]) if x not in GENERATED])
  n='TOOLCHAIN/SYSTEM/package-membership.json';files[n]=js({k:v for k,v in json.loads(files[n]).items() if k not in GENERATED})
 return files

def canonical_hash(files):
 files=canonical_inputs(files)
 return sha(json.dumps({n:sha(b) for n,b in sorted(files.items()) if n not in {'TOOLCHAIN/BUILD_IDENTITY.json'}},sort_keys=True,separators=(',',':')).encode())

def project(files,profile):
 if profile not in {'production','maintenance'}:raise ValueError('Unknown package profile')
 files=canonical_inputs(files)
 from SYSTEM.runtime_pins import build_index,CATALOG,strict
 if strict(files[CATALOG])!=build_index(files,'canonical'):raise ValueError('Canonical runtime input pins are stale; review source changes before packaging')
 membership=json.loads(files['TOOLCHAIN/SYSTEM/package-membership.json'])
 missing=set(files)-set(membership)
 if missing:raise ValueError('Unclassified source files: '+', '.join(sorted(missing)))
 digest=canonical_hash(files)
 out={n:b for n,b in files.items() if profile=='maintenance' or membership[n]=='runtime'}
 if profile=='production':
  # Rendered runtime registry is projected at canonical packaging, never edited in delivered output.
  m=json.loads(out['TOOLCHAIN/SYSTEM/modules.json']);removed={t for r in m['files'] if (r['source'][3:] if r['source'].startswith('../') else 'TOOLCHAIN/'+r['source']) not in out for t in r['targets']}
  m['files']=[r for r in m['files'] if (r['source'][3:] if r['source'].startswith('../') else 'TOOLCHAIN/'+r['source']) in out];m['expected_targets']=[n for n in m['expected_targets'] if n not in removed];m['retired_exports']={};m['distribution_profile']=profile
  out['TOOLCHAIN/SYSTEM/modules.json']=js(m)
  w=json.loads(out['TOOLCHAIN/SYSTEM/config/shared/workflow.json'])
  for row in w.get('lesson_applications',[]):row.pop('maintenance_verification',None)
  from SYSTEM.runtime_pins import protected_paths
  pinned_inputs=protected_paths(files)
  # Historical lesson sources are provenance, not files production must open.
  for n,b in list(out.items()):
   # Never slim bytes covered by the ORIGINAL native recipe. Keep all explicit
   # runtime-profile package manifests exact, including legacy selected profiles.
   if n in pinned_inputs or '/runtime-profiles/' in n and n.endswith('/package.json'):continue
   if n.endswith(('.md','.txt','.jsonl')) and not '/vendor/' in n:
    text=b.decode('utf8')
    text=re.sub(r'(?:TOOLCHAIN/)?QUALITY/[A-Za-z0-9_./-]+','maintenance evidence (not a runtime file)',text)
    text=re.sub(r'(?:TOOLCHAIN/)?tests/[A-Za-z0-9_./-]+','maintenance test evidence (not a runtime file)',text)
    text=text.replace('maintenance-closeout.md','README.md').replace('tools/test-style.cjs','python run.py self-check')
    text=text.replace('Banner.previous.jpg','historical banner (maintenance only)').replace('NEXT_CHAT_PROMPT_FA.txt','README.md').replace('END.md','README.md').replace('CHANGE_REPORT_FA.md','README.md')
    out[n]=text.encode()
   if n.endswith('.js'):out[n]=re.sub(rb'(?m)^//# sourceMappingURL=.*(?:\n|$)',b'',out[n])
   if n.endswith('/package.json'):
    d=json.loads(out[n]);d.pop('types',None);d.pop('typings',None)
    def strip_types(x):
     if isinstance(x,dict):return {k:strip_types(v) for k,v in x.items() if k not in ('types','typings')}
     if isinstance(x,list):return [strip_types(v) for v in x]
     return x
    d=strip_types(d)
    d['scripts']={k:v for k,v in d.get('scripts',{}).items() if not any(x in k for x in ['test','lint','dev','build'])};out[n]=js(d)
  w['invariants']['unchanged_approved_config_sha256']={n:sha(out['TOOLCHAIN/'+n]) for n in w['invariants']['unchanged_approved_config_sha256']}
  out['TOOLCHAIN/SYSTEM/config/shared/workflow.json']=js(w)
  # Regenerate the committed workflow guide from the same producer after projection.
  import sys
  sys.path.insert(0,str(Path(__file__).parent/'scripts/python'))
  from kit import render_workflow
  out['TOOLCHAIN/SYSTEM/rules-live/workflow.md']=render_workflow(w).encode()
  release=json.loads(out['TOOLCHAIN/RELEASE.json']);release={k:release[k] for k in ['release','status','display_name','acceptance','scope','independent_acceptance'] if k in release};release['verification']='python run.py self-check';release['distribution_profile']=profile;out['TOOLCHAIN/RELEASE.json']=js(release)
  # Historical brand asset is not a current runtime identity requirement.
  brand=json.loads(out['TOOLCHAIN/SYSTEM/config/shared/BRAND_DIRECTION.json']);brand.get('brand_assets',{}).pop('Banner.previous.jpg',None);out['TOOLCHAIN/SYSTEM/config/shared/BRAND_DIRECTION.json']=js(brand)
  w['invariants']['unchanged_approved_config_sha256']['SYSTEM/config/shared/BRAND_DIRECTION.json']=sha(out['TOOLCHAIN/SYSTEM/config/shared/BRAND_DIRECTION.json']);out['TOOLCHAIN/SYSTEM/config/shared/workflow.json']=js(w)
  # A production membership table contains only its actual closure, not absent maintenance paths.
  out['TOOLCHAIN/SYSTEM/package-membership.json']=js({n:'runtime' for n in sorted(out)})
 else:
  m=json.loads(out['TOOLCHAIN/SYSTEM/modules.json']);m['distribution_profile']=profile;out['TOOLCHAIN/SYSTEM/modules.json']=js(m)
 from SYSTEM.runtime_pins import build_index,CATALOG
 out[CATALOG]=js(build_index(out,profile))
 identity={'schema':'ledger.canonical-build.v1','profile':profile,'release':json.loads(files['TOOLCHAIN/RELEASE.json'])['release'],'canonical_source_sha256':digest,'canonical_file_hashes':{n:sha(b) for n,b in files.items() if n in out},'scope':'Source lineage/integrity, not owner authentication or episode acceptance'}
 if profile=='maintenance':identity['canonical_metadata']={n:files[n].decode() for n in METADATA}
 out['TOOLCHAIN/BUILD_IDENTITY.json']=js(identity)
 d=json.loads(out['DISTRIBUTION.json']);d.update(package_profile=profile,canonical_source_sha256=digest,profile=profile.upper()+'_STYLE_BRIEF');out['DISTRIBUTION.json']=js(d)
 # refresh hashes of deliberately projected sources; canonical commitment remains separately recorded.
 m=json.loads(out['TOOLCHAIN/SYSTEM/modules.json'])
 for row in m['files']:row['release_sha256']=sha(out[row['source'][3:] if row['source'].startswith('../') else 'TOOLCHAIN/'+row['source']])
 out['TOOLCHAIN/SYSTEM/modules.json']=js(m)
 membership_out=json.loads(out['TOOLCHAIN/SYSTEM/package-membership.json'])
 for n in sorted(GENERATED):membership_out[n]='runtime'
 out['TOOLCHAIN/SYSTEM/package-membership.json']=js(membership_out)
 out['TOOLCHAIN/SYSTEM/source-inventory.json']=js(sorted(set(out)|GENERATED))
 if profile=='maintenance':
  identity['projected_metadata_sha256']={n:sha(out[n]) for n in METADATA}
  out['TOOLCHAIN/BUILD_IDENTITY.json']=js(identity)
 # Explicit typed reference index is generated and checked on the exact projected bytes.
 from SYSTEM.reference_closure import inspect
 closure=inspect(out);out['TOOLCHAIN/REFERENCE_CLOSURE.json']=js(closure)
 if closure['dangling']:raise ValueError('Production reference closure: '+str(closure['dangling'][:12]))
 return out,digest

def package(root,out,profile='maintenance'):
 root=Path(root).resolve();out=Path(out).resolve()
 if out.exists() or out.is_relative_to(root.parent):raise ValueError('New destination outside source required')
 files=inventory(root.parent);projected,digest=project(files,profile)
 manifest={'schema':'ledger.profile-package.v1','profile':profile,'release':json.loads(files['TOOLCHAIN/RELEASE.json'])['release'],'canonical_source_sha256':digest,'scope':'Integrity only; no execution/acceptance','files':{n:{'sha256':sha(b),'bytes':len(b)} for n,b in sorted(projected.items())}}
 projected['PACK_MANIFEST.json']=js(manifest);out.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(dir=out.parent,prefix='.profile-');os.close(fd)
 try:
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
   for n,b in sorted(projected.items()):
    i=zipfile.ZipInfo(n,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(i,b)
  from SYSTEM.distribution import verify
  verify(tmp)
  if inventory(root.parent)!=files:raise ValueError('Canonical source changed during packaging')
  os.link(tmp,out)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 if profile=='maintenance':
  channel=Path(os.environ.get('LEDGER_CHANNEL_DIR','/data/TimeLedger_CHANNEL'));channel.mkdir(parents=True,exist_ok=True);(channel/'LAST_MAINTENANCE_BUILD.json').write_bytes(js({'canonical_source_sha256':digest,'release':manifest['release']}))
 return {'status':'PASS','profile':profile,'file':str(out),'bytes':out.stat().st_size,'sha256':sha(out.read_bytes()),'canonical_source_sha256':digest,'reference_closure':json.loads(projected['TOOLCHAIN/REFERENCE_CLOSURE.json'])['status']}
