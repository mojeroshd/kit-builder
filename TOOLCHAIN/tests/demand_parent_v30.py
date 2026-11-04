"""Reverse ONLY exact commissioned V30 edits, anchored to supplied V29 source hashes.
Never rebaseline historical gates or exempt whole functions/files from checking.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
DELTAS=json.loads((ROOT/'tests/fixtures/v30/authorized-source-deltas.json').read_text())
def parent_text_v30(rel,content=None):
 s=(ROOT/rel).read_text() if content is None else content
 from owner_audio_parent_v30_2 import reverse_v30_2
 s=reverse_v30_2(rel,s)
 if rel not in DELTAS:return s
 d=DELTAS[rel]
 if hashlib.sha256(s.encode()).hexdigest()!=d['after_sha256']:raise AssertionError('Changed outside exact authorized V30 edits: '+rel)
 for e in reversed(d['edits']):
  if s.count(e['new'])!=1:raise AssertionError('Missing/ambiguous V30 edit: '+rel)
  s=s.replace(e['new'],e['old'],1)
 if hashlib.sha256(s.encode()).hexdigest()!=d['parent_sha256']:raise AssertionError('V29 parent hash mismatch: '+rel)
 return s
