"""Read-only early discovery for the EXISTING kit front door. No execution/authority.
Only bounded JSON/text metadata and explicit project inputs; never reads credentials.
"""
from pathlib import Path
import json,math,re
MAX=2_000_000

def read_json(path):
 p=Path(path)
 if p.suffix.lower()!='.json' or any(t in p.name.lower() for t in ['.env','credential','secret','password','token']):raise ValueError('Non-control/private input refused')
 if p.is_symlink() or any(a.is_symlink() for a in p.parents) or not p.is_file() or p.stat().st_size>MAX:raise ValueError('Missing, linked or oversized metadata')
 return json.loads(p.read_text(encoding='utf-8'))

def contained(root,rel):
 if not isinstance(rel,str) or not rel or Path(rel).is_absolute() or '..' in Path(rel).parts or '\\' in rel:raise ValueError('Project-relative path required')
 p=Path(root)/rel
 if any(a.is_symlink() for a in [p,*p.parents] if a.is_relative_to(root)):raise ValueError('Linked project input refused')
 if not p.resolve().is_relative_to(Path(root).resolve()):raise ValueError('Project input escapes root')
 return p

def lesson_context(root,stage,data,journal_path):
 out={'canonical_ids':[],'project_entries':0,'project_journal_status':'ABSENT','actions':[],'errors':[]}
 for path,canonical in [(Path(journal_path),True),(Path(root)/'EXPERIENCE_JOURNAL.jsonl',False)]:
  if not path.exists():continue
  try:
   if path.is_symlink() or path.stat().st_size>MAX:raise ValueError('Invalid journal metadata')
   entries=[json.loads(s) for s in path.read_text().splitlines() if s.strip()]
   if not all(isinstance(e,dict) for e in entries):raise ValueError('Invalid journal rows')
   if canonical:out['canonical_ids']=[e['id'] for e in entries]
   else:out.update(project_entries=len(entries),project_journal_status='READ_NOT_AUTHORITY')
  except (OSError,ValueError,KeyError,TypeError):out['errors'].append('Canonical journal invalid' if canonical else 'Project journal invalid; preserve it')
 for row in data.get('lesson_applications',[]):
  if stage=='auto' or stage in row['stages']:
   if set(row['lessons']).issubset(out['canonical_ids']):out['actions'].append(row)
   else:out['errors'].append('Lesson implementation refers to absent journal ID')
 return out

def discover(root,host=None,audio_config=None):
 root=Path(root).resolve();findings=[];details={}
 def add(code,stage,state,action):findings.append({'code':code,'stage':stage,'state':state,'action':action})
 config=None;selected_host=host
 config_rel=audio_config or ('audio.project.json' if (root/'audio.project.json').exists() else None)
 if config_rel:
  try:
   config=read_json(contained(root,config_rel))
   if not isinstance(config,dict):raise ValueError('Not object')
   selected_host=host or config.get('diagnostic_host')
   tts=config.get('tts',{});align=config.get('alignment',{})
   if not isinstance(tts,dict) or not isinstance(align,dict):raise ValueError('Not object')
   # Values are never printed: only selected identity presence. Environment/key fields are ignored.
   details['audio_selection']={'config':config_rel,'model_explicit':bool(tts.get('model')),'voice_explicit':bool(tts.get('voice')),'alignment_provider_selected':bool(align.get('provider'))}
   if not tts.get('model') or not tts.get('voice'):add('AUDIO_IDENTITY_INCOMPLETE','audio','MISSING','Select exact model/voice before acquisition; existing master reuse remains a distinct route')
   if align.get('provider')=='faster_whisper_local':
    rel=align.get('model_path')
    if not rel:add('ASR_MODEL_LOCATION','audio','MISSING','Resolve the selected local model location; no download or another alignment branch implied')
    else:
     try:
      model=contained(root,rel)
      add('ASR_MODEL_METADATA','audio','PRESENT_NOT_LOADED' if model.is_dir() else 'MISSING','Model presence does not establish successful load or word accuracy')
     except ValueError:add('ASR_MODEL_LOCATION','audio','UNVERIFIED','Selected external model requires explicit isolated allowlist; do not copy caches into the kit')
   elif align.get('provider')=='words_import':
    try:exists=contained(root,align.get('words_file')).is_file()
    except (ValueError,TypeError):exists=False
    if not exists:add('WORD_IMPORT','audio','MISSING','Imported words must exist before selected alignment; do not synthesize to repair an ASR-only issue')
   workspace=config.get('workspace','.audioflow')
   try:
    work=contained(root,workspace)
    if (work/'master.wav').is_file() or (work/'audio-lock.json').is_file():add('EXISTING_AUDIO','audio','PRESENT_NOT_VALIDATED','Inspect original lock, attempts and master before any new acquisition; no retry or replacement inferred')
   except ValueError:add('AUDIO_WORKSPACE','audio','INVALID','Resolve the project-contained workspace without resetting attempts')
  except (OSError,ValueError,TypeError,KeyError):add('AUDIO_CONFIG','audio','INVALID','Preserve and repair supplied audio metadata; no key file is inspected')
 else:add('AUDIO_SELECTION','audio','NOT_SELECTED','Acquisition and alignment capability are not yet established; not a blocker to local story drafting')
 if selected_host is None:
  try:
   if (root/'PROJECT.json').is_file():selected_host=read_json(root/'PROJECT.json').get('host')
  except (OSError,ValueError,AttributeError):pass
 if selected_host is None and (root/'04_REMOTION_EPISODE').is_dir():selected_host='04_REMOTION_EPISODE'
 if selected_host:
  try:
   target=contained(root,selected_host)
   import runtime_env
   if (target/'runtime-selection.json').is_file():
    selection=runtime_env.validate_host(target);details['host_profile']='PINNED_MANIFESTS_MATCH_NOT_RUNTIME_READY'
    if selection.get('exact_setup_required'):
     if not any((target/n).is_file() for n in ('exact-setup.json','runtime-reuse.json')):add('EXACT_SETUP','candidate','MISSING','Use canonical run.py setup --project PROJECT: discover and verify existing runtime first; --fetch only if absent and currently permitted; no version substitutions')
     else:
      add('EXACT_SETUP','candidate','RECORDED_REVERIFY_BEFORE_DISPATCH','Guarded execution revalidates installed bytes, exact versions and local smoke evidence; marker alone is not readiness')
      # Read the binding metadata only. Never rewrite it, inspect credentials,
      # attach dependencies, or silently retry installation during startup.
      if (target/'runtime-reuse.json').is_file():
       try:
        binding=read_json(target/'runtime-reuse.json')
        recorded=binding.get('host') if isinstance(binding,dict) else None
        if not isinstance(recorded,str) or not Path(recorded).is_absolute():
         raise ValueError('Invalid recorded host')
        if Path(recorded).resolve()!=target.resolve():
         add('RUNTIME_BINDING_LOCATION','candidate','RELOCATED_BINDING_NOT_READY','Preserve the original binding and attempts. This host moved from its recorded location; consult the runtime recovery section of WORKING_RECIPE.md before canonical setup. Do not edit the host pointer or delete markers to force attachment.')
       except (OSError,ValueError,TypeError,RuntimeError):
        add('RUNTIME_BINDING_LOCATION','candidate','INVALID_OR_UNREADABLE','Preserve runtime-reuse.json and diagnose the actual binding; no fallback or marker deletion is authorized.')
   else:add('RUNTIME_SELECTION','candidate','MISSING','Record/adopt a supported profile explicitly; never migrate an existing host silently')
   package=read_json(target/'package.json')
   if not isinstance(package,dict) or not all(isinstance(package.get(k,{}),dict) for k in ['dependencies','devDependencies']):raise ValueError('Invalid package metadata')
   deps=package.get('dependencies',{})|package.get('devDependencies',{})
   installed={}
   for name in ['remotion','@remotion/cli','react','react-dom','typescript']:
    path=target/'node_modules'/name/'package.json'
    # Only these fixed known package metadata files may resolve installed dependency links.
    try:
     real=path.resolve()
     if not real.is_file() or real.stat().st_size>MAX:raise ValueError('Absent')
     row=json.loads(real.read_text());version=row.get('version');want=deps.get(name)
     installed[name]='VERSION_MATCH_METADATA_ONLY' if want and version==want else 'PIN_MISMATCH'
    except (OSError,ValueError,AttributeError):installed[name]='MISSING'
   details['installed_package_metadata']=installed
   if any(v!='VERSION_MATCH_METADATA_ONLY' for v in installed.values()):add('HOST_DEPENDENCIES','candidate','MISSING_OR_MISMATCH','Use exact declared profile; no import/install/upgrade is performed by this report')
   meta=read_json(target/'src/data/meta.json')
   if not isinstance(meta,dict):raise ValueError('Invalid host metadata')
   if meta.get('duration_policy')=='adaptive-understanding.v1':
    required=['01_SCRIPT.md','01_SCRIPT.duration-plan.json','01_SCRIPT.text-lock.json','01_SCRIPT.duration-review.json','reviews/text.json']
    missing=[n for n in required if not contained(target,n).is_file()]
    if missing:
     details['host_duration_dependencies_missing']=missing
     add('HOST_DURATION_DEPENDENCIES','candidate','FUTURE_DEPENDENCY','Before opening/candidate preflight, resolve required host-local script/plan/lock/review dependencies: '+', '.join(missing)+'. Reuse existing exact evidence at the required paths; do not fabricate reviews, issue a new Text Lock or repeat unchanged audits merely to fill paths.')
   if meta.get('production_profile')=='authored-explanatory-svg@1':
    if not (target/'src/data/production-profile.json').is_file():add('HOST_AUDIO_PROFILE','audio','MISSING','Resolve the source profile before acquiring audio')
    if not (target/'src/data/master-audio-identity.json').is_file():add('MASTER_IDENTITY','candidate','FUTURE_DEPENDENCY','Create from actual decoded master after acquisition, never fabricate before audio')
   if not (target/'src/data/motion-plan.json').is_file():add('MOTION_PLAN','candidate','MISSING','Complete whole-episode plan before audio; audit it again against actual master clock')
   add('ACTUAL_CLOCK_REPLAN','candidate','RECHECK_AFTER_AUDIO','run.py audio audit-clock --host HOST --timing TIMING; report all changed windows before installation, never silently scale schedules')
  except (OSError,ValueError,TypeError,KeyError):add('HOST_METADATA','candidate','INVALID','Inspect actual supplied host/profile metadata; preserve source and existing approvals')
 else:add('RENDER_HOST','candidate','NOT_SELECTED','Select/create host from existing pinned profile early; do not infer feasibility from package presence')
 add('EXECUTION_BOUNDARY','audio','UNVERIFIED','Metadata is not an isolation test. Reuse matching real evidence if available; otherwise establish isolated runtime/import/browser/local-audio-fetch capability within authorized scope before dependencies execute')
 add('FINAL_AV_REVIEW','delivery','FUTURE_DEPENDENCY','Actual candidate must exist before whole-file review; formal review and experimental owner scope remain distinct')
 from research_stage import project_status
 research=project_status(root);details['research_stage']=research
 if not research['ready_for_research_review']:add('YOUTUBE_RESEARCH_DEPENDENCY','inputs',research['status'],research['owner_message_fa'] or research['reason'] or 'Finish owner-subtitle-dependent research; local drafts are not stage completion')
 from adaptive_duration import project_status as duration_status
 duration=duration_status(root);details['adaptive_duration']=duration
 if duration['status']!='ADAPTIVE_PLAN_STRUCTURALLY_READY':add('ADAPTIVE_DURATION_PLAN','inputs',duration['status'],'Plan the shortest complete narrative before B audit/audio; 9-10 minutes is a reference, not padding/compression. '+duration.get('reason',''))
 return {'verification':'READ_ONLY_METADATA_AND_DEPENDENCY_DISCOVERY','findings':findings,'details':details,'can_continue_local_authoring':not any(x['state']=='INVALID' for x in findings),'runtime_import_or_workload_executed':False,'external_calls':0,'approval_created':False}
