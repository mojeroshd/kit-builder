#!/usr/bin/env python3
"""Operator CLI over scripts/packet_receipt.py (v2.12 phase 2).

A thin wrapper in episode_state.py's shape: the library does the
work and owns the semantics; this module only parses arguments,
loads caller-side inputs (the private key, the keyring from a
trusted git ref, the revocation chain file) and prints verdicts.

Subcommands:

  attest   Produce this CI run's attestation digest (decision
           O2/O3): the digest a sealing run publishes, which the
           local signer later binds into a receipt. Inputs default
           to the GitHub Actions environment.
  issue    Sign + write receipts/<packet_id>.receipt.json. An
           operator action: refuses loudly (exit 2) without the
           private key or without the sealing run's attestation
           digest — signing happens only AFTER the attestation
           exists.
  verify   Verify one packet's receipt. NEVER crashes: every
           anomaly — including a keyring that cannot be loaded
           from the trusted ref — prints FULL_CHECK_REQUIRED with
           named reasons and exits 1; VALID exits 0. The keyring
           is loaded from --keyring-ref (default origin/main,
           NEVER a PR head: a key that exists only on a branch is
           not a key).
  revoke   Append a signed entry to receipts/REVOKED.jsonl. The
           existing chain is verified first; appending to an
           unverifiable chain is refused.

Key handling mirrors the library: the private key lives outside
the tree (env TAL_RECEIPT_KEY_FILE or the protected default
path), is never printed, and CI can verify but never sign.
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import packet_receipt as pr

ATTESTATION_FORMAT = "tal-ci-attestation/v1"
REVOCATIONS_REL = pr.RECEIPTS_DIR + "/REVOKED.jsonl"


# ----------------------------------------------------------------
# Attestation production (O2/O3): the sealing CI run publishes
# this digest; the signer binds it. Deterministic over the run's
# identity — the same run always yields the same digest, and any
# other run yields a different one.
# ----------------------------------------------------------------

def attestation_digest(run_id, job_id, commit, workflow):
    body = {"v": ATTESTATION_FORMAT, "run_id": run_id,
            "job_id": job_id, "commit": commit, "workflow": workflow}
    return pr.sha256_hex(pr.canonical_json(body))


def _chain_path(repo):
    return Path(repo) / REVOCATIONS_REL


def load_chain_entries(repo):
    """Entries from the working tree's REVOKED.jsonl. Returns []
    for an absent/empty file; raises ValueError on a malformed
    line (callers decide whether that is fatal)."""
    path = _chain_path(repo)
    if not path.is_file():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        if not isinstance(entry, dict):
            raise ValueError("revocation line is not an object")
        entries.append(entry)
    return entries


# ----------------------------------------------------------------
# Subcommands
# ----------------------------------------------------------------

def cmd_attest(a):
    run_id = a.run_id or os.environ.get("GITHUB_RUN_ID")
    job_id = a.job_id or os.environ.get("GITHUB_JOB")
    commit = a.commit or os.environ.get("GITHUB_SHA")
    workflow = a.workflow or os.environ.get("GITHUB_WORKFLOW_REF") \
        or os.environ.get("GITHUB_WORKFLOW")
    missing = [name for name, value in
               (("run_id", run_id), ("job_id", job_id),
                ("commit", commit), ("workflow", workflow))
               if not value]
    if missing:
        raise ValueError("attestation identity incomplete: "
                         + ", ".join(missing)
                         + " (pass the flags or run under GitHub "
                           "Actions)")
    record = {"v": ATTESTATION_FORMAT, "run_id": run_id,
              "job_id": job_id, "commit": commit,
              "workflow": workflow,
              "digest": attestation_digest(run_id, job_id, commit,
                                           workflow)}
    print(json.dumps(record, indent=1, sort_keys=True))
    return 0


def cmd_issue(a):
    private_pem = pr.load_private_key()
    if private_pem is None:
        raise ValueError("no receipt private key available (set "
                         + pr.ENV_KEY_FILE + " or place the key at "
                         "the protected default path)")
    entries = load_chain_entries(a.repo)
    head = pr.chain_head(entries)
    envelope = pr.issue_receipt(
        a.repo, packet_id=a.packet_id, packet_path=a.packet_path,
        seal_commit=a.seal_commit, private_key_pem=private_pem,
        key_id=a.key_id,
        ci_attestation_digest=a.attestation_digest,
        checker_paths=a.checker, deps_paths=a.deps,
        revocation_head=head)
    payload_bytes = base64.b64decode(envelope["payload"])
    print("receipt issued: " + pr.receipt_relpath(a.packet_id))
    print("payload digest: " + pr.payload_digest_of(payload_bytes))
    print("revocation head bound: " + head)
    return 0


def _fail_closed(reasons):
    print(pr.FULL_CHECK_REQUIRED)
    for reason in reasons:
        print("  " + reason)
    print("skip_set: (empty)")
    return 1


def cmd_verify(a):
    repo = Path(a.repo)
    receipt_path = None
    packet_path = a.packet_path
    if a.receipt_path:
        receipt_path = repo / a.receipt_path \
            if not Path(a.receipt_path).is_absolute() \
            else Path(a.receipt_path)
        if packet_path is None:
            # Derive the packet from the signed payload itself;
            # verify_receipt re-checks the binding.
            try:
                envelope = json.loads(
                    receipt_path.read_bytes().decode("utf-8"))
                _, payload, _, _ = pr.decode_envelope(envelope)
                packet_path = payload.get("packet_path")
            except Exception:
                return _fail_closed(["receipt_unparseable"])
            if not isinstance(packet_path, str):
                return _fail_closed(["packet_mismatch"])
    try:
        keyring = pr.load_keyring_from_ref(repo, a.keyring_ref)
    except Exception:
        # A trust anchor that cannot be loaded from the trusted
        # ref proves nothing — fail closed, never crash.
        return _fail_closed(["keyring_unavailable:" + a.keyring_ref])
    try:
        entries = load_chain_entries(repo)
    except Exception:
        return _fail_closed(["revocation_list_invalid"])
    if not _chain_path(repo).is_file():
        entries = None  # no chain supplied: the library says so
    verdict = pr.verify_receipt(
        repo, packet_path, keyring=keyring,
        revocation_entries=entries,
        required_checkers=a.required_checker or None,
        deps_paths=a.deps or None,
        expected_attestation_digest=a.attestation_digest,
        receipt_path=receipt_path)
    print(verdict.status)
    for reason in verdict.reasons:
        print("  " + reason)
    print("skip_set: " + (", ".join(sorted(verdict.skip_set))
                          if verdict.skip_set else "(empty)"))
    return 0 if verdict.status == pr.VALID else 1


def cmd_revoke(a):
    if a.kind == "receipt" and not a.receipt_id:
        raise ValueError("--kind receipt requires --receipt-id")
    if a.kind == "key" and not a.target_key_id:
        raise ValueError("--kind key requires --target-key-id")
    private_pem = pr.load_private_key()
    if private_pem is None:
        raise ValueError("no receipt private key available (set "
                         + pr.ENV_KEY_FILE + " or place the key at "
                         "the protected default path)")
    keyring = pr.load_keyring_from_ref(a.repo, a.keyring_ref)
    entries = load_chain_entries(a.repo)
    ok, reasons, _ = pr.verify_revocation_chain(entries, keyring)
    if not ok:
        raise ValueError("existing revocation chain does not "
                         "verify; refusing to append: "
                         + ", ".join(reasons))
    entry = pr.new_revocation_entry(
        entries[-1] if entries else None, kind=a.kind,
        signed_by=a.signed_by, private_key_pem=private_pem,
        receipt_id=a.receipt_id, key_id=a.target_key_id,
        reason=a.reason)
    path = _chain_path(a.repo)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="") as fh:
        fh.write(pr.canonical_json(entry).decode("utf-8") + "\n")
    print("revocation appended: seq %d, head %s"
          % (entry["seq"], pr.revocation_entry_digest(entry)))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Closed-packet receipt operator CLI "
                    "(v2.12 phase 2)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("attest", help="produce a CI run's "
                                    "attestation digest")
    p.add_argument("--run-id")
    p.add_argument("--job-id")
    p.add_argument("--commit")
    p.add_argument("--workflow")
    p.set_defaults(fn=cmd_attest)

    p = sub.add_parser("issue", help="sign + write a receipt")
    p.add_argument("--repo", default=".")
    p.add_argument("--packet-id", required=True)
    p.add_argument("--packet-path", required=True)
    p.add_argument("--seal-commit", required=True)
    p.add_argument("--key-id", required=True)
    p.add_argument("--attestation-digest", required=True,
                   help="digest of the CI sealing run's "
                        "attestation (see the attest subcommand); "
                        "a receipt is never issued without one")
    p.add_argument("--checker", action="append", required=True,
                   help="repo-relative checker path (repeatable)")
    p.add_argument("--deps", action="append", default=[],
                   help="checker lockfile/config path (repeatable)")
    p.set_defaults(fn=cmd_issue)

    p = sub.add_parser("verify", help="verify a packet's receipt "
                                      "(exit 0 VALID, 1 FULL)")
    p.add_argument("--repo", default=".")
    p.add_argument("--packet-path",
                   help="repo-relative packet dir (derivable from "
                        "--receipt-path)")
    p.add_argument("--receipt-path",
                   help="receipt file, repo-relative or absolute")
    p.add_argument("--keyring-ref", default="origin/main",
                   help="git ref the keyring is loaded from "
                        "(default origin/main — never a PR head)")
    p.add_argument("--required-checker", action="append",
                   default=[], help="current required checker path "
                                    "(repeatable)")
    p.add_argument("--deps", action="append", default=[],
                   help="checker lockfile/config path (repeatable)")
    p.add_argument("--attestation-digest",
                   help="the sealing run's attestation digest, "
                        "when the caller knows it")
    p.set_defaults(fn=cmd_verify)

    p = sub.add_parser("revoke", help="append a signed revocation "
                                      "entry")
    p.add_argument("--repo", default=".")
    p.add_argument("--kind", choices=("receipt", "key"),
                   required=True)
    p.add_argument("--receipt-id",
                   help="payload digest of the receipt to revoke")
    p.add_argument("--target-key-id",
                   help="key_id to revoke (kind=key)")
    p.add_argument("--signed-by", required=True,
                   help="key_id signing the revocation entry")
    p.add_argument("--reason", default="")
    p.add_argument("--keyring-ref", default="origin/main",
                   help="git ref the keyring is loaded from "
                        "(default origin/main — never a PR head)")
    p.set_defaults(fn=cmd_revoke)

    a = parser.parse_args(argv)
    try:
        return a.fn(a)
    except ValueError as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
