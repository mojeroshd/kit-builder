"""Project configuration, immutable audio identity and strict text/acoustic binding."""
from __future__ import annotations
import hashlib, io, json, math, os, re, stat, subprocess, tempfile, unicodedata, wave
from pathlib import Path

class Blocked(ValueError): pass

def sha(data): return hashlib.sha256(data).hexdigest()
def canonical(value): return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def fingerprint(value): return sha(canonical(value))
def file_sha(path):
    # Prepared ASR weights may be GBs: hash actual bytes in bounded memory, not metadata.
    p=Path(path);before=p.stat();h=hashlib.sha256();count=0
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk);count+=len(chunk)
    after=p.stat()
    identity=lambda st:(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
    if count!=before.st_size or identity(before)!=identity(after):raise Blocked('Input changed while hashing; retry planning only after it is stable')
    return h.hexdigest()

def model_digest(path):
    folder=Path(path)
    if not folder.is_dir() or folder.is_symlink():raise Blocked('Local model directory is required; no automatic download')
    def inventory():
        result=[]
        for p in sorted(folder.rglob('*')):
            if p.is_symlink():raise Blocked('Prepared model tree must not contain symlinks')
            mode=p.stat().st_mode
            if stat.S_ISDIR(mode):continue
            if not stat.S_ISREG(mode):raise Blocked('Prepared model tree must contain regular files only')
            result.append(p)
        if not result:raise Blocked('Prepared model directory must contain actual local files')
        return result
    files=inventory();rows=[{'path':p.relative_to(folder).as_posix(),'sha256':file_sha(p)} for p in files]
    if files!=inventory():raise Blocked('Model inventory changed while hashing')
    return fingerprint({'schema_version':'audioflow.model-tree.v1','files':rows})

def alignment_inputs(project):
    adapter=project['config']['alignment'];kind=adapter['provider']
    try:
        return {'imported_words_sha256':file_sha(local(project['root'],adapter.get('words_file'))) if kind=='words_import' else None,
                'local_model_sha256':model_digest(local(project['root'],adapter.get('model_path'))) if kind=='faster_whisper_local' else None}
    except OSError:raise Blocked('Cannot verify current alignment input files; no cached proposal may be installed') from None

def reject_constant(value): raise Blocked('Non-finite JSON numbers are not allowed')
def read_json(path):
    try: return json.loads(Path(path).read_text(encoding='utf-8-sig'),parse_constant=reject_constant)
    except (OSError,ValueError) as e: raise Blocked('Cannot read valid JSON input') from e

def local(root,rel):
    if not isinstance(rel,str) or not rel or '\\' in rel: raise Blocked('Invalid project-relative path')
    p=Path(rel)
    if p.is_absolute() or '..' in p.parts: raise Blocked('Use a contained project-relative path')
    root=Path(root).resolve();out=root/p
    if not out.resolve().is_relative_to(root) or any(x.is_symlink() for x in [out,*out.parents] if x.is_relative_to(root)):
        raise Blocked('Symlink or escaping project path prohibited')
    return out

def atomic_json(path,value,replace=True):
    raw=canonical(value)+b'\n';atomic_bytes(path,raw,replace)
def atomic_bytes(path,raw,replace=True):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    if p.is_symlink() or (p.exists() and not replace): raise Blocked('Refusing to overwrite an existing artifact')
    fd,name=tempfile.mkstemp(prefix='.audioflow-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(raw)
        if not replace and p.exists():raise Blocked('Artifact changed during write')
        os.replace(name,p)
    finally:
        if os.path.exists(name):os.unlink(name)

def finite(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def jsround(x):
    if not finite(x) or x<0:raise Blocked('Invalid nonnegative frame value')
    n=math.floor(x);return n+int(x-n>=.5)

def no_embedded_secrets(value):
    if isinstance(value,dict):
        for k,v in value.items():
            if k.lower() in {'api_key','apikey','authorization','access_token','secret','password'}:raise Blocked('Secrets belong in a private env file, not project JSON')
            no_embedded_secrets(v)
    elif isinstance(value,list):
        for v in value:no_embedded_secrets(v)

def load_project(path):
    path=Path(path).resolve();cfg=read_json(path);no_embedded_secrets(cfg)
    if not isinstance(cfg,dict) or cfg.get('schema_version')!='audioflow.project.v1':raise Blocked('Unknown project schema')
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}',cfg.get('project_id','')):raise Blocked('Use a stable project ID, not content-specific naming assumptions')
    if not isinstance(cfg.get('language'),str) or not re.fullmatch(r'auto|[a-z]{2,3}',cfg['language']):raise Blocked('Explicit language or auto is required')
    fps=cfg.get('fps')
    if not isinstance(fps,int) or isinstance(fps,bool) or not 1<=fps<=120:raise Blocked('FPS must be an explicit integer from 1 to 120')
    root=path.parent;source=local(root,cfg.get('spans_file'));doc=read_json(source)
    rows=doc.get('spans') if isinstance(doc,dict) else doc
    if not isinstance(rows,list) or not rows:raise Blocked('Input needs nonempty spans with shot_id/narration')
    ids=set()
    for s in rows:
        if not isinstance(s,dict) or not isinstance(s.get('shot_id'),str) or not s['shot_id'].strip() or s['shot_id'] in ids or not isinstance(s.get('narration'),str) or not s['narration'].strip():raise Blocked('Invalid/duplicate source ID or empty narration')
        ids.add(s['shot_id'])
    workspace=local(root,cfg.get('workspace','.audioflow'))
    if workspace==root or source.is_relative_to(workspace) or path.is_relative_to(workspace):raise Blocked('Workspace must not contain configuration or locked source')
    gap=cfg.get('stitch',{}).get('gap_ms',0)
    if not isinstance(gap,int) or isinstance(gap,bool) or not 0<=gap<=10000:raise Blocked('Stitch gap must be explicit integer milliseconds from 0 to 10000')
    aliases=cfg.get('comparison_aliases',{})
    if not isinstance(aliases,dict) or any(not isinstance(k,str) or not k or not isinstance(v,str) or not v for k,v in aliases.items()):raise Blocked('Comparison aliases must explicitly map nonempty source phrases to spoken text')
    if cfg.get('comparison_mode','legacy') not in {'legacy','token_decimal_v1'}:raise Blocked('Unknown comparison mode')
    align=cfg.get('alignment',{})
    if not isinstance(align,dict) or align.get('provider') not in {'words_import','faster_whisper_local','openai_whisper','groq_whisper'}:raise Blocked('Explicit supported alignment adapter required')
    if align['provider']=='openai_whisper' and align.get('model')!='whisper-1':raise Blocked('This adapter only supports whisper-1 word timestamps; use another tested adapter for another model')
    if align['provider']=='groq_whisper':
        from .groq_acquisition import _config
        _config({k:v for k,v in align.items() if k!='max_requests'},cfg['language'])
        if 'max_requests' in align and (type(align['max_requests']) is not int or align['max_requests']<1):raise Blocked('Explicit positive ASR request cap required')
    cues=cfg.get('cues',[])
    if not isinstance(cues,list):raise Blocked('Project cues must be an explicit list')
    cueids=set()
    for cue in cues:
        if not isinstance(cue,dict) or cue.get('shot_id') not in ids or not all(isinstance(cue.get(k),str) and cue[k] for k in ['id','quote','display']) or cue['id'] in cueids:raise Blocked('Invalid or duplicate project cue')
        cueids.add(cue['id']);owner=next(s for s in rows if s['shot_id']==cue['shot_id']);occ=cue.get('occurrence',0)
        if not isinstance(occ,int) or isinstance(occ,bool) or not 0<=occ<len(list(re.finditer(re.escape(cue['quote']),owner['narration']))):raise Blocked('Project cue must identify a literal locked-source phrase')
    for item in [cfg.get('tts',{}),align]:
        if 'api_key_env' in item and not re.fullmatch(r'[A-Z][A-Z0-9_]*',item['api_key_env']):raise Blocked('Invalid secret environment variable name')
    for name in ['entry_frames','min_read_frames']:
        v=cfg.get('motion',{}).get(name)
        if v is not None and (not isinstance(v,int) or isinstance(v,bool) or v<1):raise Blocked('Motion endpoints must be explicit positive frame counts')
    return {'path':path,'root':root,'config':cfg,'spans':rows,'document':doc,'workspace':workspace,
            'source_sha256':fingerprint([{'shot_id':s['shot_id'],'narration':s['narration']} for s in rows]),'config_sha256':fingerprint(cfg)}

def channel_project(project):
    """No silent legacy fallback below an adopted project. Nested EXECUTION is unsupported.
    Config-relative inventory/recovery is still allowed; never migrate paths or consent here.
    An unadopted child PROJECT cannot hide an adopted ancestor.
    """
    root=Path(project['root']).resolve()
    for parent in (root,*root.parents):
        marker=parent/'PROJECT.json'
        if not marker.exists():continue
        if marker.is_symlink():raise Blocked('Symlink project authority prohibited')
        adopted=read_json(marker)
        if not isinstance(adopted,dict):raise Blocked('Invalid enclosing project authority')
        if adopted.get('channel_contract'):
            if parent!=root:
                raise Blocked('Nested AudioFlow execution beneath an adopted project is not supported; no legacy fallback. Use a project-root configuration with explicitly rebound contained paths and a new exact plan; no automatic migration or request.')
            return adopted
    return None

def read_private_env(path,names):
    # Plain dotenv assignments only: no eval, expansion, shell, interpolation or exports.
    values={}
    if not names:return values
    if path is not None:
        original=Path(path)
        p=original.resolve()
        if not p.is_file() or original.is_symlink():raise Blocked('Private env file must be a regular local file')
        for line in p.read_text(encoding='utf-8-sig').splitlines():
            line=line.strip()
            if not line or line.startswith('#'):continue
            m=re.fullmatch(r'([A-Z][A-Z0-9_]*)\s*=\s*(.*)',line)
            if not m:raise Blocked('Private env supports simple NAME=value assignments only')
            key,val=m.groups()
            if val[:1] in {'"',"'"}:
                if len(val)<2 or val[-1]!=val[0]:raise Blocked('Unclosed private env quote')
                val=val[1:-1]
            if any(x in val for x in ['\n','\r','\x00','$(','${','`']):raise Blocked('No shell expansion in private env')
            if key in values:raise Blocked('Duplicate private env name')
            if key in names:values[key]=val
    for name in names:
        if name not in values and os.environ.get(name):values[name]=os.environ[name]
        if not values.get(name) or any(c.isspace() for c in values[name]):raise Blocked('Required private service credential is missing or malformed')
    return values

def pcm_wav_info(source):
    """Validate available PCM frames, not just declared header duration. Never repair bytes."""
    try:
        handle=io.BytesIO(source) if isinstance(source,(bytes,bytearray)) else Path(source).open('rb')
        with handle as f:
            f.seek(0,2);size=f.tell();f.seek(0);header=f.read(12)
            if len(header)!=12 or header[:4]!=b'RIFF' or header[8:]!=b'WAVE' or int.from_bytes(header[4:8],'little')+8>size:raise Blocked('PCM WAV is incomplete or has an invalid RIFF header')
            f.seek(0)
            with wave.open(f,'rb') as w:
                frames,rate,channels,width=w.getnframes(),w.getframerate(),w.getnchannels(),w.getsampwidth()
                if w.getcomptype()!='NONE' or frames<1 or rate<1 or channels<1 or width not in {1,2,3,4}:raise Blocked('Only complete nonempty supported PCM WAV is accepted')
                left=frames
                while left:
                    n=min(left,65536);raw=w.readframes(n)
                    if len(raw)!=n*channels*width:raise Blocked('PCM WAV sample frames are incomplete; refusing header-only duration')
                    left-=n
                if w.readframes(1):raise Blocked('PCM WAV contains an incomplete trailing sample frame')
                return {'duration_seconds':frames/rate,'sample_rate':rate,'channels':channels,'sample_width':width}
    except (OSError,wave.Error,EOFError,ValueError) as exc:
        if isinstance(exc,Blocked):raise
        raise Blocked('PCM WAV is incomplete or unsupported; no repair or conversion attempted') from None

def probe_audio(path):
    p=Path(path)
    with p.open('rb') as f:header=f.read(12)
    if p.suffix.lower()=='.wav' or (header[:4]==b'RIFF' and header[8:12]==b'WAVE'):
        return pcm_wav_info(p)  # Invalid WAV NEVER falls through to ffprobe duration.
    try:
        from .host import decoded_identity
        identity=decoded_identity(p,'probe',p.name,'probe')
        duration=identity['decoded_samples']/identity['sample_rate']
    except (OSError,subprocess.SubprocessError,ValueError,KeyError) as e:raise Blocked('Non-WAV audio needs a working ffprobe; no duration is guessed') from e
    if not finite(duration) or duration<=0:raise Blocked('Invalid decoded audio duration')
    return {'duration_seconds':duration,'sample_rate':None,'channels':None,'sample_width':None}

def norm(text):
    text=unicodedata.normalize('NFKC',text).casefold();out=[]
    for i,c in enumerate(text):
        if c.isalnum() or unicodedata.category(c).startswith('M') or c in '$€£¥%¢<>+=':out.append(c)
        elif c in '.,/-–' and ((i and text[i-1].isdigit()) or (i+1<len(text) and text[i+1].isdigit())):
            # Preserve data punctuation, not a final sentence period.
            if c in '.,' and not (i and i+1<len(text) and text[i-1].isdigit() and text[i+1].isdigit()):continue
            out.append(c)
    return ''.join(out)

def source_stream(rows,aliases):
    text=[];origins=[]
    def literal(raw,start,end,si):
        for pos in range(start,end):
            c=raw[pos];canon=norm(c)
            if c in '.,' and pos>0 and pos+1<len(raw) and raw[pos-1].isdigit() and raw[pos+1].isdigit():canon=c
            elif c in '/-–' and ((pos>0 and raw[pos-1].isdigit()) or (pos+1<len(raw) and raw[pos+1].isdigit())):canon=c
            text.extend(canon);origins.extend([(si,pos,pos+1)]*len(canon))
    for si,s in enumerate(rows):
        raw=s['narration'];matches=[]
        for key,value in aliases.items():
            for m in re.finditer(r'(?<!\w)'+re.escape(key)+r'(?!\w)',raw,flags=re.IGNORECASE):matches.append((m.start(),m.end(),value))
        matches.sort();last=0
        for a,b,value in matches:
            if a<last:raise Blocked('Overlapping comparison aliases need explicit disambiguation')
            literal(raw,last,a,si);canon=norm(value)
            if not canon:raise Blocked('Comparison alias cannot erase source content')
            text.extend(canon);origins.extend([(si,a,b)]*len(canon));last=b
        literal(raw,last,len(raw),si)
    return ''.join(text),origins

def tts_turns(project):
    rows=project['spans'];groups=project['config'].get('tts',{}).get('turn_groups')
    if groups is None:groups=[[s['shot_id'] for s in rows]]
    if not isinstance(groups,list) or not groups or any(not isinstance(g,list) or not g for g in groups):raise Blocked('TTS turn groups must be nonempty ordered ID groups')
    if [sid for group in groups for sid in group]!=[s['shot_id'] for s in rows]:raise Blocked('TTS turn groups must cover source IDs exactly once in order')
    byid={s['shot_id']:s['narration'] for s in rows}
    return [{'turn_id':f'turn-{i:06d}','span_ids':group,'text':'\n\n'.join(byid[sid] for sid in group)} for i,group in enumerate(groups)]

def validate_words(words,duration,allow_numeric_fragments=False):
    if not isinstance(words,list) or not words:raise Blocked('Actual word timestamps are required')
    prev=0
    for w in words:
        if not isinstance(w,dict) or not isinstance(w.get('word'),str) or not (norm(w['word']) or (allow_numeric_fragments and w['word'].strip() in {'.',','})):raise Blocked('Invalid acoustic word')
        a,b=w.get('start'),w.get('end')
        if not finite(a) or not finite(b) or a<prev or b<=a or b>duration:raise Blocked('Word timestamps must be finite, ordered, positive and inside this audio')
        prev=b

def align_exact(rows,words,duration,aliases,fps,explicit_cues=None,comparison_mode='legacy'):
    if comparison_mode not in {'legacy','token_decimal_v1'}:raise Blocked('Unknown comparison mode')
    validate_words(words,duration,allow_numeric_fragments=comparison_mode=='token_decimal_v1')
    if comparison_mode=='token_decimal_v1':
        from .comparison import comparison_record
        comparison=comparison_record(rows,words,aliases)
        script,origins,heard,which=(comparison[k] for k in ['source_stream','source_origins','heard_stream','heard_token_indices'])
    else:
        script,origins=source_stream(rows,aliases);heard=[];which=[]
        for wi,w in enumerate(words):
            chars=norm(w['word']);heard.extend(chars);which.extend([wi]*len(chars))
        heard=''.join(heard)
    if not script or script!=heard:raise Blocked('Locked transcript and heard words differ; review ASR/text/explicit comparison aliases. No interpolation or silent omission.')
    span_positions=[[] for _ in rows]
    for i,(si,a,b) in enumerate(origins):span_positions[si].append(i)
    timed=[]
    for si,s in enumerate(rows):
        ii=span_positions[si]
        if not ii:raise Blocked('A source span has no acoustic mapping')
        a=words[which[ii[0]]]['start'];b=words[which[ii[-1]]]['end']
        if timed and a<timed[-1]['end_seconds']:raise Blocked('One heard word crosses a source span boundary; explicit reviewed segmentation is required')
        timed.append({'shot_id':s['shot_id'],'narration':s['narration'],'start_seconds':a,'end_seconds':b,'start_frame':jsround(a*fps),'end_frame':jsround(b*fps)})
    specifications=[]
    for si,s in enumerate(rows):
        # Literal digit quantities only; project cues supply arbitrary language/semantic phrases.
        for prefix in re.finditer(r'[+\-−$€£¥][+\-−$€£¥\s]*(?=\d)', s['narration']):
            if not re.fullmatch(r'(?:[+\-−][$€£¥]?|[$€£¥][+\-−]?)', prefix.group()):
                raise Blocked('Ambiguous or unsupported signed quantity prefix; no partial cue extraction')
        for mi,m in enumerate(re.finditer(r'(?<![\w.])(?:[+\-−][$€£¥]?|[$€£¥][+\-−]?|)\d[\d,]*(?:\.\d+)?(?:[%¢]|[-–/]\d+(?:\.\d+)?)?(?:[A-Za-z]+)?',s['narration'])):
            specifications.append({'id':f"{s['shot_id']}.number.{mi}",'shot_id':s['shot_id'],'quote':m.group(),'display':m.group(),'a':m.start(),'b':m.end(),'automatic':True})
    for c in explicit_cues or []:
        if not isinstance(c,dict) or c.get('shot_id') not in {s['shot_id'] for s in rows} or not all(isinstance(c.get(k),str) and c[k] for k in ['id','quote','display']):raise Blocked('Invalid project cue specification')
        si=next(i for i,s in enumerate(rows) if s['shot_id']==c['shot_id']);raw=rows[si]['narration'];occ=c.get('occurrence',0)
        matches=list(re.finditer(re.escape(c['quote']),raw))
        if not isinstance(occ,int) or isinstance(occ,bool) or not 0<=occ<len(matches):raise Blocked('Cue quote/occurrence does not identify a source phrase')
        m=matches[occ];specifications=[x for x in specifications if not(x['shot_id']==c['shot_id'] and x['a']>=m.start() and x['b']<=m.end() and x.get('automatic'))]
        specifications.append({**c,'a':m.start(),'b':m.end()})
    seen=set();cues=[]
    for c in specifications:
        if c['id'] in seen:raise Blocked('Duplicate cue ID')
        seen.add(c['id']);si=next(i for i,s in enumerate(rows) if s['shot_id']==c['shot_id'])
        positions=[i for i,(owner,a,b) in enumerate(origins) if owner==si and a<c['b'] and b>c['a']]
        if not positions:raise Blocked('Cue has no heard-word mapping')
        first,last=which[positions[0]],which[positions[-1]]
        a=words[first]['start'];b=words[last]['end']
        cues.append({'id':c['id'],'span_id':c['shot_id'],'spoken_quote':c['quote'],'display':c['display'],'spoken_anchor_seconds':a,'spoken_end_seconds':b,'start_frame':jsround(a*fps),'end_frame':jsround(b*fps),'anchor_status':'UNVERIFIED'})
    return timed,cues
