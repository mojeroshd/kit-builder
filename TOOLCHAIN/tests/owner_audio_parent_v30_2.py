"""Exact reviewed V30.2 reversal; never refreshes the supplied historical hashes."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
DELTAS=json.loads((R/'tests/fixtures/v30_2/authorized-source-deltas.json').read_text())
def reverse_v30_2(rel,text):
 from round2_parent import reverse_round2
 text=reverse_round2(rel,text)
 d=DELTAS.get(rel)
 if d is None:return text
 if hashlib.sha256(text.encode()).hexdigest()!=d['after_sha256']:raise AssertionError('Changed outside exact authorized V30.2 edits: '+rel)
 for e in reversed(d['edits']):
  if text.count(e['new'])!=1:raise AssertionError('Missing/ambiguous V30.2 edit: '+rel)
  text=text.replace(e['new'],e['old'],1)
 if hashlib.sha256(text.encode()).hexdigest()!=d['parent_sha256']:raise AssertionError('V30.1 supplied parent hash mismatch: '+rel)
 return text
