#!/usr/bin/env python3
"""v2.11 Batch 3 fixtures — N (one normalizer).

Spec: BUILD-BRIEF-v3 §1 row 8; CLASS-MAP-v2 Class N (items
17, 18, 19, 20, 21, 22, 24). Every fixture was first run
against the pre-fix code (branch start e2b7ee1) for its RED
receipt — see docs/ledger/task/v211/batch-03.md and
fixtures-red.txt / fixtures-green.txt beside it. Fixtures
marked CONTROL passed at baseline too: they are guards (the
behaviour must not regress), recorded as pass-by-design in
the red receipt.

Run: python3 scripts/test_v211_batch3.py
"""
import importlib.util
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
sys.path.insert(0, str(TOOLS))


def load_qc():
    spec = importlib.util.spec_from_file_location(
        "gemini_qc",
        ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
        / "gemini_qc.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


qc = load_qc()
import word_sync_audit as wsa  # noqa: E402


def load_nn():
    import number_normalizer as nn
    return nn


def shot(text, ats, start=0.0, end=6.0):
    toks = text.split()
    return {"shot_id": "S1", "start": start, "end": end,
            "template": "KineticStatement",
            "props": {"statement": {
                "text": text,
                "words": [{"text": t, "at": a}
                          for t, a in zip(toks, ats)]}}}


def atoms(*specs):
    return [{"word": w, "start": s, "end": e} for w, s, e in specs]


# ----------------------------------------------------------------
# gemini_qc surface — the grammar through diff_transcript
# ----------------------------------------------------------------

class GeminiGrammar(unittest.TestCase):
    def test_item17_no_g_rounding(self):
        findings = qc.diff_transcript(
            "The vault held 16,410,030 dollars in coin.",
            "The vault held 16,410,000 dollars in coin.")
        self.assertTrue(
            any(f["type"] == "number_mismatch" for f in findings),
            f"expected a number_mismatch, got {findings}")

    def test_item18_point_decimals_fold(self):
        for script, heard in (
                ("The rate was 3.25 that day.",
                 "The rate was three point twenty five that day."),
                ("It read 3.5.", "It read three point 5."),
                ("It read 3.05.", "It read three point oh five."),
                ("It read 3.1.", "It read three point ten."),
                ("It read 3.10.", "It read three point one zero.")):
            self.assertEqual(qc.diff_transcript(script, heard), [],
                             f"{script!r} vs {heard!r}")

    def test_item19_leading_point(self):
        for script, heard in (
                ("It was 0.5.", "It was point five."),
                ("It was 0.25.", "It was point twenty five.")):
            self.assertEqual(qc.diff_transcript(script, heard), [],
                             f"{script!r} vs {heard!r}")

    def test_item20_list_sum_both_directions(self):
        for script, heard in (
                ("one, two, and three", "six"),
                ("six", "one and five"),
                ("eleven", "six and five")):
            self.assertTrue(qc.diff_transcript(script, heard),
                            f"{script!r} vs {heard!r} must flag")

    def test_item20_positive_intra_number_and(self):
        for script, heard in (
                ("two hundred and fifty", "250"),
                ("250", "two hundred and fifty"),
                ("one thousand and five", "1005")):
            self.assertEqual(qc.diff_transcript(script, heard), [],
                             f"{script!r} vs {heard!r}")

    def test_decimal_folding_control(self):
        # CONTROL: 3.10 and 3.1 are the same VALUE (already true
        # at baseline through float; must stay true on Decimal).
        self.assertEqual(qc.diff_transcript(
            "The price was 3.10.", "The price was 3.1."), [])

    def test_item21_s_has_and_question_forms(self):
        for script, heard in (
                ("He has gone.", "He's gone."),
                ("Where is the ledger?", "Where's the ledger?"),
                ("It has been counted.", "It's been counted.")):
            self.assertEqual(qc.diff_transcript(script, heard), [],
                             f"{script!r} vs {heard!r}")

    def test_item21_s_swap_never_silent_control(self):
        # CONTROL: a real is/has swap flagged at baseline too.
        self.assertTrue(qc.diff_transcript(
            "He is gone.", "He has gone."))

    def test_item21_undecidable_s_is_a_minor(self):
        findings = qc.diff_transcript("He's finished.",
                                      "He's finished.")
        self.assertEqual(len(findings), 1, f"got {findings}")
        self.assertEqual(findings[0]["severity"], "minor")

    def test_decades_fold(self):
        for script, heard in (
                ("In the 1970s the rule changed.",
                 "In the seventies the rule changed."),
                ("In the '70s the rule changed.",
                 "In the seventies the rule changed."),
                ("The 1970s policy held.",
                 "The nineteen seventies policy held.")):
            self.assertEqual(qc.diff_transcript(script, heard), [],
                             f"{script!r} vs {heard!r}")

    def test_1000s_generates_thousands(self):
        self.assertEqual(qc.diff_transcript(
            "1000s of people queued.",
            "Thousands of people queued."), [])

    def test_residuals_never_silent_control(self):
        # CONTROL (brief §3 P-5): fraction/money spoken forms
        # stay OUT of the grammar — they must surface as
        # findings, never fold silently.
        self.assertTrue(qc.diff_transcript(
            "It cost 3.25 dollars.",
            "It cost three dollars twenty-five."))
        self.assertTrue(qc.diff_transcript(
            "It was 0.75.", "It was three quarters."))


# ----------------------------------------------------------------
# The normalizer itself
# ----------------------------------------------------------------

class NormalizerDirect(unittest.TestCase):
    def setUp(self):
        self.nn = load_nn()

    def test_1000s_keeps_of_as_its_own_token(self):
        res = self.nn.canonical_tokens("1000s of people")
        self.assertEqual(res.tokens[1], "of")
        self.assertEqual(res.tokens[2], "people")
        idx, readings = res.ambiguous[0]
        self.assertEqual(idx, 0)
        self.assertEqual(readings, frozenset(
            {"num<1000>", "dec<1000>"}))

    def test_possessive_s_guard(self):
        res = self.nn.canonical_tokens("John's book")
        self.assertIn("john's", res.tokens)
        self.assertNotIn("is", res.tokens)
        self.assertEqual(res.minors, [])

    def test_and_rule(self):
        nn = self.nn
        self.assertTrue(nn.and_joins_number(["seven", "hundred"]))
        self.assertTrue(nn.and_joins_number(["one", "thousand"]))
        self.assertFalse(nn.and_joins_number(["one"]))
        self.assertFalse(nn.and_joins_number(["twenty"]))

    def test_words_generator_spot_values(self):
        nn = self.nn
        self.assertEqual(nn.words_for_int(0), ["zero"])
        self.assertEqual(nn.words_for_int(250),
                         ["two", "hundred", "fifty"])
        self.assertEqual(nn.words_for_int(12500),
                         ["twelve", "thousand", "five", "hundred"])
        self.assertEqual(nn.words_for_int(1000000),
                         ["one", "million"])

    def test_round_trip_ints(self):
        nn = self.nn
        for n in range(0, 1000000):
            words = nn.words_for_int(n)
            readings = nn.parse_number_run(words, 0)
            self.assertIn((nn.num_token(n), len(words)), readings,
                          f"round trip failed for {n}: {words}")

    def test_round_trip_decimals_grid(self):
        nn = self.nn
        grid = [Decimal(f"{i}.{c:02d}")
                for i in (0, 1, 3, 10, 42, 99)
                for c in (1, 5, 10, 25, 50, 75, 80, 99)]
        grid += [Decimal("3.05"), Decimal("3.10"),
                 Decimal("10.80"), Decimal("0.25")]
        for value in grid:
            words = nn.words_for_decimal(value)
            readings = nn.parse_number_run(words, 0)
            self.assertIn((nn.num_token(value), len(words)),
                          readings,
                          f"round trip failed for {value}: {words}")


# ----------------------------------------------------------------
# word_sync surface — the grammar through pairing
# ----------------------------------------------------------------

class WordSyncGrammar(unittest.TestCase):
    def test_item22_one_and_two_fails(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("one and two", [0.0, 0.2, 0.4]),
            atoms(("one", 0.0, 0.2), ("two", 0.4, 0.6)))
        self.assertTrue(problems, f"expected problems, got {pairs}")

    def test_item22_between_without_and_fails(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("between twenty and thirty", [0.0, 0.2, 0.4, 0.6]),
            atoms(("between", 0.0, 0.2), ("twenty", 0.2, 0.4),
                  ("thirty", 0.6, 0.8)))
        self.assertTrue(problems, f"expected problems, got {pairs}")

    def test_item22_spoken_and_pairs_control(self):
        # CONTROL: when the ASR really speaks the "and", the
        # display "and" pairs with it — clean at baseline too.
        pairs, problems, _ = wsa.pair_shot(
            shot("between twenty and thirty", [0.0, 0.2, 0.4, 0.6]),
            atoms(("between", 0.0, 0.2), ("twenty", 0.2, 0.4),
                  ("and", 0.4, 0.6), ("thirty", 0.6, 0.8)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_item22_folded_atom_ride_control(self):
        # CONTROL: the genuine mid-number ride — "seven hundred
        # and two" against the folded atom stream stays clean.
        pairs, problems, _ = wsa.pair_shot(
            shot("seven hundred and two", [0.0, 0.15, 0.3, 0.55]),
            atoms(("seven", 0.0, 0.25), ("hundred", 0.25, 0.5),
                  ("two", 0.5, 0.75)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_item24_decade_pairs_with_bare_spoken_form(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("in the 1970s", [0.0, 0.2, 0.4]),
            atoms(("in", 0.0, 0.2), ("the", 0.2, 0.4),
                  ("seventies", 0.4, 0.7)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_item24_bare_decade_display(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("the '70s ended", [0.0, 0.2, 0.45]),
            atoms(("the", 0.0, 0.2), ("seventies", 0.2, 0.45),
                  ("ended", 0.45, 0.7)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_item24_1000s_pairs_and_keeps_of(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("1000s of people", [0.0, 0.3, 0.5]),
            atoms(("thousands", 0.0, 0.3), ("of", 0.3, 0.45),
                  ("people", 0.45, 0.8)))
        self.assertEqual(problems, [], f"got {problems}")
        self.assertEqual(pairs[1]["token"], "of")
        self.assertFalse(pairs[1].get("failed"))

    def test_s_pairs_by_context(self):
        pairs, problems, _ = wsa.pair_shot(
            shot("he's gone", [0.0, 0.3]),
            atoms(("he", 0.0, 0.15), ("has", 0.15, 0.3),
                  ("gone", 0.3, 0.55)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_s_unexpanded_atom_control(self):
        # CONTROL: an ASR atom carrying the contraction itself
        # pairs by the identity form — clean at baseline too.
        pairs, problems, _ = wsa.pair_shot(
            shot("he's gone", [0.0, 0.3]),
            atoms(("he's", 0.0, 0.3), ("gone", 0.3, 0.55)))
        self.assertEqual(problems, [], f"got {problems}")

    def test_s_swap_fails_control(self):
        # CONTROL: display "he is" against spoken "he has"
        # fails at baseline too.
        pairs, problems, _ = wsa.pair_shot(
            shot("he is gone", [0.0, 0.15, 0.3]),
            atoms(("he", 0.0, 0.15), ("has", 0.15, 0.3),
                  ("gone", 0.3, 0.55)))
        self.assertTrue(problems)


# ----------------------------------------------------------------
# Parity + import identity (M2 deletion-proof, items 21/24)
# ----------------------------------------------------------------

PARITY_CORPUS = [
    "The vault held 16,410,030 dollars in coin.",
    "It read three point twenty five that day.",
    "It was point five all along.",
    "one, two, and three men waited.",
    "two hundred and fifty came, then one thousand and five.",
    "He's gone and she's finished the count.",
    "Where's the ledger? It's been moved.",
    "In the 1970s and the '70s alike, 1000s of people queued.",
    "nineteen seventy-one and nineteen oh five.",
    "The price was 3.10, not three quarters.",
    "five dollars and twenty cents exactly.",
    "a hundred men, a thousand times.",
    "twenty twenty-five was the year.",
    "John's book and the bank's vault.",
    "six and five make eleven, one and two make three.",
]


class ParityAndIdentity(unittest.TestCase):
    def setUp(self):
        self.nn = load_nn()

    def test_cross_tool_parity(self):
        nn = self.nn
        for text in PARITY_CORPUS:
            expected = nn.canonical_tokens(text)
            q_tokens, q_amb, q_units = qc._normalize_tokens(text)
            w = wsa.canonical_sequence(text)
            self.assertEqual(q_tokens, expected.tokens, text)
            self.assertEqual(q_amb, expected.ambiguous, text)
            self.assertEqual(q_units, expected.units, text)
            self.assertEqual(w.tokens, expected.tokens, text)
            self.assertEqual(w.ambiguous, expected.ambiguous, text)
            self.assertEqual(w.units, expected.units, text)

    def test_import_identity(self):
        nn = self.nn
        copies = [p for p in ROOT.rglob("number_normalizer.py")
                  if ".git" not in p.parts]
        self.assertEqual(len(copies), 1, f"copies: {copies}")
        the_one = copies[0].resolve()
        self.assertEqual(Path(nn.__file__).resolve(), the_one)
        self.assertEqual(
            Path(qc._normalizer().__file__).resolve(), the_one)
        self.assertEqual(
            Path(wsa._normalizer().__file__).resolve(), the_one)

    def test_no_second_table_copy(self):
        table_defs = ("_UNITS = {", "_TENS = {", "_SCALES = {",
                      "ONES = [", "TENS = [", "_DECADE_WORDS = {",
                      "_ORDINAL_WORD = {", "_ABBREV = {")
        for path in (
                ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
                / "python" / "gemini_qc.py",
                TOOLS / "word_sync_audit.py"):
            src = path.read_text()
            self.assertIn("number_normalizer", src, str(path))
            for line in src.splitlines():
                for pat in table_defs:
                    self.assertFalse(
                        line.startswith(pat),
                        f"{path.name}: table copy survives: {line}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
