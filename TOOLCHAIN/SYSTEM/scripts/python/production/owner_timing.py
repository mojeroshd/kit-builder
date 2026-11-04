"""One owner timing authority: src/data/timing.json.
Legacy timing.estimated.json is an automatically regenerated, read-only byte cache,
never an authored schedule. Cache generation/verification is command-side, not model work.
"""
from pathlib import Path
import hashlib,json,os,tempfile

from shot_identity import require as require_shot_id

def is_owner(t):return isinstance(t,dict) and str(t.get('timing_basis','')).startswith('owner-audio/')
def materialize(root):
    root=Path(root).resolve();source=root/'src/data/timing.json'
    raw=source.read_bytes();t=json.loads(raw)
    if not is_owner(t):return None  # Legacy paths unchanged.
    if source.is_symlink() or t.get('estimated') is not True or t.get('alignment_status')!='UNVERIFIED':raise ValueError('owner timing must remain estimated / UNVERIFIED')
    for row in t['spans']:require_shot_id(row['shot_id'])
    digest=hashlib.sha256(raw).hexdigest();cache=root/'src/data/timing.estimated.json'
    if cache.is_symlink():raise ValueError('Unsafe derived timing cache')
    old=hashlib.sha256(cache.read_bytes()).hexdigest() if cache.exists() else None
    if old!=digest:
        fd,name=tempfile.mkstemp(prefix='.timing-cache-',dir=source.parent)
        try:
            with os.fdopen(fd,'wb') as f:f.write(raw)
            os.chmod(name,0o444);os.replace(name,cache)
        finally:
            if os.path.exists(name):os.unlink(name)
    if hashlib.sha256(cache.read_bytes()).hexdigest()!=digest:raise ValueError('derived timing cache hash mismatch')
    cache.chmod(0o444)
    # Audit regeneration; proof is outside presentation source, not another timing authority.
    proof=root/'out/owner-timing-cache.json';proof.parent.mkdir(exist_ok=True)
    d={'schema':'owner-timing-cache@1','source':'src/data/timing.json','source_sha256':digest,'derived_cache':'src/data/timing.estimated.json','derived_sha256':digest,'independently_editable':False,
       'decision':'deterministically regenerated legacy cache' if old!=digest else 'verified identical legacy cache','replaced_cache_sha256':old}
    proof.write_text(json.dumps(d,indent=2)+'\n');return d
