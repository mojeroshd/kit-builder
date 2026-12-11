"""Explicit client contracts. Configuration is not consent, review or budget authority."""
import copy,hashlib,json,re
from pathlib import Path
SCHEMA='ledger.client-profile.v1'
def read(path):
 p=Path(path)
 if p.is_symlink() or not p.is_file() or p.stat().st_size>1024*1024:raise ValueError('Regular bounded client profile file required')
 return json.loads(p.read_text(encoding='utf-8-sig'))
def validate(data):
 p=copy.deepcopy(data)
 if not isinstance(p,dict) or p.get('schema')!=SCHEMA or not isinstance(p.get('id'),str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}',p['id']):raise ValueError('Explicit supported client profile and stable id required')
 if set(p)-{'schema','id','display_name','audience','narration','publication','limits'}:raise ValueError('Client profile cannot carry project history, approvals, permissions or budgets')
 a=p.get('audience',{});n=p.get('narration',{});u=p.get('publication',{})
 if isinstance(a,dict) and set(a)-{'primary','language','require_us_connection'}:raise ValueError('Unknown audience contract field')
 if isinstance(n,dict) and set(n)-{'voice','style'}:raise ValueError('Narration configuration cannot carry authority')
 if isinstance(u,dict) and set(u)-{'title_count','thumbnail_count','thumbnail_width','thumbnail_height','thumbnail_format','thumbnail_extension','financial_disclaimer_required'}:raise ValueError('Unknown publication contract field')
 if not isinstance(a,dict) or not all(isinstance(a.get(k),str) and a[k].strip() for k in ['language','primary']) or type(a.get('require_us_connection')) is not bool:raise ValueError('Explicit client audience/language/connection rule required')
 if not isinstance(n,dict) or not all(isinstance(n.get(k),str) and n[k].strip() for k in ['voice','style']):raise ValueError('Explicit client narration voice and style required')
 if not isinstance(u,dict) or any(type(u.get(k)) is not int or not 1<=u[k]<=10000 for k in ['title_count','thumbnail_count','thumbnail_width','thumbnail_height']):raise ValueError('Explicit positive publication counts/dimensions required')
 if u['title_count']>20 or u['thumbnail_count']>20:raise ValueError('Publication counts exceed safe supported contract')
 if (u.get('thumbnail_format'),u.get('thumbnail_extension')) not in [('JPEG','.jpg'),('PNG','.png'),('WEBP','.webp')]:raise ValueError('Unsupported explicit thumbnail format/extension pair')
 if type(u.get('financial_disclaimer_required')) is not bool:raise ValueError('Explicit financial disclaimer rule required')
 return p
def default():
 here=Path(__file__).resolve().parent
 config=here/'CHANNEL_PROFILE.json'
 if not config.exists():config=here.parents[1]/'config/shared/CHANNEL_PROFILE.json'
 data=read(config)
 policy=here/'CHANNEL_VOICE_POLICY.json'
 if not policy.exists():policy=here.parents[2]/'../docs/archive/TOOLCHAIN-RULES/reference/shared/CHANNEL_VOICE_POLICY.json'
 voice=read(policy)
 if data.pop('narration_source',None)!='CHANNEL_VOICE_POLICY.json':raise ValueError('Current channel must bind its canonical voice policy')
 data['narration']={k:voice[k] for k in ['voice','style']}
 return validate(data)
def load(path):return validate(read(path))
def bound(root,ref):
 root=Path(root).resolve()
 if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:raise ValueError('Hash-bound client profile required')
 rel=ref['file']
 if not isinstance(rel,str) or not rel or '\\' in rel or Path(rel).is_absolute() or '..' in Path(rel).parts:raise ValueError('Project-local client profile required')
 p=root/rel
 if not p.resolve().is_relative_to(root) or any(x.is_symlink() for x in [p,*p.parents] if x.is_relative_to(root)):raise ValueError('Unsafe client profile path')
 if hashlib.sha256(p.read_bytes()).hexdigest()!=ref['sha256']:raise ValueError('Client profile hash changed; explicitly rebind and review affected inputs')
 return load(p)
def tts_preflight(cfg,profile):
 p=validate(profile);n=p['narration']
 if cfg.get('voice')!=n['voice'] or cfg.get('style')!=n['style']:raise ValueError('TTS voice/style must exactly match the bound client profile before transport')
 return p


def for_inputs(paths, explicit=None):
 """CLI consumer boundary: nearest adopted project wins; never substitute a default
 for an absent/stale adopted binding. Resolve from actual input locations, not cwd.
 """
 roots={}
 for value in paths:
  start=Path(value).resolve().parent
  for parent in [start,*start.parents]:
   project=parent/'PROJECT.json'
   if project.exists() or project.is_symlink():
    cfg=read(project)
    if cfg.get('channel_contract'):
     if cfg.get('schema')!='ledger.project-workflow.v1' or cfg['channel_contract']!='ledger.channel-brief.v1':raise ValueError('Unsupported adopted project contract')
     roots[parent]=cfg
    break  # A nearer non-adopted project is still a boundary.
 if len(roots)>1:raise ValueError('Gate inputs belong to different adopted projects')
 if roots:
  root,cfg=next(iter(roots.items()));profile=bound(root,cfg.get('client_profile'))
  if explicit is not None and load(explicit)!=profile:raise ValueError('CLI profile cannot override the adopted project binding')
  # All input paths must belong to the selected project, including paths without a PROJECT ancestor.
  if any(not Path(v).resolve().is_relative_to(root) for v in paths):raise ValueError('Gate input is outside the adopted project')
  return profile
 return load(explicit) if explicit is not None else default()
