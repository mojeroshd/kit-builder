"""Unsigned hand-off only. Signing runs on the owner's separate computer.
This helper never writes trust anchors, approvals, module acceptance or a current head.
"""
import argparse,hashlib,json,os
from pathlib import Path
from artifact_security import canonical
H=lambda b:hashlib.sha256(b).hexdigest()
def write_new(path,data):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(canonical(data)+b'\n')
def bundle(payload,artifacts,output):
    return {'schema':'ledger.owner-request.v1','payload':payload,'artifacts':artifacts,'output_file':output,
            'warning':'UNSIGNED REQUEST ONLY. Verify purpose and bytes on your own computer; not an approval.'}
def artifact(path,label=None):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError('A nonsymlink artifact file is required')
    raw=p.read_bytes();return {'file':label or p.name,'sha256':H(raw),'bytes':len(raw)}
def state_draft(source,out):
    """First use only, owner-reconciled explicit baseline, not a historical reset."""
    x=json.loads(Path(source).read_text())
    if set(x)!={'cumulative_api_calls','basis','history_complete','records'}:raise ValueError('Explicit baseline, basis, history_complete and records required')
    calls=x['cumulative_api_calls']
    if type(calls)is not int or calls<0 or type(x['history_complete'])is not bool:raise ValueError('Nonnegative integer counter and explicit history status required')
    if not isinstance(x['basis'],str) or not x['basis'].strip() or not isinstance(x['records'],list):raise ValueError('Owner reconciliation basis and records required')
    if not x['history_complete'] and calls==0:raise ValueError('Unknown historical consumption must not silently become zero')
    folder=Path(out).resolve();tool=next((x for x in Path(__file__).resolve().parents if (x/'SYSTEM/front_build.py').is_file()),Path(__file__).resolve().parent)
    if folder.is_relative_to(tool):raise ValueError('State draft must be outside TOOLCHAIN')
    if folder.exists():raise ValueError('Use a fresh draft directory; never overwrite state')
    event={'seq':1,'previous_sha256':'0'*64,'kind':'migration','api_calls_delta':calls,'cumulative_api_calls':calls,'data':{'owner_reconciliation':x,'status':'UNSIGNED_OWNER_REVIEW_REQUIRED'}}
    folder.mkdir(parents=True);raw=canonical(event)+b'\n';(folder/'OWNER_STATE.jsonl').write_bytes(raw)
    payload={'schema':'ledger.owner-state-head.v1','head_sha256':H(canonical(event)),'events':1,'cumulative_api_calls':calls}
    request=bundle(payload,[artifact(folder/'OWNER_STATE.jsonl')],'OWNER_STATE_HEAD.json');request['first_use']=True
    write_new(folder/'REQUEST.json',request);return request

def state_request(path,previous_head):
    old=json.loads(Path(previous_head).read_text());prior=old['payload']
    if set(old)!={'payload','signature'} or prior.get('schema')!='ledger.owner-state-head.v1':raise ValueError('Previous signed head required')
    p=Path(path);raw=p.read_bytes();rows=[json.loads(line)for line in raw.splitlines()];previous='0'*64;total=0
    if p.is_symlink()or not rows:raise ValueError('Nonempty nonsymlink external state required')
    for index,d in enumerate(rows,1):
        if d.get('seq')!=index or d.get('previous_sha256')!=previous:raise ValueError('State chain reordered or truncated')
        delta=d.get('api_calls_delta');current=d.get('cumulative_api_calls')
        if type(delta)is not int or type(current)is not int or delta<0 or current!=total+delta:raise ValueError('Numeric budget mismatch')
        if d.get('kind')not in ('migration','episode','query','budget','decision','registry-reconciliation'):raise ValueError('Unknown state event')
        total=current;previous=H(canonical(d))
        if index==prior.get('events') and (previous!=prior.get('head_sha256')or total!=prior.get('cumulative_api_calls')):raise ValueError('State does not extend previous head')
    if type(prior.get('events'))is not int or not 0<prior['events']<=len(rows):raise ValueError('Truncated previous head')
    result=bundle({'schema':'ledger.owner-state-head.v1','head_sha256':previous,'events':len(rows),'cumulative_api_calls':total},[artifact(p)],'OWNER_STATE_HEAD.json');result['previous_head']=old;return result

def review_request(root,record,scope,media=None):
    from project_workflow import load_project,safe,private,snapshot
    root=Path(root).resolve();c=load_project(root)
    if scope not in {'preview-acceptance','final-acceptance','final-render-consent','publication-consent'}:raise ValueError('Unknown owner scope')
    p=safe(root,record)
    if private(record):raise ValueError('Private record is not review evidence')
    art=[artifact(p)];mh=None
    if media:
        m=safe(root,media)
        if m.suffix.lower()not in {'.mp4','.webm','.mov','.mkv'}:raise ValueError('Video bytes required')
        art.append(artifact(m));mh=art[-1]['sha256']
    if scope!='final-render-consent' and not mh:raise ValueError('Actual media required')
    snap=snapshot(root,c);identity=snap['sha256']
    # Snapshot is an explicit hash set, not a claim that a media review happened.
    payload={'schema':'ledger.owner-authorization.v1','run_key':c['run_key'],'scope':scope,'artifact_sha256':identity if scope=='final-render-consent' else mh,'record_sha256':art[0]['sha256'],'source_inventory_sha256':identity}
    req=bundle(payload,art,p.name+'.owner.json');req['source_snapshot']=snap
    return req

def module_request(manifest,module):
    d=json.loads(Path(manifest).read_text());entry=d['modules'][module]
    if module not in {'production','workflow','audioflow','research'}:raise ValueError('Unknown module')
    if H(canonical({'source_files':entry['source_files'],'runtime_files':entry['runtime_files']}))!=entry['sha256']:raise ValueError('Module commitment mismatch')
    expected={'schema':'ledger.module-acceptance.v1','scope':'production-module-acceptance','module':module,'module_sha256':entry['sha256']}
    q=bundle(expected,[artifact(manifest)],'accept-'+module+'-'+entry['sha256']+'.json');q['module_commitment']=entry;return q

def doctor():
    return {'mode':'MANUAL_SESSION_PORTABLE_CONTINUATION','cron_required':False,'signing':'OWNER_COMPUTER_ONLY','agent_can_sign':False,
    'release_acceptance':'NOT_GRANTED','trust_directory_present':Path('/etc/time-and-ledger').is_dir(),
    'isolation':'NOT_ATTESTED: root-owned files are not an agent boundary when the agent has sudo. Administrator-controlled restricted execution is separate from signing.',
    'next':'Use owner-console.html locally on your own computer. Never upload the private vault/password. Public key and signed proofs only return to the session.'}
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True);s.add_parser('doctor')
    q=s.add_parser('state-draft');q.add_argument('--source',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('request-state');q.add_argument('--state',required=True);q.add_argument('--previous-head',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('request-module');q.add_argument('--manifest',required=True);q.add_argument('--module',required=True);q.add_argument('--out',required=True)
    q=s.add_parser('request-review');q.add_argument('--project',required=True);q.add_argument('--record',required=True);q.add_argument('--scope',required=True);q.add_argument('--media');q.add_argument('--out',required=True)
    a=p.parse_args(argv)
    try:
        if a.cmd=='doctor':r=doctor()
        elif a.cmd=='state-draft':r=state_draft(a.source,a.out)
        elif a.cmd=='request-state':r=state_request(a.state,a.previous_head);write_new(a.out,r)
        elif a.cmd=='request-module':r=module_request(a.manifest,a.module);write_new(a.out,r)
        else:r=review_request(a.project,a.record,a.scope,a.media);write_new(a.out,r)
        print(json.dumps(r,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError)as e:print('BLOCKED: '+str(e));return 2
if __name__=='__main__':raise SystemExit(main())
