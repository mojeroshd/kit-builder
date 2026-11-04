"""Exact reversible reference-only delta against unchanged V27 identities."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
PATCHES=json.loads((ROOT/'tests/fixtures/v28/reference-insertions.json').read_text())
HASHES=json.loads((ROOT/'tests/fixtures/v28/parent-hashes.json').read_text())
def parent_text(rel):
 from demand_parent_v30 import parent_text_v30
 s=parent_text_v30(rel)
 if rel not in PATCHES:return s
 for e in reversed(PATCHES[rel]):
  if s.count(e['new'])!=1:raise AssertionError('Missing/ambiguous authorized reference delta: '+rel)
  s=s.replace(e['new'],e['old'],1)
 if hashlib.sha256(s.encode()).hexdigest()!=HASHES[rel]:raise AssertionError('Changed outside exact reference delta: '+rel)
 return s
