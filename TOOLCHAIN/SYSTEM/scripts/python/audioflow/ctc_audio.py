"""Opt-in existing-audio -> actual emissions -> existing CTC diagnostic adapter.

Preparation extracts/hashes audio only. Model execution requires the resulting current
plan hash. No model download, ASR/TTS, defaults migration or host installation exists.
"""
from __future__ import annotations
import array
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from .core import (Blocked,atomic_bytes,atomic_json,file_sha,fingerprint,finite,local,
                   no_embedded_secrets,pcm_wav_info,read_json)
from . import ctc_review

SCHEMA='audioflow.existing-ctc-request.v1'
LABELS=list("-|ETAONIHSRDLUMWCFGYPBVK'XJQZ")
MODULES=('ctc_audio.py','ctc_worker.py','ctc_review.py','core.py','cli.py')
ENV_QUERY="import importlib.metadata,json,sys; print(json.dumps({'python':sys.version.split()[0],'executable':sys.executable,'packages':{d.metadata['Name']:d.version for d in importlib.metadata.distributions()}}))"


def require(value,message):
    if not value:raise Blocked(message)


def positive_int(x):return isinstance(x,int) and not isinstance(x,bool) and x>0


def command(args,timeout):
    try:
        return subprocess.run(args,capture_output=True,check=True,timeout=timeout)
    except (OSError,subprocess.SubprocessError):
        raise Blocked('Explicit local process failed; inspect operation logs. No fallback or automatic retry.') from None


def selected_text(source,selection):
    if selection.get('format')=='text':
        text=Path(source).read_text(encoding='utf-8')
        require(bool(text.strip()),'Empty selected source');return text
    require(selection.get('format')=='spans_json','Explicit text or spans_json source selection required')
    doc=read_json(source);rows=doc.get('spans') if isinstance(doc,dict) else doc
    idkey=selection.get('id_key');textkey=selection.get('text_key');ids=selection.get('ids')
    require(isinstance(rows,list) and isinstance(idkey,str) and isinstance(textkey,str),'Invalid source selection schema')
    require(isinstance(ids,list) and ids and all(isinstance(x,str) for x in ids) and len(ids)==len(set(ids)),'Explicit unique bounded source IDs required')
    found=[]
    for key in ids:
        matches=[r for r in rows if isinstance(r,dict) and r.get(idkey)==key]
        require(len(matches)==1 and isinstance(matches[0].get(textkey),str) and matches[0][textkey].strip(),'Source ID is missing/ambiguous or text empty')
        found.append(matches[0][textkey])
    return '\n'.join(found)


def _validated(request_path):
    request=Path(request_path)
    require(not request.is_symlink(),'Request must not be a symlink')
    request=request.resolve();root=request.parent;cfg=read_json(request);no_embedded_secrets(cfg)
    require(isinstance(cfg,dict) and cfg.get('schema_version')==SCHEMA,'Unknown existing-audio CTC schema')
    files={k:local(root,cfg.get('files',{}).get(k)) for k in ['master','source','checkpoint','environment']}
    identities={k:file_sha(p) for k,p in files.items()}
    require(identities==cfg.get('expected_sha256'),'Recorded master/source/model/environment identity differs; stop')
    decoding=cfg.get('decoding',{});align=cfg.get('alignment',{})
    for k in ['sample_rate_hz','channels','decoded_master_samples','start_sample','end_sample']:
        value=decoding.get(k)
        require((positive_int(value) or (k=='start_sample' and isinstance(value,int) and value==0 and not isinstance(value,bool))),'Explicit integer decoded sample coordinates required')
    rate=decoding['sample_rate_hz'];start=decoding['start_sample'];end=decoding['end_sample']
    require(decoding['channels']==1,'This bounded adapter requires an explicitly mono master; no silent downmix')
    require(0<=start<end<=decoding['decoded_master_samples'],'Excerpt is outside the recorded decoded-master clock')
    seconds=(end-start)/rate
    require(finite(align.get('maximum_excerpt_seconds')) and 0<seconds<=align['maximum_excerpt_seconds'],'Excerpt exceeds explicit consent scope')
    require(all(positive_int(align.get(k)) for k in ['maximum_frames','maximum_target_tokens','worker_timeout_seconds','threads']),'Explicit positive resource bounds required')
    require(align.get('bundle')=='WAV2VEC2_ASR_BASE_960H' and align.get('language')=='en','Only the explicitly selected prepared English bundle is supported; no model/language substitution')
    require(align.get('sample_rate_hz')==16000,'This prepared bundle requires explicit 16000 Hz input')
    require(all(align.get('boundaries',{}).get(k) in ctc_review.BOUNDARIES for k in ['start','end']),'Explicit cut-boundary hypotheses required')
    require(align.get('torch_version')=='2.6.0+cpu' and align.get('torchaudio_version')=='2.6.0+cpu','Unsupported optional worker versions; no installation/substitution')
    text=selected_text(files['source'],cfg.get('source_selection',{}))
    target_words,target=ctc_review._target(text,align.get('transcript_transform'),'|')
    require(len(target)<=align['maximum_target_tokens'],'Target exceeds explicit token bound')
    # Known pinned bundle alphabet; runtime worker verifies actual labels before use.
    labels=LABELS
    require(all(c in labels and c!='-' for c in target),'Target unsupported by the explicitly selected model vocabulary')
    env=read_json(files['environment']);python=Path(cfg.get('python_executable',''))
    require(python.is_absolute() and python.is_file() and str(python)==env.get('python_executable'),'Explicit prepared Python environment required')
    actual=json.loads(command([str(python),'-I','-B','-c',ENV_QUERY],30).stdout)
    require(actual['executable']==str(python) and actual['packages']==env.get('packages'),'Prepared environment distributions changed')
    require(actual['python']==cfg.get('python_version'),'Prepared Python version changed')
    for package,key in [('torch','torch_version'),('torchaudio','torchaudio_version')]:
        require(actual['packages'].get(package)==align[key],'Prepared optional worker pin changed')
    libraries={}
    # The prepared metadata lists exact installed library hashes. Check bytes without importing Torch/model.
    libroot=python.parent.parent/'lib'/('python'+'.'.join(actual['python'].split('.')[:2]))/'site-packages/torchaudio/lib'
    for item in env.get('shared_libraries',[]):
        library=libroot/item['filename'];require(file_sha(library)==item['sha256'],'Prepared compiled library changed')
        libraries[str(library)]=item['sha256']
    require(bool(libraries),'Prepared compiled-library identity evidence required')
    tools={}
    for name in ['ffmpeg_executable','ffprobe_executable']:
        p=Path(decoding.get(name,''));require(p.is_absolute() and p.is_file(),'Explicit existing decoder/probe executable required')
        tools[name]={'path':str(p),'sha256':file_sha(p)}
    probe=json.loads(command([tools['ffprobe_executable']['path'],'-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels','-of','json',str(files['master'])],30).stdout)
    streams=probe.get('streams',[])
    require(len(streams)==1 and int(streams[0]['sample_rate'])==rate and streams[0]['channels']==1,'Original decoder format differs from declared clock; no resampling/downmix fallback')
    output=local(root,cfg.get('output_directory'))
    require(output!=root and not any(p.is_relative_to(output) for p in [request,*files.values()]),'Output must not contain original inputs/request')
    source_hashes={name:file_sha(Path(__file__).with_name(name)) for name in MODULES}
    phrase_specs=cfg.get('phrases',[])
    require(isinstance(phrase_specs,list),'Explicit phrase inventory must be a list')
    seen=set()
    for item in phrase_specs:
        require(isinstance(item,dict) and isinstance(item.get('id'),str) and item['id'] not in seen and isinstance(item.get('quote'),str) and item['quote'] and text.count(item['quote'])==1,'Phrase must select one literal bounded-source occurrence')
        seen.add(item['id'])
    require({k:file_sha(p) for k,p in files.items()}==identities,'Inputs changed during preparation')
    binding={'request':{'path':str(request),'sha256':file_sha(request)},
             'files':{k:{'path':str(p),'sha256':identities[k]} for k,p in files.items()},
             'python':{'path':str(python),'sha256':file_sha(python),'pyvenv_sha256':file_sha(python.parent.parent/'pyvenv.cfg')},
             'environment_actual':actual,'libraries':libraries,'tools':tools,'module_sha256':source_hashes}
    return root,cfg,files,text,target_words,binding,output


def _pcm(path):
    with wave.open(str(path),'rb') as w:return w.getparams(),w.readframes(w.getnframes())


def edge_metrics(path):
    params,pcm=_pcm(path);samples=array.array('h',pcm)
    if sys.byteorder!='little':samples.byteswap()
    size=min(len(samples)//2,max(1,params.framerate//4))
    def measure(values):return {'sample_count':len(values),'peak_fraction_full_scale':max(abs(v) for v in values)/32768,
                                'rms_fraction_full_scale':math.sqrt(sum(v*v for v in values)/len(values))/32768}
    return {'leading':measure(samples[:size]),'trailing':measure(samples[-size:]),
            'interpretation':'Energy diagnostics only, not proof of silence, complete words or listening; no acceptance threshold applied'}


def prepare_existing_audio(request_path):
    root,cfg,files,text,_,binding,output=_validated(request_path)
    require(not output.exists(),'Operation directory already exists; inspect it, never overwrite or silently re-extract')
    output.mkdir(parents=True)
    atomic_json(output/'preparation.started.json',{'input_binding':binding,'status':'PREPARATION_ONLY_NO_MODEL'})
    d=cfg['decoding'];a=cfg['alignment'];count=d['end_sample']-d['start_sample'];duration=count/d['sample_rate_hz']
    review=output/'listening.wav';analysis=output/'analytical.wav'
    # No fast input seek: use the decoded sample clock. Decoder reads necessary
    # preroll/prefix, output stops at the selected end; model never receives the prefix.
    filters=f"atrim=start_sample={d['start_sample']}:end_sample={d['end_sample']},asetpts=PTS-STARTPTS"
    args=[binding['tools']['ffmpeg_executable']['path'],'-nostdin','-hide_banner','-loglevel','error','-n',
          '-i',str(files['master']),'-af',filters,'-t',format(duration,'.12f'),'-map','0:a:0','-vn','-c:a','pcm_s16le',str(review)]
    process=command(args,a['worker_timeout_seconds']);atomic_bytes(output/'decode.stderr.log',process.stderr,replace=False)
    info=pcm_wav_info(review)
    require(info['sample_rate']==d['sample_rate_hz'] and info['channels']==1 and info['duration_seconds']==duration,'Decoded sample count/rate differs; no trimming repair')
    resampler=f"aresample={a['sample_rate_hz']}:resampler=swr:filter_size=32:phase_shift=10:linear_interp=0:exact_rational=1:dither_method=none"
    args2=[binding['tools']['ffmpeg_executable']['path'],'-nostdin','-hide_banner','-loglevel','error','-n','-i',str(review),'-af',resampler,'-c:a','pcm_s16le',str(analysis)]
    process=command(args2,a['worker_timeout_seconds']);atomic_bytes(output/'resample.stderr.log',process.stderr,replace=False)
    analytical_info=pcm_wav_info(analysis)
    require((count*a['sample_rate_hz'])%d['sample_rate_hz']==0,'Requested interval has no exact model-rate sample duration; choose explicit sample boundaries')
    expected=count*a['sample_rate_hz']//d['sample_rate_hz']
    require(analytical_info['sample_rate']==a['sample_rate_hz'] and analytical_info['duration_seconds']==expected/a['sample_rate_hz'],'Analytical duration mismatch; no stretch/padding')
    atomic_bytes(output/'transcript.txt',text.encode('utf-8'),replace=False)
    metrics=edge_metrics(review)
    atomic_json(output/'audio.provenance.json',{'master_sha256':binding['files']['master']['sha256'],
          'decoded_master_sample_rate_hz':d['sample_rate_hz'],'decoded_master_samples_claim':d['decoded_master_samples'],
          'master_start_sample_inclusive':d['start_sample'],'master_end_sample_exclusive':d['end_sample'],
          'master_start_s':d['start_sample']/d['sample_rate_hz'],'master_end_s':d['end_sample']/d['sample_rate_hz'],
          'listening_samples':count,'analytical_samples':expected,'analytical_sample_rate_hz':a['sample_rate_hz'],
          'mapping':'master_seconds = decoded_start_sample / decoded_rate + analytical_sample_index / analytical_rate; offset once',
          'decode_command':args,'resample_command':args2,'edge_metrics':metrics,'speed_change':False,'new_model_inference':False})
    require(_validated(request_path)[5]==binding,'Binding changed during audio preparation; no model consent plan accepted')
    derivatives={name:{'path':str(output/name),'sha256':file_sha(output/name)} for name in ['listening.wav','analytical.wav','transcript.txt','audio.provenance.json']}
    plan={'schema_version':'audioflow.existing-ctc-plan.v1','adapter':'existing_audio_ctc_local_v1',
          'binding':binding,'derivatives':derivatives,'request_configuration':cfg,
          'duration_s':duration,'model_samples':expected,'master_offset_s':d['start_sample']/d['sample_rate_hz'],
          'maximum_acoustic_forward_calls':1,'automatic_retry':False,'external_requests':[],
          'model_loaded_during_preparation':False,'alignment_status':'UNVERIFIED','estimated':True,
          'production_ready':False,'publish_ready':False}
    plan['consent_sha256']=fingerprint(plan)
    atomic_json(output/'prepared.plan.json',plan,replace=False)
    return {'status':'PREPARED_WAITING_EXPLICIT_MODEL_EXECUTION_CONSENT','prepared_plan':str(output/'prepared.plan.json'),
            'consent_sha256':plan['consent_sha256'],'production_ready':False,'publish_ready':False}


def _check_prepared(prepared_path):
    path=Path(prepared_path);require(not path.is_symlink(),'Prepared plan must not be a symlink')
    plan=read_json(path);copy=dict(plan);digest=copy.pop('consent_sha256',None)
    require(plan.get('schema_version')=='audioflow.existing-ctc-plan.v1' and fingerprint(copy)==digest,'Prepared plan integrity changed')
    root,cfg,files,text,words,binding,output=_validated(plan['binding']['request']['path'])
    require(binding==plan['binding'] and cfg==plan['request_configuration'],'Current input/code/model/environment binding differs')
    for name,row in plan['derivatives'].items():require(local(output,name)==Path(row['path']) and file_sha(row['path'])==row['sha256'],'Prepared derivative changed')
    require(path.resolve()==output/'prepared.plan.json','Plan belongs to another operation directory')
    return plan,root,cfg,files,words,output


def _launch_worker(python,worker,job,output,timeout):
    # The parent records the attempted execution before launching; failure is terminal.
    try:
        with (output/'worker.stdout.log').open('xb') as stdout,(output/'worker.stderr.log').open('xb') as stderr:
            result=subprocess.run([python,'-I','-B',str(worker),str(job)],stdout=stdout,stderr=stderr,timeout=timeout)
    except (OSError,subprocess.SubprocessError):raise Blocked('Acoustic worker failed/timed out; raw artifacts retained, no retry') from None
    require(result.returncode==0,'Acoustic worker failed; inspect retained stderr/failure artifacts. No retry.')


def execute_prepared(prepared_path,confirm):
    plan,root,cfg,files,words,output=_check_prepared(prepared_path)
    require(confirm==plan['consent_sha256'],'Explicit current plan consent required for ONE new model forward call')
    try:
        with (output/'execution.started.lock').open('x') as f:f.write(plan['consent_sha256']+'\n')
    except FileExistsError:raise Blocked('Execution already attempted; inspect retained emissions instead of rerunning inference') from None
    alignment=cfg['alignment'];provenance=read_json(output/'audio.provenance.json')
    bindings={**plan['binding']['files'],'analytical':plan['derivatives']['analytical.wav']}
    for path,digest in plan['binding']['libraries'].items():
        bindings['library:'+path]={'path':path,'sha256':digest}
    worker=Path(__file__).with_name('ctc_worker.py');bindings['worker']={'path':str(worker),'sha256':plan['binding']['module_sha256']['ctc_worker.py']}
    job={'bindings':bindings,'output_directory':str(output),'analytical_file':str(output/'analytical.wav'),
         'checkpoint_file':str(files['checkpoint']),'environment_packages':plan['binding']['environment_actual']['packages'],
         'python_executable':cfg['python_executable'],'bundle':alignment['bundle'],
         'torch_version':alignment['torch_version'],'torchaudio_version':alignment['torchaudio_version'],
         'sample_rate_hz':alignment['sample_rate_hz'],'input_samples':plan['model_samples'],
         'maximum_frames':alignment['maximum_frames'],'threads':alignment['threads'],
         'expected_labels':LABELS,'plan_sha256':plan['consent_sha256']}
    atomic_json(output/'worker.job.json',job,replace=False)
    _launch_worker(cfg['python_executable'],worker,output/'worker.job.json',output,alignment['worker_timeout_seconds'])
    result=read_json(output/'worker.result.json');require(result.get('status')=='SUCCESS' and result.get('acoustic_forward_calls')==1,'Worker did not record one successful forward call')
    _check_prepared(prepared_path)
    expected_model={'bundle':alignment['bundle'],'checkpoint_sha256':plan['binding']['files']['checkpoint']['sha256'],
                    'torch':alignment['torch_version'],'torchaudio':alignment['torchaudio_version']}
    require(result.get('model_identity')==expected_model,'Actual worker model identity differs')
    require(result.get('worker_sha256')==file_sha(worker),'Actual worker source identity differs')
    require(result.get('job_sha256')==file_sha(output/'worker.job.json'),'Actual worker job differs')
    emission=read_json(output/'acoustic_emissions.json')
    require(emission.get('labels')==LABELS,'Acquired model vocabulary differs; no substitution')
    require(emission.get('input_samples')==plan['model_samples'] and emission.get('sample_rate_hz')==alignment['sample_rate_hz'],
            'Actual acquisition clock differs')
    obs={'schema_version':'audioflow.ctc-observations.v1','master_sha256':plan['binding']['files']['master']['sha256'],
         'excerpt_sha256':plan['derivatives']['analytical.wav']['sha256'],'sample_rate_hz':alignment['sample_rate_hz'],
         'input_samples':plan['model_samples'],'stride_samples':emission['stride_samples'],
         'receptive_field_samples':emission['receptive_field_samples'],'master_offset_s':plan['master_offset_s'],
         'decoded_master_duration_s':cfg['decoding']['decoded_master_samples']/cfg['decoding']['sample_rate_hz'],
         'labels':emission['labels'],'blank_id':0,'word_separator':'|','log_probs':emission['log_probs'],
         'model_identity':result['model_identity'],'provenance':{'type':'ACTUAL_LOCAL_ACOUSTIC_ACQUISITION',
         'plan_sha256':plan['consent_sha256'],'worker_job_sha256':file_sha(output/'worker.job.json'),'worker_sha256':file_sha(worker),'worker_result_sha256':file_sha(output/'worker.result.json'),
         'original_emissions_json_sha256':file_sha(output/'acoustic_emissions.json'),
         'original_emissions_pt_sha256':file_sha(output/'acoustic_emissions.pt'),'source_sha256':plan['binding']['files']['source']['sha256'],
         'input_analytical_sha256':plan['derivatives']['analytical.wav']['sha256']},
         'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}
    atomic_json(output/'observations.json',obs,replace=False)
    # Reuse the existing adapter validation, CTC trellis and support screening, not
    # a project-local implementation. A unique project-root request keeps paths contained.
    relative=lambda p:Path(p).relative_to(root).as_posix()
    request={'schema_version':'audioflow.ctc-request.v1','master_file':relative(files['master']),
             'source_file':relative(files['source']),'excerpt_file':relative(output/'analytical.wav'),
             'transcript_file':relative(output/'transcript.txt'),'observations_file':relative(output/'observations.json'),
             'output_directory':relative(output/'alignment'),'master_offset_s':plan['master_offset_s'],
             'maximum_excerpt_seconds':alignment['maximum_excerpt_seconds'],'maximum_frames':alignment['maximum_frames'],
             'maximum_target_tokens':alignment['maximum_target_tokens'],'transcript_transform':alignment['transcript_transform'],
             'boundaries':alignment['boundaries']}
    request_path=local(root,'ctc-acquired-'+plan['consent_sha256'][:24]+'.request.json')
    atomic_json(request_path,request,replace=False)
    adapter_plan=ctc_review.make_ctc_plan(request_path)
    diagnostic=ctc_review.run_ctc_review(request_path,adapter_plan['consent_sha256'])
    report=read_json(diagnostic['report']);phrases=[]
    for spec in cfg.get('phrases',[]):
        phrase_words,_=ctc_review._target(spec['quote'],alignment['transcript_transform'],'|')
        indices=[i for i in range(len(words)-len(phrase_words)+1) if words[i:i+len(phrase_words)]==phrase_words]
        require(len(indices)==1,'Phrase has ambiguous normalized ownership; no interval invented')
        group=report['words'][indices[0]:indices[0]+len(phrase_words)]
        first,last=group[0]['raw_forced_interval'],group[-1]['raw_forced_interval']
        raw={key:(first[key] if 'start' in key else last[key]) for key in first}
        unresolved=any(x['candidate_interval'] is None for x in group)
        phrases.append({'id':spec['id'],'quote':spec['quote'],'raw_forced_envelope':raw,
                        'candidate_interval':None if unresolved else raw,'assessment':'UNRESOLVED' if unresolved else 'CANDIDATE_UNVERIFIED',
                        'alignment_status':'UNVERIFIED'})
    atomic_json(output/'phrases.proposed.json',{'phrases':phrases,'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False},replace=False)
    atomic_json(output/'words.proposed.diagnostic.json',report['words'],replace=False)
    _check_prepared(prepared_path)
    summary={'status':'ACQUIRED_AND_ALIGNED_DIAGNOSTIC_ONLY','plan_sha256':plan['consent_sha256'],
             'worker_result':result,'diagnostic':diagnostic,'master_offset_s':plan['master_offset_s'],
             'duration_s':plan['duration_s'],'acoustic_inference_passes':1,'no_automatic_retry':True,
             'normal_audioflow_timing_installed':False,'alignment_status':'UNVERIFIED','estimated':True,
             'production_ready':False,'publish_ready':False}
    atomic_json(output/'operation.result.json',summary,replace=False)
    return summary
