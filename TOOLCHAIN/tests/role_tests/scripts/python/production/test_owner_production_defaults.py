"""Focused owner-default regression; unrelated publication gates remain active."""
import unittest
from test_audit1_gates import raw_pack,DESC_SECTION
class OwnerProductionDefaults(unittest.TestCase):
 def test_title_count(self):
  for n in [1,2,3,4]:
   with self.subTest(count=n):
    r=raw_pack('## Titles\n'+'\n'.join(f'{i}. Evidence angle {i}' for i in range(1,n+1))+'\n\n'+DESC_SECTION)
    self.assertEqual(any('exactly 3 video title alternatives' in e for e in r.errors),n!=3)
 def test_duplicate_titles(self):
  r=raw_pack('## Titles\n1. Same title\n2. same title\n3. Other title\n\n'+DESC_SECTION)
  self.assertTrue(any('duplicate title' in e for e in r.errors))
if __name__=='__main__':unittest.main()
