"""Read owner-held append-only JSONL state; detached signed head prevents silent reset.
The OS/launcher must deny agents write access to state, trust anchor and checkpoints.
Appending is an owner/broker operation; this module never mints owner records.
"""
import hashlib,json,os
from pathlib import Path
from artifact_security import canonical,authorize_owner as verify_owner,current_state_head

def validate(path,checkpoint,toolchain=None):
    from manual_chat import mode,MODE,load_session
    if mode()==MODE:
        selected,_=load_session()
        if selected.get('schema')=='ledger.manual-observation-session.v1':
            from scoped_requests import session_state
            if Path(path).resolve()!=Path(selected['state_file']).resolve() or Path(checkpoint).resolve()!=Path(selected['state_head_file']).resolve():raise ValueError('Observation state paths differ from selected session')
            return session_state(selected)
    original=Path(path);p=original.resolve()
    if original.is_symlink() or not p.is_file() or (toolchain and p.is_relative_to(Path(toolchain).resolve())):raise ValueError('Owner state must be external and nonsymlink')
    previous='0'*64;total=0;events=[]
    for index,line in enumerate(p.read_bytes().splitlines(),1):
        d=json.loads(line)
        if d.get('seq')!=index or d.get('previous_sha256')!=previous:raise ValueError('State chain reordered or truncated')
        delta=d.get('api_calls_delta');current=d.get('cumulative_api_calls')
        if type(delta) is not int or type(current) is not int or delta<0 or current!=total+delta:raise ValueError('Numeric cumulative API budget ledger mismatch/reset')
        if d.get('kind') not in ('migration','episode','query','budget','decision','registry-reconciliation'):raise ValueError('Unknown state event')
        total=current;previous=hashlib.sha256(canonical(d)).hexdigest();events.append(d)
    if not events:raise ValueError('Empty owner state')
    raw_head=Path(checkpoint).read_bytes()
    if hashlib.sha256(raw_head).digest()!=hashlib.sha256(current_state_head()).digest():raise ValueError('Supplied state head is stale or not the owner-provisioned current checkpoint')
    proof=json.loads(raw_head)
    expected={'schema':'ledger.owner-state-head.v1','head_sha256':previous,'events':len(events),'cumulative_api_calls':total}
    verify_owner(proof,expected,p.parent,current_consent_mode='evidence')
    return {**expected,'file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'events_data':events}

def session_state():
    name=os.environ.get('LEDGER_OWNER_STATE');head=os.environ.get('LEDGER_OWNER_STATE_HEAD')
    if not name or not head:raise ValueError('Pass owner-held state and signed head to every research session; no export-local fallback')
    here=Path(__file__).resolve()
    canonical_root=next((p for p in here.parents if (p/'SYSTEM/front_build.py').is_file()),here.parent)
    return validate(name,head,canonical_root)

def registry_row(run_key,decision,brief_sha256,decision_sha256,project_root=None):
    # Validate the LATEST external state/head first. A historical artifact reference
    # is never a replacement for current authorization or cumulative-budget checks.
    if decision.get('current_project_reference') is not None:
        if project_root is None:raise ValueError('Explicit fresh project root required; no environment/session fallback')
        from current_consent import registry
        return registry(project_root,run_key,decision,brief_sha256,decision_sha256)
    state=session_state()
    if state.get('schema')=='ledger.observation-head.v1':
        from scoped_requests import reference_state
        from manual_chat import load_session
        selected,_=load_session();ref=decision.get('observation_reference')
        if run_key!=selected['run_key']:raise ValueError('Research registry observation belongs to another run/project')
        if decision.get('cumulative_api_calls') is not None or decision.get('cumulative_budget_reference') is not None or not isinstance(ref,dict):raise ValueError('Observation scope must not masquerade as historical cumulative accounting')
        reference_state(selected,ref)
        return {'schema':'ledger.registry-row.observation.v1','run_key':run_key,'decision':decision['decision'],'brief_sha256':brief_sha256,'decision_sha256':decision_sha256,'observation_reference':ref,'historical_usage':'UNKNOWN','reconciliation':'OWNER_APPEND_REQUIRED','publication':'UNKNOWN'}
    if decision.get('observation_reference') is not None:raise ValueError('Observation reference requires an observation session; no legacy fallback')
    reference=decision.get('cumulative_budget_reference')
    selection_calls=decision.get('cumulative_api_calls')
    if type(selection_calls) is not int or selection_calls < 0:
        raise ValueError('Decision budget must be a nonnegative integer')
    if reference==state['head_sha256']:
        referenced_calls=state['cumulative_api_calls']
    else:
        # validate() has checked this complete append-only chain and its current
        # checkpoint. Match exact committed prefix bytes, never a count/label alone.
        matching=[event for event in state['events_data']
                  if hashlib.sha256(canonical(event)).hexdigest()==reference]
        if len(matching)!=1:
            raise ValueError('Decision state head is not a committed prefix of current state')
        referenced_calls=matching[0]['cumulative_api_calls']
    if selection_calls!=referenced_calls:
        raise ValueError('Decision budget differs from its committed selection state')
    return {'schema':'ledger.registry-row.v1','run_key':run_key,'decision':decision['decision'],'brief_sha256':brief_sha256,'decision_sha256':decision_sha256,'state_head_sha256':reference,'cumulative_api_calls':referenced_calls,'reconciliation':'OWNER_APPEND_REQUIRED','publication':'UNKNOWN'}

def migrate(destination):
    """Historical bootstrap is intentionally unavailable in a clean content base."""
    raise ValueError('Historical migration disabled in clean base; restore the existing authoritative external ledger and head. Never bootstrap or reset ongoing accounting.')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('command',choices=['migrate','check']);p.add_argument('path');p.add_argument('--checkpoint')
    a=p.parse_args();print(json.dumps(migrate(a.path) if a.command=='migrate' else validate(a.path,a.checkpoint),indent=2))
