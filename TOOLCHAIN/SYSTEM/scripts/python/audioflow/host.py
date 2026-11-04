"""Shared audio host and decoding checks, isolated from Studio rendering."""
from __future__ import annotations
from pathlib import Path
from .core import *

SVG='authored-explanatory-svg@1'
def profile_preflight(host):
    host=Path(host).resolve();meta=read_json(local(host,'src/data/meta.json'))
    profile=meta.get('production_profile','legacy-cinema@1')
    if profile not in ('legacy-cinema@1',SVG):raise Blocked('Unsupported diagnostic production profile')
    if profile==SVG:
        d=read_json(local(host,'src/data/production-profile.json'))
        if d.get('id')!=SVG or d.get('audio')!={'mode':'unchanged-imported-master','identity':'src/data/master-audio-identity.json','offset_samples':0,'playback_rate':1}:raise Blocked('Unsupported SVG audio clock contract; stop before synthesis')
    return profile

def target_host(project):
    channel_project(project)
    cfg=project['config'];enclosing=project['root']/'PROJECT.json'
    rel=cfg.get('diagnostic_host')
    if enclosing.is_file():
        adopted=read_json(enclosing)
        if adopted.get('host'):
            if rel and rel!=adopted['host']:raise Blocked('Diagnostic/project host mismatch')
            rel=adopted['host']
    profile=cfg.get('production_profile')
    if rel:
        host=local(project['root'],rel)
        selected=profile_preflight(host)
        if profile and profile!=selected:raise Blocked('Diagnostic profile selection mismatch')
        return host,selected
    if profile and profile!='legacy-cinema@1':raise Blocked('Explicit diagnostic_host required before synthesis for this profile')
    return None,'legacy-cinema@1'

def decoded_identity(master,run_key,filename,origin):
    # Count decoded PCM frames at the ORIGINAL rate/channels, never resample/retime.
    import subprocess,json
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels','-of','json',str(master)]))['streams'][0]
    rate=int(info['sample_rate']);channels=int(info['channels'])
    with __import__('tempfile').TemporaryFile() as errors:
        p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(master),'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','-'],stdout=subprocess.PIPE,stderr=errors)
        count=0
        try:
            for block in iter(lambda:p.stdout.read(1048576),b''):count+=len(block)
            code=p.wait();errors.seek(0);error=errors.read()
        finally:
            p.stdout.close()
            if p.poll() is None:p.terminate();p.wait()
    if code or error.strip() or rate<=0 or channels<=0 or count==0 or count%(2*channels):raise Blocked('Frozen master full decode failed')
    return {'schema':'audioflow.svg-master-adoption@1','run_key':run_key,'file':'audio/'+filename,'sha256':file_sha(master),'sample_rate':rate,'decoded_samples':count//(2*channels),'channels':channels,'origin':origin,'adoption':'frozen-original-bytes-to-imported-single-clock','alignment_status':'UNVERIFIED','production_ready':False}

