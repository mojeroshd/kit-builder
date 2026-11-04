import copy
import json
import os
import tempfile
import unittest
from pathlib import Path

import check as C
import parse as P


class RegressionTests(unittest.TestCase):
    def write(self, folder, name, text):
        path = os.path.join(folder, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def locked_script(self, folder, transcript="Evidence ends."):
        pending = (
            "# 01_SCRIPT\n"
            "Pipeline Version: Pipeline v4.2\n"
            "Run Key: RUN-20260928-test-e1\n"
            "Revision: 1\n"
            "Spoken SHA-256: PENDING\n"
            "Status: DRAFT\n\n"
            "## BEAT 1 - Test\n"
            "### CHUNK 1\n"
            "#### TRANSCRIPT\n"
            f"{transcript}\n"
        )
        path = self.write(folder, "01_SCRIPT.md", pending)
        measured = P.spoken_fingerprint(P.read_script(path))
        self.write(folder, "01_SCRIPT.md", pending.replace("PENDING", measured))
        return path, measured

    def test_limits_reject_unknown_values_and_accept_shipped_config(self):
        self.assertEqual(P.limits()["script"]["beats_min"], 5)
        self.assertEqual(P.limits()["script"]["total_words_min"], 2070)
        self.assertEqual(P.limits()["script"]["total_words_max"], 2760)
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "LIMITS.json", "[]")
            with self.assertRaises(P.LimitsError):
                P.limits(path)
        for mutation in (
            lambda limits: limits.update({"extra": {"limit": 1}}),
            lambda limits: limits["script"].update({"unused_limit": 1}),
            lambda limits: limits["storyboard"]["pause_word_equivalents"].update(
                {"dramatic pause": 3}),
        ):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as folder:
                limits = copy.deepcopy(P.limits())
                mutation(limits)
                path = self.write(folder, "LIMITS.json", json.dumps(limits))
                with self.assertRaises(P.LimitsError):
                    P.limits(path)

    def test_report_route_order_is_stable(self):
        self.assertEqual(
            list(C.ROUTES),
            ["SCENE", "DATA CARD", "HOLD", "BUILD"],
        )
        self.assertEqual(list({route: 0 for route in C.ROUTES}), list(C.ROUTES))

    def test_duplicate_appendix_is_rejected_and_single_appendix_is_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            script, _ = self.locked_script(folder)
            base = Path(script).read_text(encoding="utf-8")
            self.write(folder, "01_SCRIPT.md", base + "\n## AUDIT APPENDIX\none\n")
            self.assertFalse(P.read_script(script).errors)
            self.write(
                folder, "01_SCRIPT.md",
                base + "\n## AUDIT APPENDIX\none\n## AUDIT APPENDIX\ntwo\n")
            self.assertTrue(any("duplicate" in error for error in P.read_script(script).errors))

    def test_script_lock_rejects_duplicate_header_and_accepts_unique_header(self):
        with tempfile.TemporaryDirectory() as folder:
            script, measured = self.locked_script(folder)
            report = C.Report()
            C.script_lock(script, report)
            self.assertFalse(report.errors)
            body = Path(script).read_text(encoding="utf-8")
            line = f"Spoken SHA-256: {measured}"
            self.write(folder, "01_SCRIPT.md", body.replace(line, line + "\n" + line, 1))
            report = C.Report()
            C.script_lock(script, report)
            self.assertTrue(any("duplicate header field" in error for error in report.errors))

    def test_storyboard_preamble_rejects_unknown_content_and_accepts_header(self):
        valid = (
            "# 02_STORYBOARD\n"
            "Pipeline Version: Pipeline v4.2\n"
            "Run Key: RUN-20260928-test-e1\n"
            "Revision: 1\n"
            "Status: DRAFT\n\n"
            "### SHOT 1.1 [OBJECT]\n"
            "Visual Route: SCENE\n"
            "Narration Span: Evidence ends.\n"
            "Continuity Link: New Composition\n"
            "Spec: A sealed folder icon (Lucide Folder) rests beside a balance-scale diagram; ease-out enter.\n"
        )
        report = C.Report()
        self.assertEqual(len(C.parse_board(valid, report)), 1)
        self.assertFalse(report.errors)
        report = C.Report()
        C.parse_board(valid.replace("Status: DRAFT\n", "Status: DRAFT\nignored prose\n"), report)
        self.assertTrue(any("before the first shot" in error for error in report.errors))

    def test_spoken_support_is_verbatim_and_not_token_equivalent(self):
        with tempfile.TemporaryDirectory() as folder:
            script, _ = self.locked_script(folder)
            template = (
                "# 03_PUBLISHING\n"
                "Pipeline Version: Pipeline v4.2\n"
                "Run Key: RUN-20260928-test-e1\n"
                "Revision: 1\n"
                "Status: DRAFT\n\n"
                "## Titles\nTitle: Test\nTitle: Evidence Trail\nTitle: How the Records Connect\n\n"
                "## Description\nDescription: Test. Source: https://example.org/primary-report. Not financial advice. Narration is AI-generated.\n\n"
                "## Tags\nvalidation\n\n"
                "Thumbnail Spec: A sealed folder diagram with the word \"Evidence\" above.\n"
                "Thumbnail Spec: A cracked wax seal splits open over a stack of files marked \"Opened\".\n"
                "Thumbnail Spec: A magnifying-glass graphic highlights one line marked \"Proof\".\n\n"
                "Spoken support: \"{}\"\n"
            )
            pack = self.write(folder, "03_PUBLISHING.md", template.format("Evidence ends."))
            report = C.Report()
            C.check_pack(pack, script, report)
            self.assertFalse(report.errors)
            self.write(folder, "03_PUBLISHING.md", template.format("evidence ends"))
            report = C.Report()
            C.check_pack(pack, script, report)
            self.assertTrue(any("not verbatim" in error for error in report.errors))

    def test_pack_requires_three_distinct_thumbnail_prompts(self):
        with tempfile.TemporaryDirectory() as folder:
            script, _ = self.locked_script(folder)
            head = (
                "# 03_PUBLISHING\n"
                "Pipeline Version: Pipeline v4.2\n"
                "Run Key: RUN-20260928-test-e1\n"
                "Revision: 1\n"
                "Status: DRAFT\n\n"
                "## Titles\nTitle: Test\nTitle: Evidence Trail\nTitle: How the Records Connect\n\n"
                "## Description\nDescription: Test. Source: https://example.org/primary-report. Not financial advice. Narration is AI-generated.\n\n"
                "## Tags\nvalidation\n\n"
            )
            one = "Thumbnail Spec: A sealed folder with the word \"Evidence\" above.\n"
            two = "Thumbnail Spec: A cracked wax seal over files marked \"Opened\".\n"
            three = "Thumbnail Spec: A magnifying-glass graphic over one line marked \"Proof\".\n"
            cases = {
                "single": (one, "exactly 3"),
                "four": (one + two + three + three.replace("Proof", "Clue"), "exactly 3"),
                "duplicate": (one + two + one, "repeat an earlier prompt"),
            }
            for name, (prompts, expected) in cases.items():
                with self.subTest(name):
                    pack = self.write(folder, "03_PUBLISHING.md", head + prompts)
                    report = C.Report()
                    C.check_pack(pack, script, report)
                    self.assertTrue(any(expected in error for error in report.errors), report.errors)
            pack = self.write(folder, "03_PUBLISHING.md", head + one + two + three)
            report = C.Report()
            C.check_pack(pack, script, report)
            self.assertFalse(report.errors)
            self.assertEqual(report.checks["pack"]["thumbnail_prompts"], 3)

    def test_character_language_is_rejected_in_spec(self):
        bad = (
            "# 02_STORYBOARD\n"
            "Pipeline Version: Pipeline v4.2\n"
            "Run Key: RUN-20260928-test-e1\n"
            "Revision: 1\n"
            "Status: DRAFT\n\n"
            "### SHOT 1.1 [OBJECT]\n"
            "Visual Route: SCENE\n"
            "Narration Span: Evidence ends.\n"
            "Continuity Link: New Composition\n"
            "Spec: @Character holds a folder beside a scale.\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            script, _ = self.locked_script(folder, "Evidence ends.")
            board = self.write(folder, "02_STORYBOARD.md", bad)
            report = C.Report()
            C.check_visual(board, script, report)
            self.assertTrue(any("invalid composition-spec content" in error for error in report.errors),
                            report.errors)



    def test_thumbnail_spec_field_accepted(self):
        import check as C
        md = (
            "# Titles\n- Alpha title here now\n\n"
            "# Description\nBody text for description paragraph.\n\n"
            "# Tags\ntag-one, tag-two\n\n"
            'Thumbnail Spec: A sealed folder diagram with the word "Evidence" above.\n'
            'Thumbnail Spec: A cracked wax seal splits open over files marked "Opened".\n'
            'Thumbnail Spec: A magnifying-glass graphic highlights one line marked "Proof".\n'
        )
        prompts = C.collect_fields(md, ("Thumbnail Spec", "Thumbnail Prompt"))
        self.assertEqual(len(prompts), 3)

    def test_thumbnail_prompt_alias_still_accepted(self):
        import check as C
        md = (
            'Thumbnail Prompt: A sealed folder diagram with the word "Evidence" above.\n'
            'Thumbnail Prompt: A cracked wax seal splits open over files marked "Opened".\n'
            'Thumbnail Prompt: A magnifying-glass graphic highlights one line marked "Proof".\n'
        )
        prompts = C.collect_fields(md, ("Thumbnail Spec", "Thumbnail Prompt"))
        self.assertEqual(len(prompts), 3)

    def test_character_word_in_diagram_label_not_blocked(self):
        import check as C
        self.assertEqual(C.prompt_hygiene_errors('Node labeled Character Class on a flow diagram'), [])

    def test_at_character_still_blocked(self):
        import check as C
        self.assertTrue(C.prompt_hygiene_errors('@Character holds a folder'))

if __name__ == "__main__":
    unittest.main()
