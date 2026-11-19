"""Owner-supplied subtitle stop for the existing Research Brief; stdlib, no network.
Readiness is byte/provenance consistency, NOT truth, independent review or authority.
No API key, caption fetching, waiver, synthetic native gate or account-state writes.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,html,json,re,sys,zipfile
BASE=Path(__file__).resolve().parent
if (BASE/'TOOLS').is_dir():sys.path.insert(0,str(BASE/'TOOLS'))
SCHEMA='ledger.youtube-research.v1'
COMPARISON='ledger.youtube-comparison.v1'
MAX=12*1024*1024
H=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def text(v):return isinstance(v,str) and bool(v.strip())
def safe(root,name):
 need(isinstance(name,str) and text(name),'Project-relative evidence path required')
 p=PurePosixPath(name)
 need(not p.is_absolute() and '..' not in p.parts and '\\' not in name and p.as_posix()==name,'Unsafe research evidence path')
 from checkpoint_safety import private
 need(not private(name),'Private evidence path refused')
 path=Path(root)/name
 need(not any(x.is_symlink() for x in [path,*path.parents] if x.is_relative_to(root)),'Linked research input refused')
 need(path.resolve().is_relative_to(Path(root).resolve()),'Research input escapes project')
 return path
def raw_file(root,name,files=None):
 if files is None:
  p=safe(root,name);need(p.is_file() and p.stat().st_size<=MAX,'Missing/oversized research evidence: '+str(name));raw=p.read_bytes()
 else:
  # Pack loader already checks safe member names and aggregate size.
  need(isinstance(name,str) and name in files,'Missing research pack evidence: '+str(name));raw=files[name]
 need(len(raw)<=MAX,'Oversized research evidence')
 from checkpoint_safety import screen_bytes
 screen_bytes(name,raw)
 return raw
def obj(raw):
 from research_bridge import strict_json
 return strict_json(raw.decode('utf-8-sig'))
def norm(s):return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',s)).split())
def subtitles(raw,fmt):
 need(fmt in {'srt','vtt','txt'},'Only owner SRT/VTT/TXT accepted')
 s=raw.decode('utf-8-sig');need('\x00' not in s,'Binary subtitle refused')
 if fmt=='txt':body=norm(s);segments=None
 else:
  if fmt=='vtt':need(s.lstrip().startswith('WEBVTT'),'VTT header missing')
  rows=[];starts=[]
  def clock(t):
   parts=t.replace(',','.').split(':');need(len(parts) in (2,3),'Invalid subtitle clock')
   nums=list(map(float,parts));need(all(v>=0 for v in nums) and nums[-1]<60 and nums[-2]<60,'Invalid subtitle clock')
   return nums[-1]+60*nums[-2]+(3600*nums[-3] if len(nums)==3 else 0)
  # Whitespace-only VTT lines are payload, not blank block separators.
  separator=r'(?:\r?\n){2,}' if fmt=='vtt' else r'\r?\n\s*\r?\n'
  for block in re.split(separator,s.strip()):
   lines=block.splitlines();ix=next((i for i,l in enumerate(lines) if '-->' in l),None)
   if ix is None:
    need(fmt=='vtt' and (block.startswith(('WEBVTT','NOTE','STYLE','REGION'))),'Cue without time range');continue
   match=re.fullmatch(r'\s*((?:\d+:)?\d{2}:\d{2}[.,]\d{3})\s*-->\s*((?:\d+:)?\d{2}:\d{2}[.,]\d{3})(?:\s+.*)?',lines[ix])
   need(match is not None,'Invalid subtitle cue')
   a,b=map(clock,match.groups());need(a<b and (not starts or a>=starts[-1]),'Reversed/unordered subtitle cue')
   raw_cue=' '.join(lines[ix+1:]);cue=norm(raw_cue);starts.append(a)
   # WebVTT permits zero cue components (W3C WebVTT 4.2.2). Preserve and
   # validate original cue clocks, but omit truly empty VTT payloads from
   # textual evidence. SRT/tag-only/whole-empty content still fails closed.
   if fmt=='vtt' and not raw_cue.strip():continue
   need(text(cue),'Empty subtitle cue');rows.append(cue)
  need(bool(rows),'No subtitle cues');body=norm(' '.join(rows));segments=len(rows)
 need(len(body)>=24,'Empty/truncated subtitle content; supply actual full transcript')
 return {'text':body,'text_sha256':H(body.encode()),'segments':segments}
def reference(root,ref,files=None):
 need(isinstance(ref,dict) and set(ref)=={'file','sha256'} and re.fullmatch('[0-9a-f]{64}',str(ref['sha256'])),'Invalid evidence identity')
 raw=raw_file(root,ref['file'],files);need(H(raw)==ref['sha256'],'Changed research evidence: '+ref['file']);return raw
def refs(audit):
 out=[]
 if isinstance(audit,dict):
  if isinstance(audit.get('search'),dict):out.append(audit['search'].get('evidence'))
  out.append(audit.get('comparison'))
  for row in audit.get('videos',[]):
   if isinstance(row,dict) and isinstance(row.get('transcript'),dict):out.append(row['transcript'].get('evidence'))
 return [r['file'] for r in out if isinstance(r,dict) and isinstance(r.get('file'),str)]
def video(row):
 need(isinstance(row,dict) and set(row)=={'video_id','title','url','language','transcript'},'Selected video fields invalid')
 need(re.fullmatch(r'[A-Za-z0-9_-]{11}',str(row['video_id'])),'Invalid selected video ID')
 need(row['url']=='https://www.youtube.com/watch?v='+row['video_id'],'Video URL/ID mismatch')
 need(text(row['title']) and len(row['title'])<=240 and '\n' not in row['title'],'Video title required')
 need(re.fullmatch(r'[A-Za-z]{2,3}(?:-[A-Za-z0-9]+)*',str(row['language'])),'Declared subtitle language required')
def result(state,missing=None,reason=None):
 rows=missing or [];ready=state=='SUBTITLES_AND_COMPARISON_READY'
 message='برای ادامهٔ ارزیابی ویدیوها، فایل کامل زیرنویس این موارد را بفرست؛ SRT، VTT یا متن، با شناسهٔ ویدیو و زبان مشخص:' if rows else None
 if rows:message+='\n'+'\n'.join(f"{i}. {r['title']} — {r['url']} — زبان: {r['language']} — ID: {r['video_id']}" for i,r in enumerate(rows,1))
 return {'schema':SCHEMA,'status':state,'ready_for_research_review':ready,'research_complete':False,'production_authorized':False,'independent_review':'NOT_GRANTED_BY_SUBTITLE_CHECK','owner_request':rows,'owner_message_fa':message,'reason':reason,'allowed_while_waiting':'Independent historical/source research and clearly provisional notes only; do not mark research complete or lock text/acquire narration/render.','network_calls':0,'automatic_transcript_acquisition':False,'waiver_supported':False}
def evaluate(record,root=None,files=None):
 a=record.get('youtube_audit')
 if a is None:return result('WAITING_VIDEO_SELECTION',reason='YouTube episode research requires an actual bounded video selection and traceable search/metadata evidence; 0/0 is not completion. Reuse valid supplied data first; request access only if fresh authorized metadata is actually needed.')
 need(isinstance(a,dict) and set(a)=={'schema','search','videos','comparison'} and a['schema']==SCHEMA,'Invalid YouTube research state; no legacy/waiver fallback')
 search=a['search'];need(isinstance(search,dict) and set(search)=={'method','observed_at','queries','evidence','limitations'},'Search evidence fields invalid')
 need(search['method'] in {'youtube_data_api','owner_supplied_metadata','existing_verified_export','public_metadata'} and text(search['observed_at']) and text(search['limitations']),'Actual metadata provenance required')
 need(isinstance(search['queries'],list) and bool(search['queries']) and all(text(q) for q in search['queries']),'Actual search/selection scope required')
 reference(root,search['evidence'],files)
 vs=a['videos'];need(isinstance(vs,list) and 1<=len(vs)<=20,'At least one selected video; no silent 0/0 bypass')
 need(len({v.get('video_id') for v in vs if isinstance(v,dict)})==len(vs),'Duplicate selected video')
 missing=[];bound={};texts={};used_transcripts=set()
 for v in vs:
  video(v);t=v['transcript']
  if t is None:missing.append({k:v[k] for k in ['video_id','title','url','language']});continue
  need(isinstance(t,dict) and set(t)=={'video_id','language','supplied_by','coverage','format','evidence','text_sha256','segments'},'Invalid transcript receipt')
  need(t['video_id']==v['video_id'] and t['language']==v['language'] and t['supplied_by'] in {'owner','agent'} and t['coverage']=='full','Transcript video/language/origin/full-coverage mismatch')
  raw=reference(root,t['evidence'],files);need(Path(t['evidence']['file']).suffix.lower()=='.'+t['format'],'Subtitle file/format mismatch')
  need(t['evidence']['sha256'] not in used_transcripts,'One transcript cannot silently cover multiple selected videos');used_transcripts.add(t['evidence']['sha256'])
  parsed=subtitles(raw,t['format']);need(t['text_sha256']==parsed['text_sha256'] and t['segments']==parsed['segments'],'Transcript content identity changed')
  bound[v['video_id']]=t['evidence']['sha256'];texts[v['video_id']]=parsed['text']
 if missing:return result('WAITING_OWNER_TRANSCRIPTS',missing,'Do not run caption download/yt-dlp/timedtext/ASR; batch these exact links and STOP the dependent research stage.')
 if a['comparison'] is None:return result('WAITING_CONTENT_COMPARISON',reason='All owner files are present. Read the actual transcripts and record a source-bound content comparison before advancing.')
 review=obj(reference(root,a['comparison'],files))
 need(isinstance(review,dict) and set(review)=={'schema','transcripts','videos','treatment_difference','limitations'} and review['schema']==COMPARISON,'Invalid comparison report')
 need(review['transcripts']==bound,'Comparison is stale or covers another transcript/video set')
 rows=review['videos'];need(isinstance(rows,list) and len(rows)==len(vs) and {x.get('video_id') for x in rows if isinstance(x,dict)}==set(bound),'Comparison must cover every selected video')
 for row in rows:
  need(isinstance(row,dict) and set(row)=={'video_id','opening_promise','covered_topics','unanswered_or_not_established','quote','limitations'},'Incomplete video comparison')
  need(all(text(row[k]) for k in ['opening_promise','unanswered_or_not_established','quote','limitations']),'Comparison needs actual scoped observations')
  need(isinstance(row['covered_topics'],list) and bool(row['covered_topics']) and all(text(s) for s in row['covered_topics']),'Covered topics required')
  need(norm(row['quote']) in texts[row['video_id']],'Comparison quote absent from supplied transcript')
 need(text(review['treatment_difference']) and text(review['limitations']),'Treatment difference and limitations required; no forced omission claim')
 d=result('SUBTITLES_AND_COMPARISON_READY');d['video_ids']=list(bound);d['transcript_sha256']=bound;d['limitations']='File/declared video-language identity and exact quoted text checked; full semantic coverage, owner provenance and market/source truth are not authenticated.';return d
def read_brief(root,brief):
 from research_bridge import section
 raw=raw_file(root,brief);return raw,section(raw,'RESEARCH TO STORY')
def status(root,brief):
 try:return evaluate(read_brief(root,brief)[1],Path(root))
 except (OSError,ValueError,KeyError,TypeError,UnicodeError) as e:return result('BLOCKED_INVALID_RESEARCH_EVIDENCE',reason=str(e))
def project_status(root,brief=None):
 root=Path(root).resolve()
 try:
  if brief:return status(root,brief)
  for control in ['PROJECT.json','OFFLINE_AUTHORING.json']:
   if not (root/control).exists():continue
   d=obj(raw_file(root,control))
   if control=='OFFLINE_AUTHORING.json':return status(root,d['brief'])
   if isinstance(d.get('local_research'),dict) and not d.get('research_pack'):return status(root,d['local_research']['brief'])
   ref=d.get('research_pack')
   if not ref:return result('WAITING_RESEARCH_BINDING',reason='Actual original research EpisodePack required; local files are not handoff completion.')
   raw=reference(root,ref)
   import io
   with zipfile.ZipFile(io.BytesIO(raw)) as z:
    names=z.namelist();need(len(names)==len(set(names)) and sum(i.file_size for i in z.infolist())<=64*1024*1024,'Invalid/oversized research pack')
    from evidence_tools import validate_member_names
    from research_bridge import section
    validate_member_names(names);files={n:z.read(n) for n in names};briefs=[n for n in names if re.fullmatch(r'Episode_Research_Brief_.*\.md',n)]
    need(len(briefs)==1,'One canonical research brief required');return evaluate(section(files[briefs[0]],'RESEARCH TO STORY'),files=files)
  candidates=sorted(root.glob('Episode_Research_Brief_*.md'))
  need(len(candidates)<=1,'Ambiguous briefs; choose actual current project/brief explicitly')
  return status(root,candidates[0].name) if candidates else result('WAITING_VIDEO_SELECTION',reason='Start YouTube research before production setup. Select relevant video links using permitted metadata or supplied evidence; request missing credentials only when needed. No API request is made by startup.')
 except (OSError,ValueError,KeyError,TypeError,UnicodeError,zipfile.BadZipFile) as e:return result('BLOCKED_INVALID_RESEARCH_EVIDENCE',reason=str(e))
def require_project_ready(root):
 d=project_status(root)
 if not d['ready_for_research_review']:raise ValueError(d['status']+': '+(d['owner_message_fa'] or d['reason'] or 'Research evidence missing'))
 return d
def require_for_script(path):
 path=Path(path).resolve();roots=[p for p in list(path.parents)[:6] if (p/'PROJECT.json').exists() or (p/'OFFLINE_AUTHORING.json').exists()]
 if roots and (roots[0]/'PROJECT.json').exists():
  c=obj((roots[0]/'PROJECT.json').read_bytes())
  if c.get('front_policy')=='timeledger.front.v31':
   from front_research import require_research
   return require_research(roots[0])
 return require_project_ready(roots[0] if roots else path.parent)
def commit(root,brief,before,record):
 from research_bridge import section
 from project_workflow import atomic
 raw=before.decode('utf-8-sig');tail=raw.split('## RESEARCH TO STORY\n',1)[1]
 match=re.match(r'\s*```json\n(.*?)\n```(?:\n|$)',tail,re.S);need(match is not None,'Research block missing')
 old=match.group(1);after=raw.replace(old,json.dumps(record,ensure_ascii=False,indent=2),1).encode()
 p=safe(root,brief);need(p.read_bytes()==before,'Research brief changed during update; no commit')
 if after==before:return
 # Preserve each replaced brief as immutable, non-authoritative source history.
 backup=safe(root,'.ledger/research-stage/brief-'+H(before)+'.md');backup.parent.mkdir(parents=True,exist_ok=True)
 if backup.exists():need(backup.read_bytes()==before,'Conflicting research history')
 else:
  with backup.open('xb')as f:f.write(before)
 atomic(p,after)
def select(root,brief,selection_file):
 before,record=read_brief(root,brief);selection=obj(raw_file(root,selection_file))
 need(isinstance(selection,dict) and set(selection)=={'search','videos'},'Selection file needs search provenance and selected videos')
 a={'schema':SCHEMA,'search':selection['search'],'videos':selection['videos'],'comparison':None}
 need(all(isinstance(v,dict) and v.get('transcript') is None for v in a['videos']),'New selection must not predeclare imported transcripts')
 state=evaluate({'youtube_audit':a},Path(root))
 need(state['status']=='WAITING_OWNER_TRANSCRIPTS','Valid video selection required')
 existing=record.get('youtube_audit')
 if existing is not None:
  need(existing['search']==a['search'] and [{k:v[k] for k in v if k!='transcript'}for v in existing['videos']]==[{k:v[k] for k in v if k!='transcript'}for v in a['videos']],'Selection is already bound; do not remove missing videos/reset evidence to bypass the stop. Use an explicit reviewed new brief version for a changed research scope.')
  return status(root,brief)
 record['youtube_audit']=a;commit(root,brief,before,record);return status(root,brief)
def import_transcript(root,brief,video_id,file,language,owner_supplied=False):
 need(owner_supplied is True,'Only actually owner-supplied files may be imported; no auto-download/ASR route')
 before,record=read_brief(root,brief);a=record.get('youtube_audit');need(isinstance(a,dict),'Select videos first')
 evaluate(record,Path(root));rows=[v for v in a['videos'] if v['video_id']==video_id];need(len(rows)==1,'Video was not selected')
 v=rows[0];need(language==v['language'],'Transcript language differs from selected video language')
 raw=raw_file(root,file);fmt=Path(file).suffix.lower().lstrip('.');p=subtitles(raw,fmt)
 t={'video_id':video_id,'language':language,'supplied_by':'owner','coverage':'full','format':fmt,'evidence':{'file':file,'sha256':H(raw)},'text_sha256':p['text_sha256'],'segments':p['segments']}
 if v['transcript'] is not None:need(v['transcript']==t,'Existing imported transcript differs; preserve it. Explicit reviewed brief revision required, never silently overwrite.')
 else:
  v['transcript']=t
  evaluate(record,Path(root))
  commit(root,brief,before,record)
 return status(root,brief)
def import_agent_transcript(root,brief,video_id,file,language):
 before,record=read_brief(root,brief);a=record.get('youtube_audit');need(isinstance(a,dict),'Select videos first')
 evaluate(record,Path(root));rows=[v for v in a['videos'] if v['video_id']==video_id];need(len(rows)==1,'Video was not selected')
 v=rows[0];need(language==v['language'],'Transcript language differs from selected video language')
 raw=raw_file(root,file);fmt=Path(file).suffix.lower().lstrip('.');p=subtitles(raw,fmt)
 t={'video_id':video_id,'language':language,'supplied_by':'agent','coverage':'full','format':fmt,'evidence':{'file':file,'sha256':H(raw)},'text_sha256':p['text_sha256'],'segments':p['segments']}
 if v['transcript'] is not None:need(v['transcript']==t,'Existing imported transcript differs; preserve it. Explicit reviewed brief revision required, never silently overwrite.')
 else:
  v['transcript']=t
  evaluate(record,Path(root))
  commit(root,brief,before,record)
 return status(root,brief)
def bind_comparison(root,brief,file):
 before,record=read_brief(root,brief);d=evaluate(record,Path(root));need(d['status'] in {'WAITING_CONTENT_COMPARISON','SUBTITLES_AND_COMPARISON_READY'},'Import all selected owner transcripts before comparison')
 raw=raw_file(root,file);ref={'file':file,'sha256':H(raw)}
 if record['youtube_audit']['comparison'] is not None:need(record['youtube_audit']['comparison']==ref,'Comparison already bound; no silent replacement')
 record['youtube_audit']['comparison']=ref;ready=evaluate(record,Path(root));need(ready['ready_for_research_review'],'Comparison incomplete');commit(root,brief,before,record);return ready
def owner_provenance(root,brief,supply_date,retrieval_method,original_download_date=None):
 from research_bridge import OWNER_TRANSCRIPT_PROVENANCE,validate_owner_transcript_transfer
 _,record=read_brief(root,brief);ready=evaluate(record,Path(root))
 need(ready['ready_for_research_review'],'Complete the selected owner transcript comparison first')
 project=obj(raw_file(root,'PROJECT.json'));run_key=project.get('run_key');need(text(run_key),'Project Run Key required')
 rows=[]
 for v in record['youtube_audit']['videos']:
  t=v['transcript']
  rows.append({'video_id':v['video_id'],'video_url':v['url'],'title':v['title'],
               'retrieval_method':retrieval_method,'supply_date':supply_date,
               'original_download_date':original_download_date,
               'transcript_file':t['evidence']['file'],'sha256':t['evidence']['sha256']})
 doc={'schema':'ledger.owner-transcript-provenance.v1','run_key':run_key,'origin':'owner_supplied','transcripts':rows}
 raw=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
 files={OWNER_TRANSCRIPT_PROVENANCE:raw}
 for row in rows:files[row['transcript_file']]=raw_file(root,row['transcript_file'])
 validated=validate_owner_transcript_transfer(files,run_key,f'{len(rows)}/{len(rows)}','COMPLETE',record['youtube_audit'])
 path=safe(root,OWNER_TRANSCRIPT_PROVENANCE);path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(path.read_bytes()==raw,'Existing owner provenance differs; preserve prior evidence')
 else:
  with path.open('xb') as f:f.write(raw)
 return {'schema':'ledger.owner-transcript-provenance.v1','status':'RECORDED',
         'file':OWNER_TRANSCRIPT_PROVENANCE,'sha256':H(raw),'transcript_evidence':validated,
         'ready_for_research_review':True,'research_complete':False,'production_authorized':False,'network_calls':0}
def agent_provenance(root,brief,retrieval_date,retrieval_method):
 from research_bridge import AGENT_TRANSCRIPT_PROVENANCE,validate_agent_transcript_transfer
 _,record=read_brief(root,brief);ready=evaluate(record,Path(root))
 need(ready['ready_for_research_review'],'Complete the selected agent-fetched transcript comparison first')
 if (Path(root)/'PROJECT.json').exists():run_key=obj(raw_file(root,'PROJECT.json')).get('run_key')
 else:run_key=record.get('run_key')
 need(text(run_key),'Project Run Key required')
 rows=[]
 for v in record['youtube_audit']['videos']:
  t=v['transcript'];need(t['supplied_by']=='agent','Agent provenance requires agent-fetched transcripts')
  rows.append({'video_id':v['video_id'],'video_url':v['url'],'title':v['title'],
               'retrieval_method':retrieval_method,'retrieval_date':retrieval_date,
               'transcript_file':t['evidence']['file'],'sha256':t['evidence']['sha256']})
 doc={'schema':'ledger.agent-transcript-provenance.v1','run_key':run_key,'origin':'agent_fetched','transcripts':rows}
 raw=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
 files={AGENT_TRANSCRIPT_PROVENANCE:raw}
 for row in rows:files[row['transcript_file']]=raw_file(root,row['transcript_file'])
 validated=validate_agent_transcript_transfer(files,run_key,f'{len(rows)}/{len(rows)}','COMPLETE',record['youtube_audit'])
 path=safe(root,AGENT_TRANSCRIPT_PROVENANCE);path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(path.read_bytes()==raw,'Existing agent provenance differs; preserve prior evidence')
 else:
  with path.open('xb') as f:f.write(raw)
 return {'schema':'ledger.agent-transcript-provenance.v1','status':'RECORDED',
         'file':AGENT_TRANSCRIPT_PROVENANCE,'sha256':H(raw),'transcript_evidence':validated,
         'ready_for_research_review':True,'research_complete':False,'production_authorized':False,'network_calls':0}
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
 for cmd in ['status','select','import-transcript','bind-comparison','owner-provenance','agent-provenance']:
  x=s.add_parser(cmd);x.add_argument('project');x.add_argument('--brief',required=cmd!='status')
  if cmd=='select':x.add_argument('--selection',required=True)
  if cmd in {'import-transcript','bind-comparison'}:x.add_argument('--file',required=True)
  if cmd=='import-transcript':x.add_argument('--video-id',required=True);x.add_argument('--language',required=True);x.add_argument('--owner-supplied',action='store_true',help='Declare actual user-provided full file; never generated/downloaded captions');x.add_argument('--agent-fetched',action='store_true',help='Declare actual agent-retrieved full file (owner decision 2026-11-19); never label owner-supplied or native')
  if cmd=='agent-provenance':
   x.add_argument('--retrieval-date',required=True,help='Date the agent retrieved the transcripts (YYYY-MM-DD)')
   x.add_argument('--retrieval-method',required=True,help='Actual retrieval method, e.g. yt-dlp subtitle download')
  if cmd=='owner-provenance':
   x.add_argument('--supply-date','--date',dest='supply_date',required=True,help='Date the owner supplied the transcript to the kit (YYYY-MM-DD), NOT the original download date')
   x.add_argument('--original-download-date',default=None,help='Owner-stated original download date (YYYY-MM-DD), or exactly unknown (owner-stated); omit if not stated')
   x.add_argument('--retrieval-method',required=True,help='Actual owner-declared retrieval method')
 a=p.parse_args(argv)
 try:
  root=Path(a.project).resolve()
  if a.command=='status':d=project_status(root,a.brief)
  elif a.command=='select':d=select(root,a.brief,a.selection)
  elif a.command=='import-transcript':
   need(a.owner_supplied!=a.agent_fetched,'Declare exactly one transcript origin: --owner-supplied or --agent-fetched')
   d=import_transcript(root,a.brief,a.video_id,a.file,a.language,True) if a.owner_supplied else import_agent_transcript(root,a.brief,a.video_id,a.file,a.language)
  elif a.command=='bind-comparison':d=bind_comparison(root,a.brief,a.file)
  elif a.command=='agent-provenance':d=agent_provenance(root,a.brief,a.retrieval_date,a.retrieval_method)
  else:d=owner_provenance(root,a.brief,a.supply_date,a.retrieval_method,a.original_download_date)
 except (OSError,ValueError,KeyError,TypeError,UnicodeError)as e:d=result('BLOCKED_INVALID_RESEARCH_EVIDENCE',reason=str(e))
 print(json.dumps(d,ensure_ascii=False,indent=2));return 0 if d['ready_for_research_review'] else 2
if __name__=='__main__':sys.exit(main())
