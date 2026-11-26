#!/usr/bin/env python3
"""v2.11 Batch 8F — Class F (scan scope, items 23/25/26).

Row 9 of the frozen brief (BUILD-BRIEF-v3 §1), adjudication
§14: the boundary exemption is DELETED (a sub-atom tail is
never exempt — words match whole atoms or they are findings);
the D7 cap scopes to the shared cue's own atoms while the
scan continues to shot end; cue authority is replaced by
cross-validation against the sealed narration alignment over
the WHOLE shot's coverage; the carry flush flushes pending
carries UNCONDITIONALLY at shot end. Plus the Batch 8
integration: the alignment artifact's hash is bound into
episode_state (voice stage), so the seal stands behind the
alignment word_sync consumes.

Acceptance is PROVISIONAL (ERRATA-1, E-1): this suite
re-runs against the FINAL cue builders at Batch 9's exit.
Re-run command:
    python3 scripts/test_v211_batch8f.py
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(NATIVE))
import word_sync_audit as wsa  # noqa: E402
import narration_alignment as na  # noqa: E402
import episode_state as E  # noqa: E402

EARLY, LATE = 0.05, 0.20


def shot(text, ats, start=0.0, end=6.0, cue_end=None,
         shot_id="S1", cue_ids=None):
    toks = text.split()
    s = {"shot_id": shot_id, "start": start, "end": end,
         "template": "KineticStatement",
         "props": {"statement": {"mode": "words", "text": text,
                                 "words": [{"text": t, "at": a}
                                           for t, a in
                                           zip(toks, ats)]}}}
    if cue_end is not None:
        s["cue_end"] = cue_end
    if cue_ids is not None:
        s["narration"] = {"cue_ids": cue_ids}
    return s


def asr(*atoms):
    return [{"word": w, "start": s, "end": e} for w, s, e in atoms]


def alignment_for(narration, atoms):
    nb = (narration + "\n").encode()
    ab = json.dumps({"words": asr(*atoms)}).encode()
    return na.seal(na.build_alignment(nb, ab))


# ----------------------------------------------------------------
# Item 23 — the boundary exemption is deleted
# ----------------------------------------------------------------
class BoundaryExemptionDeleted(unittest.TestCase):
    def test_sub_atom_tail_before_the_cut_is_a_finding(self):
        # Hark F13's repro: the ASR split "bankers" into two
        # atoms; the display shows only "bank"; the tail atom
        # "ers" starts 0.08 s before the cut. At baseline the
        # leftover scan's 0.1 s boundary exemption swallows
        # it ([]). Post-F it is a FINDING.
        _, problems, _e, _inc = wsa.pair_shot_full(
            shot("The bank", [0.1, 5.0]),
            asr(("The", 0.1, 0.4), ("bank", 5.0, 5.92),
                ("ers", 5.92, 6.3)))
        self.assertTrue(
            any("not shown on screen" in p and "ers" in p
                for p in problems), problems)

    def test_tail_shown_as_its_own_token_passes(self):
        # Guard (must-build): the same atoms with the tail
        # shown as a display token pair clean — the fix must
        # not become an always-fail.
        _, problems, _e, _inc = wsa.pair_shot_full(
            shot("The bank ers", [0.1, 5.0, 5.92]),
            asr(("The", 0.1, 0.4), ("bank", 5.0, 5.92),
                ("ers", 5.92, 6.3)))
        self.assertEqual(problems, [])


# ----------------------------------------------------------------
# Item 25 — the D7 cap scopes to the shared cue's own atoms;
# the scan continues to shot end
# ----------------------------------------------------------------
class D7CapRescoped(unittest.TestCase):
    OMITTED = (("all", 3.5, 3.8), ("the", 3.9, 4.1),
               ("silver", 4.2, 4.7), ("reserves", 4.8, 5.2))

    def test_cue_end_inside_the_shot_never_truncates(self):
        # stream4 F2 / stream6 F5: cue_end 3.0 silences four
        # omitted words at 3.5-5.2 s at baseline ([]). The
        # scan continues to the shot end post-F.
        _, problems, _e, _inc = wsa.pair_shot_full(
            shot("The bank held", [0.1, 0.5, 1.0], cue_end=3.0),
            asr(("The", 0.1, 0.4), ("bank", 0.5, 0.9),
                ("held", 1.0, 1.4), *self.OMITTED))
        self.assertTrue(
            any("not shown on screen" in p and "silver" in p
                for p in problems), problems)

    def test_shared_cue_positive_pair(self):
        # Positive shared-cue (D7) case: shots A and B share
        # one cue whose span ends with B. A's statement
        # validates on its own span; the shared cue's later
        # atoms (starting at/after A's end) are not A's
        # leftovers — A passes. The sibling: an omitted word
        # INSIDE A's span still flags despite the shared cue.
        atoms = asr(("The", 0.1, 0.4), ("bank", 0.5, 0.9),
                    ("held", 1.0, 1.4), ("the", 1.5, 1.7),
                    ("silver", 1.8, 2.2),
                    ("reserves", 6.0, 6.5), ("in", 6.6, 6.8),
                    ("the", 6.8, 7.0), ("vault", 7.1, 7.6))
        a = shot("The bank held the silver",
                 [0.1, 0.5, 1.0, 1.5, 1.8], start=0.0, end=6.0,
                 shot_id="A", cue_ids=["C1"])
        b = shot("reserves in the vault", [0.0, 0.6, 0.8, 1.1],
                 start=6.0, end=12.0, shot_id="B", cue_ids=["C1"])
        violations, _stats = wsa.audit(
            {"shots": [a, b]}, atoms, EARLY, LATE,
            cue_ends={"C1": 12.0})
        self.assertEqual(violations, [])
        # Sibling: "silver" (1.8-2.2, inside A's span) omitted
        # from A's statement while the cue is still shared.
        a2 = shot("The bank held the", [0.1, 0.5, 1.0, 1.5],
                  start=0.0, end=6.0, shot_id="A", cue_ids=["C1"])
        violations, _stats = wsa.audit(
            {"shots": [a2, b]}, atoms, EARLY, LATE,
            cue_ends={"C1": 12.0})
        self.assertTrue(
            any("not shown on screen" in v and "silver" in v
                for v in violations), violations)


# ----------------------------------------------------------------
# Item 26 — the carry flush is unconditional at shot end
# ----------------------------------------------------------------
class CarryFlushUnconditional(unittest.TestCase):
    def test_atom_starting_after_shot_end_is_decided(self):
        # Batch 1's F-36 shape (atom 6.2-7.0 vs shot end 6.0):
        # at baseline pair_shot reports NO problem (the outcome
        # hides in the dropped incomplete channel). Post-F the
        # flush fires as a problem — decided, not dropped
        # (adjudication §14 supersedes the F-36 disposition;
        # registered as CE-8F-1).
        s = shot("The bank", [0.1, 1.0])
        atoms = asr(("The", 0.1, 0.4), ("bankers", 6.2, 7.0))
        _, problems, _e, inc = wsa.pair_shot_full(s, atoms)
        self.assertTrue(
            any("not fully shown" in p for p in problems),
            problems)
        self.assertEqual(inc, [])
        violations, stats = wsa.audit({"shots": [s]}, atoms,
                                      EARLY, LATE)
        self.assertTrue(violations)
        self.assertEqual(stats["incomplete"], [])

    def test_atom_starting_exactly_at_shot_end_is_decided(self):
        # stream6 F4's probe numbers: the atom spans
        # 6.0-6.49 against shot_end 6.0 — both start and end
        # are >= the shot end, so no `< shot_end` test can
        # ever fire (reply-9's arithmetic, accepted in
        # adjudication §14). The unconditional flush decides
        # it.
        _, problems, _e, _inc = wsa.pair_shot_full(
            shot("The bank", [0.1, 1.0]),
            asr(("The", 0.1, 0.4), ("bankers", 6.0, 6.49)))
        self.assertTrue(
            any("not fully shown" in p for p in problems),
            problems)


# ----------------------------------------------------------------
# Item 25 — cue authority replaced by the sealed alignment,
# cross-validated over the WHOLE shot's coverage
# ----------------------------------------------------------------
NARR = "The bank held all the silver reserves in the vault"
TRUE = (("The", 0.1, 0.4), ("bank", 0.5, 0.9), ("held", 1.0, 1.4),
        ("all", 3.5, 3.8), ("the", 3.9, 4.1),
        ("silver", 4.2, 4.7), ("reserves", 4.8, 5.2),
        ("in", 5.3, 5.5), ("the", 5.5, 5.7), ("vault", 5.7, 6.0))
FULL_ATS = [0.1, 0.5, 1.0, 3.5, 3.9, 4.2, 4.8, 5.3, 5.5, 5.7]


class ScanCrossShotAccounting(unittest.TestCase):
    """The episode-level accounting over the per-shot scan:
    a leftover form's owner is the shot whose span contains
    its midpoint; consumption by the owning statement shot
    and carriage by a non-statement shot withdraw the
    charge, nothing else does."""

    def test_next_shot_consumption_rescues(self):
        a = shot("The bank held", [0.1, 0.6, 1.2], start=0.0,
                 end=6.0, shot_id="A")
        b = shot("So it goes", [0.05, 0.6, 1.0], start=6.0,
                 end=12.0, shot_id="B")
        atoms = asr(("The", 0.1, 0.4), ("bank", 0.6, 1.0),
                    ("held", 1.2, 1.6), ("so", 5.95, 6.3),
                    ("it", 6.6, 6.9), ("goes", 7.0, 7.5))
        violations, _stats = wsa.audit(
            {"shots": [a, b]}, atoms, EARLY, LATE)
        self.assertEqual(
            [v for v in violations
             if "not shown on screen" in v], [], violations)

    def test_carried_speech_rescues(self):
        a = shot("The bank held", [0.1, 0.6, 1.2], start=0.0,
                 end=6.0, shot_id="A")
        doc = {"shot_id": "D", "start": 6.0, "end": 12.0,
               "template": "DocPage", "props": {}}
        atoms = asr(("The", 0.1, 0.4), ("bank", 0.6, 1.0),
                    ("held", 1.2, 1.6), ("and", 5.95, 6.4))
        violations, _stats = wsa.audit(
            {"shots": [a, doc]}, atoms, EARLY, LATE)
        self.assertEqual(
            [v for v in violations
             if "not shown on screen" in v], [], violations)

    def test_tail_is_not_rescued_by_the_next_shot(self):
        a = shot("The bank", [0.1, 5.0], start=0.0, end=6.0,
                 shot_id="A")
        b = shot("Silver fell", [0.4, 1.2], start=6.0,
                 end=12.0, shot_id="B")
        atoms = asr(("The", 0.1, 0.4), ("bank", 5.0, 5.92),
                    ("ers", 5.92, 6.3), ("Silver", 6.4, 7.0),
                    ("fell", 7.2, 7.6))
        violations, _stats = wsa.audit(
            {"shots": [a, b]}, atoms, EARLY, LATE)
        # The tail is charged to A (here in the scan's
        # leftover wording — the two-atom shape; the
        # one-atom split shape is the carry fixture above):
        # B owns its midpoint but never consumed it, so the
        # accounting does not rescue it.
        self.assertTrue(
            any(v.startswith("A:") and "ers" in v
                for v in violations), violations)

    def test_partial_rescue_keeps_the_unrescued_form(self):
        a = shot("The bank held", [0.1, 0.6, 1.2], start=0.0,
                 end=6.0, shot_id="A")
        b = shot("So it goes", [0.05, 0.6, 1.0], start=6.0,
                 end=12.0, shot_id="B")
        atoms = asr(("The", 0.1, 0.4), ("bank", 0.6, 1.0),
                    ("held", 1.2, 1.6), ("silver", 3.0, 3.5),
                    ("so", 5.95, 6.3), ("it", 6.6, 6.9),
                    ("goes", 7.0, 7.5))
        violations, _stats = wsa.audit(
            {"shots": [a, b]}, atoms, EARLY, LATE)
        left = [v for v in violations
                if "not shown on screen" in v]
        self.assertEqual(len(left), 1, violations)
        self.assertIn("silver", left[0])
        self.assertNotIn("'so'", left[0])


class AlignmentAuthority(unittest.TestCase):
    def setUp(self):
        self.al = alignment_for(NARR, TRUE)

    def test_independence_cue_and_atoms_corrupted_together(self):
        # The cue AND its Whisper atoms omit the same words;
        # the statement built from them agrees with them
        # perfectly. The sealed alignment holds the omitted
        # words inside the shot's span — the shot FAILS,
        # proving the check does not consume the atoms it
        # was built from. At baseline this returns [].
        corrupt = [a for a in TRUE
                   if a[0] in ("The", "bank", "held")]
        violations, _stats = wsa.audit(
            {"shots": [shot("The bank held", [0.1, 0.5, 1.0])]},
            asr(*corrupt), EARLY, LATE, alignment=self.al)
        self.assertTrue(
            any("sealed alignment" in v for v in violations),
            violations)

    def test_stale_early_cue_fails(self):
        # Stale-EARLY cue: cue end 3.5 in a 6 s shot — the
        # statement and its atoms end at 3.5 while the sealed
        # alignment holds speech through 6.0 inside the
        # shot's span. At baseline this returns [].
        early = [a for a in TRUE if a[2] <= 3.5]
        violations, _stats = wsa.audit(
            {"shots": [shot("The bank held", [0.1, 0.5, 1.0])]},
            asr(*early), EARLY, LATE, alignment=self.al)
        self.assertTrue(
            any("sealed alignment" in v for v in violations),
            violations)

    def test_stale_late_cue_fails(self):
        # Stale-LATE cue: the tail's atoms and reveal times
        # are shifted +0.7 s past the sealed onsets — the
        # cross-validation rejects disagreement in this
        # direction too (already caught at baseline by the
        # onset comparison; the per-shot cross-check must
        # keep catching it).
        late = [(w, s + (0.7 if s >= 3.5 else 0),
                 e + (0.7 if s >= 3.5 else 0)) for w, s, e in TRUE]
        ats = [a if a < 3.5 else a + 0.7 for a in FULL_ATS]
        violations, _stats = wsa.audit(
            {"shots": [shot(NARR, ats, end=7.0)]},
            asr(*late), EARLY, LATE, alignment=self.al)
        self.assertTrue(
            any("sealed alignment" in v for v in violations),
            violations)

    def test_genuine_full_statement_passes(self):
        violations, _stats = wsa.audit(
            {"shots": [shot(NARR, FULL_ATS)]},
            asr(*TRUE), EARLY, LATE, alignment=self.al)
        self.assertEqual(violations, [])

    def test_genuine_excerpt_passes(self):
        # Batch 5's genuine shape: the statement excerpts
        # the narration and the shot ends with the excerpt —
        # sealed tokens beyond the shot's span are not its
        # coverage. Must keep passing under per-shot
        # cross-validation.
        narr = "The bank held 250 dollars in coin and then closed."
        atoms = (("the", 0.00, 0.18), ("bank", 0.22, 0.48),
                 ("held", 0.52, 0.78), ("two", 0.82, 0.98),
                 ("hundred", 0.98, 1.26), ("and", 1.26, 1.40),
                 ("fifty", 1.40, 1.66), ("dollars", 1.70, 2.06),
                 ("in", 2.10, 2.24), ("coin", 2.28, 2.62),
                 ("and", 2.66, 2.80), ("then", 2.84, 3.06),
                 ("closed", 3.10, 3.44))
        al = alignment_for(narr, atoms)
        s = shot("The bank held 250 dollars in coin",
                 [0.00, 0.22, 0.52, 0.82, 1.70, 2.10, 2.28],
                 end=2.64)
        violations, _stats = wsa.audit(
            {"shots": [s]}, asr(*atoms), EARLY, LATE,
            alignment=al)
        self.assertEqual(violations, [])

    def test_unscanned_words_after_cue_end_fail(self):
        # Per-shot coverage (addendum-sol #2): the cue
        # agrees on its own span (ends 3.0) and the atoms
        # carry the whole shot, but the statement stops at
        # the cue end — words at 3.5-5.2 sit unscanned
        # inside the shot. Both the scan and the sealed
        # cross-validation must fire.
        s = shot("The bank held", [0.1, 0.5, 1.0], cue_end=3.0)
        violations, _stats = wsa.audit(
            {"shots": [s]}, asr(*TRUE), EARLY, LATE,
            alignment=self.al)
        self.assertTrue(
            any("not shown on screen" in v for v in violations),
            violations)
        self.assertTrue(
            any("sealed alignment" in v for v in violations),
            violations)


# ----------------------------------------------------------------
# The seal binding — episode_state stands behind the alignment
# ----------------------------------------------------------------
class AlignmentSealBinding(unittest.TestCase):
    NARRATION = "The bank held the silver.\n"
    ATOMS = (("The", 0.1, 0.4), ("bank", 0.5, 0.9),
             ("held", 1.0, 1.4), ("the", 1.5, 1.7),
             ("silver", 1.8, 2.2))

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.dir = Path(self._td.name)
        narr = self.dir / "narration.md"
        narr.write_text(self.NARRATION, encoding="utf-8")
        self.narr_sha = hashlib.sha256(
            narr.read_bytes()).hexdigest()
        art = alignment_for(self.NARRATION.rstrip("\n"),
                            self.ATOMS)
        self.al_path = self.dir / "alignment.json"
        self.al_path.write_text(json.dumps(art, indent=1),
                                encoding="utf-8")
        self.al_sha = hashlib.sha256(
            self.al_path.read_bytes()).hexdigest()
        self.record = {"stages": {"text_lock": {
            "artifact": "narration.md", "sha256": self.narr_sha}}}

    def tearDown(self):
        self._td.cleanup()

    def _entry(self, day="2026-11-27", binding="valid"):
        checks = {"synthesis_requests": 1, "repair_requests": 0}
        if binding == "valid":
            checks["narration_alignment"] = {
                "artifact": "alignment.json",
                "sha256": self.al_sha}
        elif binding == "badsha":
            checks["narration_alignment"] = {
                "artifact": "alignment.json",
                "sha256": "0" * 64}
        return {"artifact": "master.wav", "sha256": "f" * 64,
                "date": day, "sealed_on": day + "T10:00:00Z",
                "recorded_by": "test", "checks": checks}

    def _errors(self, entry):
        return E._alignment_binding_errors(
            self.record, entry, self.dir)

    def test_valid_binding_stands(self):
        self.assertEqual(self._errors(self._entry()), [])

    def test_valid_binding_stands_through_the_registry(self):
        errs = E.stage_check_errors(
            self.record, "voice", self._entry(), base=self.dir)
        self.assertFalse(
            any("alignment" in e for e in errs), errs)

    def test_tampered_artifact_file_refused(self):
        self.al_path.write_text(
            self.al_path.read_text(encoding="utf-8") + " ",
            encoding="utf-8")
        self.assertTrue(
            any("alignment" in e for e in self._errors(
                self._entry())), self._errors(self._entry()))

    def test_wrong_file_hash_refused(self):
        self.assertTrue(self._errors(self._entry(
            binding="badsha")))

    def test_narration_linkage_refused(self):
        # An alignment sealed against a DIFFERENT narration:
        # its narration_sha256 cannot equal the record's
        # text_lock binding.
        other = alignment_for("Another narration entirely.",
                              (("Another", 0.1, 0.5),
                               ("narration", 0.6, 1.0),
                               ("entirely", 1.1, 1.6)))
        self.al_path.write_text(json.dumps(other, indent=1),
                                encoding="utf-8")
        entry = self._entry()
        entry["checks"]["narration_alignment"] = {
            "artifact": "alignment.json",
            "sha256": hashlib.sha256(
                self.al_path.read_bytes()).hexdigest()}
        self.assertTrue(
            any("alignment" in e for e in self._errors(entry)),
            self._errors(entry))

    def test_edited_artifact_refused(self):
        # The artifact's self-hash no longer matches its
        # contents (a token onset edited after sealing).
        art = json.loads(self.al_path.read_text(encoding="utf-8"))
        art["tokens"][0]["onset"] = 9.99
        self.al_path.write_text(json.dumps(art, indent=1),
                                encoding="utf-8")
        entry = self._entry()
        entry["checks"]["narration_alignment"] = {
            "artifact": "alignment.json",
            "sha256": hashlib.sha256(
                self.al_path.read_bytes()).hexdigest()}
        self.assertTrue(
            any("alignment" in e for e in self._errors(entry)),
            self._errors(entry))

    def test_missing_binding_refused_after_adoption(self):
        self.assertTrue(
            any("alignment" in e for e in self._errors(
                self._entry(binding="absent"))),
            self._errors(self._entry(binding="absent")))

    def test_missing_binding_tolerated_before_adoption(self):
        # E10-era shape: a governed voice entry sealed
        # 2026-11-25, before the binding existed — the seal
        # must not retro-fail it.
        self.assertEqual(
            self._errors(self._entry(day="2026-11-25",
                                     binding="absent")), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
