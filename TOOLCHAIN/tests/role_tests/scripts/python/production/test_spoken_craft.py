"""Spoken Script Craft: advisory written-for-the-ear heuristics (warnings only, never errors)."""
import unittest

import check as C


def beats(*chunks_per_beat):
    return [{"id": i, "chunks": [{"text": t} for t in chunks]}
            for i, chunks in enumerate(chunks_per_beat, start=1)]


def warns(*chunks_per_beat):
    return C.spoken_craft_findings(beats(*chunks_per_beat))[0]


class SpokenCraft(unittest.TestCase):
    def test_clean_spoken_text_has_no_findings(self):
        text = ("In 1954, Washington collected 2,338 million dollars from drivers. It didn't spend it on roads. "
                "The money went to the general treasury. Senators knew it. Governors knew it. "
                "So why did nobody change the rule for another two years?")
        self.assertEqual(warns([text]), [])

    def test_cliches_are_flagged(self):
        w = warns(["But here's the thing. Let that sink in. The rest is history."])
        self.assertTrue(any("cliche" in m for m in w))

    def test_listener_hostile_constructions(self):
        w = warns(["The state and the city paid 40 and 60 percent respectively; the former complained."])
        self.assertTrue(any("listener-hostile" in m for m in w))

    def test_number_dense_sentence(self):
        w = warns(["In 1921 roads took 1,409 million dollars, 749 from property and 123 from drivers."])
        self.assertTrue(any("3+ numbers" in m for m in w))

    def test_two_numbers_are_fine(self):
        self.assertFalse(any("3+ numbers" in m for m in warns(["By 1933 drivers paid 701 million dollars."])))

    def test_digit_opener(self):
        self.assertTrue(any("open on a number" in m for m in warns(["1954 was the year it broke."])))

    def test_question_run(self):
        w = warns(["Who paid? Who profited? Who carried the cost? The ledger answers."])
        self.assertTrue(any("rhetorical questions" in m for m in w))

    def test_hype_budget(self):
        w = warns(["An incredible, shocking, insane and staggering plan."])
        self.assertTrue(any("hype adjectives" in m for m in w))

    def test_no_contractions_in_long_script(self):
        sentence = "The state did not pay for the road and the county did not either. "
        self.assertTrue(any("no contractions" in m for m in warns([sentence * 30])))

    def test_short_script_skips_contraction_rule(self):
        self.assertFalse(any("no contractions" in m for m in warns(["The state did not pay."])))

    def test_flat_rhythm(self):
        flat = " ".join(["The road was built with money from the county."] * 10)
        self.assertTrue(any("flat rhythm" in m for m in warns([flat])))

    def test_varied_rhythm_passes(self):
        varied = ("It failed. The county raised a second levy on every farm along the route that spring. "
                  "Nobody paid. Then the state stepped in with a bond that took thirty years to retire. "
                  "It worked. Farmers sold more grain. Towns grew. "
                  "But the bond carried interest that outlived every official who signed it.")
        self.assertFalse(any("flat rhythm" in m for m in warns([varied])))

    def test_tags_are_ignored(self):
        self.assertEqual(warns(["<short pause> It didn't work. <sigh> Nobody paid."]), [])

    def test_stats_marked_advisory(self):
        self.assertTrue(C.spoken_craft_findings(beats(["It didn't work."]))[1]["advisory_only"])


if __name__ == "__main__":
    unittest.main()
