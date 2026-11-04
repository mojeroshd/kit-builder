import unittest,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'AI2_Pipeline_Agent/SKILLS';B=R/'AI1_Research_Agent/SKILLS_REF'
class TypographyShotResources(unittest.TestCase):
 def test_01_shot_mirror(self):self.assertEqual((A/'explanatory-motion/semantic-shot-contract.md').read_bytes(),(B/'explanatory-motion/semantic-shot-contract.md').read_bytes())
 def test_02_typography_mirror(self):self.assertEqual((A/'explanatory-motion/typography-contract.md').read_bytes(),(B/'explanatory-motion/typography-contract.md').read_bytes())
 def test_03_font_kit_mirror(self):
  for f in (A/'typography-kit').rglob('*'):
   if f.is_file():self.assertEqual(f.read_bytes(),(B/'typography-kit'/f.relative_to(A/'typography-kit')).read_bytes())
 def test_04_asset_hashes(self):
  k=A/'typography-kit';records=json.loads((k/'FONT_PROVENANCE.json').read_text());self.assertEqual(len(records),2)
  for x in records:
   f=k/'public/fonts'/x['file'];self.assertEqual(f.stat().st_size,x['bytes']);self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),x['sha256'])
 def test_05_license_hashes(self):
  k=A/'typography-kit'
  for x in json.loads((k/'FONT_PROVENANCE.json').read_text()):
   f=k/'public/fonts'/x['license_file'];self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),x['license_sha256']);self.assertIn('SIL OPEN FONT LICENSE',f.read_text())
 def test_06_entry_routes(self):
  for a in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   for n in ['START_PROMPT.md','MOTION_SYSTEM.md']:
    text=(R/a/n).read_text();self.assertIn('semantic-shot-contract.md',text);self.assertIn('typography-contract.md',text)
 def test_07_preset_roles(self):
  d=json.loads((A/'explanatory-motion/typography-preset.json').read_text())['typography'];self.assertEqual(d['family'],'Manrope');self.assertEqual(d['display_family'],'Space Grotesk');self.assertEqual(d['numeric_features'],'tabular-nums');self.assertEqual(d['legacy_family'],'Inter')
 def test_08_legacy_skeleton_not_migrated(self):
  text=(R/'AI2_Pipeline_Agent/EPISODE_SKELETON/src/fonts.ts').read_text();self.assertIn("family: 'Inter'",text);self.assertNotIn('Space Grotesk',text)
 def test_09_loader_cancels_failure(self):
  text=(A/'typography-kit/src/fonts.ts').read_text();self.assertIn('cancelRender(error)',text);self.assertIn('fontReady',text);self.assertNotIn('fonts.googleapis.com',text)
 def test_10_native_font_assets(self):
  for f in (A/'typography-kit/public/fonts').glob('*.ttf'):self.assertIn(f.read_bytes()[:4],[b'\x00\x01\x00\x00',b'OTTO'])
