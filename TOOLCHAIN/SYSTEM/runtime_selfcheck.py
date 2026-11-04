"""Small production self-check, no external fixture, install, service, episode or render."""
from pathlib import Path
import json,tempfile,subprocess,sys,hashlib

def run(root):
 from SYSTEM import manager
 root=Path(root);checks={};errors=[]
 try:
  out=manager.render(root);checks['registry']='PASS'
  if (root/'BUILD_IDENTITY.json').is_file():
   identity=json.loads((root/'BUILD_IDENTITY.json').read_text());checks['canonical_source_sha256']=identity['canonical_source_sha256']
  from SYSTEM.profiles import inventory
  files=inventory(root.parent)
  if (root/'BUILD_IDENTITY.json').is_file():
   manifest_path=root.parent/'PACK_MANIFEST.json'
   if not manifest_path.is_file():raise ValueError('Packaged build identity requires package manifest')
   manifest=json.loads(manifest_path.read_text());entries=manifest['files']
   if set(entries)!=set(files):raise ValueError('Package manifest coverage mismatch')
   for n,b in files.items():
    if entries[n]['sha256']!=hashlib.sha256(b).hexdigest() or entries[n]['bytes']!=len(b):raise ValueError('Package manifest mismatch: '+n)
   checks['package_manifest']='PASS'
  else:checks['package_manifest']='CANONICAL_SOURCE_INVENTORY_NOT_YET_PACKAGED'
  from SYSTEM.reference_closure import inspect
  closure=inspect(files);checks['reference_closure']=closure['status']
  if closure['dangling']:errors.extend(closure['dangling'])
  from SYSTEM.runtime_pins import verify as verify_runtime_pins
  checks['pinned_recipe_inputs']=verify_runtime_pins(root,files)
  sys.path.insert(0,str(root/'SYSTEM/scripts/python'))
  from audioflow import tolerant
  a=tolerant.align([{'shot_id':'tiny','narration':'alpha beta gamma'}],[{'word':w,'start':i*.3,'end':i*.3+.2} for i,w in enumerate(['alpha','beta','gamma'])],3,30)
  assert a['coverage_percent']==100 and a['shots'][0]['start_frame']==0 and a['shots'][0]['end_frame']==90
  checks['timing_adapter']='PASS'
  with tempfile.TemporaryDirectory(prefix='ledger-selfcheck-') as td:
   host=Path(td);(host/'src/scenes').mkdir(parents=True)
   for n,b in out.items():
    if n.startswith('AI2_Pipeline_Agent/tools/') or n.startswith('AI2_Pipeline_Agent/profiles/authored-svg/'):
     q=host/n.split('/',1)[1];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
   (host/'src/scenes/Visual.tsx').write_bytes(out['AI2_Pipeline_Agent/profiles/authored-svg/Visual.motion.tsx'])
   scene='import {Motion,Reveal} from "./Visual"; export const Tiny=()=> <svg width="1920" height="1080" viewBox="0 0 1920 1080"><Reveal at={0}><Motion start={0} frames={14} kind="translate" from={24} to={0} entity="tiny" action="arrive" easing="doc_calm_entrance"><circle cx={960} cy={540} r={20}/></Motion></Reveal></svg>;'
   (host/'src/scenes/Tiny.tsx').write_text(scene)
   payload={'files':['src/scenes/Tiny.tsx'],'scene_files':['src/scenes/Tiny.tsx'],'covered':['src/scenes/Tiny.tsx','src/scenes/Visual.tsx']}
   def scan():
    p=subprocess.run(['node',str(host/'tools/svg-structure-scan.cjs'),str(host)],input=json.dumps(payload),text=True,capture_output=True);return p,json.loads(p.stdout)
   p,d=scan();assert p.returncode==0,d
   checks['scanner_positive']='PASS'
   (host/'src/scenes/Tiny.tsx').write_text(scene.replace('doc_calm_entrance','arbitrary_bounce'))
   p,d=scan();assert p.returncode!=0 and d['errors'];checks['scanner_negative']='PASS'
   compiler=root/'SYSTEM/scripts/python'/('scene_'+'compiler.py')
   if compiler.is_file():
    import scene_compiler
    checks['scene_compiler']=scene_compiler.selfcheck(root)
   else:checks['scene_compiler']='PENDING_PART3'
 except (ValueError,OSError,AssertionError,KeyError,ImportError,TypeError) as e:errors.append(str(e))
 return {'status':'PASS' if not errors and checks.get('scene_compiler')=='PASS' else 'PARTIAL' if not errors else 'FAIL','checks':checks,'errors':errors,'episode_or_render':False,'full_suite':'maintenance only'}
def main(root):
 r=run(root);print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if r['status']=='PASS' else 1
