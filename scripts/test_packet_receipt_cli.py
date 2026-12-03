#!/usr/bin/env python3
"""Closed-packet receipt CLI (v2.12 phase 2) — fixture suite.

Drives scripts/packet_receipt_cli.py as a subprocess against
real fixture git repos: the issue -> commit -> verify roundtrip
through the CLI's default trust route (keyring loaded from a
simulated origin/main ref, private key supplied only via the
TAL_RECEIPT_KEY_FILE env var pointing at scratch), the fail-
closed verify exits, the attestation digest's determinism, and
the revoke -> verify-full flow.

All keys are throwaway keys generated in scratch; no real key
material is ever in a fixture.

Run: python3 -B -m unittest scripts.test_packet_receipt_cli
"""
import hashlib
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

CLI = Path(__file__).resolve().parent / "packet_receipt_cli.py"
PACKET_PATH = "packets/e99"
PACKET_ID = "e99-fixture"
CHECKERS = ["scripts/check_a.py", "scripts/check_b.py"]
DEPS = ["deps/config.json", "deps/lock.txt"]
ATTEST_DIGEST = "c" * 64
GIT_ENV = dict(os.environ,
               GIT_AUTHOR_NAME="Receipt CLI Test",
               GIT_AUTHOR_EMAIL="receipt-cli@example.invalid",
               GIT_COMMITTER_NAME="Receipt CLI Test",
               GIT_COMMITTER_EMAIL="receipt-cli@example.invalid")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo)] + list(args),
                       env=GIT_ENV, capture_output=True)
    if r.returncode != 0:
        raise AssertionError("git %s failed: %s" % (
            " ".join(args), r.stderr.decode("utf-8", "replace")))
    return r.stdout.decode("utf-8", "replace").strip()


class PacketReceiptCli(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="receipt-cli-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main", ".")
        packet = self.repo / PACKET_PATH
        packet.mkdir(parents=True)
        state = {"episode": PACKET_ID,
                 "schema": "timeledger.episode-state.v1",
                 "stages": {"final_package": {
                     "artifact": "final-package-record.json",
                     "sha256": "b" * 64, "date": "2026-12-03"}}}
        (packet / "episode-state.json").write_text(
            json.dumps(state, indent=1))
        (packet / "narration.md").write_text("the locked narration\n")
        for rel in CHECKERS + DEPS:
            p = self.repo / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("fixture\n")
        self.c0 = self.commit_all("packet + checkers + deps")
        self.priv, self.pub = pr.generate_keypair()
        self.key_file = self.tmp / "key.pem"
        self.key_file.write_text(self.priv)
        keyring = {"keys": [{
            "key_id": "test-key-1", "pubkey_pem": self.pub,
            "status": "active", "valid_from_commit": self.c0,
            "retired_at_commit": None}]}
        keyring_path = self.repo / pr.KEYRING_PATH
        keyring_path.parent.mkdir(parents=True, exist_ok=True)
        keyring_path.write_text(json.dumps(keyring, indent=1))
        (self.repo / "receipts").mkdir(exist_ok=True)
        (self.repo / "receipts" / "REVOKED.jsonl").write_bytes(b"")
        self.seal = self.commit_all("keyring + empty chain")

    # -- plumbing ---------------------------------------------------
    def commit_all(self, msg):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", msg)
        return git(self.repo, "rev-parse", "HEAD")

    def point_origin_main(self, commit):
        git(self.repo, "update-ref", "refs/remotes/origin/main",
            commit)

    def cli(self, *args, key_file="default", drop_env=()):
        env = dict(GIT_ENV)
        for name in drop_env:
            env.pop(name, None)
        if key_file == "default":
            env[pr.ENV_KEY_FILE] = str(self.key_file)
        elif key_file is not None:
            env[pr.ENV_KEY_FILE] = str(key_file)
        return subprocess.run(
            [sys.executable, "-B", str(CLI)] + list(args),
            env=env, capture_output=True, text=True)

    def issue_via_cli(self):
        args = ["issue", "--repo", str(self.repo),
                "--packet-id", PACKET_ID,
                "--packet-path", PACKET_PATH,
                "--seal-commit", self.seal,
                "--key-id", "test-key-1",
                "--attestation-digest", ATTEST_DIGEST]
        for c in CHECKERS:
            args += ["--checker", c]
        for d in DEPS:
            args += ["--deps", d]
        return self.cli(*args)

    def verify_via_cli(self, *extra):
        args = ["verify", "--repo", str(self.repo),
                "--packet-path", PACKET_PATH,
                "--attestation-digest", ATTEST_DIGEST]
        for c in CHECKERS:
            args += ["--required-checker", c]
        for d in DEPS:
            args += ["--deps", d]
        return self.cli(*(args + list(extra)))

    def issue_commit_and_point(self):
        r = self.issue_via_cli()
        self.assertEqual(r.returncode, 0, r.stderr)
        head = self.commit_all("receipt")
        self.point_origin_main(head)
        return r

    # -- tests --------------------------------------------------------
    def test_issue_verify_roundtrip(self):
        r = self.issue_commit_and_point()
        self.assertIn("receipt issued", r.stdout)
        v = self.verify_via_cli()
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertTrue(v.stdout.startswith(pr.VALID), v.stdout)
        self.assertIn("check_a.py", v.stdout)  # the skip set

    def test_verify_derives_packet_from_receipt_path(self):
        self.issue_commit_and_point()
        v = self.cli("verify", "--repo", str(self.repo),
                     "--receipt-path",
                     pr.receipt_relpath(PACKET_ID))
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertTrue(v.stdout.startswith(pr.VALID), v.stdout)

    def test_verify_tampered_fails_closed(self):
        self.issue_commit_and_point()
        (self.repo / PACKET_PATH / "narration.md").write_text(
            "tampered\n")
        v = self.verify_via_cli()
        self.assertEqual(v.returncode, 1, v.stdout + v.stderr)
        self.assertTrue(
            v.stdout.startswith(pr.FULL_CHECK_REQUIRED), v.stdout)
        self.assertIn("tampered_file:", v.stdout)
        self.assertNotIn("Traceback", v.stderr)

    def test_verify_unknown_keyring_ref_fails_closed(self):
        self.issue_commit_and_point()
        v = self.verify_via_cli("--keyring-ref", "origin/nonexistent")
        self.assertEqual(v.returncode, 1, v.stdout + v.stderr)
        self.assertIn("keyring_unavailable", v.stdout)
        self.assertNotIn("Traceback", v.stderr)

    def test_issue_without_attestation_refused(self):
        args = ["issue", "--repo", str(self.repo),
                "--packet-id", PACKET_ID,
                "--packet-path", PACKET_PATH,
                "--seal-commit", self.seal,
                "--key-id", "test-key-1",
                "--checker", CHECKERS[0]]
        r = self.cli(*args)  # argparse: --attestation-digest required
        self.assertEqual(r.returncode, 2)
        self.assertFalse(
            (self.repo / pr.receipt_relpath(PACKET_ID)).exists())

    def test_issue_without_key_refused(self):
        args = ["issue", "--repo", str(self.repo),
                "--packet-id", PACKET_ID,
                "--packet-path", PACKET_PATH,
                "--seal-commit", self.seal,
                "--key-id", "test-key-1",
                "--attestation-digest", ATTEST_DIGEST,
                "--checker", CHECKERS[0]]
        r = self.cli(*args, key_file=self.tmp / "absent.pem")
        self.assertEqual(r.returncode, 2)
        self.assertIn("BLOCKED", r.stderr)
        self.assertFalse(
            (self.repo / pr.receipt_relpath(PACKET_ID)).exists())

    def test_attest_digest_deterministic_and_bound(self):
        args = ["attest", "--run-id", "123", "--job-id", "gate",
                "--commit", "a" * 40, "--workflow", "ci.yml"]
        r1 = self.cli(*args, key_file=None)
        r2 = self.cli(*args, key_file=None)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        rec = json.loads(r1.stdout)
        self.assertEqual(rec["digest"], json.loads(r2.stdout)["digest"])
        expected = hashlib.sha256(json.dumps(
            {"v": "tal-ci-attestation/v1", "run_id": "123",
             "job_id": "gate", "commit": "a" * 40,
             "workflow": "ci.yml"},
            sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(rec["digest"], expected)
        # a different run id produces a different digest
        args2 = ["attest", "--run-id", "124", "--job-id", "gate",
                 "--commit", "a" * 40, "--workflow", "ci.yml"]
        other = self.cli(*args2, key_file=None)
        self.assertNotEqual(json.loads(other.stdout)["digest"],
                            rec["digest"])

    def test_attest_incomplete_identity_refused(self):
        # Hermetic: the CLI fills missing identity fields from the
        # Actions env, so the incomplete state must be set explicitly
        # here — never inherited from the runner this suite runs on.
        r = self.cli("attest", "--run-id", "123", key_file=None,
                     drop_env=("GITHUB_RUN_ID", "GITHUB_JOB",
                               "GITHUB_SHA", "GITHUB_WORKFLOW_REF",
                               "GITHUB_WORKFLOW"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("BLOCKED", r.stderr)

    def test_revoke_then_verify_full(self):
        out = self.issue_commit_and_point()
        digest = [ln.split(": ", 1)[1] for ln in out.stdout.splitlines()
                  if ln.startswith("payload digest:")][0]
        r = self.cli("revoke", "--repo", str(self.repo),
                     "--kind", "receipt", "--receipt-id", digest,
                     "--signed-by", "test-key-1",
                     "--reason", "defect found post-closure")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("seq 0", r.stdout)
        chain = (self.repo / "receipts" / "REVOKED.jsonl").read_text()
        self.assertEqual(len(chain.strip().splitlines()), 1)
        v = self.verify_via_cli()
        self.assertEqual(v.returncode, 1, v.stdout + v.stderr)
        self.assertIn("receipt_revoked", v.stdout)


if __name__ == "__main__":
    unittest.main()
