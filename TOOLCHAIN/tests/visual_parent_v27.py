"""Verify unchanged V26 contracts after reversing ONLY exact authorized insertions.
The independent V26 source is retained, not generated from current implementations.
"""
from pathlib import Path
import ast,json
ROOT=Path(__file__).resolve().parents[1]
PATCHES=json.loads((ROOT/'tests/fixtures/v27/authorized-insertions.json').read_text())
def assert_visual_parent(case,rel):
 from reference_parent_v29 import parent_text_v29
 s=parent_text_v29(rel)
 for p in reversed(PATCHES[rel]):
  case.assertEqual(s.count(p['new']),1,'authorized insertion missing/duplicated: '+rel)
  s=s.replace(p['new'],p['old'],1)
 original=(ROOT/'tests/fixtures/v27'/(Path(rel).name+'.parent.txt')).read_text()
 case.assertEqual(ast.dump(ast.parse(s),include_attributes=False),ast.dump(ast.parse(original),include_attributes=False),rel+' changed outside exact commercial-motion insertions')

ADAPTER_PATCHES=json.loads((ROOT/'tests/fixtures/v27/adapter-insertions.json').read_text())
def assert_adapter_parent(case,rel):
 import hashlib
 d=ADAPTER_PATCHES[rel];original=(ROOT/'tests/fixtures/v27'/d['parent_file']).read_bytes()
 case.assertEqual(hashlib.sha256(original).hexdigest(),d['original_sha256'])
 # The immutable original is also checked against the historical V25 inventory by the caller.
 from round2_parent import reverse_round2
 s=reverse_round2(rel,(ROOT/rel).read_text())
 for e in reversed(d['edits']):
  case.assertTrue(e['after'] and s.count(e['after'])==1,'ambiguous/missing authorized adapter change: '+rel)
  s=s.replace(e['after'],e['before'],1)
 case.assertEqual(s.encode(),original,'adapter changed outside exact bounded additions')
