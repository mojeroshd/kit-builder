"""Offline autonomy contract/routing checks, not an agent-behaviour simulation."""
from pathlib import Path
import copy
import importlib.util
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autonomy_manager", ROOT / "SYSTEM/manager.py")
manager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manager)


class ResearchAutonomyTests(unittest.TestCase):
    def test_active_contract_present(self):
        out = manager.render(ROOT)
        self.assertTrue("AI1_Research_Agent/AI1_AUTONOMY.md" in out,
                        "Missing active AI1 end-to-end autonomy contract")

    def test_both_roles_and_controllers_validate(self):
        manager.validate_research_autonomy(manager.render(ROOT))

    def mutate(self, path, before, after):
        out = manager.render(ROOT)
        self.assertIn(before, out[path])
        out[path] = out[path].replace(before, after)
        with self.assertRaises(ValueError):
            manager.validate_research_autonomy(out)

    def test_both_role_policy_bytes_identical(self):
        out = manager.render(ROOT)
        self.assertEqual(out["AI1_Research_Agent/AI1_AUTONOMY.md"],
                         out["AI2_Pipeline_Agent/AI1_AUTONOMY.md"])

    def test_missing_policy_rejected(self):
        for role in ("AI1_Research_Agent", "AI2_Pipeline_Agent"):
            with self.subTest(role=role):
                out = manager.render(ROOT)
                del out[role + "/AI1_AUTONOMY.md"]
                with self.assertRaises(ValueError):
                    manager.validate_research_autonomy(out)

    def test_bad_entry_pointer_rejected(self):
        for role in ("AI1_Research_Agent", "AI2_Pipeline_Agent"):
            for entry in ("START_PROMPT.md", "WORKFLOW.md"):
                with self.subTest(role=role, entry=entry):
                    self.mutate(role + "/" + entry, b"`AI1_AUTONOMY.md`", b"`MISSING.md`")

    def test_bad_controller_pointer_rejected(self):
        base = "AI1_Research_Agent/TOOLS/Universal_System-v1.3.2/"
        for name in manager.AUTONOMY_CONTROLLERS:
            with self.subTest(controller=name):
                self.mutate(base + name, b"`../../AI1_AUTONOMY.md`", b"`../../MISSING.md`")

    def test_role_boundary_cannot_be_removed(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"Do not enter AI2", b"Enter AI2")

    def test_quota_truth_cannot_be_removed(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"does not prove unlimited provider quota", b"proves unlimited provider quota")

    def test_internal_gap_resolution_required(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"Resolve internally solvable gaps", b"Return every gap to the owner")

    def test_usable_outcome_not_stage_receipt(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"A stage receipt is not a terminal outcome", b"A stage receipt ends the work")

    def test_exact_chain_required(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"Outlier Research -> Content Audit Collector -> Universal System",
                    b"Stop after Outlier Research")

    def test_no_fabricated_pass(self):
        self.mutate("AI1_Research_Agent/AI1_AUTONOMY.md",
                    b"Never fabricate COMPLETE, PASS, saturation or approval",
                    b"Infer approval from autonomy")

    def test_active_precedence_required(self):
        self.mutate("AI1_Research_Agent/START_PROMPT.md",
                    b"not an approval checkpoint", b"approval required at every checkpoint")

    def test_transcript_recovery_precedes_owner_question(self):
        out = manager.render(ROOT)
        text = out["AI1_Research_Agent/EPISODE_PACK_CONTRACT.md"].decode()
        self.assertIn("First recover supplied tracks", text)
        self.assertIn("Only when the missing input cannot be recovered", text)
        self.assertIn("Do not choose for the operator", text)
        self.assertIn("`BLOCKED` or a missing line", text)

    def test_exports_contain_identical_active_policy(self):
        with tempfile.TemporaryDirectory() as td:
            for role, prefix in (("ai1", "AI1_Research_Agent"), ("ai2", "AI2_Pipeline_Agent")):
                archive = Path(td) / (role + ".zip")
                manager.export_agent(role, archive, ROOT)
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(z.read(prefix + "/AI1_AUTONOMY.md"),
                                     (ROOT / "../docs/archive/TOOLCHAIN-RULES/ai1-autonomy.md").read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)