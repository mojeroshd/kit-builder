"""Read-only pre-opening inventory; no render, install, reservation or receipt creation."""
from pathlib import Path
import argparse,json
from current_consent import read
from scene_compiler import local
from review_workflow import SCOPES,H

def inspect(project):
 project=Path(project).resolve();c=read(project/'PROJECT.json');host=local(project,c['host']);brief=read(project/'CHANNEL_BRIEF.json');rows=[]
 def check(id,producer,fn):
  try:value=fn();rows.append({'id':id,'state':'SATISFIED','producer':producer,'facts':value})
  except Exception as e:rows.append({'id':id,'state':'BLOCKED','producer':producer,'error':str(e)})
 from owner_master_binding import validate
 check('master-contract','render-host plan/finalize',lambda:validate(host,decode=True))
 def compile_check():
  from scene_compiler import compile_spec
  m=read(host/'src/data/scene-compile.manifest.json');r=compile_spec(host,host/'src/data/scene-spec.bound.json',host/'src/data/words.json',write=False,runtime_contract=m.get('runtime_contract')=='owner-master@1')
  if r['status']!='PASS' or r.get('manifest_sha256')!=H((host/'src/data/scene-compile.manifest.json').read_bytes()):raise ValueError('Compiled input/output proof stale: '+str(r['errors']))
  return {'shots':r['generated_shots'],'manifest':r['manifest_sha256']}
 check('compiled-host','scene compile --finalize-runtime',compile_check)
 for name in ['script_source_review','engineering_preflight','narration_content_review','runtime_policy_check','risky_visual_review']:
  def receipt(name=name):
   ref=brief.get('evidence',{}).get(name)
   if not ref:raise ValueError('Missing genuine review result')
   p=local(project,ref['file']);d=read(p)
   if H(p.read_bytes())!=ref['sha256'] or d.get('result')!='PASS':raise ValueError('Failed/stale receipt')
   from review_domain import check_receipt
   check_receipt(project,c,d);return {'scope':d['scope'],'sha256':ref['sha256']}
  check(name,'review engineering' if name=='engineering_preflight' else 'review packet / review record --mode owner-attested',receipt)
 def runtime():
  from locked_setup import verify_host
  verify_host(host);return 'EXACT_VERIFIED_NO_INSTALL'
 check('runtime','setup --project PROJECT --verify; --fetch only with explicit owner consent',runtime)
 from routine_consent import verify
 check('routine','routine-consent record/rebind then adopt',lambda:{'record_id':verify(project,'opening-sample',require_adoption=True)['record_id']})
 for rel in ['out/.render.lock','out/guarded-diagnostic.mp4']:
  if (host/rel).exists():rows.append({'id':rel,'state':'BLOCKED','producer':'Inspect retained attempt; no automatic repeat','error':'Existing lock/sample retained'})
 return {'schema':'ledger.resume-doctor.v1','project':str(project),'rows':rows,'ready':all(x['state']=='SATISFIED' for x in rows),'writes':0,'future':['Actual opening review and separately authorized candidate remain future outputs, not current opening grants']}
def main(argv=None):
 p=argparse.ArgumentParser();p.add_argument('op',choices=['doctor']);p.add_argument('project');p.add_argument('--json',action='store_true');a=p.parse_args(argv);d=inspect(a.project);print(json.dumps(d,indent=2));return 0 if d['ready'] else 2
