"""Optional retained-emission CTC diagnostic adapter (stdlib, no model loader).

This deliberately cannot enter workflow.run/asr-cache/latest/host installation.
Emission acquisition is a separate consented operation, not implemented here.
"""
from __future__ import annotations
import difflib
import math
import unicodedata
from pathlib import Path
from .core import (Blocked, atomic_json, file_sha, fingerprint, finite, local,
                   no_embedded_secrets, pcm_wav_info, read_json)

FILES = ('master_file','excerpt_file','source_file','transcript_file','observations_file')
BOUNDARIES = {'complete','incomplete','unknown'}


def _positive_int(value):
    return isinstance(value,int) and not isinstance(value,bool) and value>0


def _target(text, transform, separator):
    if transform=='identity_words':
        words=text.split()
    elif transform=='upper_sentence_periods':
        # Explicit transform, not a language/model default. No aliases or numbers rewritten.
        words=unicodedata.normalize('NFKC',text).upper().replace('.','').split()
        if any(any(ch.isdigit() for ch in word) for word in words):
            raise Blocked('Period-removal CTC transform does not support numeric text; choose an explicit suitable vocabulary/transform')
    else: raise Blocked('Explicit supported CTC transcript transform required')
    if not words: raise Blocked('Nonempty CTC transcript required')
    return words,separator.join(words)


def _prepare(request_path):
    original=Path(request_path)
    if original.is_symlink():raise Blocked('CTC request must not be a symlink')
    path=original.resolve(); cfg=read_json(path); no_embedded_secrets(cfg)
    if not isinstance(cfg,dict) or cfg.get('schema_version')!='audioflow.ctc-request.v1':
        raise Blocked('Unknown CTC diagnostic request schema')
    root=path.parent
    paths={k:local(root,cfg.get(k)) for k in FILES}
    hashes={k:file_sha(p) for k,p in paths.items()}
    if not finite(cfg.get('master_offset_s')) or cfg['master_offset_s']<0:
        raise Blocked('Explicit nonnegative decoded-master offset required')
    if not finite(cfg.get('maximum_excerpt_seconds')) or cfg['maximum_excerpt_seconds']<=0:
        raise Blocked('Explicit bounded excerpt limit required')
    if any(cfg.get('boundaries',{}).get(k) not in BOUNDARIES for k in ['start','end']):
        raise Blocked('Declare each cut edge complete/incomplete/unknown; never assume full edge words')
    if any(not _positive_int(cfg.get(k)) for k in ['maximum_frames','maximum_target_tokens']):
        raise Blocked('Explicit finite frame/token resource limits required')
    info=pcm_wav_info(paths['excerpt_file'])
    obs=read_json(paths['observations_file']); no_embedded_secrets(obs)
    if not isinstance(obs,dict) or obs.get('schema_version')!='audioflow.ctc-observations.v1':
        raise Blocked('Retained CTC observations and acquisition provenance are required')
    if obs.get('master_sha256')!=hashes['master_file'] or obs.get('excerpt_sha256')!=hashes['excerpt_file']:
        raise Blocked('Retained emissions belong to different audio; no rebinding')
    if not isinstance(obs.get('provenance'),dict) or not obs['provenance'] or not isinstance(obs.get('model_identity'),dict) or not obs['model_identity']:
        raise Blocked('Retain actual acquisition/model identity claims; hashes do not authenticate their origin')
    rate=obs.get('sample_rate_hz');samples=obs.get('input_samples');stride=obs.get('stride_samples');rf=obs.get('receptive_field_samples')
    if not all(_positive_int(x) for x in [rate,samples,stride,rf]) or samples<rf:
        raise Blocked('Valid acoustic lattice geometry required')
    if (info['sample_rate']!=rate or info['channels']!=1 or
        abs(info['duration_seconds']-samples/rate)>1e-10 or
        info['duration_seconds']>cfg['maximum_excerpt_seconds']):
        raise Blocked('Observed input lattice differs from the complete mono analytical WAV or scope limit')
    if not finite(obs.get('decoded_master_duration_s')) or obs['decoded_master_duration_s']<=0 or cfg['master_offset_s']+samples/rate>obs['decoded_master_duration_s']:
        raise Blocked('Excerpt clock is outside the recorded decoded-master duration; no interval repair')
    if obs.get('master_offset_s')!=cfg['master_offset_s']:
        raise Blocked('Decoded-master offset differs from retained observation provenance')
    labels=obs.get('labels');blank=obs.get('blank_id');separator=obs.get('word_separator')
    if not isinstance(labels,list) or not labels or any(not isinstance(x,str) or len(x)!=1 for x in labels) or len(set(labels))!=len(labels):
        raise Blocked('Explicit unique single-character CTC labels required')
    if not isinstance(blank,int) or isinstance(blank,bool) or not 0<=blank<len(labels) or separator not in labels or labels[blank]==separator:
        raise Blocked('Explicit distinct blank and word-separator labels required')
    if not _positive_int(cfg['maximum_frames']) or not _positive_int(cfg['maximum_target_tokens']): raise Blocked('Invalid resource limits')
    probs=obs.get('log_probs')
    if not isinstance(probs,list) or len(probs)!=(samples-rf)//stride+1 or not 1<=len(probs)<=cfg['maximum_frames']:
        raise Blocked('Emission count differs from acoustic lattice or explicit resource limit')
    for row in probs:
        if not isinstance(row,list) or len(row)!=len(labels) or any(not finite(v) or v>0 for v in row):
            raise Blocked('Finite nonpositive CTC log probabilities required; no floor or repair')
        if abs(sum(math.exp(v) for v in row)-1)>1e-4:
            raise Blocked('CTC rows must already be log-softmax probabilities; no silent score conversion')
    text=paths['transcript_file'].read_text(encoding='utf-8')
    words, target=_target(text,cfg.get('transcript_transform'),separator)
    try:ids=[labels.index(ch) for ch in target]
    except ValueError:raise Blocked('Target character is unsupported by the retained model vocabulary') from None
    if blank in ids or not 1<=len(ids)<=cfg['maximum_target_tokens']:
        raise Blocked('Invalid/oversized exact CTC target')
    if len(probs)<len(ids)+sum(a==b for a,b in zip(ids,ids[1:])):
        raise Blocked('Insufficient acoustic frames for this exact target; no invented frames')
    output=local(root,cfg.get('output_directory'))
    if output==root or any(p.is_relative_to(output) for p in [path,*paths.values()]):
        raise Blocked('Diagnostic output must not contain request/source/observations')
    if any(paths[k].stat().st_size==0 for k in FILES):raise Blocked('Empty diagnostic binding')
    # Bound file identity before and after parsing; no in-place observation upgrade.
    if hashes!={k:file_sha(p) for k,p in paths.items()}:raise Blocked('Input changed while preparing diagnostic')
    plan={'schema_version':'audioflow.ctc-plan.v1','adapter':'retained_emission_ctc_v1',
          'request_sha256':file_sha(path),'file_sha256':hashes,
          'adapter_source_sha256':file_sha(Path(__file__)),
          'shared_core_source_sha256':file_sha(Path(__file__).with_name('core.py')),
          'transcript_sha256':hashes['transcript_file'],'model_identity_claim':obs['model_identity'],
          'acquisition_provenance_claim':obs['provenance'],'decoded_master_duration_claim_s':obs['decoded_master_duration_s'],
          'acoustic_frames':len(probs),'target_tokens':len(ids),'duration_s':samples/rate,
          'master_offset_s':cfg['master_offset_s'],'boundaries':cfg['boundaries'],
          'external_requests':[],'acoustic_inference_passes':0,'ctc_backend':'stdlib_log_viterbi_v1',
          'automatic_retry':False,'host_installation_supported':False,
          'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}
    plan['consent_sha256']=fingerprint(plan)
    return cfg,obs,words,ids,paths,output,plan


def make_ctc_plan(request_path):
    """Read-only, no inference, provider calls, installation or output writes."""
    return _prepare(request_path)[-1]


def viterbi(log_probs, target, blank):
    """Exact CTC trellis; returns a raw forced path, NOT speech verification."""
    extended=[blank]
    for token in target:extended.extend([token,blank])
    count=len(extended); previous=[-math.inf]*count
    previous[0]=log_probs[0][blank];previous[1]=log_probs[0][target[0]]
    back=[[-1]*count]
    for row in log_probs[1:]:
        current=[-math.inf]*count;links=[-1]*count
        for j,token in enumerate(extended):
            candidates=[j]
            if j:candidates.append(j-1)
            if j>1 and token!=blank and token!=extended[j-2]:candidates.append(j-2)
            best=max(candidates,key=lambda k:previous[k])
            current[j]=previous[best]+row[token];links[j]=best
        back.append(links);previous=current
    end=max([count-1,count-2],key=lambda j:previous[j])
    if not math.isfinite(previous[end]):raise Blocked('No finite forced CTC path; no fallback intervals')
    states=[end]
    for t in range(len(log_probs)-1,0,-1):states.append(back[t][states[-1]])
    states.reverse();path=[extended[j] for j in states]
    return path,[row[token] for row,token in zip(log_probs,path)]


def _runs(path, scores, blank):
    runs=[];start=0
    for end in range(1,len(path)+1):
        if end==len(path) or path[end]!=path[start]:
            if path[start]!=blank:
                values=scores[start:end]
                runs.append({'token_id':path[start],'start_frame':start,'end_frame':end,
                             'mean_probability':sum(math.exp(x) for x in values)/len(values),
                             'mean_log_probability':sum(values)/len(values),
                             'minimum_probability':min(math.exp(x) for x in values)})
            start=end
    return runs


def review_observations(obs, words, target, boundaries):
    probs=obs['log_probs'];blank=obs['blank_id'];labels=obs['labels'];sep=obs['word_separator']
    path,scores=viterbi(probs,target,blank)
    runs=_runs(path,scores,blank)
    if [r['token_id'] for r in runs]!=target:raise Blocked('Forced path does not collapse to exact target')
    greedy_ids=[max(range(len(row)),key=row.__getitem__) for row in probs]
    greedy_runs=_runs(greedy_ids,[row[i] for row,i in zip(probs,greedy_ids)],blank)
    greedy_text=''.join(labels[r['token_id']] for r in greedy_runs).replace(sep,' ').strip()
    greedy_words=greedy_text.split();matching=set()
    matcher=difflib.SequenceMatcher(a=words,b=greedy_words,autojunk=False)
    diffs=[]
    for tag,a,b,c,d in matcher.get_opcodes():
        if tag=='equal':matching.update(range(a,b))
        else:diffs.append({'operation':tag,'target_indices':[a,b],'target_words':words[a:b],'greedy_words':greedy_words[c:d]})
    # Greedy repetition means more than one possible word occurrence. Even exact
    # word equality cannot resolve ownership; retain a conservative ambiguity flag.
    repeated={w for w in words if words.count(w)>1 or greedy_words.count(w)>1}
    groups=[];group=[]
    for run in runs+[{'token_id':labels.index(sep)}]:
        if labels[run['token_id']]==sep:
            if group:groups.append(group);group=[]
        else:group.append(run)
    if len(groups)!=len(words):raise Blocked('Exact transcript word aggregation failed')
    def interval(start,end):
        a=start*obs['stride_samples']/obs['sample_rate_hz'];b=end*obs['stride_samples']/obs['sample_rate_hz']
        if not 0<=a<b<=obs['input_samples']/obs['sample_rate_hz']:raise Blocked('Invalid CTC interval; never repair')
        return {'acoustic_start_frame':start,'acoustic_end_frame_exclusive':end,
                'local_start_s':a,'local_end_s':b,'master_start_s':a+obs['master_offset_s'],
                'master_end_s':b+obs['master_offset_s']}
    items=[]
    for i,group in enumerate(groups):
        issues=[]
        if i not in matching:issues.append('NOT_SUPPORTED_BY_SAME_EMISSION_GREEDY_SEQUENCE')
        if words[i] in repeated:issues.append('REPEATED_WORD_OWNERSHIP_AMBIGUOUS')
        if i==0 and boundaries['start']!='complete':issues.append('INCOMPLETE_OR_UNKNOWN_START_BOUNDARY')
        if i==len(words)-1 and boundaries['end']!='complete':issues.append('INCOMPLETE_OR_UNKNOWN_END_BOUNDARY')
        a,b=group[0]['start_frame'],group[-1]['end_frame']
        raw=interval(a,b)
        nonblank=[scores[f] for r in group for f in range(r['start_frame'],r['end_frame'])]
        items.append({'word_index':i,'word':words[i],
                      'raw_forced_interval':raw,
                      'candidate_interval':None if issues else raw,
                      'assessment':'UNRESOLVED' if issues else 'CANDIDATE_UNVERIFIED',
                      'issues':issues,'mean_probability':sum(math.exp(v) for v in nonblank)/len(nonblank),
                      'mean_log_probability':sum(nonblank)/len(nonblank),
                      'minimum_probability':min(math.exp(v) for v in nonblank),
                      'lowest_character_mean_probability':min(r['mean_probability'] for r in group)})
    return {'schema_version':'audioflow.ctc-diagnostic.v1','raw_forced_path_ids':path,
            'raw_forced_path_log_scores':scores,'raw_character_runs':runs,'words':items,
            'same_emission_greedy_text':greedy_text,'strict_greedy_target_equal':greedy_words==words,
            'differences':diffs,'boundaries':boundaries,
            'clock':{'sample_rate_hz':obs['sample_rate_hz'],'stride_samples':obs['stride_samples'],
                     'acoustic_frames':len(probs),'seconds_per_acoustic_stride':obs['stride_samples']/obs['sample_rate_hz'],
                     'master_offset_s':obs['master_offset_s'],'interval_convention':'half-open left stride-grid word envelopes, not measured onsets/offsets',
                     'duration_s':obs['input_samples']/obs['sample_rate_hz'],'derived_video_frame_indices':None},
            'confidence_threshold':None,'score_calibration':'NONE; no universal acceptance threshold',
            'full_transcript_verified':False,'word_boundaries_verified':False,
            'alignment_status':'UNVERIFIED','estimated':True,'production_ready':False,'publish_ready':False,
            'limitations':['A forced path can impose supplied text.','Greedy agreement is not speech or boundary verification.',
                           'Repeated-word ownership and cut edges remain conservative unresolved cases.',
                           'No automatic model acquisition, inference, ASR rerun or AudioFlow timing installation.']}


def run_ctc_review(request_path, confirm):
    cfg,obs,words,ids,paths,output,plan=_prepare(request_path)
    if confirm!=plan['consent_sha256']:raise Blocked('Explicit current CTC plan consent required')
    report=review_observations(obs,words,ids,cfg['boundaries'])
    if make_ctc_plan(request_path)!=plan:raise Blocked('CTC inputs changed; no output accepted')
    report['plan']=plan
    report['raw_observations_sha256']=plan['file_sha256']['observations_file']
    report['preservation']='Reads retained observations only; original audio/text/emission bytes are not rewritten'
    # Distinct schema/location: deliberately never writes words.proposed, timing,
    # latest, asr-cache or any installable production artifact.
    dest=local(output,'ctc-review-'+plan['consent_sha256'][:24]+'.json')
    atomic_json(dest,report,replace=False)
    return {'status':'CTC_DIAGNOSTIC_ONLY','report':str(dest),'plan_sha256':plan['consent_sha256'],
            'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}
