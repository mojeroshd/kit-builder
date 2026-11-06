"""Reconstruct v3 word output for an already confirmed historical alignment.

Offline only: original evidence and the real listening record remain unchanged.
The replay must match every old alignment field before adding the output to state.
"""
from pathlib import Path
from front_common import load, safe, sha, require
import workflow_state as W
from audioflow import owner_audio as O, tolerant as TOL, v3_words
from audioflow.core import atomic_json


def recover(root):
    root=Path(root).resolve()
    state=W.read(root); check=W.verify(root)
    require(check.get('consistent') and state['state']=='TIMING_ACCEPTED', 'Existing accepted timing required')
    report_path=safe(root,'audio/ALIGNMENT_REPORT.json'); report=load(report_path)
    require('in_audio_words' not in report and report.get('status') in ('PASS','PASS_WITH_WARNINGS'), 'Only a previously passing pre-output alignment can be recovered')
    receipt=load(safe(root,'audio/AUDIO_INTAKE_RECEIPT.json')); master=safe(root,'audio/owner/narration_master.wav'); source=safe(root,'audio/owner/words.json')
    host=state['extra'].get('host','04_REMOTION_EPISODE'); host_words=safe(root,host+'/src/data/words.json')
    require(sha(master.read_bytes())==receipt['master']['sha256']==report.get('master_sha256'), 'Master binding mismatch')
    require(sha(source.read_bytes())==receipt['files_sha256']['words.json']==sha(host_words.read_bytes()), 'Word evidence binding mismatch')
    exports=load(safe(root,'AUDIO_HANDOFF/NARRATION_EXPORT.json'))
    duration=receipt['master']['duration_seconds']; fps=state['extra'].get('fps',30)
    cfg=root/host/'audio.project.json'; cues=load(cfg).get('cues',[]) if cfg.is_file() else []
    owner_shots=None if receipt.get('origin')=='kit_synthesis' else load(safe(root,'audio/owner/timing.json'))['shots']
    policy={k:report['thresholds'][k] for k in TOL.DEFAULTS if k in report['thresholds']}
    replay=v3_words.align(exports['shots'],load(source)['words'],duration,fps,W.aliases(root),policy,cues,owner_shots)
    for key,value in replay.items():
        if key not in ('in_audio_words','audio_duration_seconds'):
            require(report.get(key)==value, 'Historical alignment replay mismatch: '+key)
    timing=load(safe(root,host+'/src/data/timing.json'))
    require(report['shots']==timing['spans'], 'Historical alignment and accepted timing differ')
    record=load(safe(root,host+'/out/owner-listening/RECORD.json'))
    require(record.get('status')=='CONFIRMED' and record.get('audio_sha256')==receipt['master']['sha256'], 'Actual owner listening confirmation required')
    cps=load(safe(root,host+'/'+record['checkpoints']['file']))
    fields=('id','time','shot_id','text','reasons')
    require([{k:q.get(k) for k in fields} for q in report['checkpoints']]==[{k:q.get(k) for k in fields} for q in cps['checkpoints']], 'Historical checkpoint mismatch')
    target=safe(root,'audio/ALIGNMENT_V3.json',False);require(not target.exists(),'V3 recovery output already exists; no overwrite')
    output={**report,'in_audio_words':replay['in_audio_words'],'audio_duration_seconds':duration,
            'reconstruction':{'original_alignment_sha256':sha(report_path.read_bytes()),'source_words_sha256':sha(source.read_bytes()),'method':'offline deterministic replay; original report and owner record unchanged'}}
    atomic_json(target,output,replace=False)
    W.transition(root,'TIMING_ACCEPTED','audio recover-v3-alignment',list(state['evidence'])+['audio/ALIGNMENT_V3.json'])
    return {'status':'PASS','words':len(output['in_audio_words']),'excluded':output['excluded_after_audio'],'coverage_percent':report['coverage_percent'],'alignment_output_sha256':sha(target.read_bytes())}
