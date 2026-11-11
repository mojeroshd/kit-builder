"""Recover preserved ASR using only a verified private checkpoint and local work.

GH_TOKEN is supplied by the caller for private GitHub release reads. This tool
never calls an audio, speech, synthesis or other provider endpoint.
"""
import argparse, json, re, subprocess
from pathlib import Path
from audioflow.core import Blocked, file_sha, fingerprint, read_json
from audioflow import groq_acquisition as G, offline_asr_reconcile as R
from front_common import encode, project, safe


def _gh(*args):
    try:return subprocess.run(['gh',*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    except (OSError,subprocess.CalledProcessError) as exc:raise Blocked('Cannot verify private GitHub release') from exc


def _inventory(repo,tag,run_key,cache,attempt_end):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) or not re.fullmatch(r'[A-Za-z0-9_-]+',run_key) or tag!='project-'+run_key:raise Blocked('Invalid private repository or project release')
    if json.loads(_gh('api','repos/'+repo)).get('private') is not True:raise Blocked('Private repository required')
    release=json.loads(_gh('api','repos/'+repo+'/releases/tags/'+tag))
    if release.get('tag_name')!=tag or type(release.get('id')) is not int:raise Blocked('Project release identity mismatch')
    def listing():
        pages=json.loads(_gh('api','--paginate','--slurp','repos/'+repo+'/releases/'+str(release['id'])+'/assets?per_page=100'))
        assets=[a for page in pages for a in page if a.get('name','').startswith('CHECKPOINT_FRONT_'+run_key+'_') and a.get('name','').endswith('.zip') and R._time(a.get('created_at'))>R._time(attempt_end)]
        return sorted(assets,key=lambda a:a['id'])
    assets=listing();cache=Path(cache).resolve();cache.mkdir(parents=True,exist_ok=True)
    result=[]
    for a in assets:
        name=a['name'];digest=a.get('digest')
        if not re.fullmatch(r'[A-Za-z0-9_.-]+\.zip',name) or a.get('state')!='uploaded' or not isinstance(digest,str) or not re.fullmatch(r'sha256:[0-9a-f]{64}',digest):raise Blocked('Invalid checkpoint asset metadata')
        p=cache/name
        if not p.exists():_gh('release','download',tag,'--repo',repo,'--pattern',name,'--dir',str(cache))
        if p.is_symlink() or file_sha(p)!=digest[7:]:raise Blocked('Private release asset digest mismatch')
        result.append({'name':name,'created_at':a['created_at'],'digest':digest,'path':p})
    if listing()!=assets:raise Blocked('Private release changed during checkpoint inventory; recheck')
    return result


def run(root,plan_file,journal,reply_file,repo,cache,attempt_end):
    import front_audio,front_safety
    from v31_content_audio import audio_input_hashes
    from v31_gate_receipts import private_project,require_shot_receipt
    root=private_project(Path(root).resolve());c=project(root)
    grant=front_safety.require_consent(root)
    if grant['owner_message']!=Path(reply_file).read_text(encoding='utf-8').strip() or grant.get('quota_units')!=0:raise Blocked('Current scoped offline owner consent does not match')
    text=require_shot_receipt(root);prior=read_json(plan_file);plan=prior.get('plan')
    if prior.get('schema')!='timeledger.v31-content-audio-plan.v1' or prior.get('project_id')!=c['authorization_origin']['project_id'] or prior.get('run_key')!=c['run_key'] or prior.get('plan_sha256')!=fingerprint({k:v for k,v in plan.items() if k!='consent_sha256'}) or prior['plan_sha256']!=plan.get('consent_sha256') or prior.get('input_sha256')!=audio_input_hashes(root):raise Blocked('Original audio-plan witness differs from current inputs')
    if front_audio.auto_plan(root,plan['external_requests'][1]['maximum_requests'])!=plan:raise Blocked('Current plan differs from original attempt plan')
    from front_common import sha
    if prior.get('text_receipt_sha256')!=sha(encode(text)):raise Blocked('Text Lock receipt differs from original plan')
    master=safe(root,'FRONT/AUTO_AUDIO/narration_master.wav');work=safe(root,'FRONT/auto-work/audio-lock.json').parent
    audio_lock=read_json(work/'audio-lock.json')
    if file_sha(master)!=audio_lock.get('audio_sha256') or file_sha(safe(work,audio_lock['file']))!=audio_lock.get('audio_sha256'):raise Blocked('Frozen master audio mismatch')
    out=safe(root,'FRONT/AUTO_AUDIO/words.json',False)
    asr_plan=G.plan(master,plan['alignment'],plan['language'],fps=plan['fps'],frame_tolerance=plan['frame_tolerance'])
    assets=_inventory(repo,'project-'+c['run_key'],c['run_key'],cache,attempt_end)
    if front_safety.require_consent(root)!=grant or require_shot_receipt(root)!=text:raise Blocked('Consent or Text Lock changed')
    words=R.adopt(master=master,cfg=plan['alignment'],language=plan['language'],work=work,expected_master_sha256=audio_lock['audio_sha256'],expected_plan_sha256=asr_plan['consent_sha256'],journal=Path(journal),expected_journal_sha256=file_sha(journal),assets=assets,attempt_end=attempt_end,fps=plan['fps'],frame_tolerance=plan['frame_tolerance'],output=out)
    return {'status':'OFFLINE_ASR_RECONCILED','words_file':str(out),'word_count':len(words['words']),'provider_requests':0,'checkpoint_assets_verified':len(assets)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('project','plan-file','journal','reply-file','repo','cache','attempt-end'):p.add_argument('--'+arg,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.project,a.plan_file,a.journal,a.reply_file,a.repo,a.cache,a.attempt_end),indent=2))

if __name__=='__main__':main()
