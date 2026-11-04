"""Reverse only the exact current-reference fix, anchored to the delivered V28 source."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def parent_text_v29(rel):
 from demand_parent_v30 import parent_text_v30
 s=parent_text_v30(rel)
 d=json.loads((ROOT/'tests/fixtures/v29/visual-reference-delta.json').read_text())
 if rel!=d['source']:return s
 if s.count(d['new'])!=1:raise AssertionError('Missing/ambiguous exact V29 reference fix')
 s=s.replace(d['new'],d['old'],1)
 if hashlib.sha256(s.encode()).hexdigest()!=d['parent_source_sha256']:raise AssertionError('Changed outside exact V29 reference fix')
 return s
