from pathlib import Path
import json, shutil, tempfile, unittest
from check_brand import inspect_brand, GOLD, PROFILE
ROOT=Path(__file__).resolve().parent
class BrandProfileTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        for n in ["src/data/meta.json","src/data/brand.json","src/theme.ts"]:
            p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/"EPISODE_SKELETON"/n,p)
    def tearDown(self):self.tmp.cleanup()
    def change(self,rel,key,value):
        p=self.root/rel;d=json.loads(p.read_text());d[key]=value;p.write_text(json.dumps(d))
    def test_current_skeleton_passes(self):self.assertEqual(inspect_brand(self.root)["result"],"OK")
    def test_wrong_accent_fails(self):
        self.change("src/data/meta.json","accent","#FF9F4A");self.assertTrue(inspect_brand(self.root)["errors"])
    def test_wrong_profile_fails(self):
        self.change("src/data/meta.json","brand_profile","old");self.assertTrue(inspect_brand(self.root)["errors"])
    def test_missing_tokens_fails(self):
        (self.root/"src/data/brand.json").unlink();self.assertTrue(inspect_brand(self.root)["errors"])
    def test_broken_json_fails(self):
        (self.root/"src/data/meta.json").write_text("{");self.assertTrue(inspect_brand(self.root)["errors"])
    def test_theme_wiring_required(self):
        (self.root/"src/theme.ts").write_text("export const theme = {};");self.assertTrue(inspect_brand(self.root)["errors"])
    def test_gate_never_approves_visual_quality(self):
        d=inspect_brand(self.root);self.assertEqual(d["visual_quality"],"UNVERIFIED");self.assertFalse(d["publish_ready"])
    def test_mirrored_brand_contract(self):
        self.assertEqual((ROOT/"BRAND_STYLE.md").read_bytes(),(ROOT.parent/"AI1_Research_Agent/BRAND_STYLE.md").read_bytes())
    def test_muted_defaults(self):
        base=ROOT/"EPISODE_SKELETON/src/cinema"
        self.assertIn("reflect = false",(base/"floor.tsx").read_text())
        self.assertNotIn("<ChromaticAberration",(base/"fx.tsx").read_text())
if __name__=="__main__":unittest.main()
