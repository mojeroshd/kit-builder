"""Explicit provider adapters. Stdlib cloud transport; optional local ASR, no auto-install."""
from __future__ import annotations
import base64, io, json, secrets, urllib.error, urllib.request, wave
from pathlib import Path
from .core import Blocked, canonical, local, validate_words, pcm_wav_info

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise Blocked('Credentialed requests must not redirect')

def request(url,headers,body,timeout=240,max_bytes=128*1024*1024):
    req=urllib.request.Request(url,data=body,headers=headers,method='POST')
    opener=urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req,timeout=timeout) as response:
            raw=response.read(max_bytes+1)
            if len(raw)>max_bytes:raise Blocked('Provider response exceeded configured safety limit')
            return raw
    except urllib.error.HTTPError as e:raise Blocked('Provider HTTP failure '+str(e.code)+'; no retry or estimated fallback') from None
    except (urllib.error.URLError,TimeoutError,OSError):raise Blocked('Provider connection failed; no retry or estimated fallback') from None

def validate_tts_config(cfg):
    if not isinstance(cfg,dict) or cfg.get('provider')!='gemini_interactions_tts':raise Blocked('Select the explicit tested-shape TTS adapter')
    if not all(isinstance(cfg.get(k),str) and cfg[k].strip() for k in ['model','voice','api_key_env']):raise Blocked('Configure a real TTS model, voice and private env name')
    limit=cfg.get('max_characters_per_request')
    if not isinstance(limit,int) or isinstance(limit,bool) or limit<1:raise Blocked('Explicit TTS request text limit required')
    if 'style' in cfg and not isinstance(cfg['style'],str):raise Blocked('TTS style must be separate text metadata')

def gemini_tts(text,cfg,key,send=request):
    validate_tts_config(cfg)
    if len(text)>cfg['max_characters_per_request']:raise Blocked('Source span exceeds configured provider turn limit; split the source explicitly before generation')
    content={'type':'text','text':text}
    if cfg.get('style'):content['annotations']=[{'type':'speech_metadata','style':cfg['style']}]
    payload={'model':cfg['model'],'input':[{'type':'user_input','content':[content]}],
             'response_format':{'type':'audio','mime_type':'audio/wav'},
             'generation_config':{'speech_config':[{'voice':cfg['voice']}]}}
    raw=send('https://generativelanguage.googleapis.com/v1beta/interactions',{'x-goog-api-key':key,'Content-Type':'application/json'},canonical(payload))
    try:
        doc=json.loads(raw);parts=[c for step in doc['steps'] if step.get('type')=='model_output' for c in step.get('content',[]) if c.get('type')=='audio']
        if len(parts)!=1:raise Blocked('Unsupported TTS audio-part count: '+str(len(parts))+'; expected exactly one; no selection, concatenation or automatic retry')
        data=base64.b64decode(parts[0]['data'],validate=True)
        pcm_wav_info(data)
        return data
    except Blocked as e:raise Blocked('TTS response was not a complete valid PCM WAV; '+str(e)) from None
    except (KeyError,TypeError,ValueError,AttributeError,wave.Error,EOFError):raise Blocked('TTS response was not a complete valid PCM WAV; no guessed header or resampling') from None

def openai_words(audio,cfg,language,key,send=request):
    if cfg.get('model')!='whisper-1':raise Blocked('This adapter requires whisper-1 word timestamps')
    p=Path(audio)
    if p.stat().st_size>25_000_000:raise Blocked('Cloud ASR upload exceeds 25 MB; use local ASR or an explicit reviewed partitioning adapter')
    if p.suffix.lower() not in {'.mp3','.mp4','.mpeg','.mpga','.m4a','.wav','.webm'}:raise Blocked('Audio format is unsupported by this ASR adapter')
    boundary='audioflow-'+secrets.token_hex(20);parts=[]
    fields={'model':'whisper-1','response_format':'verbose_json','timestamp_granularities[]':'word'}
    if language!='auto':fields['language']=language
    for name,value in fields.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    mime={'.wav':'audio/wav','.mp3':'audio/mpeg','.m4a':'audio/mp4','.mp4':'audio/mp4','.webm':'audio/webm'}.get(p.suffix.lower(),'audio/mpeg')
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="narration{p.suffix.lower()}"\r\nContent-Type: {mime}\r\n\r\n'.encode()+p.read_bytes()+b'\r\n')
    parts.append(f'--{boundary}--\r\n'.encode())
    raw=send('https://api.openai.com/v1/audio/transcriptions',{'Authorization':'Bearer '+key,'Content-Type':'multipart/form-data; boundary='+boundary},b''.join(parts))
    try:
        doc=json.loads(raw);words=doc['words']
        if not isinstance(words,list) or not words:raise ValueError()
        return [{'word':w['word'],'start':w['start'],'end':w['end']} for w in words]
    except (KeyError,TypeError,ValueError):raise Blocked('ASR response has no valid word timestamps; no text-only or segment interpolation fallback') from None

def local_readiness(cfg,root):
    """Explicit offline capability check; no install, download, audio or provider use."""
    from .core import model_digest
    model=local(root,cfg.get('model_path'));before=model_digest(model)
    try:from faster_whisper import WhisperModel
    except ImportError:raise Blocked('Local alignment is not ready: faster-whisper is not installed; no synthesis request sent') from None
    try:
        engine=WhisperModel(str(model),device=cfg.get('device','cpu'),compute_type=cfg.get('compute_type','int8'),local_files_only=True)
        del engine
    except Exception:raise Blocked('Local alignment model/device cannot load offline; no synthesis request sent') from None
    if model_digest(model)!=before:raise Blocked('Local model changed during readiness check')
    import importlib.metadata
    try:version=importlib.metadata.version('faster-whisper')
    except importlib.metadata.PackageNotFoundError:version='UNAVAILABLE_METADATA'
    return {'status':'LOCAL_MODEL_LOAD_READY','provider':'faster_whisper_local','model_sha256':before,
            'package_version':version,'device':cfg.get('device','cpu'),'compute_type':cfg.get('compute_type','int8'),
            'network_used':False,'audio_transcribed':False,'alignment_accuracy':'NOT_TESTED'}

def local_words(audio,cfg,root,language):
    model=local(root,cfg.get('model_path'))
    if not model.is_dir():raise Blocked('Provide existing local ASR model files; automatic downloads are disabled')
    try:from faster_whisper import WhisperModel
    except ImportError:raise Blocked('Optional faster-whisper is not installed; install deliberately or choose another adapter') from None
    try:
        engine=WhisperModel(str(model),device=cfg.get('device','cpu'),compute_type=cfg.get('compute_type','int8'),local_files_only=True)
        segments,_=engine.transcribe(str(audio),language=None if language=='auto' else language,word_timestamps=True,vad_filter=False)
        return [{'word':w.word,'start':float(w.start),'end':float(w.end)} for s in segments for w in s.words]
    except Exception:raise Blocked('Local ASR failed; no download, model substitution or text-weight fallback') from None
