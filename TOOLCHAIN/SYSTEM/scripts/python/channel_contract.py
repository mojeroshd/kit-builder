"""Explicit new-project editorial/sequence preflight; no network/render/approval writing.
Declarations and hashes are consistency evidence, not reviewer authentication or taste QA.
"""
from pathlib import Path
import argparse,hashlib,json,math,re,sys,zipfile
SCHEMA='ledger.channel-brief.v1'
SVG='authored-explanatory-svg@1'
PHASES=('plan','before-audio','before-preview','before-candidate','before-final')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 def number(text):
  value=float(text)
  if not math.isfinite(value):raise ValueError('Nonfinite JSON')
  return value
 return json.loads(p.read_text(),parse_float=number,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('Nonfinite JSON')))
def safe(root,rel):
 if not isinstance(rel,str) or not rel or '\\' in rel or Path(rel).is_absolute() or '..' in Path(rel).parts:raise ValueError('Project-local path required')
 p=root/rel
 if not p.resolve().is_relative_to(root) or any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(root)):raise ValueError('Unsafe project path')
 if any(x.lower()=='.env' or x.lower().startswith('.env.') or x.lower().endswith(('.key','.pem','.p12','.pfx')) for x in Path(rel).parts):raise ValueError('Private evidence forbidden')
 if not p.is_file():raise ValueError('Missing evidence: '+rel)
 return p

def research_pack_check(path, run_key, require_native=False,project_root=None):
 tools = Path(__file__).resolve().parent/'TOOLS'
 sys.path.insert(0,str(tools if tools.is_dir() else Path(__file__).resolve().parent))
 try:
  import research_bridge
  return research_bridge.inspect_pack(path,run_key,require_native=require_native,project_root=project_root)
 finally:
  sys.path.pop(0)


def render_context(host, phase):
 """Resolve an explicitly adopted project and enforce its actual channel phase.
 Legacy standalone hosts remain legacy; absence never grants new-project permission.
 """
 host=Path(host).resolve()
 for parent in host.parents:
  project=parent/'PROJECT.json'
  if not project.is_file():continue
  c=load(project)
  rel=c.get('host')
  if not isinstance(rel,str) or not rel or '\\' in rel or Path(rel).is_absolute() or '..' in Path(rel).parts:
   raise ValueError('Unsafe enclosing PROJECT host binding')
  lexical=parent/rel
  if any(x.is_symlink() for x in (lexical,*lexical.parents) if x.is_relative_to(parent)):
   raise ValueError('Symlink project host binding')
  if lexical.resolve()!=host:continue
  if not c.get('channel_contract'):
   return {'mode':'LEGACY_PROJECT_NOT_MIGRATED','project_root':str(parent),'project_sha256':sha(project),'approval':'NOT_GRANTED'}
  if c['channel_contract']!=SCHEMA:raise ValueError('Unknown enclosing channel contract')
  result=inspect(parent,phase)
  if result['errors']:raise ValueError('Channel '+phase+': '+'; '.join(result['errors']))
  return {'mode':'CHANNEL_PHASE_CONSISTENT','phase':phase,'project_root':str(parent),
          'project_sha256':sha(project),'brief_sha256':sha(parent/'CHANNEL_BRIEF.json'),
          'checked_receipts':result['checked_receipts'],'approval':'NOT_GRANTED'}
 return {'mode':'LEGACY_STANDALONE_NOT_MIGRATED','approval':'NOT_GRANTED'}


def preview_execution_check(root, c):
 """New opt-in projects bind reviewed preview bytes to current presentation inputs.
 Later CHANNEL_BRIEF review pointers are deliberately not recursive source inputs.
 """
 host=safe(root,c['host']+'/src/data/meta.json').parents[2]
 gate=load(safe(root,c['host']+'/out/GATE_FULL_PREVIEW.json'))
 e=gate.get('execution',{})
 if gate.get('errors')!=[] or e.get('schema')!='ledger.render-execution.v1' or e.get('status')!='COMPLETED' or e.get('renderer_exit')!=0 or e.get('output_file')!='out/guarded-full-preview.mp4':
  raise ValueError('Actual completed full-preview execution binding required')
 if e.get('output_sha256')!=sha(safe(root,c['host']+'/out/guarded-full-preview.mp4')):
  raise ValueError('Reviewed preview differs from actual render execution bytes')
 import importlib.util
 spec=importlib.util.spec_from_file_location('_preview_workflow',Path(__file__).with_name('project_workflow.py'))
 w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 w.validate_render_completion(host,host/'out/GATE_FULL_PREVIEW.json')
 current={'host/'+rel:value for rel,value in w.presentation_files(host).items()}
 inputs=e.get('input_scope',{})
 if inputs.get('deferred_windows'):raise ValueError('A partial diagnostic scope cannot establish full-preview acceptance')
 if inputs.get('host_files')!=current:raise ValueError('Reviewed preview source changed; review current-source media, not stale output')
 expected={n:h for n,h in w.snapshot(root,c)['files'].items() if not n.startswith(c['host']+'/') and n!='CHANNEL_BRIEF.json'}
 if inputs.get('project_inputs')!=expected:raise ValueError('Reviewed preview script/research/project inputs changed')



def opening_execution_check(root,c,ref):
 import project_workflow as w
 d=load(safe(root,ref['file']));refs=d.get('inputs',[])
 media=c['host']+'/out/guarded-diagnostic.mp4'
 if {'file':media,'sha256':sha(safe(root,media))} not in refs:raise ValueError('Opening acceptance must bind actual sample bytes')
 attempts=[x for x in refs if x['file'].startswith(c['host']+'/out/render-receipts/')]
 if len(attempts)!=1:raise ValueError('Opening acceptance requires one immutable execution receipt')
 p=safe(root,attempts[0]['file'])
 # Read-only opening evidence is disjoint from the candidate output being created.
 # The candidate guard already owns .render.lock during before-candidate checks.
 # Whole-candidate acceptance below NEVER permits a live lock.
 w.validate_render_completion(root/c['host'],p,allow_locked=True)
 gate=load(p);e=gate['execution'];cmd=e.get('command',[])
 ranges=[x.split('=',1)[1] for x in cmd if isinstance(x,str) and x.startswith('--frames=')]
 if e.get('output_file')!='out/guarded-diagnostic.mp4' or len(ranges)!=1 or not re.fullmatch(r'0-\d+',ranges[0]):raise ValueError('Actual frame-zero opening render required')
 fps=load(safe(root,c['host']+'/src/data/timing.json'))['fps']
 if int(ranges[0].split('-')[1])+1>float(fps)*60:raise ValueError('Opening sample exceeds 60 seconds')
 return gate

def candidate_owner_acceptance(root,c,evidence,required_record=None):
 """Revalidate the existing mode-aware user record, not a generic PASS label.
 The decision document explicitly binds media, execution and owner review bytes.
 It is recorded AFTER brief evidence is finalized, avoiding a source-hash cycle.
 This is cooperative manual evidence or an actual detached signature, never both.
 """
 import project_workflow as w
 from artifact_security import authorized_kind
 media=c['host']+'/out/guarded-episode.mp4'
 media_ref={'file':media,'sha256':sha(safe(root,media))}
 owner_ref=evidence['owner_candidate_acceptance']
 owner=load(safe(root,owner_ref['file']))
 if sha(safe(root,owner_ref['file']))!=owner_ref['sha256']:raise ValueError('Owner review receipt changed')
 attempts=[x for x in owner.get('inputs',[]) if x.get('file','').startswith(c['host']+'/out/render-receipts/')]
 if len(attempts)!=1:raise ValueError('Owner decision needs exact immutable candidate execution')
 attempt=attempts[0]
 if sha(safe(root,attempt['file']))!=attempt['sha256']:raise ValueError('Owner decision execution changed')
 expected={'schema':'ledger.candidate-owner-decision.v1','decision':'ACCEPT',
           'media':media_ref,'execution_receipt':attempt,'owner_candidate_acceptance':owner_ref}
 current=w.snapshot(root,c)['sha256']
 for row in w.review_records(root,current,"evidence"):
  if not (row.get('role')=='user' and row.get('scope')=='final-acceptance'
          and row.get('current_source') and row.get('record_integrity') and row.get('media_integrity')
          and row.get('media_sha256')==media_ref['sha256'] and authorized_kind(row.get('authenticity'))):continue
  rel='.ledger/reviews/'+row['id']+'.json';p=safe(root,rel);ref={'file':rel,'sha256':sha(p)}
  if required_record is not None and ref!=required_record:continue
  record=load(p)
  if record.get('media_file')!=media:continue
  try:decision=load(safe(root,record['record_file']))
  except (OSError,ValueError,KeyError,TypeError):continue
  if isinstance(decision,dict) and all(decision.get(k)==v for k,v in expected.items()):return ref
 raise ValueError('Current mode-verified owner final-acceptance required for exact candidate media/execution/review; generic PASS is not authorization')

def candidate_execution_check(root,c,evidence):
 import project_workflow as w
 host=root/c['host'];media=c['host']+'/out/guarded-episode.mp4'
 rows=[]
 for name in ('full_candidate_av_review','owner_candidate_acceptance'):
  d=load(safe(root,evidence[name]['file']));refs=d.get('inputs',[])
  if {'file':media,'sha256':sha(safe(root,media))} not in refs:raise ValueError('Whole-candidate receipt must bind exact candidate media')
  attempts=[x for x in refs if x['file'].startswith(c['host']+'/out/render-receipts/')]
  if len(attempts)!=1:raise ValueError('Whole-candidate receipt requires immutable execution binding')
  rows.append(attempts[0])
 if rows[0]!=rows[1]:raise ValueError('Whole reviews refer to different executions')
 p=safe(root,rows[0]['file']);w.validate_render_completion(host,p)
 gate=load(p);e=gate['execution']
 if (gate.get('errors')!=[] or gate.get('result')!='RENDERED_AWAITING_FULL_REVIEW' or gate.get('candidate_policy')!='ledger.single-candidate.v1' or e.get('output_file')!='out/guarded-episode.mp4' or e.get('renderer_exit')!=0 or gate.get('output_profile',{}).get('kind')!='candidate' or gate.get('render_output',{}).get('dimensions_verified') is not True):raise ValueError('Only newly gated native1080 candidate executions can be accepted; diagnostic media cannot be promoted')
 current={'host/'+rel:h for rel,h in w.presentation_files(host).items()};inputs=e.get('input_scope',{})
 if inputs.get('deferred_windows') or inputs.get('host_files')!=current:raise ValueError('Candidate presentation inputs changed or partial scope')
 expected={n:h for n,h in w.snapshot(root,c)['files'].items() if not n.startswith(c['host']+'/') and n!='CHANNEL_BRIEF.json'}
 if inputs.get('project_inputs')!=expected:raise ValueError('Candidate project/script/research inputs changed')
 brief=load(safe(root,'CHANNEL_BRIEF.json'))
 content=hashlib.sha256(json.dumps({k:v for k,v in brief.items() if k!='evidence'},sort_keys=True,separators=(',',':')).encode()).hexdigest()
 if inputs.get('channel_brief_content_sha256')!=content:raise ValueError('Candidate editorial brief changed; only review pointers are nonrecursive')
 here=w.guard_dir() or Path(__file__).parent
 tools={n:sha(here/n) for n in ('project_workflow.py','channel_contract.py','production_guard.py') if (here/n).is_file()}
 if inputs.get('tools')!=tools:raise ValueError('Candidate executing tools changed; no silent receipt migration')
 candidate_owner_acceptance(root,c,evidence)
 return gate

def template(run_key, profile=None, commercial_motion=False):
 import client_profile as CP
 profile=CP.validate(profile) if profile is not None else CP.default()
 result = {'schema':SCHEMA,'run_key':run_key,'audience':{'primary':'US','language':'en','accessibility':'general audience ages 15-90; no finance prerequisites'},'topic':{'title':'','us_connection':'','viewer_stakes':''},'story':{'opening_hook':'','central_promise':'','ending_payoff':'','question_payoff_chain':[]},'terminology':[],'visuals':{'profile':SVG,'direction_policy':'ledger.story-motion.v1','silent_comprehension_policy':'ledger.silent-comprehension.v1','silent_story':{'silent_thesis':'','vocabulary':[]},'treatment':{k:'' for k in ('opening_visual_question','visual_thesis','progression','text_role','anti_slide_test')},'disclosures':[]},'evidence':{}}
 if commercial_motion:
  import commercial_motion_contract as CM
  result['visuals']['commercial_motion_policy']=CM.POLICY
  result['visuals']['commercial_treatment']=CM.blank()
 result['audience'].update({k:profile['audience'][k] for k in ['primary','language']})
 return result

def inspect(root,phase='plan'):
 root=Path(root).resolve();errors=[];warnings=[];checked=[]
 def need(condition,message):
  if not condition:errors.append(message)
 def text(v):return isinstance(v,str) and bool(v.strip())
 try:
  if phase not in PHASES:raise ValueError('Unknown channel phase')
  c=load(safe(root,'PROJECT.json'));b=load(safe(root,'CHANNEL_BRIEF.json'))
  need(b.get('schema')==SCHEMA,'Unsupported channel brief schema')
  need(b.get('run_key')==c.get('run_key'),'Brief/project Run Key mismatch')
  import client_profile as CP
  profile=CP.bound(root,c.get('client_profile'))
  a=b.get('audience',{});need(all(a.get(k)==profile['audience'][k] for k in ['primary','language']),'Audience/language must match the hash-bound client profile')
  need(text(a.get('accessibility')),'Explicit plain-language accessibility target required')
  t=b.get('topic',{});need(all(text(t.get(k)) for k in ('title','viewer_stakes')) and (not profile['audience']['require_us_connection'] or text(t.get('us_connection'))),'Topic needs viewer stakes and the concrete connection required by its client profile')
  s=b.get('story',{});need(all(text(s.get(k)) for k in ('opening_hook','central_promise','ending_payoff')),'Opening hook, central promise and ending payoff required')
  chain=s.get('question_payoff_chain');need(isinstance(chain,list) and bool(chain),'A concrete question/payoff chain is required')
  if isinstance(chain,list):
   for row in chain:need(isinstance(row,dict) and all(text(row.get(k)) for k in ('question','payoff','placement')),'Every open loop needs a real payoff and placement')
  terms=b.get('terminology');need(isinstance(terms,list),'Terminology plan must be an array (empty if no unfamiliar terms)')
  if isinstance(terms,list):
   for row in terms:need(isinstance(row,dict) and all(text(row.get(k)) for k in ('term','plain_english','first_use')),'Each necessary term needs an immediate plain-English explanation and first-use location')
  import visual_direction as VD
  VD.treatment(c,b)
  import commercial_motion as CM
  import silent_comprehension as SC
  SC.treatment(c,b)
  v=b.get('visuals',{});need(v.get('profile')==SVG,'Default new channel host is explicit authored SVG, not legacy cinema; another profile needs a separately reviewed contract change')
  disclosures=v.get('disclosures');need(isinstance(disclosures,list),'Disclosure plan must be an array; clean shared frame is default')
  if isinstance(disclosures,list):
   for row in disclosures:
    need(isinstance(row,dict) and row.get('scope')=='specific-document' and text(row.get('reason')) and isinstance(row.get('span_ids'),list) and bool(row.get('span_ids')) and all(text(x) for x in row.get('span_ids',[])),'Disclosure needs a specific-document scope, reason and actual span IDs; no automatic episode-wide footer')
  if c.get('research_contract'):
   need(c['research_contract']=='ledger.research-story.v1','Unknown research handoff contract')
   ref=c.get('research_pack')
   if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:raise ValueError('Hash-bound original research EpisodePack required before drafting; AI1 prepares it without an owner form-filling ceremony')
   source=safe(root,ref['file'])
   if sha(source)!=ref['sha256']:raise ValueError('Research EpisodePack changed; do not reuse stale source/script review')
   research_pack_check(source,c['run_key'],require_native=c.get('execution_contract')=='ledger.render-execution.v1',project_root=root)
  rank=PHASES.index(phase)
  authoritative=c.get('authoritative',{})
  def authoritative_ref(name):
   ref=authoritative.get(name)
   if not isinstance(ref,dict) or set(ref)!={'file','sha256'} or sha(safe(root,ref['file']))!=ref['sha256']:raise ValueError('Declare current authoritative '+name+' identity in PROJECT.json')
   if name=='script' and ref['file'] not in c.get('inputs',[]):raise ValueError('Authoritative script must be a declared production input')
   if name=='master_audio':
    timing=load(safe(root,c['host']+'/src/data/timing.json'))
    master_sha=timing['audio'].get('sha256')
    if (root/c['host']/'src/data/owner-master-binding.json').exists():
     from owner_master_binding import validate
     master_sha=validate(root/c['host'],timing)['sha256']
    if ref['file']!=c['host']+'/public/'+timing.get('audio',{}).get('file','') or master_sha!=ref['sha256']:raise ValueError('Authoritative master must be the exact consumed locked audio')
   return ref

  evidence=b.get('evidence',{})
  def receipt(name,scope,independent=False):
   ref=evidence.get(name)
   if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:raise ValueError('Hash-bound receipt required: '+name)
   p=safe(root,ref['file'])
   if sha(p)!=ref['sha256']:raise ValueError('Changed receipt: '+name)
   d=load(p)
   from review_domain import check_receipt
   check_receipt(root,c,d)
   if d.get('scope')!=scope or d.get('result')!='PASS':raise ValueError('Missing/failed actual scope: '+name)
   if not text(d.get('limitations')) or d.get('publication_authorized') is not False:raise ValueError('Receipt must disclose limitations and no publication authorization: '+name)
   if independent and (not text(d.get('reviewer_id')) or not text(d.get('producer_id')) or d['reviewer_id']==d['producer_id']):raise ValueError('Distinct actual reviewer required: '+name)
   refs=d.get('inputs')
   if not isinstance(refs,list) or not refs:raise ValueError('Receipt needs current actual input identities: '+name)
   # Risky-visual inputs use the already import-checked presentation identity.
   # Never compare its normalized motion-plan hash to raw file bytes. Other
   # receipt types and extra evidence retain exact raw-byte verification.
   covered={}
   if name=='risky_visual_review':
    import project_workflow as workflow
    covered={c['host']+'/'+n:h for n,h in workflow.presentation_files(root/c['host']).items()}
    covered[c['storyboard']]=sha(safe(root,c['storyboard']))
   for x in refs:
    if not isinstance(x,dict) or set(x)!={'file','sha256'}:raise ValueError('Changed/missing receipt input: '+name)
    actual=safe(root,x['file'])
    expected=covered[x['file']] if x['file'] in covered else sha(actual)
    if expected!=x['sha256']:raise ValueError('Changed/missing receipt input: '+name)
   paths=[x['file'] for x in refs]
   if name=='script_source_review' and c.get('research_contract') and c['research_pack']['file'] not in paths:raise ValueError('Script/source review must bind original research EpisodePack as well as script')
   if name=='script_source_review' and authoritative_ref('script') not in refs:raise ValueError('Script review must bind the authoritative script hash, not a superseded namesake')
   if name=='engineering_preflight' and 'PROJECT.json' not in paths:raise ValueError('Engineering preflight must bind PROJECT.json')
   if name in ('narration_content_review','runtime_policy_check') and authoritative_ref('master_audio') not in refs:raise ValueError(name+' must bind the exact consumed locked master')
   if name=='risky_visual_review':
    if d.get('covered_input_hashes')!=covered or any({'file':n,'sha256':h} not in refs for n,h in covered.items()):raise ValueError('Risky visual review must cover the complete current consequential visual input set; changed inputs require renewed review')
    if c.get('render_policy')=='ledger.single-candidate.v1':
     raw={n:sha(safe(root,n)) for n in covered}
     if d.get('raw_input_hashes')!=raw:raise ValueError('New single-candidate visual review requires exact raw input hashes in addition to normalized presentation coverage; never rewrite old receipts')
   if name=='risky_visual_review' and VD.adopted(c,b):
    plan=load(safe(root,c['host']+'/src/data/motion-plan.json'));VD.review(d,list(plan.get('windows',{})))
    if CM.adopted(c,b):CM.review(d,list(plan.get('windows',{})),'source-prediction')
    if SC.adopted(c,b):SC.source_review(d,list(plan.get('windows',{})))
   if name in ('full_preview_av_review','owner_preview_acceptance') and c.get('host','')+'/out/guarded-full-preview.mp4' not in paths:raise ValueError('Whole-preview receipt must bind the current integrated preview')
   if name in ('full_preview_av_review','owner_preview_acceptance') and c.get('execution_contract')=='ledger.render-execution.v1':preview_execution_check(root,c)
   checked.append(name)
   return d
  if rank>=1:
   receipt('script_source_review','script-source-review',True)
   receipt('engineering_preflight','final-route-feasibility')
  if rank>=2:
   receipt('narration_content_review','actual-narration-content-review')
   receipt('runtime_policy_check','actual-master-duration-policy')
   receipt('risky_visual_review','source-quantity-visual-plan',True)
   host=c.get('host')
   meta=load(safe(root,host+'/src/data/meta.json'))
   if VD.adopted(c,b) and meta.get('visual_direction_policy')!=VD.POLICY:raise ValueError('Actual host must adopt story-motion policy; no silent static fallback')
   if SC.adopted(c,b):
    plan=load(safe(root,c['host']+'/src/data/motion-plan.json'))
    if not SC.host(meta,plan):raise ValueError('Actual host must adopt silent comprehension policy')
    if plan['concept_vocabulary']!=v['silent_story']['vocabulary']:raise ValueError('Actual concept vocabulary differs from the reviewed episode brief')
   if CM.adopted(c,b):
    plan=load(safe(root,c['host']+'/src/data/motion-plan.json'));CM.host(c,b,meta,plan)
   need(meta.get('production_profile')==v.get('profile'),'Actual host profile differs from the declared authored-SVG selection')
   # Warning only: literals cannot establish actual global appearance or scope.
   for rel in ('src/scenes/Visual.tsx','src/scenes/EpisodeVisual.tsx','src/Episode.tsx','src/components/Frame.tsx'):
    p=root/host/rel
    if p.is_file() and re.search(r'SCHEMATIC|NOT AN ORIGINAL DOCUMENT',p.read_text(),re.I):warnings.append('Review actual pixels for persistent disclosure in shared helper: '+rel)
  if phase in ('before-candidate','before-final') and c.get('render_policy')=='ledger.single-candidate.v1':
   receipt('opening_sample_acceptance','owner-opening-sample-acceptance')
   opening_gate=opening_execution_check(root,c,evidence['opening_sample_acceptance'])
   if VD.adopted(c,b):VD.opening(load(safe(root,evidence['opening_sample_acceptance']['file'])),reference=CM.REFERENCE_SHA256 if CM.adopted(c,b) else VD.REFERENCE_SHA256)
   if SC.adopted(c,b):
    covered=opening_gate.get('production_profile',{}).get('coverage',{}).get('checked_windows')
    if not isinstance(covered,list) or not covered or any(not isinstance(x,str) for x in covered) or len(set(covered))!=len(covered) or covered!=list(plan['windows'])[:len(covered)]:raise ValueError('Actual immutable opening execution needs exact checked-window coverage')
    SC.media_review(load(safe(root,evidence['opening_sample_acceptance']['file'])),covered,'opening-sample')
   if CM.adopted(c,b):
    actual=opening_gate.get('production_profile',{}).get('coverage',{}).get('checked_windows')
    if not isinstance(actual,list) or not actual or actual!=list(plan['windows'])[:len(actual)]:raise ValueError('Commercial opening requires actual checked window coverage')
    CM.review(load(safe(root,evidence['opening_sample_acceptance']['file'])),actual,'opening-sample')
  if phase=='before-candidate' and c.get('render_policy')!='ledger.single-candidate.v1':raise ValueError('Single candidate route requires explicit new-project policy; no legacy upgrade')
  if phase=='before-final':
   if c.get('render_policy')=='ledger.single-candidate.v1':
    av=receipt('full_candidate_av_review','full-candidate-audiovisual-review',True)
    if SC.adopted(c,b):SC.media_review(av,list(plan['windows']),'whole-candidate')
    if CM.adopted(c,b):CM.review(av,list(plan['windows']),'whole-candidate')
    receipt('owner_candidate_acceptance','owner-whole-candidate-acceptance')
    candidate_execution_check(root,c,evidence)
   else:
    receipt('full_preview_av_review','full-preview-audiovisual-review',True)
    receipt('owner_preview_acceptance','owner-whole-preview-acceptance')
   warnings.append('Run unchanged final gates and explicit measured/reviewed-estimate policy; this preflight cannot authorize a final render.')
 except (OSError,ValueError,KeyError,TypeError,AttributeError,zipfile.BadZipFile,UnicodeError) as exc:errors.append(str(exc))
 return {'schema':SCHEMA,'phase':phase,'result':'BLOCKED' if errors else 'DECLARATIONS_AND_RECEIPTS_CONSISTENT','errors':errors,'warnings':warnings,'checked_receipts':checked,'reviewer_authenticity':'NOT_AUTHENTICATED_BY_THIS_PREFLIGHT','semantic_quality':'NOT_PROVEN_BY_DECLARATIONS','render_authorized':False,'publish_ready':False}

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['check']);p.add_argument('root');p.add_argument('--phase',choices=PHASES,default='plan');a=p.parse_args(argv);d=inspect(a.root,a.phase);print(json.dumps(d,indent=2));return int(bool(d['errors']))

if __name__=='__main__':
 raise SystemExit(main())
