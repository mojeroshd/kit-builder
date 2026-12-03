#!/usr/bin/env python3
"""Closed-packet receipt (v2.12 phase 1) — fixture suite.

Happy path plus every proven-attack shape from the 2026-12-03
receipt round: a verification anomaly must come back as
FULL_CHECK_REQUIRED with a named reason — never as a pass, never
as an exception. All keys are throwaway keys generated in scratch;
no real key material is ever in a fixture.

Run: python3 -B -m unittest scripts.test_packet_receipt
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import packet_receipt as pr

COMMIT = "a" * 40
WINDOW = {"not_before": "2026-01-01T00:00:00Z",
          "not_after": "2027-01-01T00:00:00Z"}
TOOLS = [{"path": "scripts/episode_state.py", "blob_sha": "e" * 40},
         {"path": "TOOLCHAIN/FROZEN_FORMAT_V1/tools/check_render.py",
          "blob_sha": "f" * 40}]
ATTESTATION = {"provider": "github-actions", "run_id": "47110000000",
               "job_id": "47110000001", "workflow": "ci",
               "commit_sha": COMMIT, "attestation_sha256": "c" * 64}
ISSUED = "2026-12-03T12:00:00Z"


def write_packet(root):
    root.mkdir(parents=True)
    state = {"episode": "e99-fixture", "schema": "timeledger.episode-state.v1",
             "stages": {"final_package": {
                 "artifact": "final-package-record.json",
                 "sha256": "b" * 64, "date": "2026-12-03"}}}
    (root / "episode-state.json").write_text(json.dumps(state, indent=1))
    (root / "narration.md").write_text("the locked narration\n")
    (root / "build").mkdir()
    (root / "build" / "notes.md").write_text("build notes\n")


class PacketReceipt(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="receipt-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.packet = self.tmp / "packet"
        write_packet(self.packet)
        self.priv, self.pub = pr.generate_keypair()
        self.registry = {"test-key-1": {
            "public_key_pem": self.pub, "not_before": WINDOW["not_before"],
            "not_after": WINDOW["not_after"], "revoked": False}}
        self.revocation = pr.new_revocation_list(
            signed_by="test-key-1", private_key_pem=self.priv,
            issued_at=ISSUED)

    def issue(self, **over):
        args = dict(packet_slug="e99-fixture", private_key_pem=self.priv,
                    key_id="test-key-1", key_validity=dict(WINDOW),
                    commit_sha=COMMIT, tools=TOOLS,
                    ci_attestation=dict(ATTESTATION), issuer="ci-fixture",
                    issued_at=ISSUED)
        args.update(over)
        return pr.issue_receipt(self.packet, **args)

    def verify(self, **over):
        args = dict(key_registry=self.registry,
                    revocation_list=self.revocation,
                    expected_commit_sha=COMMIT, expected_tools=TOOLS)
        args.update(over)
        return pr.verify_receipt(self.packet, **args)

    def assertFull(self, verdict, reason):
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED,
                         verdict.reasons)
        self.assertIn(reason, verdict.reasons)

    # -- happy paths ------------------------------------------------
    def test_happy_path_valid(self):
        self.issue()
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.VALID, verdict.reasons)

    def test_revocation_chain_appends(self):
        receipt = self.issue()
        v1 = pr.append_revocation(
            self.revocation,
            {"kind": "receipt", "receipt_id": "0" * 64,
             "revoked_at": ISSUED, "reason": "some other packet"},
            signed_by="test-key-1", private_key_pem=self.priv,
            issued_at=ISSUED)
        ok, reasons = pr.verify_revocation_list(v1, self.registry)
        self.assertTrue(ok, reasons)
        # An unrelated revocation does not touch this receipt.
        self.assertEqual(self.verify(revocation_list=v1).status, pr.VALID)
        self.assertEqual(receipt["packet"], "e99-fixture")

    # -- packet-content attacks --------------------------------------
    def test_tampered_file(self):
        self.issue()
        (self.packet / "narration.md").write_text("edited after closure\n")
        self.assertFull(self.verify(), "tampered_file:narration.md")

    def test_extra_file(self):
        self.issue()
        (self.packet / "sneaked-in.md").write_text("not in the manifest\n")
        self.assertFull(self.verify(), "extra_file:sneaked-in.md")

    def test_missing_file(self):
        self.issue()
        (self.packet / "build" / "notes.md").unlink()
        self.assertFull(self.verify(), "missing_file:build/notes.md")

    def test_state_record_tampered(self):
        self.issue()
        state = json.loads((self.packet / "episode-state.json").read_text())
        state["stages"]["final_package"]["sha256"] = "0" * 64
        (self.packet / "episode-state.json").write_text(json.dumps(state))
        verdict = self.verify()
        self.assertFull(verdict, "state_record_mismatch")
        self.assertIn("final_stage_mismatch", verdict.reasons)

    # -- binding attacks ---------------------------------------------
    def test_wrong_commit(self):
        self.issue()
        self.assertFull(self.verify(expected_commit_sha="d" * 40),
                        "wrong_commit")

    def test_tool_mismatch(self):
        self.issue()
        other = [{"path": "scripts/episode_state.py", "blob_sha": "0" * 40}]
        self.assertFull(self.verify(expected_tools=other), "tool_mismatch")

    def test_payload_edited_after_signing(self):
        self.issue()
        path = self.packet / pr.RECEIPT_FILENAME
        receipt = json.loads(path.read_text())
        receipt["tools"][0]["blob_sha"] = "0" * 40
        path.write_text(json.dumps(receipt))
        self.assertFull(self.verify(), "bad_signature")

    def test_multiple_receipts(self):
        self.issue()
        shutil.copy(self.packet / pr.RECEIPT_FILENAME,
                    self.packet / "receipt-copy.json")
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)
        self.assertTrue(any(r.startswith("multiple_receipts")
                            for r in verdict.reasons), verdict.reasons)

    # -- key attacks ---------------------------------------------------
    def test_unknown_key(self):
        self.issue()
        verdict = self.verify(key_registry={})
        self.assertFull(verdict, "unknown_key")

    def test_key_outside_validity(self):
        self.issue(issued_at="2025-06-01T00:00:00Z")
        self.assertFull(self.verify(), "key_outside_validity")

    def test_key_revoked_by_list(self):
        self.issue()
        lst = pr.append_revocation(
            self.revocation,
            {"kind": "key", "key_id": "test-key-1",
             "revoked_at": ISSUED, "reason": "key compromised"},
            signed_by="test-key-1", private_key_pem=self.priv,
            issued_at=ISSUED)
        self.assertFull(self.verify(revocation_list=lst), "key_revoked")

    def test_receipt_revoked_by_list(self):
        receipt = self.issue()
        lst = pr.append_revocation(
            self.revocation,
            {"kind": "receipt", "receipt_id": receipt["receipt_id"],
             "revoked_at": ISSUED, "reason": "defect found post-closure"},
            signed_by="test-key-1", private_key_pem=self.priv,
            issued_at=ISSUED)
        self.assertFull(self.verify(revocation_list=lst), "receipt_revoked")

    # -- revocation-list attacks --------------------------------------
    def test_revocation_list_missing(self):
        self.issue()
        self.assertFull(self.verify(revocation_list=None),
                        "revocation_list_missing")

    def test_revocation_list_forged_signature(self):
        self.issue()
        _, other_pub = pr.generate_keypair()
        other_priv, _ = pr.generate_keypair()
        forged = pr.new_revocation_list(
            signed_by="test-key-1", private_key_pem=other_priv,
            issued_at=ISSUED)
        verdict = self.verify(revocation_list=forged)
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)
        self.assertTrue(any(r.startswith("revocation_list_invalid")
                            for r in verdict.reasons), verdict.reasons)
        self.assertNotEqual(other_pub, self.pub)  # distinct fixture keys

    # -- garbage in, FULL out, never an exception ----------------------
    def test_receipt_not_json(self):
        (self.packet / pr.RECEIPT_FILENAME).write_text("not json at all")
        self.assertFull(self.verify(), "receipt_unparseable")

    def test_receipt_field_wrong_type(self):
        self.issue()
        path = self.packet / pr.RECEIPT_FILENAME
        receipt = json.loads(path.read_text())
        receipt["files"] = "a string, not a manifest"
        path.write_text(json.dumps(receipt))
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)

    def test_packet_dir_missing(self):
        verdict = pr.verify_receipt(self.tmp / "does-not-exist",
                                    key_registry=self.registry,
                                    revocation_list=self.revocation)
        self.assertFull(verdict, "packet_missing")


if __name__ == "__main__":
    unittest.main()
