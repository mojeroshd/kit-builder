"""Narrow non-executable approval projection; static import boundary is mandatory."""
import hashlib,json,subprocess
from pathlib import Path

def project_bytes(rel,raw):
    if rel=='src/data/motion-plan.json':
        d=json.loads(raw)
        if not isinstance(d,dict):raise ValueError('Motion plan must be an object')
        d.pop('sample_approval',None)
        return json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    if rel=='render-policy.json':
        d=json.loads(raw)
        if d.get('mode')=='reviewed-estimate@1' and set(d)=={'mode','record_file'}:
            rel=d['record_file']
            if not isinstance(rel,str) or not rel.startswith('out/') or '\\' in rel or '..' in Path(rel).parts:raise ValueError('Policy evidence must be under out/')
        elif d!={'mode':'measured-only@1'}:raise ValueError('Unknown/incomplete render policy')
        return None # operational gate policy; forbidden as a presentation import
    return raw

def inventory(host,files,checker,deferred_windows=()):
    host=Path(host).resolve();entries={}
    for rel,p in files.items():
        raw=project_bytes(rel,p.read_bytes())
        if raw is not None:entries[rel]=hashlib.sha256(raw).hexdigest()
    # Source code may not observe omitted metadata; reject whole-object escapes,
    # reflective reads and computed approval paths rather than assuming them harmless.
    payload={'files':list(entries),'approval_projection':True}
    if deferred_windows:
        payload.update({'deferred_windows':list(deferred_windows),'validation_roots':['src/index.ts','src/scenes/Visual.tsx','src/scenes/EpisodeVisual.tsx']})
    proc=subprocess.run(['node',str(checker),str(host)],input=json.dumps(payload),text=True,capture_output=True)
    try:d=json.loads(proc.stdout)
    except ValueError:raise ValueError('Presentation projection import scan unavailable')
    if proc.returncode or d.get('errors'):raise ValueError('Unsafe approval projection: '+str(d.get('errors',proc.stderr)))
    return entries
