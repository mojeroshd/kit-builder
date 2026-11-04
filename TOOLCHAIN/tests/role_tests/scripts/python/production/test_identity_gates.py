"""Ledger & Time identity gates: plan structure, hook, packaging, not-advice / source / disclosure lines.

Fixtures are synthetic. They test what the gate can see (text patterns), not editorial quality.
"""
import json
import os
import tempfile
import unittest

import check as C
import parse as P

HEADER = "Pipeline Version: Pipeline v4.2\nRun Key: RUN-20260928-test-e1\nRevision: 1\n"
GOOD_DESCRIPTION = ("Description: Who paid for the road network, and who carried the cost. "
                    "Source: https://example.org/primary-report. Not financial advice. "
                    "Narration is AI-generated.")
THUMBS = ('Thumbnail Spec: A ledger page with one highlighted row and the word "Paid?" above.\n'
          'Thumbnail Spec: A cracked wax seal splits open over a bond contract marked "Opened".\n'
          'Thumbnail Spec: A coin stack tilts on a balance scale marked "Cost".\n')


def write(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def locked_script(folder, transcript):
    pending = ("# 01_SCRIPT\n" + HEADER + "Spoken SHA-256: PENDING\nStatus: DRAFT\n\n"
               "## BEAT 1 - Test\n### CHUNK 1\n#### TRANSCRIPT\n" + transcript + "\n")
    path = write(folder, "01_SCRIPT.md", pending)
    measured = P.spoken_fingerprint(P.read_script(path))
    write(folder, "01_SCRIPT.md", pending.replace("PENDING", measured))
    return path


def pack(title="Who Paid for the Interstate", description=GOOD_DESCRIPTION, thumbs=THUMBS):
    return ("# 03_PUBLISHING\n" + HEADER + "Status: DRAFT\n\n"
            f"## Titles\nTitle: {title}\nTitle: The Road Funding Mechanism\nTitle: How the Highway Bill Was Financed\n\n## Description\n{description}\n\n"
            "## Tags\nhistory, economics\n\n" + thumbs)


class PackIdentityGates(unittest.TestCase):
    def run_pack(self, **kwargs):
        with tempfile.TemporaryDirectory() as folder:
            script = locked_script(folder, "Evidence ends.")
            path = write(folder, "03_PUBLISHING.md", pack(**kwargs))
            report = C.Report()
            C.check_pack(path, script, report)
            return report

    def test_clean_pack_passes(self):
        report = self.run_pack()
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])

    def test_description_requires_not_advice_line(self):
        report = self.run_pack(description=GOOD_DESCRIPTION.replace(" Not financial advice.", ""))
        self.assertTrue(any("not financial advice" in e.lower() for e in report.errors), report.errors)

    def test_not_investment_advice_wording_is_accepted(self):
        report = self.run_pack(description=GOOD_DESCRIPTION.replace("Not financial advice", "This is not investment advice"))
        self.assertEqual(report.errors, [])

    def test_description_requires_source_url(self):
        report = self.run_pack(description=GOOD_DESCRIPTION.replace("https://example.org/primary-report", "the archive"))
        self.assertTrue(any("source URL" in e for e in report.errors), report.errors)

    def test_section_body_description_is_read(self):
        body = ("Who paid for the road network.\n\nSources:\n- https://example.org/a\n\n"
                "Not financial advice. AI-generated narration.")
        report = self.run_pack(description=body)
        self.assertFalse(any("source URL" in e or "not financial advice" in e.lower() for e in report.errors), report.errors)

    def test_missing_ai_narration_disclosure_is_blocking(self):
        report = self.run_pack(description=GOOD_DESCRIPTION.replace(" Narration is AI-generated.", ""))
        self.assertTrue(any("disclosure" in e for e in report.errors), report.errors)

    def test_title_hard_cap_and_advisory(self):
        report = self.run_pack(title="W" * 101)
        self.assertTrue(any("hard cap" in e for e in report.errors), report.errors)
        report = self.run_pack(title="Who Paid " + "x" * 70)
        self.assertEqual(report.errors, [])
        self.assertTrue(any("truncated" in w for w in report.warnings), report.warnings)

    def test_get_rich_and_urgency_titles_are_blocked(self):
        for title in ("How Rome Got Rich Quick", "Guaranteed Returns: The Medici Way",
                      "Watch Before It's Too Late", "Become a Millionaire Like the Medici"):
            report = self.run_pack(title=title)
            self.assertTrue(any("get-rich" in e for e in report.errors), (title, report.errors))

    def test_history_money_words_are_not_hype(self):
        for title in ("How Empires Made Money From Salt", "The Gold Guarantee That Broke Britain",
                      "Rome's Last Chance to Pay Its Army", "How Venice Became Rich"):
            report = self.run_pack(title=title)
            self.assertEqual(report.errors, [], title)

    def test_thumbnail_hype_text_and_shock_imagery_are_blocked(self):
        hype = THUMBS.replace('"Paid?"', '"Get Rich"')
        report = self.run_pack(thumbs=hype)
        self.assertTrue(any("urgency text" in e for e in report.errors), report.errors)
        shock = THUMBS.replace("A coin stack tilts", "Bloody corpses lie beside a coin stack that tilts")
        report = self.run_pack(thumbs=shock)
        self.assertTrue(any("gore / shock" in e for e in report.errors), report.errors)


class HookGate(unittest.TestCase):
    def run_text(self, transcript):
        with tempfile.TemporaryDirectory() as folder:
            report = C.Report()
            C.check_text(locked_script(folder, transcript), report)
            return report

    def test_greeting_and_announcement_openers_are_blocked(self):
        for opener in ("Welcome back to the channel.", "Hey guys, the toll road had a secret.",
                       "In this video, we follow the toll money.",
                       "Today we're going to look at who paid for the road.",
                       "Before we begin, a quick note on the bonds."):
            report = self.run_text(opener + " The bond was signed in 1956.")
            self.assertTrue(any(e.startswith("Hook:") for e in report.errors), (opener, report.errors))

    def test_story_opening_passes_hook(self):
        report = self.run_text("In 1956 a single tax paid for 41,000 miles of road. Nobody voted on the bill.")
        self.assertFalse(any(e.startswith("Hook:") for e in report.errors), report.errors)

    def test_late_call_to_action_warns(self):
        story = " ".join(["The fund kept growing every year without a vote."] * 5)
        report = self.run_text(story + " Subscribe for the next ledger.")
        self.assertFalse(any(e.startswith("Hook:") for e in report.errors), report.errors)
        self.assertTrue(any("Call-to-action" in w for w in report.warnings), report.warnings)


GOOD_PLAN = """# 00_PLAN
Run Key: RUN-20260928-test-e1

## RETENTION SPINE
Opening gap: A road network nobody voted to pay for.
Promise: You will see exactly whose money built it.
Question chain: Who paid, then who profited, then who carried the cost.
Escalation: The fund outlives its purpose.
Payoff: The same mechanism in a modern budget line.

## MONEY TRAIL
Who paid: Fuel-tax payers through a dedicated fund.
Who profited: Contractors and suburban landowners.
Who bore the cost: Neighbourhoods the routes cut through.

## VISUAL THESIS
Ledger rows fill as the road ribbon extends.

## PACKAGING LOCK
Title promise: who paid. Thumbnail: ledger + road.

## DECISIONS
- Cut the toll-road detour; it does not move the money trail.
"""


class PlanGate(unittest.TestCase):
    def run_plan(self, text):
        with tempfile.TemporaryDirectory() as folder:
            report = C.Report()
            C.check_plan(write(folder, "00_PLAN.md", text), report)
            return report

    def test_complete_plan_passes(self):
        report = self.run_plan(GOOD_PLAN)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.checks["plan"]["money_trail"], "present")

    def test_missing_sections_are_blocking(self):
        for section in ("RETENTION SPINE", "MONEY TRAIL", "VISUAL THESIS", "PACKAGING LOCK", "DECISIONS"):
            start = GOOD_PLAN.index(f"## {section}")
            end = GOOD_PLAN.find("\n## ", start + 3)
            text = GOOD_PLAN[:start] + (GOOD_PLAN[end + 1:] if end != -1 else "")
            report = self.run_plan(text)
            self.assertTrue(any(section in e for e in report.errors), (section, report.errors))

    def test_placeholder_values_are_blocking(self):
        report = self.run_plan(GOOD_PLAN.replace("Who profited: Contractors and suburban landowners.", "Who profited: TBD"))
        self.assertTrue(any("Who profited" in e for e in report.errors), report.errors)
        report = self.run_plan(GOOD_PLAN.replace("Payoff: The same mechanism in a modern budget line.", ""))
        self.assertTrue(any("Payoff" in e for e in report.errors), report.errors)

    def test_money_trail_waiver_needs_reason(self):
        trail = GOOD_PLAN[GOOD_PLAN.index("## MONEY TRAIL"):GOOD_PLAN.index("## VISUAL THESIS")]
        waived = GOOD_PLAN.replace(trail, "## MONEY TRAIL\nMoney trail: WAIVED (taxonomy episode compares systems, no single payer)\n\n")
        report = self.run_plan(waived)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.checks["plan"]["money_trail"], "waived")
        report = self.run_plan(GOOD_PLAN.replace(trail, "## MONEY TRAIL\nMoney trail: WAIVED (n/a)\n\n"))
        self.assertTrue(any("waiver" in e for e in report.errors), report.errors)


class LimitsConsistency(unittest.TestCase):
    def load_mutated(self, mutate):
        with open(os.path.join(os.path.dirname(C.__file__), "LIMITS.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        mutate(data)
        with tempfile.TemporaryDirectory() as folder:
            path = write(folder, "LIMITS.json", json.dumps(data))
            return P.limits(path)

    def test_unreachable_beat_minimum_is_rejected(self):
        with self.assertRaises(P.LimitsError):
            self.load_mutated(lambda d: d["script"].update({"beats_min": 4}))

    def test_unreachable_total_is_rejected(self):
        with self.assertRaises(P.LimitsError):
            self.load_mutated(lambda d: d["script"].update({"beats_max": 5, "total_words_min": 2400, "beats_min": 5,
                                                            "beat_words_max": 450}))

    def test_title_advisory_above_cap_is_rejected(self):
        with self.assertRaises(P.LimitsError):
            self.load_mutated(lambda d: d["publishing"].update({"title_chars_advisory": 120}))

    def test_runtime_window_matches_identity(self):
        lim = P.limits()
        self.assertEqual((lim["script"]["total_words_min"], lim["script"]["total_words_max"]), (2070, 2760))
        self.assertEqual(lim["storyboard"]["speech_words_per_minute"], 138)


class SpecHygiene(unittest.TestCase):
    def test_shock_imagery_in_spec_is_flagged(self):
        problems = C.prompt_hygiene_errors("Slow push past a bloodstained ledger and corpses on the dock")
        self.assertTrue(any("shock" in p for p in problems))

    def test_neutral_money_spec_is_clean(self):
        self.assertEqual(C.prompt_hygiene_errors("Slow push across a ledger book; coin stack rises; contract execution date"), [])


if __name__ == "__main__":
    unittest.main()
