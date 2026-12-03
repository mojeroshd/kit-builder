#!/usr/bin/env python3
"""Closed-packet receipt — v2.12 (phase 1: library core).

When an episode packet closes, a receipt is issued over it: an
Ed25519 signature covering the packet's Merkle root (every file's
contents + the episode-state record), the git commit SHA, the
checker tools' blob SHAs, and the receipt's own metadata (key ID,
validity window, CI attestation binding). A verifier that cannot
fully verify a receipt — unknown key, bad signature, tampered,
extra or missing file, revoked receipt or key, wrong commit —
returns FULL_CHECK_REQUIRED. There is no third outcome and no
exception path: verification fails closed to work, never to a pass.

Spec: the five shipped properties of the 2026-12-03 receipt round
(runtime/redteam-2026-12-03 + the Infinall Prompt-2 replies;
recorded in docs/DECISIONS.md's adjudication-hardening entry).
Plan: runtime/receipt-build/plan.md.

Threat model (DECISIONS, plainly): the key holder is the owner's
own agent, trusted by design. This mechanism does not restrain
the key holder; it makes every closure a structured, hash-bound,
auditable object and stops careless or confused closures from
passing on form alone.

Key handling: the private key lives OUTSIDE the tree in the
protected files location (proposed; env override
TAL_RECEIPT_KEY_FILE — the seal_key.py pattern). Public keys are
pinned in code in KEY_REGISTRY below; rotation is a code change.
Phase 1 ships the registry EMPTY: no production key exists yet,
and verify takes the registry as a parameter so tests pin their
own throwaway keys.

Signature backend: Ed25519 via the OpenSSL CLI (>= 3.0), behind
_sign/_verify — no Python crypto library is installed or pinned
by this repo. Swapping the backend touches only those functions.
"""
import base64
import binascii
import hashlib
import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

FORMAT = "tal-packet-receipt/1"
REVOCATION_FORMAT = "tal-receipt-revocations/1"
RECEIPT_FILENAME = "packet-receipt.json"
STATE_RECORD_NAME = "episode-state.json"
FINAL_STAGE = "final_package"

ENV_KEY_FILE = "TAL_RECEIPT_KEY_FILE"
DEFAULT_KEY_PATH = (Path.home() / "workspace" / "user" / "files"
                    / "Receipt-Ed25519-Key.pem")

# Pinned public keys: key_id -> {"public_key_pem", "not_before",
# "not_after", "revoked"}. EMPTY in phase 1 by design (see module
# docstring). Adding/rotating/revoking a key is a code change.
KEY_REGISTRY = {}

VALID = "VALID"
FULL_CHECK_REQUIRED = "FULL_CHECK_REQUIRED"


# ----------------------------------------------------------------
# Canonical form + hashing
# ----------------------------------------------------------------

def canonical_json(obj):
    """The one serialisation signatures are computed over."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def _leaf_hash(relpath, content):
    return hashlib.sha256(
        b"tal-leaf-v1\x00" + relpath.encode("utf-8") + b"\x00"
        + hashlib.sha256(content).digest()).digest()


def _merkle_root(leaf_hashes):
    if not leaf_hashes:
        return hashlib.sha256(b"tal-empty-v1").digest()
    level = list(leaf_hashes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level) - 1, 2):
            nxt.append(hashlib.sha256(
                b"tal-node-v1\x00" + level[i] + level[i + 1]).digest())
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return level[0]


def compute_manifest(packet_dir):
    """(files, merkle_root_hex) over every packet file's contents.

    The receipt file itself (packet root only) is the one exclusion:
    a receipt cannot cover its own bytes. Paths are POSIX-relative,
    sorted bytewise; each leaf binds path + content hash.
    """
    packet_dir = Path(packet_dir)
    files = []
    leaves = []
    for path in sorted(packet_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(packet_dir).as_posix()
        if rel == RECEIPT_FILENAME:
            continue
        content = path.read_bytes()
        files.append({"path": rel, "sha256": sha256_hex(content),
                      "bytes": len(content)})
        leaves.append(_leaf_hash(rel, content))
    files.sort(key=lambda f: f["path"].encode("utf-8"))
    return files, _merkle_root(leaves).hex()


# ----------------------------------------------------------------
# Ed25519 backend (OpenSSL CLI; the only crypto surface)
# ----------------------------------------------------------------

def _openssl(args, **kw):
    return subprocess.run(["openssl"] + args, capture_output=True, **kw)


def generate_keypair():
    """(private_pem, public_pem) strings — for tests and key setup."""
    with tempfile.TemporaryDirectory() as td:
        priv = Path(td) / "priv.pem"
        pub = Path(td) / "pub.pem"
        r = _openssl(["genpkey", "-algorithm", "ED25519", "-out", str(priv)])
        if r.returncode != 0:
            raise RuntimeError("openssl genpkey failed: "
                               + r.stderr.decode("utf-8", "replace"))
        r = _openssl(["pkey", "-in", str(priv), "-pubout", "-out", str(pub)])
        if r.returncode != 0:
            raise RuntimeError("openssl pkey -pubout failed: "
                               + r.stderr.decode("utf-8", "replace"))
        return priv.read_text(), pub.read_text()


def _sign(private_pem, payload):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "priv.pem").write_text(private_pem)
        (td / "payload").write_bytes(payload)
        r = _openssl(["pkeyutl", "-sign", "-inkey", str(td / "priv.pem"),
                      "-rawin", "-in", str(td / "payload"),
                      "-out", str(td / "sig")])
        if r.returncode != 0:
            raise RuntimeError("openssl sign failed: "
                               + r.stderr.decode("utf-8", "replace"))
        return (td / "sig").read_bytes()


def _verify(public_pem, payload, signature):
    """True/False only — any backend error is a False, never a raise."""
    try:
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "pub.pem").write_text(public_pem)
            (td / "payload").write_bytes(payload)
            (td / "sig").write_bytes(signature)
            r = _openssl(["pkeyutl", "-verify", "-pubin",
                          "-inkey", str(td / "pub.pem"), "-rawin",
                          "-in", str(td / "payload"),
                          "-sigfile", str(td / "sig")])
            return r.returncode == 0
    except Exception:
        return False


def load_private_key():
    """The receipt private key PEM text, or None when unavailable.

    Mirrors seal_key.load_key: the value is never printed or logged.
    """
    path = Path(os.environ.get(ENV_KEY_FILE, DEFAULT_KEY_PATH))
    try:
        return path.read_text()
    except OSError:
        return None


# ----------------------------------------------------------------
# Receipt issue
# ----------------------------------------------------------------

def _utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def payload_of(receipt):
    """The signed payload: every field except signature/receipt_id."""
    return {k: v for k, v in receipt.items()
            if k not in ("signature", "receipt_id")}


def receipt_id_of(payload):
    return sha256_hex(canonical_json(payload))


def _final_stage_binding(packet_dir):
    """(state_rel, state_sha256, artifact_sha256) from the state record.

    Raises ValueError when the packet has no state record or its
    final stage is not sealed — a receipt is issued only beside a
    sealed final stage.
    """
    packet_dir = Path(packet_dir)
    state_path = packet_dir / STATE_RECORD_NAME
    if not state_path.is_file():
        raise ValueError("no state record at " + str(state_path))
    raw = state_path.read_bytes()
    record = json.loads(raw.decode("utf-8"))
    stage = (record.get("stages") or {}).get(FINAL_STAGE) or {}
    artifact_sha = stage.get("sha256")
    if not artifact_sha:
        raise ValueError("state record has no sealed " + FINAL_STAGE
                         + " stage binding")
    return STATE_RECORD_NAME, sha256_hex(raw), artifact_sha


def issue_receipt(packet_dir, *, packet_slug, private_key_pem, key_id,
                  key_validity, commit_sha, tools, ci_attestation,
                  issuer, issued_at=None):
    """Build, sign and write packet-receipt.json; returns the receipt.

    An operator action: raises on a bad key, a missing state record
    or an unsealed final stage. `tools` is [{path, blob_sha}];
    `key_validity` is {not_before, not_after} copied from the
    registry entry the issuer claims.
    """
    packet_dir = Path(packet_dir)
    state_rel, state_sha, artifact_sha = _final_stage_binding(packet_dir)
    files, root = compute_manifest(packet_dir)
    payload = {
        "format": FORMAT,
        "packet": packet_slug,
        "issued_at": issued_at or _utcnow(),
        "issuer": issuer,
        "key_id": key_id,
        "key_validity": key_validity,
        "commit_sha": commit_sha,
        "merkle_root": root,
        "files": files,
        "state_record": {"path": state_rel, "sha256": state_sha},
        "final_stage": {"stage": FINAL_STAGE,
                        "state_record_sha256": state_sha,
                        "artifact_sha256": artifact_sha},
        "tools": tools,
        "ci_attestation": ci_attestation,
    }
    signature = _sign(private_key_pem, canonical_json(payload))
    receipt = dict(payload)
    receipt["receipt_id"] = receipt_id_of(payload)
    receipt["signature"] = base64.b64encode(signature).decode("ascii")
    (packet_dir / RECEIPT_FILENAME).write_text(
        json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    return receipt


# ----------------------------------------------------------------
# Revocation list
# ----------------------------------------------------------------

def _revocation_payload(lst):
    return {k: v for k, v in lst.items() if k != "signature"}


def _sign_revocation(payload, private_key_pem):
    out = dict(payload)
    out["signature"] = base64.b64encode(
        _sign(private_key_pem, canonical_json(payload))).decode("ascii")
    return out


def new_revocation_list(*, signed_by, private_key_pem, issued_at=None):
    """The genesis list: sequence 0, empty chain head, no entries."""
    payload = {"format": REVOCATION_FORMAT, "sequence": 0,
               "prev_list_sha256": "0" * 64,
               "issued_at": issued_at or _utcnow(),
               "signed_by": signed_by, "entries": []}
    return _sign_revocation(payload, private_key_pem)


def append_revocation(lst, entry, *, signed_by, private_key_pem,
                      issued_at=None):
    """A new list version with `entry` appended. Append-only by
    construction: the new version signs the previous version's
    payload hash and increments its sequence."""
    payload = {"format": REVOCATION_FORMAT,
               "sequence": int(lst["sequence"]) + 1,
               "prev_list_sha256": sha256_hex(
                   canonical_json(_revocation_payload(lst))),
               "issued_at": issued_at or _utcnow(),
               "signed_by": signed_by,
               "entries": list(lst["entries"]) + [entry]}
    return _sign_revocation(payload, private_key_pem)


def verify_revocation_list(lst, key_registry):
    """(ok, reasons). The list's signature must verify under a
    known, non-revoked registry key."""
    reasons = []
    try:
        if not isinstance(lst, dict) or lst.get("format") != REVOCATION_FORMAT:
            return False, ["revocation_list_invalid:format"]
        entry = key_registry.get(lst.get("signed_by"))
        if entry is None:
            return False, ["revocation_list_invalid:unknown_signer"]
        if entry.get("revoked"):
            reasons.append("revocation_list_invalid:signer_revoked")
        sig = base64.b64decode(lst["signature"], validate=True)
        if not _verify(entry["public_key_pem"],
                       canonical_json(_revocation_payload(lst)), sig):
            reasons.append("revocation_list_invalid:bad_signature")
    except Exception as exc:  # any anomaly: the list proves nothing
        reasons.append("revocation_list_invalid:" + type(exc).__name__)
    return (not reasons), reasons


# ----------------------------------------------------------------
# Receipt verify — NEVER raises; every anomaly is a reason
# ----------------------------------------------------------------

class Verdict:
    def __init__(self, reasons):
        self.reasons = list(reasons)
        self.status = VALID if not self.reasons else FULL_CHECK_REQUIRED

    def __repr__(self):
        return "Verdict(%s, %r)" % (self.status, self.reasons)


def _parse_ts(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc)


def verify_receipt(packet_dir, *, key_registry, revocation_list=None,
                   expected_commit_sha=None, expected_tools=None):
    """Verify the packet's receipt. Returns a Verdict; never raises.

    VALID only when every check passes: exactly one receipt, known
    key inside its validity window, signature over the payload,
    on-disk manifest == signed manifest (no extra, missing or
    tampered file), Merkle root match, state-record + sealed final
    stage binding, CI attestation present and commit-bound, and —
    when the caller supplies them — the expected commit, the
    expected tool set, and a signed revocation list that does not
    name this receipt or its key. Anything else is
    FULL_CHECK_REQUIRED with machine-readable reasons.
    """
    reasons = []
    try:
        _verify_into(Path(packet_dir), key_registry, revocation_list,
                     expected_commit_sha, expected_tools, reasons)
    except Exception as exc:  # fail closed, never crash, never pass
        reasons.append("unverifiable:" + type(exc).__name__)
    return Verdict(reasons)


def _verify_into(packet_dir, key_registry, revocation_list,
                 expected_commit_sha, expected_tools, reasons):
    if not packet_dir.is_dir():
        reasons.append("packet_missing")
        return
    # One receipt per packet: the canonical file, and no other
    # receipt-shaped file beside it.
    receipt_path = packet_dir / RECEIPT_FILENAME
    for path in packet_dir.rglob("*"):
        if (path.is_file() and path != receipt_path
                and "receipt" in path.name.lower()):
            reasons.append("multiple_receipts:" + path.name)
    if not receipt_path.is_file():
        reasons.append("receipt_missing")
        return
    try:
        receipt = json.loads(receipt_path.read_bytes().decode("utf-8"))
    except Exception:
        reasons.append("receipt_unparseable")
        return
    if not isinstance(receipt, dict) or receipt.get("format") != FORMAT:
        reasons.append("receipt_format")
        return
    payload = payload_of(receipt)
    if receipt.get("receipt_id") != receipt_id_of(payload):
        reasons.append("receipt_id_mismatch")

    # Key: known, not revoked, receipt issued inside its window,
    # and the receipt's claimed window equals the registry's.
    key_id = receipt.get("key_id")
    entry = key_registry.get(key_id) if isinstance(key_id, str) else None
    if entry is None:
        reasons.append("unknown_key")
    else:
        if entry.get("revoked"):
            reasons.append("key_revoked")
        window = {"not_before": entry.get("not_before"),
                  "not_after": entry.get("not_after")}
        if receipt.get("key_validity") != window:
            reasons.append("key_validity_mismatch")
        try:
            issued = _parse_ts(receipt["issued_at"])
            if not (_parse_ts(window["not_before"]) <= issued
                    <= _parse_ts(window["not_after"])):
                reasons.append("key_outside_validity")
        except Exception:
            reasons.append("key_outside_validity")
        # Signature over the canonical payload.
        try:
            sig = base64.b64decode(receipt["signature"], validate=True)
        except (binascii.Error, KeyError, TypeError):
            sig = b""
        if not sig or not _verify(entry["public_key_pem"],
                                  canonical_json(payload), sig):
            reasons.append("bad_signature")

    # Packet contents vs the signed manifest.
    files_now, root_now = compute_manifest(packet_dir)
    signed_files = receipt.get("files")
    if not isinstance(signed_files, list):
        reasons.append("manifest_invalid")
        signed_files = []
    now_by_path = {f["path"]: f for f in files_now}
    signed_by_path = {}
    for f in signed_files:
        if isinstance(f, dict) and isinstance(f.get("path"), str):
            signed_by_path[f["path"]] = f
    for rel in sorted(set(now_by_path) - set(signed_by_path)):
        reasons.append("extra_file:" + rel)
    for rel in sorted(set(signed_by_path) - set(now_by_path)):
        reasons.append("missing_file:" + rel)
    for rel in sorted(set(now_by_path) & set(signed_by_path)):
        if now_by_path[rel]["sha256"] != signed_by_path[rel].get("sha256"):
            reasons.append("tampered_file:" + rel)
    if root_now != receipt.get("merkle_root"):
        reasons.append("merkle_mismatch")

    # State record + sealed final stage binding.
    state = receipt.get("state_record") or {}
    state_now = now_by_path.get(state.get("path", ""))
    if state_now is None or state_now["sha256"] != state.get("sha256"):
        reasons.append("state_record_mismatch")
    final = receipt.get("final_stage") or {}
    if final.get("state_record_sha256") != state.get("sha256"):
        reasons.append("final_stage_mismatch")
    else:
        try:
            _, _, artifact_sha = _final_stage_binding(packet_dir)
            if artifact_sha != final.get("artifact_sha256"):
                reasons.append("final_stage_mismatch")
        except Exception:
            reasons.append("final_stage_mismatch")

    # CI attestation: present and bound to the receipt's commit.
    att = receipt.get("ci_attestation")
    if not isinstance(att, dict) or not att.get("run_id") \
            or not att.get("job_id"):
        reasons.append("ci_attestation_missing")
    elif att.get("commit_sha") != receipt.get("commit_sha"):
        reasons.append("ci_attestation_mismatch")

    # Caller expectations (CI supplies these).
    if expected_commit_sha is not None \
            and receipt.get("commit_sha") != expected_commit_sha:
        reasons.append("wrong_commit")
    if expected_tools is not None:
        def _toolset(tools):
            return {(t.get("path"), t.get("blob_sha"))
                    for t in tools if isinstance(t, dict)}
        if _toolset(receipt.get("tools") or []) != _toolset(expected_tools):
            reasons.append("tool_mismatch")

    # Revocation: an unchecked list proves nothing.
    if revocation_list is None:
        reasons.append("revocation_list_missing")
    else:
        ok, list_reasons = verify_revocation_list(revocation_list,
                                                  key_registry)
        if not ok:
            reasons.extend(list_reasons)
        else:
            for e in revocation_list.get("entries", []):
                if e.get("kind") == "receipt" \
                        and e.get("receipt_id") == receipt.get("receipt_id"):
                    reasons.append("receipt_revoked")
                elif e.get("kind") == "key" \
                        and e.get("key_id") == key_id:
                    reasons.append("key_revoked")
