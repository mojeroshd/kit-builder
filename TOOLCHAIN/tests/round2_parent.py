"""Exact reviewed profile/style extension; supplied historical contracts remain intact."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reverse_round2(rel,text):
 d=json.loads((R/'tests/fixtures/round2/authorized-source-deltas.json').read_text()).get(rel)
 if not d:return text
 if hashlib.sha256(text.encode()).hexdigest()!=d['after_sha256']:raise AssertionError('Changed outside exact authorized round2 edits: '+rel)
 if hashlib.sha256(d['parent_text'].encode()).hexdigest()!=d['parent_sha256']:raise AssertionError('Round2 parent corrupted: '+rel)
 return d['parent_text']
def canonical_metadata_bytes(rel,raw,root=None):
 root=Path(root or R);stamp=root/'BUILD_IDENTITY.json'
 if rel!='SYSTEM/source-inventory.json' or not stamp.is_file():return raw
 identity=json.loads(stamp.read_text());key='TOOLCHAIN/'+rel
 if identity.get('profile')!='maintenance':raise AssertionError('Parent contract requires canonical maintenance source')
 original=identity.get('canonical_metadata',{}).get(key)
 if not isinstance(original,str) or hashlib.sha256(raw).hexdigest()!=identity.get('projected_metadata_sha256',{}).get(key):raise AssertionError('Projected source inventory changed outside exact producer bytes')
 original=original.encode()
 if hashlib.sha256(original).hexdigest()!=identity.get('canonical_file_hashes',{}).get(key):raise AssertionError('Canonical source inventory commitment corrupt')
 return original

def parent_bytes(rel):
 raw=canonical_metadata_bytes(rel,(R/rel).read_bytes())
 d=json.loads((R/'tests/fixtures/round2/authorized-source-deltas.json').read_text()).get(rel)
 return reverse_round2(rel,raw.decode()).encode() if d else raw
