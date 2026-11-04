"""Opt-in saved-report review axes. No acoustic inference, CTC recomputation or promotion.

Boundary claims, exact spelling, ownership, and acoustic evidence are separate. Raw
forced envelopes remain inspectable, including when legacy candidate_interval is null.
This module has NO review-acceptance or production-installation API.
"""
from __future__ import annotations
import copy
import difflib
import math
from pathlib import Path
from .core import (Blocked,atomic_json,file_sha,finite,local,no_embedded_secrets,
                   pcm_wav_info,read_json)

AXES={'boundary_review','lexical_comparison','acoustic_alignment_quality'}
SCORES=('mean_probability','mean_log_probability','minimum_probability','lowest_character_mean_probability')


def require(ok,message):
    if not ok:raise Blocked(message)


def geometry_valid(raw,clock):
    if not isinstance(raw,dict):return False
    a=raw.get('acoustic_start_frame');b=raw.get('acoustic_end_frame_exclusive')
    if not all(isinstance(x,int) and not isinstance(x,bool) for x in [a,b]):return False
    if not 0<=a<b<=clock['acoustic_frames']:return False
    keys=('local_start_s','local_end_s','master_start_s','master_end_s')
    if not all(finite(raw.get(k)) for k in keys):return False
    if not 0<=raw['local_start_s']<raw['local_end_s']<=clock['duration_s']:return False
    step=clock['seconds_per_acoustic_stride'];offset=clock['master_offset_s']
    pairs=[(raw['local_start_s'],a*step),(raw['local_end_s'],b*step),
           (raw['master_start_s'],offset+raw['local_start_s']),
           (raw['master_end_s'],offset+raw['local_end_s'])]
    return all(math.isclose(x,y,rel_tol=0,abs_tol=1e-9) for x,y in pairs)


def separate_axes(report,annotations=()):
    """Pure saved-evidence projection; never modifies input or recalculates timings."""
    require(isinstance(report,dict) and report.get('schema_version')=='audioflow.ctc-diagnostic.v1','Expected a saved CTC diagnostic report')
    no_embedded_secrets(report)
    no_embedded_secrets(annotations)
    words=report.get('words');clock=report.get('clock',{});bounds=report.get('boundaries',{})
    require(isinstance(words,list) and words,'Nonempty saved word inventory required')
    require(all(bounds.get(k) in {'unknown','complete','incomplete'} for k in ['start','end']),'Saved boundary declarations required')
    for key in ['duration_s','seconds_per_acoustic_stride']:
        require(finite(clock.get(key)) and clock[key]>0,'Invalid saved acoustic clock')
    require(finite(clock.get('master_offset_s')) and clock['master_offset_s']>=0,'Invalid saved master offset')
    require(isinstance(clock.get('acoustic_frames'),int) and not isinstance(clock['acoustic_frames'],bool) and clock['acoustic_frames']>0,'Invalid saved frame count')
    for i,word in enumerate(words):
        require(isinstance(word,dict) and isinstance(word.get('word_index'),int) and not isinstance(word['word_index'],bool) and word['word_index']==i and isinstance(word.get('word'),str) and word['word'],'Invalid word ownership')
        require(isinstance(word.get('issues'),list),'Saved legacy issue inventory required')
        for key in SCORES:
            value=word.get(key);require(finite(value),'Invalid saved score; no conversion/repair')
            require(value<=0 if key=='mean_log_probability' else 0<=value<=1,'Invalid saved score range')
    target=[w['word'] for w in words];greedy=report.get('same_emission_greedy_text')
    require(isinstance(greedy,str),'Saved greedy text required')
    heard=greedy.split();require(report.get('strict_greedy_target_equal')==(target==heard),'Inconsistent saved spelling comparison')
    matches={};segments={}
    for op,a,b,c,d in difflib.SequenceMatcher(a=target,b=heard,autojunk=False).get_opcodes():
        for i in range(a,b):
            if op=='equal':matches[i]=heard[c+i-a]
            else:segments[i]={'operation':op,'target_indices':[a,b],'greedy_indices':[c,d],'greedy_words':heard[c:d]}
    grouped={i:{axis:[] for axis in AXES} for i in range(len(words))}
    for note in annotations:
        require(isinstance(note,dict) and note.get('axis') in AXES,'Explicit annotation axis required')
        i=note.get('word_index');require(isinstance(i,int) and not isinstance(i,bool) and i in grouped,'Explicit annotation word index required')
        require(note.get('word')==words[i]['word'],'Annotation word identity differs; no guessed ownership')
        require(isinstance(note.get('evidence'),dict) and bool(note['evidence']),'Annotation evidence required')
        grouped[i][note['axis']].append(copy.deepcopy(note))
    items=[]
    for i,w in enumerate(words):
        edges=[]
        if i==0:edges.append({'edge':'start','declared_status':bounds['start']})
        if i==len(words)-1:edges.append({'edge':'end','declared_status':bounds['end']})
        raw=copy.deepcopy(w['raw_forced_interval']);valid=geometry_valid(raw,clock)
        acoustic_notes=grouped[i]['acoustic_alignment_quality']
        items.append({'word_index':i,'word':w['word'],'raw_forced_interval':raw,
            'diagnostic_interval':copy.deepcopy(raw) if valid else None,
            'diagnostic_interval_role':'UNVERIFIED_FORCED_ENVELOPE_FOR_INSPECTION_ONLY',
            'reviewed_interval':None,'production_consumable_interval':None,'production_consumer_eligible':False,
            'legacy_assessment':{k:copy.deepcopy(w[k]) for k in ['assessment','candidate_interval','issues']},
            'boundary_review':{'edge_declarations':edges,
                'status':'REQUEST_DECLARATION_ONLY_REVIEW_PENDING' if edges else 'NOT_AN_EXCERPT_EDGE',
                'unknown_edge_review_required':any(e['declared_status']=='unknown' for e in edges),
                'declared_incomplete':any(e['declared_status']=='incomplete' for e in edges),
                'reviewed':False,'review_evidence_applied':False,
                'clipping_established_by_this_axis':False,
                'retained_annotations':grouped[i]['boundary_review'],
                'interpretation':'Unknown is not clipped; incomplete/complete are request claims, not authenticated listening review.'},
            'lexical_comparison':{'status':'EXACT_GREEDY_SPELLING_MATCH' if i in matches else 'GREEDY_SPELLING_DISAGREEMENT',
                'source_word':w['word'],'greedy_equal_word':matches.get(i),'disagreement_segment':segments.get(i),
                'pronunciation_relation':'NOT_ASSESSED','incorrect_speech_established':False,
                'boundary_invalidity_established':False,'alias_or_normalization_applied':False,
                'retained_annotations':grouped[i]['lexical_comparison']},
            'occurrence_ownership':{'status':'AMBIGUOUS' if 'REPEATED_WORD_OWNERSHIP_AMBIGUOUS' in w['issues'] else 'NO_REPETITION_FLAG_IN_LEGACY_REPORT',
                'reviewed':False},
            'acoustic_alignment_quality':{'status':'INVALID_GEOMETRY' if not valid else ('RETAINED_WARNING_REVIEW_REQUIRED' if acoustic_notes else 'UNCALIBRATED_NOT_REVIEWED'),
                'interval_geometry':'VALID_STRIDE_GRID_ENVELOPE' if valid else 'INVALID',
                'scores':{k:w[k] for k in SCORES},'score_calibration':'NONE','universal_confidence_threshold':None,
                'warnings':acoustic_notes+([] if valid else [{'code':'INVALID_INTERVAL_GEOMETRY_NO_REPAIR'}]),
                'boundary_accuracy_verified':False},
            'alignment_status':'UNVERIFIED'})
    return {'schema_version':'audioflow.ctc-review-axes.v1','words':items,'clock':copy.deepcopy(clock),
            'boundary_declarations_unchanged':copy.deepcopy(bounds),'strict_greedy_target_equal':target==heard,
            'raw_path_and_scores_recomputed':False,'original_report_required_for_raw_path':True,
            'legacy_candidate_policy_changed':False,'model_inference_passes':0,
            'review_acceptance_supported':False,'production_installation_supported':False,
            'full_transcript_verified':False,'word_boundaries_verified':False,
            'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}


def resolve_evidence(value,path):
    require(isinstance(path,list),'Evidence path must be an explicit key/index list')
    for key in path:
        if isinstance(value,dict) and isinstance(key,str) and key in value:value=value[key]
        elif isinstance(value,list) and isinstance(key,int) and not isinstance(key,bool) and 0<=key<len(value):value=value[key]
        else:raise Blocked('Evidence path is missing/ambiguous')
    require(isinstance(value,dict),'Evidence path must select a retained note object')
    return copy.deepcopy(value)


def load_annotations(path,report_sha):
    if path is None:return [],{}
    p=Path(path).resolve();doc=read_json(p);no_embedded_secrets(doc)
    require(doc.get('schema_version')=='audioflow.ctc-review-annotations.v1' and doc.get('source_report_sha256')==report_sha,'Annotations bound to a different saved report')
    rows=doc.get('annotations');require(isinstance(rows,list),'Annotation inventory required')
    notes=[];bindings={str(p):file_sha(p)}
    for row in rows:
        require(isinstance(row,dict),'Invalid annotation record')
        evidence=local(p.parent,row.get('evidence_file'));digest=file_sha(evidence)
        require(digest==row.get('evidence_sha256'),'Retained warning evidence identity differs')
        payload=resolve_evidence(read_json(evidence),row.get('evidence_path'))
        require('word' not in payload or payload['word']==row.get('word'),'Retained warning word differs from annotation anchor')
        bindings[str(evidence)]=digest
        notes.append({'axis':row.get('axis'),'word_index':row.get('word_index'),'word':row.get('word'),
            'provenance':{'evidence_sha256':digest,'evidence_path':row.get('evidence_path'),
                          'interpretation':'Retained producer diagnostic note, not authenticated review or new measurement'},
            'evidence':payload})
    require(all(file_sha(f)==h for f,h in bindings.items()),'Annotation evidence changed while reading')
    return notes,bindings


def listening_tasks(report,report_sha,audio_binding=None):
    clock=report['clock'];tasks=[]
    for edge,index in [('start',0),('end',len(report['words'])-1)]:
        w=report['words'][index]
        tasks.append({'edge':edge,'word_index':index,'source_word':w['word'],
            'current_declaration':report['boundaries'][edge],'task_status':'PENDING_HUMAN_LISTENING_REVIEW',
            'questions':['At unchanged speed, is the complete edge word audible, without its start/end being cut?',
                'Is sufficient surrounding audio present to judge completeness? If unclear, keep unknown.',
                'Record complete / clipped / uncertain separately from spelling and acoustic-boundary precision.'],
            'evidence_to_record':['reviewer identity and role','audio SHA-256 and report SHA-256','edge and observed local/master range',
                                  'listening finding and rationale','uncertainties; scope is edge completeness only'],
            'requested_outcome':'REVIEW_RECORD_ONLY_NOT_AUTOMATIC_BOUNDARY_CHANGE',
            'current_raw_forced_envelope_not_a_review_range':copy.deepcopy(w['raw_forced_interval']),
            'playback_scope':'Listen to the whole existing short excerpt for context; no new fixed-duration edge cuts',
            'audio_binding':audio_binding,'source_report_sha256':report_sha,
            'local_excerpt_range_s':[0,clock['duration_s']],
            'master_excerpt_range_s':[clock['master_offset_s'],clock['master_offset_s']+clock['duration_s']],
            'mapping':'master_seconds = master_offset_s + excerpt_local_seconds; offset once',
            'boundary_declaration_changed':False,'exact_word_times_verified':False})
    return {'schema_version':'audioflow.ctc-edge-review-tasks.v1','tasks':tasks,
            'review_results':[],'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}


def write_review_axes(report_path,output_directory,annotations_path=None,listening_audio=None,listening_sha256=None):
    report_path=Path(report_path).resolve();digest=file_sha(report_path);report=read_json(report_path)
    notes,bindings=load_annotations(annotations_path,digest);bindings[str(report_path)]=digest
    result=separate_axes(report,notes);audio=None
    require((listening_audio is None)==(listening_sha256 is None),'Explicit audio and expected SHA-256 must be supplied together')
    if listening_audio is not None:
        p=Path(listening_audio).resolve();require(file_sha(p)==listening_sha256,'Listening WAV differs')
        info=pcm_wav_info(p)
        require(info['channels']==1 and math.isclose(info['duration_seconds'],report['clock']['duration_s'],abs_tol=1e-10),'Listening WAV duration/channels differ')
        audio={'path':str(p),'sha256':listening_sha256,'sample_rate_hz':info['sample_rate'],
               'duration_s':info['duration_seconds'],'interpretation':'Explicit caller-selected listening artifact; hash/duration do not independently authenticate its master mapping'}
        bindings[str(p)]=listening_sha256
    out=Path(output_directory).resolve()
    require(not out.exists() and not any(Path(p).is_relative_to(out) for p in bindings),'Use a new separate review-output directory')
    require(all(file_sha(p)==h for p,h in bindings.items()),'Inputs changed; no derived view accepted')
    result['source_report']={'path':str(report_path),'sha256':digest}
    result['input_sha256']=bindings;result['projection_source_sha256']=file_sha(__file__)
    out.mkdir(parents=True)
    atomic_json(out/'diagnostic.axes.json',result,replace=False)
    atomic_json(out/'boundary-listening.tasks.json',listening_tasks(report,digest,audio),replace=False)
    return {'status':'SAVED_EVIDENCE_AXES_ONLY','report':str(out/'diagnostic.axes.json'),
            'listening_tasks':str(out/'boundary-listening.tasks.json'),'model_inference_passes':0,
            'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}
