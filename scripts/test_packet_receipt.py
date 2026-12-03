#!/usr/bin/env python3
"""Closed-packet receipt (v2.12 phase 1.5) — fixture suite.

The phase-1 suite's 19 cases, adapted to the consultation
format (DSSE-style envelope beside the packet, Merkle over the
git tree at seal_commit, keyring file + git-ancestry validity,
JSONL revocation chain), plus the consultation's first test —
the differential invariant — and its named binding/key attacks
(identical-contents packet swap, reseal replay, envelope-only
key_id edit, keyring-from-PR-head, CRLF flip, content swap).

A verification anomaly must come back as FULL_CHECK_REQUIRED
with a named reason — never as a pass, never as an exception.
All keys are throwaway keys generated in scratch; no real key
material is ever in a fixture. Fixture repos are real git repos:
ancestry is the validity mechanism, so the tests must be too.

Run: python3 -B -m unittest scripts.test_packet_receipt
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import packet_receipt as pr

PACKET_PATH = "packets/e99"
PACKET_ID = "e99-fixture"
CHECKERS = ["scripts/check_a.py", "scripts/check_b.py"]
DEPS = ["deps/config.json", "deps/lock.txt"]
ATTEST_DIGEST = "c" * 64
ISSUED = "2026-12-03T12:00:00Z"
GIT_ENV = dict(os.environ,
               GIT_AUTHOR_NAME="Receipt Test",
               GIT_AUTHOR_EMAIL="receipt-test@example.invalid",
               GIT_COMMITTER_NAME="Receipt Test",
               GIT_COMMITTER_EMAIL="receipt-test@example.invalid")


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo)] + list(args),
                       env=GIT_ENV, capture_output=True)
    if check and r.returncode != 0:
        raise AssertionError("git %s failed: %s" % (
            " ".join(args), r.stderr.decode("utf-8", "replace")))
    return r.stdout.decode("utf-8", "replace").strip()


def write_packet(root, slug=PACKET_ID):
    root.mkdir(parents=True, exist_ok=True)
    state = {"episode": slug, "schema": "timeledger.episode-state.v1",
             "stages": {"final_package": {
                 "artifact": "final-package-record.json",
                 "sha256": "b" * 64, "date": "2026-12-03"}}}
    (root / "episode-state.json").write_text(json.dumps(state, indent=1))
    (root / "narration.md").write_text("the locked narration\n")
    (root / "build").mkdir(exist_ok=True)
    (root / "build" / "notes.md").write_text("build notes\n")


class PacketReceipt(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="receipt-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main", ".")
        self.packet = self.repo / PACKET_PATH
        write_packet(self.packet)
        for rel in CHECKERS:
            p = self.repo / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# checker fixture\n")
        for rel in DEPS:
            p = self.repo / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("deps fixture\n")
        self.c0 = self.commit_all("packet + checkers + deps")
        self.priv, self.pub = pr.generate_keypair()
        self.keyring_obj = {"keys": [{
            "key_id": "test-key-1", "pubkey_pem": self.pub,
            "status": "active", "valid_from_commit": self.c0,
            "retired_at_commit": None}]}
        keyring_path = self.repo / pr.KEYRING_PATH
        keyring_path.parent.mkdir(parents=True, exist_ok=True)
        keyring_path.write_text(json.dumps(self.keyring_obj, indent=1))
        self.seal = self.commit_all("keyring")
        self.keyring = pr.parse_keyring(self.keyring_obj)
        self.envelope = self.issue()
        self.c2 = self.commit_all("receipt")

    # -- fixture plumbing -------------------------------------------
    def commit_all(self, msg):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", msg)
        return git(self.repo, "rev-parse", "HEAD")

    def issue(self, **over):
        args = dict(packet_id=PACKET_ID, packet_path=PACKET_PATH,
                    seal_commit=self.seal, private_key_pem=self.priv,
                    key_id="test-key-1",
                    ci_attestation_digest=ATTEST_DIGEST,
                    checker_paths=CHECKERS, deps_paths=DEPS,
                    revocation_head=pr.GENESIS_HEAD, issued_at=ISSUED)
        args.update(over)
        return pr.issue_receipt(self.repo, **args)

    def verify(self, **over):
        args = dict(keyring=self.keyring, revocation_entries=[],
                    required_checkers=CHECKERS, deps_paths=DEPS,
                    expected_attestation_digest=ATTEST_DIGEST)
        args.update(over)
        return pr.verify_receipt(self.repo, PACKET_PATH, **args)

    def receipt_file(self):
        return self.repo / pr.receipt_relpath(PACKET_ID)

    def payload_of(self, envelope):
        return json.loads(base64.b64decode(envelope["payload"]))

    def payload_digest(self, envelope):
        return pr.payload_digest_of(base64.b64decode(envelope["payload"]))

    def assertFull(self, verdict, reason):
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED,
                         verdict.reasons)
        self.assertIn(reason, verdict.reasons)

    # -- happy paths ------------------------------------------------
    def test_happy_path_valid(self):
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.VALID, verdict.reasons)
        # A VALID receipt earns exactly the skip set it binds.
        self.assertEqual(verdict.skip_set, set(CHECKERS))
        # The keyring also loads from a git ref (the caller's route).
        loaded = pr.load_keyring_from_ref(self.repo, "HEAD")
        self.assertEqual(self.verify(keyring=loaded).status, pr.VALID)

    def test_revocation_chain_appends(self):
        # An unrelated revocation in the chain does not touch this
        # receipt (its head is the genesis the entry chains from).
        e1 = pr.new_revocation_entry(
            None, kind="receipt", receipt_id="0" * 64,
            signed_by="test-key-1", private_key_pem=self.priv,
            reason="some other packet", issued_at=ISSUED)
        ok, reasons, _ = pr.verify_revocation_chain([e1], self.keyring)
        self.assertTrue(ok, reasons)
        self.assertEqual(self.verify(revocation_entries=[e1]).status,
                         pr.VALID)
        e2 = pr.new_revocation_entry(
            e1, kind="receipt", receipt_id="1" * 64,
            signed_by="test-key-1", private_key_pem=self.priv,
            reason="another packet", issued_at=ISSUED)
        self.assertEqual(
            self.verify(revocation_entries=[e1, e2]).status, pr.VALID)

    # -- packet-content attacks --------------------------------------
    def test_tampered_file(self):
        (self.packet / "narration.md").write_text("edited after closure\n")
        self.assertFull(self.verify(),
                        "tampered_file:%s/narration.md" % PACKET_PATH)

    def test_extra_file(self):
        (self.packet / "sneaked-in.md").write_text("not sealed\n")
        self.assertFull(self.verify(),
                        "extra_file:%s/sneaked-in.md" % PACKET_PATH)

    def test_missing_file(self):
        (self.packet / "build" / "notes.md").unlink()
        self.assertFull(self.verify(),
                        "missing_file:%s/build/notes.md" % PACKET_PATH)

    def test_state_record_tampered(self):
        state = json.loads((self.packet / "episode-state.json").read_text())
        state["stages"]["final_package"]["sha256"] = "0" * 64
        (self.packet / "episode-state.json").write_text(json.dumps(state))
        # The state record is a packet file: the tree comparison is
        # what catches its tampering now (phase 1 named it via the
        # in-payload manifest instead).
        self.assertFull(
            self.verify(),
            "tampered_file:%s/episode-state.json" % PACKET_PATH)

    def test_crlf_flip(self):
        (self.packet / "narration.md").write_bytes(
            b"the locked narration\r\n")
        self.assertFull(self.verify(),
                        "tampered_file:%s/narration.md" % PACKET_PATH)

    def test_content_swap_two_files(self):
        narration = (self.packet / "narration.md").read_bytes()
        notes = (self.packet / "build" / "notes.md").read_bytes()
        (self.packet / "narration.md").write_bytes(notes)
        (self.packet / "build" / "notes.md").write_bytes(narration)
        verdict = self.verify()
        self.assertFull(verdict,
                        "tampered_file:%s/narration.md" % PACKET_PATH)
        self.assertIn("tampered_file:%s/build/notes.md" % PACKET_PATH,
                      verdict.reasons)

    # -- binding attacks ---------------------------------------------
    def test_wrong_commit(self):
        # Verify against a divergent root commit the seal commit
        # does not descend into: ancestry fails closed.
        tree = subprocess.run(
            ["git", "-C", str(self.repo), "mktree"], env=GIT_ENV,
            input=b"", capture_output=True).stdout.decode().strip()
        divergent = subprocess.run(
            ["git", "-C", str(self.repo), "commit-tree", tree,
             "-m", "divergent root"], env=GIT_ENV,
            capture_output=True).stdout.decode().strip()
        self.assertFull(self.verify(head_ref=divergent),
                        "seal_commit_not_ancestor")

    def test_tool_mismatch(self):
        # A checker ADDED to the required set after sealing forces
        # full checks even though every recorded blob still matches.
        self.assertFull(
            self.verify(required_checkers=CHECKERS
                        + ["scripts/check_c.py"]),
            "checker_set_mismatch")
        # ... and so does a checker dropped from the required set.
        self.assertFull(self.verify(required_checkers=CHECKERS[:1]),
                        "checker_set_mismatch")

    def test_payload_edited_after_signing(self):
        envelope = json.loads(self.receipt_file().read_text())
        payload = self.payload_of(envelope)
        payload["checkers"][CHECKERS[0]] = "0" * 40
        envelope["payload"] = base64.b64encode(
            pr.canonical_json(payload)).decode("ascii")
        self.receipt_file().write_text(json.dumps(envelope))
        self.assertFull(self.verify(), "bad_signature")

    def test_multiple_receipts(self):
        shutil.copy(self.receipt_file(),
                    self.repo / pr.RECEIPTS_DIR / "e99-copy.receipt.json")
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)
        self.assertTrue(any(r.startswith("multiple_receipts")
                            for r in verdict.reasons), verdict.reasons)

    def test_identical_contents_packet_swap(self):
        # A second packet with byte-identical files: the first
        # packet's receipt must not validate it (paths and the
        # payload's packet binding are inside the signed tree).
        twin = self.repo / "packets" / "e100"
        write_packet(twin)
        self.commit_all("identical twin packet")
        verdict = pr.verify_receipt(
            self.repo, "packets/e100", keyring=self.keyring,
            revocation_entries=[], required_checkers=CHECKERS,
            deps_paths=DEPS,
            expected_attestation_digest=ATTEST_DIGEST,
            receipt_path=self.receipt_file())
        self.assertFull(verdict, "packet_mismatch")

    def test_reseal_replay(self):
        # Seal again after a packet change; the OLD receipt must
        # not validate the resealed packet.
        old_envelope = self.receipt_file().read_text()
        (self.packet / "narration.md").write_text("revised narration\n")
        new_seal = self.commit_all("reseal")
        self.issue(seal_commit=new_seal)
        self.commit_all("receipt for reseal")
        stale = self.repo / "old-receipt.json"
        stale.write_text(old_envelope)
        self.commit_all("archive the old envelope at repo root")
        verdict = self.verify(receipt_path=stale)
        self.assertFull(verdict,
                        "tampered_file:%s/narration.md" % PACKET_PATH)

    # -- key attacks ---------------------------------------------------
    def test_unknown_key(self):
        self.assertFull(self.verify(keyring={}), "unknown_key")

    def test_key_outside_validity(self):
        # issued_at NEVER decides validity: an absurd timestamp on
        # a well-anchored receipt still verifies.
        self.envelope = self.issue(issued_at="1999-01-01T00:00:00Z")
        self.commit_all("receipt with absurd issued_at")
        self.assertEqual(self.verify().status, pr.VALID)
        # Ancestry decides: a key whose valid_from_commit the
        # receipt's first-adding commit does not descend from is
        # outside its validity.
        later = self.commit_all("later commit")
        keyring = pr.parse_keyring({"keys": [{
            "key_id": "test-key-1", "pubkey_pem": self.pub,
            "status": "active", "valid_from_commit": later,
            "retired_at_commit": None}]})
        self.assertFull(self.verify(keyring=keyring),
                        "key_not_yet_valid")

    def test_envelope_only_key_id_edit(self):
        # key_id lives INSIDE the signed payload; editing only the
        # envelope copy must fail (the two must agree).
        envelope = json.loads(self.receipt_file().read_text())
        envelope["key_id"] = "test-key-2"
        self.receipt_file().write_text(json.dumps(envelope))
        self.assertFull(self.verify(), "key_id_mismatch")

    def test_keyring_from_pr_head(self):
        # An attacker key that exists only in a keyring on a
        # branch: loaded from the branch it verifies; loaded from
        # main (the caller's duty) the receipt is an unknown key.
        evil_priv, evil_pub = pr.generate_keypair()
        self.issue(key_id="evil-key", private_key_pem=evil_priv)
        self.commit_all("receipt signed by the branch-only key")
        pr_branch = {"keys": self.keyring_obj["keys"] + [{
            "key_id": "evil-key", "pubkey_pem": evil_pub,
            "status": "active", "valid_from_commit": self.c0,
            "retired_at_commit": None}]}
        keyring_path = self.repo / pr.KEYRING_PATH
        keyring_path.write_text(json.dumps(pr_branch, indent=1))
        branch_commit = self.commit_all("keyring with the evil key")
        from_branch = pr.load_keyring_from_ref(self.repo, branch_commit)
        from_main = pr.load_keyring_from_ref(self.repo, self.seal)
        self.assertFull(self.verify(keyring=from_main), "unknown_key")
        # The API trusts the keyring it is handed — which is why
        # the caller loads it from origin/main, never a PR head.
        self.assertEqual(self.verify(keyring=from_branch).status,
                         pr.VALID)

    def test_retired_key_old_valid_new_rejected(self):
        retired_at = self.commit_all("key retirement lands after")
        retired = pr.parse_keyring({"keys": [{
            "key_id": "test-key-1", "pubkey_pem": self.pub,
            "status": "retired", "valid_from_commit": self.c0,
            "retired_at_commit": retired_at}]})
        # The receipt added BEFORE retirement stays valid.
        self.assertEqual(self.verify(keyring=retired).status, pr.VALID)
        # A receipt first added AFTER retirement is rejected.
        twin = self.repo / "packets" / "e100"
        write_packet(twin, slug="e100-fixture")
        new_seal = self.commit_all("second packet sealed")
        pr.issue_receipt(
            self.repo, packet_id="e100-fixture",
            packet_path="packets/e100", seal_commit=new_seal,
            private_key_pem=self.priv, key_id="test-key-1",
            ci_attestation_digest=ATTEST_DIGEST,
            checker_paths=CHECKERS, deps_paths=DEPS,
            revocation_head=pr.GENESIS_HEAD, issued_at=ISSUED)
        self.commit_all("second packet receipt")
        verdict = pr.verify_receipt(
            self.repo, "packets/e100", keyring=retired,
            revocation_entries=[], required_checkers=CHECKERS,
            deps_paths=DEPS,
            expected_attestation_digest=ATTEST_DIGEST)
        self.assertFull(verdict, "key_retired_before_issue")

    def test_revoked_key_status(self):
        revoked = pr.parse_keyring({"keys": [{
            "key_id": "test-key-1", "pubkey_pem": self.pub,
            "status": "revoked", "valid_from_commit": self.c0,
            "retired_at_commit": None}]})
        self.assertFull(self.verify(keyring=revoked), "key_revoked")

    def test_key_revoked_by_list(self):
        lst = [pr.new_revocation_entry(
            None, kind="key", key_id="test-key-1",
            signed_by="test-key-1", private_key_pem=self.priv,
            reason="key compromised", issued_at=ISSUED)]
        self.assertFull(self.verify(revocation_entries=lst),
                        "key_revoked")

    def test_receipt_revoked_by_list(self):
        lst = [pr.new_revocation_entry(
            None, kind="receipt",
            receipt_id=self.payload_digest(self.envelope),
            signed_by="test-key-1", private_key_pem=self.priv,
            reason="defect found post-closure", issued_at=ISSUED)]
        self.assertFull(self.verify(revocation_entries=lst),
                        "receipt_revoked")

    # -- revocation-chain attacks --------------------------------------
    def test_revocation_list_missing(self):
        self.assertFull(self.verify(revocation_entries=None),
                        "revocation_list_missing")

    def test_revocation_list_forged_signature(self):
        other_priv, _ = pr.generate_keypair()
        forged = [pr.new_revocation_entry(
            None, kind="receipt", receipt_id="0" * 64,
            signed_by="test-key-1", private_key_pem=other_priv,
            reason="forged", issued_at=ISSUED)]
        verdict = self.verify(revocation_entries=forged)
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)
        self.assertTrue(any(r.startswith("revocation_list_invalid")
                            for r in verdict.reasons), verdict.reasons)

    def test_append_only_prefix_check(self):
        old = b'{"seq":0}\n{"seq":1}\n'
        self.assertTrue(pr.check_append_only(old, old + b'{"seq":2}\n'))
        self.assertTrue(pr.check_append_only(old, old))
        self.assertFalse(pr.check_append_only(old, old[:-6]))
        self.assertFalse(pr.check_append_only(
            old, b'{"seq":0}\n{"seq":9}\n'))
        self.assertFalse(pr.check_append_only(old, "not bytes"))

    # -- garbage in, FULL out, never an exception ----------------------
    def test_receipt_not_json(self):
        garbage = self.repo / "garbage.receipt.json"
        garbage.write_text("not json at all")
        self.assertFull(self.verify(receipt_path=garbage),
                        "receipt_unparseable")

    def test_receipt_field_wrong_type(self):
        envelope = json.loads(self.receipt_file().read_text())
        payload = self.payload_of(envelope)
        payload["checkers"] = "a string, not a map"
        envelope["payload"] = base64.b64encode(
            pr.canonical_json(payload)).decode("ascii")
        self.receipt_file().write_text(json.dumps(envelope))
        verdict = self.verify()
        self.assertEqual(verdict.status, pr.FULL_CHECK_REQUIRED)

    def test_packet_dir_missing(self):
        verdict = pr.verify_receipt(
            self.repo, "packets/does-not-exist", keyring=self.keyring,
            revocation_entries=[])
        self.assertFull(verdict, "packet_missing")

    # -- the consultation's first test: the differential invariant -----
    def test_differential_invariant(self):
        """verdict(packet, receipt) == verdict(packet, no receipt),
        with checker-invocation counts: a tampered fixture FAILS
        with EVERY checker run, not merely a declined fast path."""
        counts = {p: 0 for p in CHECKERS}
        structural = {"runs": 0}

        def toy_checkers():
            def check_a():
                counts[CHECKERS[0]] += 1
                return (self.packet / "narration.md").read_text() \
                    == "the locked narration\n"

            def check_b():
                counts[CHECKERS[1]] += 1
                state = json.loads(
                    (self.packet / "episode-state.json").read_text())
                return bool(state["stages"]["final_package"]["sha256"])
            return {CHECKERS[0]: check_a, CHECKERS[1]: check_b}

        def run_verdict(use_receipt):
            for p in counts:
                counts[p] = 0
            structural["runs"] = 0
            skip = set()
            if use_receipt:
                verdict = self.verify()
                if verdict.status == pr.VALID:
                    skip = verdict.skip_set
            results = []
            for path, fn in toy_checkers().items():
                if path in skip:
                    continue  # the receipt attests CI ran it
                results.append(fn())
            structural["runs"] += 1  # non-skippable, always runs
            results.append((self.packet / "build" / "notes.md").exists())
            return all(results)

        # Healthy packet: equal verdicts; the receipt path runs
        # strictly fewer checkers.
        self.assertTrue(run_verdict(use_receipt=False))
        self.assertEqual(counts[CHECKERS[0]], 1)
        self.assertTrue(run_verdict(use_receipt=True))
        self.assertEqual(counts[CHECKERS[0]], 0)
        self.assertEqual(structural["runs"], 1)

        # Tampered packet: equal verdicts (FAIL), and with the
        # receipt EVERY checker ran — the fast path declined by
        # emptying the skip set, not by passing silently.
        (self.packet / "narration.md").write_text("tampered\n")
        self.assertFalse(run_verdict(use_receipt=False))
        self.assertFalse(run_verdict(use_receipt=True))
        self.assertEqual(counts[CHECKERS[0]], 1)
        self.assertEqual(counts[CHECKERS[1]], 1)
        self.assertEqual(structural["runs"], 1)


if __name__ == "__main__":
    unittest.main()
