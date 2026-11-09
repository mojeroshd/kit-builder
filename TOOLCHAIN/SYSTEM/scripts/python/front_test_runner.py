"""Run the declared active front-half suite; legacy render tests are not certified."""
from pathlib import Path
import argparse,ast,datetime,hashlib,json,os,re,shutil,subprocess,sys,tempfile,xml.etree.ElementTree as ET
from front_acceptance import ACCEPTED, RESEARCH_ROOT, RESEARCH_COUNT
ROOT=Path(__file__).resolve().parents[3]

def select_groups(registry, accepted, extended):
 """Fail closed on unclassified tests; no active IDs vanish from declared profiles."""
 groups={}; profiles={}; seen=set()
 for row in registry['tests']:
  status=row.get('status'); identity=row.get('id'); path=row.get('path')
  if not isinstance(identity,str) or not isinstance(path,str) or identity in seen or '.' not in identity: raise ValueError('Duplicate or invalid registry test ID')
  seen.add(identity)
  if not isinstance(row.get('reason'),str) or not row['reason'].strip(): raise ValueError('Registry test reason required: '+identity)
  if status=='legacy_quarantined': continue
  if status!='active': raise ValueError('Unknown registry test status: '+str(status))
  profile=row.get('profile')
  if profile not in ('default_acceptance','extended_active') or not isinstance(row.get('profile_reason'),str) or not row['profile_reason'].strip(): raise ValueError('Active test profile and reason required: '+identity)
  if path in profiles and profiles[path]!=profile: raise ValueError('Suite mixes active profiles: '+path)
  profiles[path]=profile;groups.setdefault(path,[]).append(identity.split('.',1)[1])
 default={path for path,profile in profiles.items() if profile=='default_acceptance'}
 if default!=set(accepted): raise ValueError('Default profile and accepted suite registry differ')
 for path,(count,digest) in accepted.items():
  names=groups[path]
  if len(names)!=count or hashlib.sha256('\n'.join(names).encode()).hexdigest()!=digest: raise ValueError('Accepted tests changed: '+path)
 return groups if extended else {path:names for path,names in groups.items() if profiles[path]=='default_acceptance'}

def validate_suite_source_registry(registry, root):
 """Detect unregistered test methods in top-level unittest source files."""
 rows=registry['tests'];recorded={row['id'] for row in rows}
 for source in sorted((root/'tests').glob('test_*.py')):
  tree=ast.parse(source.read_text(encoding='utf-8'),filename=str(source))
  for cls in (node for node in tree.body if isinstance(node,ast.ClassDef)):
   for method in (node for node in cls.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name.startswith('test_')):
    identity=source.stem+'.'+cls.name+'.'+method.name
    if identity not in recorded: raise ValueError('Unregistered test method: '+identity)

def main(argv=None):
 ap=argparse.ArgumentParser();ap.add_argument('--out');ap.add_argument('--extended','--legacy',dest='extended',action='store_true',help='Run every active default and extended test; quarantined historical IDs remain excluded (--legacy is an alias)');a=ap.parse_args(argv)
 registry_path=ROOT/'SYSTEM/config/shared/front-test-boundary.json'; registry_raw=registry_path.read_bytes();registry=json.loads(registry_raw)
 if registry['research_pytest_root']!=RESEARCH_ROOT: raise ValueError('Research suite registry differs from pinned baseline')
 groups=select_groups(registry,ACCEPTED,a.extended)
 validate_suite_source_registry(registry,ROOT)
 # Assemble SQL/config assets exactly as shipped, not ad-hoc copies into sources.
 sys.path.insert(0,str(ROOT))
 from front_research import setup as verify_phase1_setup
 verify_phase1_setup()
 from SYSTEM.front_build import build_research
 build_research(ROOT)
 reports=[]
 with tempfile.TemporaryDirectory() as td:
  guard=Path(td)
  # No network, models, TTS, render or installs in test children. LOCAL audio decode
  # and source-only build operations required by existing front-half tests remain.
  (guard/'sitecustomize.py').write_text("import socket\ndef denied(*a,**k): raise RuntimeError('Active front-half tests forbid network')\nsocket.socket.connect=denied\nsocket.socket.connect_ex=denied\nsocket.create_connection=denied\nsocket.getaddrinfo=denied\n")
  deps=ROOT.parent/'test-deps'
  env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ('API_KEY','ACCESS_TOKEN','YOUTUBE_COOKIE','YOUTUBE_PO_TOKEN','YOUTUBE_VISITOR_DATA'))}
  paths=[str(guard),str(deps),str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'SYSTEM/scripts/python/production'),str(ROOT/'.front-work/AI1_Research_Agent/TOOLS/youtube-outlier-research-v1.10.1/src')]
  env['PYTHONPATH']=os.pathsep.join(paths);env['PYTHONDONTWRITEBYTECODE']='1'
  launcher="import sys,unittest;from pathlib import Path;import importlib;sys.path.insert(0,str(Path(sys.argv[1]).parent));m=importlib.import_module(Path(sys.argv[1]).stem);s=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n,m) for n in sys.argv[2:]);r=unittest.TextTestRunner(verbosity=2).run(s);sys.exit(not r.wasSuccessful())"
  for path,names in groups.items():
   r=subprocess.run([sys.executable,'-B','-c',launcher,str(ROOT/path),*names],cwd=ROOT,env=env,capture_output=True,text=True)
   text=r.stdout+'\n'+r.stderr
   count=re.search(r'Ran (\d+) tests?',text);f=re.search(r'failures=(\d+)',text);e=re.search(r'errors=(\d+)',text);s=re.search(r'skipped=(\d+)',text)
   observed=int(count[1]) if count else 0;skips=int(s[1]) if s else 0
   complete=observed==len(names) and skips==0
   reports.append({'suite':path,'ran':observed,'failures':int(f[1]) if f else 0,'errors':int(e[1]) if e else int(bool(r.returncode) and not f),'skipped':skips,'successful':r.returncode==0 and bool(count) and complete,'returncode':r.returncode,'details':text})
  xml=guard/'research.xml'
  # Research tests require the real tool layout: schemas/config/pyproject beside
  # src and tests. Never patch asset lookup in the actual research runtime.
  research=guard/'research-tool'
  shutil.copytree(ROOT/'.front-work/AI1_Research_Agent/TOOLS/youtube-outlier-research-v1.10.1',research)
  shutil.copytree(ROOT/registry['research_pytest_root'],research/'tests',dirs_exist_ok=True)
  research_env={**env,'PYTHONPATH':os.pathsep.join([str(research/'src'),env['PYTHONPATH']])}
  r=subprocess.run([sys.executable,'-B','-m','pytest','-q',str(research/'tests'),'--junitxml='+str(xml)],cwd=research,env=research_env,capture_output=True,text=True)
  stats={'ran':0,'failures':0,'errors':0,'skipped':0}
  if xml.exists():
   doc=ET.parse(xml).getroot()
   for row in doc.iter('testsuite'):
    for field,key in [('ran','tests'),('failures','failures'),('errors','errors'),('skipped','skipped')]:stats[field]+=int(row.get(key,0))
  elif r.returncode:stats['errors']=1
  reports.append({'suite':registry['research_pytest_root'],**stats,'successful':r.returncode==0 and stats['ran']>0 and (stats['ran']==RESEARCH_COUNT and stats['skipped']==0),'returncode':r.returncode,'details':r.stdout+'\n'+r.stderr})
  handoff_result=None
  if not a.extended:
   h=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/acceptance_rebuild.py')],cwd=ROOT,env=env,capture_output=True,text=True)
   try:handoff_result=json.loads(h.stdout) if h.returncode==0 else {'status':'FAIL','details':h.stdout+'\n'+h.stderr}
   except json.JSONDecodeError:handoff_result={'status':'FAIL','details':'Rebuild returned invalid JSON'}
   if h.returncode:handoff_result['status']='FAIL'
 report={'scope':'Extended active suites (includes default; excludes quarantine)' if a.extended else 'Owner-approved Phase 1 default acceptance','suite_boundary':'SYSTEM/config/shared/front-test-boundary.json','registry_sha256':hashlib.sha256(registry_raw).hexdigest(),'selected_registry_tests':sum(map(len,groups.values())),'selected_research_tests':RESEARCH_COUNT,'selection_changes_after_failures':False,'reports':reports,'legacy_quarantined':sum(x['status']=='legacy_quarantined' for x in registry['tests']),'handoff':handoff_result}
 for k in ('ran','failures','errors','skipped'):report[k]=sum(x[k] for x in reports)
 report['successful']=all(x['successful'] for x in reports) and (a.extended or (len(reports)==len(ACCEPTED)+1 and handoff_result.get('status')=='PASS'))
 target=Path(a.out) if a.out else ROOT/'.build/front-test-results'/ (datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
 target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({**{k:report[k] for k in ('scope','selected_registry_tests','selected_research_tests','ran','failures','errors','skipped','successful')},'suites':len(reports),'suites_passed':sum(x['successful'] for x in reports),'handoff':handoff_result,'report':str(target)}))
 return int(not report['successful'])
