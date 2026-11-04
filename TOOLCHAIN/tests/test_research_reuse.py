"""Offline reuse/routing tests; no new collection, semantic or live-provider acceptance."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'tests'))
from SYSTEM.manager import render
import test_research_bridge as F

class ResearchReuseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = render(ROOT)

    def test_both_roles_reuse_existing_routed_documents(self):
        for role in ('AI1_Research_Agent','AI2_Pipeline_Agent'):
            for entry in ('START_PROMPT.md','WORKFLOW.md'):
                raw=self.out[role+'/'+entry]
                self.assertIn(b'`RESEARCH_STORY.md`',raw)
                self.assertIn(b'`EVIDENCE_TOOLS.md`',raw)
            for name in ('RESEARCH_STORY.md','EVIDENCE_TOOLS.md'):
                self.assertIn(b'research-reuse.v1',self.out[role+'/'+name])

    def test_templates_shared_and_unknown_not_fabricated(self):
        a=self.out['AI1_Research_Agent/TOOLS/evidence_templates.json']
        self.assertEqual(a,self.out['AI2_Pipeline_Agent/TOOLS/evidence_templates.json'])
        d=json.loads(a)
        for name in ('competitor_comparison_note','opening_promise_payoff_note'):
            self.assertEqual(d[name]['review_status'],'UNTESTED')
            self.assertIsNone(d[name]['limitations'])
        self.assertFalse(d['competitor_comparison_note']['requires_new_collection'])
        self.assertEqual(d['opening_promise_payoff_note']['visual_quality'],'NOT_VERIFIED')
        self.assertIsNone(d['opening_promise_payoff_note']['observed_thumbnail'])
        self.assertEqual(d['opening_promise_payoff_note']['ctr_effect'],'NOT_ESTABLISHED')

    def test_legacy_template_fields_remain(self):
        d=json.loads(self.out['AI1_Research_Agent/TOOLS/evidence_templates.json'])
        self.assertTrue(d['semantic_annotation']['not_fixed_15_seconds'])
        self.assertEqual(d['semantic_annotation']['modality'],'TEXT_ONLY')
        for n in ('claim_review','research_story','research_source','research_question','early_packaging_concept','topic_decision'):
            self.assertIn(n,d)

    def test_existing_packet_without_notes_still_passes(self):
        for slug,episode in (('road-funding',7),('patent-licensing',23)):
            f=F.fixture(slug,episode)
            result=F.B.inspect_payload(F.payload(f))
            self.assertEqual(result['run_key'],f['key'])
            self.assertFalse(result['production_authorized'])

    def test_real_cli_notes_are_prose_not_a_new_gate(self):
        f=F.fixture();files=F.payload(f)
        brief=f['names']['brief']
        files[brief]+=b'\n## Optional comparison note\nSynthetic notes only. No new source, no semantic acceptance.\n'
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for n,raw in files.items():
                p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
            cp=subprocess.run([sys.executable,'-B',str(ROOT/'SYSTEM/scripts/python/evidence_tools.py'),'story-check',brief,'--root',str(root)],cwd=td,capture_output=True,text=True)
            self.assertEqual(cp.returncode,0,cp.stderr)
            result=json.loads(cp.stdout)
            self.assertEqual(result['concepts'],3)
            self.assertFalse(result['production_authorized'])
            self.assertEqual(result['factual_correctness'],'NOT_PROVEN')

    def test_reuse_does_not_weaken_unsupported_claim_gate(self):
        f=F.fixture();f['claims'][0]['evidence_status']='UNRESOLVED'
        with self.assertRaises(ValueError):F.B.inspect_payload(F.payload(f))

    def test_notes_do_not_replace_native_transcript_gate(self):
        f=F.fixture();files=F.payload(f)
        del files['native/transcript_gate.json']
        with self.assertRaises(ValueError):F.B.inspect_payload(files)

    def test_dependency_pin_lock_constants_remain_consistent(self):
        base='SYSTEM/config/research/TOOLS/youtube-content-audit-collector-v1.3.1/'
        package=json.loads((ROOT/(base+'package.json')).read_text())
        lock=json.loads((ROOT/(base+'package-lock.json')).read_text())
        self.assertEqual(package['dependencies']['youtubei.js'],'18.2.0')
        self.assertEqual(lock['packages']['node_modules/youtubei.js']['version'],'18.2.0')
        constants=(ROOT/'SYSTEM/runtime/research/TOOLS/youtube-content-audit-collector-v1.3.1/src/constants.ts').read_text()
        self.assertIn('18.2.0',constants)
        policy=self.out['AI1_Research_Agent/YOUTUBE_ACCESS_POLICY.md'].decode()
        self.assertIn('v18.3.0 assessment',policy)
        self.assertIn('no dependency change',policy)

    def test_recipe_has_semantic_and_permission_boundaries(self):
        raw=self.out['AI1_Research_Agent/RESEARCH_STORY.md'].decode()
        for text in ('not a new gate','transcript-only access does not establish visuals',
                     'no second claim ledger','do not evaluate the optional note fields',
                     'Do not bypass a native handoff','No requirement for subagents'):
            self.assertIn(text,raw)

if __name__=='__main__':unittest.main()
