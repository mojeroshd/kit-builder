#!/usr/bin/env python3
"""Closed-packet receipt — v2.12 (phase 1.5: consultation build).

When an episode packet closes, a receipt is issued over it: an
Ed25519 signature (DSSE-style envelope, domain prefix
``packet-receipt/v1``) over a canonical payload binding the
packet's Merkle root, the seal commit, the final state record's
hash, the CI attestation digest, the checker tools' git blob
SHAs (+ their dependency lockfile/config digest), the revocation
chain head at issue time, and the signing key's ID.

The verifier RECOMPUTES, never trusts: the Merkle leaf set is
rebuilt from ``git ls-tree -r <seal_commit>`` and the working
tree must match it exactly (extra / missing / tampered /
non-regular -> FULL_CHECK_REQUIRED); checker blob SHAs are
re-read at seal_commit and the receipt's checker set is compared
against the CURRENT required set (a checker added after sealing
forces full checks). Key validity is anchored to git ancestry
via the repo keyring (``keys/receipt-keyring.json``, loaded by
the caller from a trusted ref — origin/main, never a PR head):
the commit that first added the receipt must descend from the
key's valid_from_commit and not from its retired_at_commit;
``issued_at`` is diagnostic only and never decides validity.
A revoked key, or a revocation-chain entry naming the receipt's
payload digest or its key, forces full checks.

verify_receipt returns a Verdict whose skip_set is empty unless
the receipt is fully VALID — the fast path can only ever skip
the checkers the receipt binds, and every anomaly empties it.

Spec: the five shipped properties of the 2026-12-03 receipt
round (docs/DECISIONS.md adjudication-hardening entry) as
refined by the Infinall consultation synthesis
(runtime/infinall-2026-12-03/receipt-consultation.md).
Plan: runtime/receipt-build/plan.md.

Threat model (DECISIONS, plainly): the key holder is the owner's
own agent, trusted by design. This mechanism does not restrain
the key holder; it makes every closure a structured, hash-bound,
auditable object and stops careless or confused closures from
passing on form alone.

Key handling: the private key lives OUTSIDE the tree in the
protected files location (env override TAL_RECEIPT_KEY_FILE —
the seal_key.py pattern); it is never in CI secrets or images
(CI can verify, never sign). Public keys live ONLY in the
keyring file; there is no pinned-in-code registry and no inline
public key in the receipt envelope.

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

PAYLOAD_FORMAT = "packet-receipt/v1"
ENVELOPE_FORMAT = "tal-packet-receipt-envelope/1"
REVOCATION_FORMAT = "tal-receipt-revocations-jsonl/1"
DOMAIN_PREFIX = b"packet-receipt/v1\x00"
MERKLE_ALG = "sha256-gitblob/v1"
STATE_RECORD_NAME = "episode-state.json"
FINAL_STAGE = "final_package"

KEYRING_PATH = "keys/receipt-keyring.json"
RECEIPTS_DIR = "receipts"
GENESIS_HEAD = "0" * 64  # revocation-chain head of the empty chain

ENV_KEY_FILE = "TAL_RECEIPT_KEY_FILE"
DEFAULT_KEY_PATH = (Path.home() / "workspace" / "user" / "files"
                    / "Receipt-Ed25519-Key.pem")

VALID = "VALID"
FULL_CHECK_REQUIRED = "FULL_CHECK_REQUIRED"
REGULAR_MODES = {"100644", "100755"}


# ----------------------------------------------------------------
# Canonical form + hashing
# ----------------------------------------------------------------

def canonical_json(obj):
    """The one serialisation signatures are computed over."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(content):
    """The git blob id (SHA-1 hex) of raw content."""
    return hashlib.sha1(b"blob " + str(len(content)).encode("ascii")
                        + b"\x00" + content).hexdigest()


# ----------------------------------------------------------------
# Git plumbing (read-only). Helpers return None on any failure;
# verify treats None as unverifiable, never as a pass.
# ----------------------------------------------------------------

def _git(repo_root, *args):
    try:
        r = subprocess.run(["git", "-C", str(repo_root)] + list(args),
                           capture_output=True)
    except Exception:
        return None
    if r.returncode != 0:
        return None
    return r.stdout


def _git_ok(repo_root, *args):
    """True/False for exit-code questions; None when git itself fails."""
    try:
        r = subprocess.run(["git", "-C", str(repo_root)] + list(args),
                           capture_output=True)
    except Exception:
        return None
    if r.returncode == 0:
        return True
    if r.returncode == 1:
        return False
    return None


def is_shallow_repo(repo_root):
    out = _git(repo_root, "rev-parse", "--is-shallow-repository")
    if out is None:
        return None
    return out.strip() == b"true"


def is_ancestor(repo_root, ancestor, descendant):
    """True/False by merge-base; None when unverifiable."""
    return _git_ok(repo_root, "merge-base", "--is-ancestor",
                   ancestor, descendant)


def tree_entries(repo_root, commit, packet_path):
    """[(mode, blob_sha_hex, repo_relative_path)] at <commit> under
    packet_path, from `git ls-tree -r`. None on failure."""
    out = _git(repo_root, "ls-tree", "-r", "-z", commit, "--", packet_path)
    if out is None:
        return None
    entries = []
    for record in out.split(b"\x00"):
        if not record:
            continue
        meta, _, path = record.partition(b"\t")
        parts = meta.split(b" ")
        if len(parts) != 3 or parts[1] != b"blob":
            return None
        entries.append((parts[0].decode("ascii"),
                        parts[2].decode("ascii"),
                        path.decode("utf-8")))
    entries.sort(key=lambda e: e[2].encode("utf-8"))
    return entries


def blob_sha_at(repo_root, commit, path):
    """The blob SHA of <path> at <commit>, or None."""
    entries = tree_entries(repo_root, commit, path)
    if not entries:
        return None
    for mode, sha, p in entries:
        if p == path:
            return sha
    return None


def blob_content_at(repo_root, commit, path):
    out = _git(repo_root, "show", "%s:%s" % (commit, path))
    return out


def first_added_commit(repo_root, path):
    """The first commit that added <path>, or None."""
    out = _git(repo_root, "log", "--diff-filter=A", "--format=%H",
               "--reverse", "--", path)
    if out is None:
        return None
    lines = [ln.strip() for ln in out.decode("ascii", "replace")
             .splitlines() if ln.strip()]
    return lines[0] if lines else None


def read_ref_file(repo_root, ref, path):
    """Bytes of <path> as of <ref> (e.g. origin/main), or None."""
    return _git(repo_root, "show", "%s:%s" % (ref, path))


# ----------------------------------------------------------------
# Merkle tree over the sealed tree (consultation construction)
# ----------------------------------------------------------------

def _leaf_hash(path, blob_sha_hex):
    path_b = path.encode("utf-8")
    return hashlib.sha256(
        b"\x00" + len(path_b).to_bytes(8, "big") + path_b
        + bytes.fromhex(blob_sha_hex)).digest()


def _merkle_root(leaf_hashes):
    if not leaf_hashes:
        return hashlib.sha256(b"packet-receipt/v1:empty-tree").digest()
    level = list(leaf_hashes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level) - 1, 2):
            nxt.append(hashlib.sha256(
                b"\x01" + level[i] + level[i + 1]).digest())
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return level[0]


def merkle_root_of_entries(entries):
    """Root over [(mode, blob_sha, path)] sorted by raw path bytes."""
    leaves = [_leaf_hash(p, sha) for _, sha, p in entries]
    return _merkle_root(leaves).hex()


def scan_working_tree(repo_root, packet_path):
    """{repo_relative_path: blob_sha_hex} for the packet's on-disk
    files, plus a list of non-regular paths (symlinks, fifos, ...).
    .gitignore is never consulted; dotfiles and empty files count."""
    base = Path(repo_root) / packet_path
    found = {}
    non_regular = []
    if not base.is_dir():
        return found, non_regular
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        dirnames.sort()
        for name in sorted(dirnames):
            p = Path(dirpath) / name
            if p.is_symlink():
                non_regular.append(
                    p.relative_to(repo_root).as_posix())
        for name in sorted(filenames):
            p = Path(dirpath) / name
            rel = p.relative_to(repo_root).as_posix()
            if p.is_symlink() or not p.is_file():
                non_regular.append(rel)
                continue
            found[rel] = git_blob_sha(p.read_bytes())
    return found, non_regular


def compare_tree(repo_root, packet_path, entries):
    """(reasons, disk_map): the working tree must equal the sealed
    tree exactly — no extra, missing, tampered or non-regular file."""
    reasons = []
    sealed = {}
    for mode, sha, path in entries:
        if mode not in REGULAR_MODES:
            reasons.append("non_regular_file:" + path)
        sealed[path] = sha
    disk, non_regular = scan_working_tree(repo_root, packet_path)
    for rel in non_regular:
        reasons.append("non_regular_file:" + rel)
    for rel in sorted(set(disk) - set(sealed)):
        reasons.append("extra_file:" + rel)
    for rel in sorted(set(sealed) - set(disk)):
        if rel not in [r.split(":", 1)[1] for r in reasons
                       if r.startswith("non_regular_file:")]:
            reasons.append("missing_file:" + rel)
    for rel in sorted(set(disk) & set(sealed)):
        if disk[rel] != sealed[rel]:
            reasons.append("tampered_file:" + rel)
    return reasons, disk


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
# Keyring — a repo FILE, loaded by the caller from a trusted ref.
# Entry: {key_id, pubkey_pem, status: active|retired|revoked,
#         valid_from_commit, retired_at_commit|null}
# ----------------------------------------------------------------

def parse_keyring(obj):
    """Validate keyring JSON data -> {key_id: entry}. Raises
    ValueError on malformed data (a caller-side load error)."""
    if isinstance(obj, (bytes, str)):
        obj = json.loads(obj)
    if not isinstance(obj, dict) or not isinstance(obj.get("keys"), list):
        raise ValueError("keyring must be an object with a keys list")
    out = {}
    for entry in obj["keys"]:
        if not isinstance(entry, dict):
            raise ValueError("keyring entry is not an object")
        key_id = entry.get("key_id")
        if not isinstance(key_id, str) or not key_id:
            raise ValueError("keyring entry without key_id")
        if entry.get("status") not in ("active", "retired", "revoked"):
            raise ValueError("keyring entry %s: bad status" % key_id)
        if not isinstance(entry.get("pubkey_pem"), str):
            raise ValueError("keyring entry %s: no pubkey_pem" % key_id)
        if not isinstance(entry.get("valid_from_commit"), str):
            raise ValueError("keyring entry %s: no valid_from_commit"
                             % key_id)
        out[key_id] = entry
    return out


def load_keyring_from_ref(repo_root, ref, path=KEYRING_PATH):
    """The keyring as of <ref> — callers pass origin/main, NEVER a
    PR head: a key that exists only on a branch is not a key."""
    raw = read_ref_file(repo_root, ref, path)
    if raw is None:
        raise ValueError("no keyring at %s:%s" % (ref, path))
    return parse_keyring(raw)


# ----------------------------------------------------------------
# Receipt issue
# ----------------------------------------------------------------

def _utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def deps_digest(repo_root, commit, deps_paths):
    """SHA-256 over the sorted (path, blob_sha) pairs of the
    checkers' dependency lockfile + config files at <commit>."""
    pairs = []
    for path in sorted(deps_paths):
        sha = blob_sha_at(repo_root, commit, path)
        if sha is None:
            raise ValueError("deps path not present at seal commit: "
                             + path)
        pairs.append([path, sha])
    return sha256_hex(canonical_json(pairs))


def _sealed_final_record(repo_root, commit, packet_path):
    """(state_rel, content) of the state record at <commit>;
    raises ValueError unless its final stage is sealed."""
    state_rel = packet_path + "/" + STATE_RECORD_NAME
    content = blob_content_at(repo_root, commit, state_rel)
    if content is None:
        raise ValueError("no state record at seal commit: " + state_rel)
    record = json.loads(content.decode("utf-8"))
    stage = (record.get("stages") or {}).get(FINAL_STAGE) or {}
    if not stage.get("sha256"):
        raise ValueError("state record has no sealed " + FINAL_STAGE
                         + " stage binding")
    return state_rel, content


def receipt_relpath(packet_id):
    if "/" in packet_id or "\\" in packet_id or packet_id in ("", ".", ".."):
        raise ValueError("packet_id must be a bare slug: " + packet_id)
    return RECEIPTS_DIR + "/" + packet_id + ".receipt.json"


def issue_receipt(repo_root, *, packet_id, packet_path, seal_commit,
                  private_key_pem, key_id, ci_attestation_digest,
                  checker_paths, deps_paths, revocation_head,
                  issued_at=None):
    """Build, sign and write receipts/<packet_id>.receipt.json;
    returns the envelope dict.

    An operator action: raises on a bad key, an uncommitted or
    dirty packet, an unsealed final stage, or a checker/deps path
    missing at the seal commit. Per decision O2 the receipt's
    authority derives from the CI sealing run: the caller supplies
    the attestation digest of that run, and signing happens only
    after the attestation exists — a receipt is never issued
    without one.
    """
    repo_root = Path(repo_root)
    if not ci_attestation_digest:
        raise ValueError("no CI attestation digest: a receipt's "
                         "authority derives from the CI sealing run")
    entries = tree_entries(repo_root, seal_commit, packet_path)
    if entries is None:
        raise ValueError("cannot read the packet tree at " + seal_commit)
    reasons, _ = compare_tree(repo_root, packet_path, entries)
    if reasons:
        raise ValueError("working tree differs from the seal tree: "
                         + ", ".join(reasons))
    _, state_content = _sealed_final_record(repo_root, seal_commit,
                                            packet_path)
    checkers = {}
    for path in sorted(checker_paths):
        sha = blob_sha_at(repo_root, seal_commit, path)
        if sha is None:
            raise ValueError("checker not present at seal commit: "
                             + path)
        checkers[path] = sha
    payload = {
        "v": PAYLOAD_FORMAT,
        "packet_id": packet_id,
        "packet_path": packet_path,
        "merkle_alg": MERKLE_ALG,
        "merkle_root": merkle_root_of_entries(entries),
        "seal_commit": seal_commit,
        "final_record_sha256": sha256_hex(state_content),
        "ci_attestation_digest": ci_attestation_digest,
        "checkers": checkers,
        "deps_lock_sha": deps_digest(repo_root, seal_commit, deps_paths),
        "revocation_head": revocation_head,
        "key_id": key_id,
        "issued_at": issued_at or _utcnow(),
    }
    payload_bytes = canonical_json(payload)
    signature = _sign(private_key_pem, DOMAIN_PREFIX + payload_bytes)
    envelope = {
        "format": ENVELOPE_FORMAT,
        "payload_type": PAYLOAD_FORMAT,
        "payload": base64.b64encode(payload_bytes).decode("ascii"),
        "key_id": key_id,
        "signature": base64.b64encode(signature).decode("ascii"),
    }
    out = repo_root / receipt_relpath(packet_id)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(envelope, indent=1, sort_keys=True) + "\n")
    return envelope


def payload_digest_of(payload_bytes):
    """The receipt's content address — the handle revocation names."""
    return sha256_hex(payload_bytes)


def decode_envelope(envelope):
    """(payload_bytes, payload_dict, key_id, signature_bytes).
    Raises ValueError on any structural defect."""
    if not isinstance(envelope, dict) \
            or envelope.get("format") != ENVELOPE_FORMAT \
            or envelope.get("payload_type") != PAYLOAD_FORMAT:
        raise ValueError("not a receipt envelope")
    payload_bytes = base64.b64decode(envelope["payload"], validate=True)
    payload = json.loads(payload_bytes.decode("utf-8"))
    if not isinstance(payload, dict) or payload.get("v") != PAYLOAD_FORMAT:
        raise ValueError("payload format mismatch")
    signature = base64.b64decode(envelope["signature"], validate=True)
    return payload_bytes, payload, envelope.get("key_id"), signature


# ----------------------------------------------------------------
# Revocation chain — receipts/REVOKED.jsonl: one signed,
# hash-chained entry per line (seq, prev). Entries name a receipt
# by payload digest (kind "receipt") or a key (kind "key").
# ----------------------------------------------------------------

def revocation_entry_digest(entry):
    body = {k: v for k, v in entry.items() if k != "signature"}
    return sha256_hex(canonical_json(body))


def chain_head(entries):
    """The digest the next entry chains from / a receipt binds."""
    if not entries:
        return GENESIS_HEAD
    return revocation_entry_digest(entries[-1])


def new_revocation_entry(prev_entry, *, kind, signed_by,
                         private_key_pem, receipt_id=None, key_id=None,
                         reason="", issued_at=None):
    """Build + sign the next chain entry after prev_entry (None =
    genesis). Append-only by construction: seq and prev bind the
    entire history before it."""
    entry = {
        "format": REVOCATION_FORMAT,
        "seq": 0 if prev_entry is None else int(prev_entry["seq"]) + 1,
        "prev": GENESIS_HEAD if prev_entry is None
                else revocation_entry_digest(prev_entry),
        "kind": kind,
        "signed_by": signed_by,
        "reason": reason,
        "issued_at": issued_at or _utcnow(),
    }
    if kind == "receipt":
        entry["receipt_id"] = receipt_id
    elif kind == "key":
        entry["key_id"] = key_id
    else:
        raise ValueError("revocation kind must be receipt or key")
    entry["signature"] = base64.b64encode(
        _sign(private_key_pem,
              canonical_json({k: v for k, v in entry.items()}))
        ).decode("ascii")
    return entry


def verify_revocation_chain(entries, keyring):
    """(ok, reasons, digests). Every entry's signature must verify
    under a known, non-revoked keyring key, and seq/prev must
    chain from the genesis head without a gap."""
    reasons = []
    digests = []
    try:
        prev = GENESIS_HEAD
        for i, entry in enumerate(entries):
            if not isinstance(entry, dict) \
                    or entry.get("format") != REVOCATION_FORMAT:
                reasons.append("revocation_list_invalid:format")
                break
            if entry.get("seq") != i or entry.get("prev") != prev:
                reasons.append("revocation_list_invalid:chain")
                break
            signer = keyring.get(entry.get("signed_by"))
            if signer is None:
                reasons.append("revocation_list_invalid:unknown_signer")
                break
            if signer.get("status") == "revoked":
                reasons.append("revocation_list_invalid:signer_revoked")
                break
            body = {k: v for k, v in entry.items() if k != "signature"}
            sig = base64.b64decode(entry["signature"], validate=True)
            if not _verify(signer["pubkey_pem"], canonical_json(body),
                           sig):
                reasons.append("revocation_list_invalid:bad_signature")
                break
            prev = revocation_entry_digest(entry)
            digests.append(prev)
    except Exception as exc:  # any anomaly: the chain proves nothing
        reasons.append("revocation_list_invalid:" + type(exc).__name__)
    return (not reasons), reasons, digests


def check_append_only(old_bytes, new_bytes):
    """Pure CI-side append-only check: the chain file may only
    grow by appending whole lines — origin/main's bytes must be a
    byte prefix of the new bytes. (A hash chain alone does NOT
    stop truncation; the prefix check does.)"""
    if not isinstance(old_bytes, (bytes, bytearray)) \
            or not isinstance(new_bytes, (bytes, bytearray)):
        return False
    return bytes(new_bytes).startswith(bytes(old_bytes))


# ----------------------------------------------------------------
# Receipt verify — NEVER raises; every anomaly is a reason, and
# the skip set is empty unless the verdict is VALID.
# ----------------------------------------------------------------

class Verdict:
    def __init__(self, reasons, skip_set=()):
        self.reasons = list(reasons)
        self.status = VALID if not self.reasons else FULL_CHECK_REQUIRED
        # Fail-closed structure: only a fully VALID receipt earns a
        # skip set, and it names exactly the checkers it binds.
        self.skip_set = set(skip_set) if not self.reasons else set()

    def __repr__(self):
        return "Verdict(%s, %r, skip=%r)" % (
            self.status, self.reasons, sorted(self.skip_set))


def verify_receipt(repo_root, packet_path, *, keyring,
                   revocation_entries=None, required_checkers=None,
                   deps_paths=None, expected_attestation_digest=None,
                   head_ref="HEAD", receipt_path=None):
    """Verify the receipt issued for the packet at <packet_path>.

    Returns a Verdict; never raises. VALID only when every check
    passes: exactly one receipt for the packet, envelope/payload
    key agreement, signature under a keyring key whose ancestry
    window covers the receipt's first-adding commit (retired keys
    keep old receipts valid; revoked keys void all of theirs),
    seal_commit an ancestor of head_ref, the sealed tree equal to
    the working tree and to the payload's Merkle root, the sealed
    final stage bound by final_record_sha256, the CI attestation
    digest present (and equal to the caller's, when supplied),
    checker blob SHAs recomputed at seal_commit with the receipt's
    set equal to the CURRENT required set, the deps digest
    recomputed, and the revocation chain valid with the receipt's
    revocation_head present in it and neither the payload digest
    nor the key named. Anything else is FULL_CHECK_REQUIRED.
    """
    reasons = []
    skip = set()
    try:
        _verify_into(Path(repo_root), packet_path, keyring,
                     revocation_entries, required_checkers, deps_paths,
                     expected_attestation_digest, head_ref,
                     receipt_path, reasons, skip)
    except Exception as exc:  # fail closed, never crash, never pass
        reasons.append("unverifiable:" + type(exc).__name__)
    return Verdict(reasons, skip)


def _verify_into(repo_root, packet_path, keyring, revocation_entries,
                 required_checkers, deps_paths,
                 expected_attestation_digest, head_ref, receipt_path,
                 reasons, skip):
    packet_dir = repo_root / packet_path
    if not packet_dir.is_dir():
        reasons.append("packet_missing")
        return
    if receipt_path is None:
        # The packet_id is not known until the envelope is read;
        # the caller (CI) locates receipts by packet — here the
        # single receipt naming this packet_path is found by
        # scanning the receipts dir.
        receipt_file = _find_receipt(repo_root, packet_path, reasons)
        if receipt_file is None:
            return
    else:
        receipt_file = Path(receipt_path)
        if not receipt_file.is_file():
            reasons.append("receipt_missing")
            return
    try:
        envelope = json.loads(receipt_file.read_bytes().decode("utf-8"))
    except Exception:
        reasons.append("receipt_unparseable")
        return
    try:
        payload_bytes, payload, env_key_id, signature = \
            decode_envelope(envelope)
    except Exception:
        reasons.append("receipt_format")
        return
    payload_digest = payload_digest_of(payload_bytes)
    if payload.get("packet_path") != packet_path:
        reasons.append("packet_mismatch")
    packet_id = payload.get("packet_id")

    # One receipt per packet: no OTHER envelope in receipts/ may
    # name the same packet_id.
    receipts_dir = repo_root / RECEIPTS_DIR
    if receipts_dir.is_dir():
        for other in sorted(receipts_dir.glob("*.receipt.json")):
            if other == receipt_file:
                continue
            try:
                _, other_payload, _, _ = decode_envelope(
                    json.loads(other.read_bytes().decode("utf-8")))
                if other_payload.get("packet_id") == packet_id:
                    reasons.append("multiple_receipts:" + other.name)
            except Exception:
                continue

    # Key: envelope and payload must agree on key_id (no decision
    # field lives outside the signed bytes); the key must be in
    # the keyring, not revoked, and its ancestry window must
    # cover the commit that first added this receipt.
    key_id = payload.get("key_id")
    if env_key_id != key_id:
        reasons.append("key_id_mismatch")
    entry = keyring.get(key_id) if isinstance(key_id, str) else None
    if entry is None:
        reasons.append("unknown_key")
        entry = None
    if entry is not None:
        if entry.get("status") == "revoked":
            reasons.append("key_revoked")
        else:
            _check_key_ancestry(repo_root, receipt_file, entry, reasons)
        if not _verify(entry["pubkey_pem"],
                       DOMAIN_PREFIX + payload_bytes, signature):
            reasons.append("bad_signature")

    # Seal commit + sealed tree == working tree == Merkle root.
    seal_commit = payload.get("seal_commit")
    if not isinstance(seal_commit, str):
        reasons.append("seal_commit_invalid")
        seal_commit = None
    if seal_commit is not None:
        anc = is_ancestor(repo_root, seal_commit, head_ref)
        if anc is None:
            reasons.append("history_unverifiable")
        elif not anc:
            reasons.append("seal_commit_not_ancestor")
        entries = tree_entries(repo_root, seal_commit, packet_path)
        if entries is None:
            reasons.append("history_unverifiable")
        else:
            tree_reasons, _ = compare_tree(repo_root, packet_path,
                                           entries)
            reasons.extend(tree_reasons)
            if payload.get("merkle_alg") != MERKLE_ALG \
                    or merkle_root_of_entries(entries) \
                    != payload.get("merkle_root"):
                reasons.append("merkle_mismatch")
        # Sealed final stage: the state record at seal_commit.
        try:
            _, state_content = _sealed_final_record(
                repo_root, seal_commit, packet_path)
            if sha256_hex(state_content) \
                    != payload.get("final_record_sha256"):
                reasons.append("final_record_mismatch")
        except Exception:
            reasons.append("final_record_mismatch")

    # CI attestation binding (decision O2): present in the signed
    # payload, and equal to the sealing run's digest when the
    # caller supplies it. Absent or mismatched = full checks.
    att = payload.get("ci_attestation_digest")
    if not isinstance(att, str) or not att:
        reasons.append("ci_attestation_missing")
    elif expected_attestation_digest is not None \
            and att != expected_attestation_digest:
        reasons.append("ci_attestation_mismatch")

    # Checkers: blob SHAs recomputed at seal_commit (never taken
    # from the payload), set compared against the CURRENT
    # required set — a checker added after sealing forces full
    # checks even when every recorded blob still matches.
    signed_checkers = payload.get("checkers")
    if not isinstance(signed_checkers, dict):
        reasons.append("checker_set_invalid")
        signed_checkers = {}
    if seal_commit is not None:
        for path, sha in sorted(signed_checkers.items()):
            if blob_sha_at(repo_root, seal_commit, path) != sha:
                reasons.append("checker_mismatch:" + path)
    if required_checkers is not None \
            and set(signed_checkers) != set(required_checkers):
        reasons.append("checker_set_mismatch")
    if deps_paths is not None and seal_commit is not None:
        try:
            if deps_digest(repo_root, seal_commit, deps_paths) \
                    != payload.get("deps_lock_sha"):
                reasons.append("deps_mismatch")
        except Exception:
            reasons.append("deps_mismatch")

    # Revocation: an unchecked chain proves nothing.
    if revocation_entries is None:
        reasons.append("revocation_list_missing")
    else:
        ok, chain_reasons, digests = verify_revocation_chain(
            revocation_entries, keyring)
        if not ok:
            reasons.extend(chain_reasons)
        else:
            heads = set(digests) | {GENESIS_HEAD}
            if payload.get("revocation_head") not in heads:
                reasons.append("revocation_head_stale")
            for e in revocation_entries:
                if e.get("kind") == "receipt" \
                        and e.get("receipt_id") == payload_digest:
                    reasons.append("receipt_revoked")
                elif e.get("kind") == "key" \
                        and e.get("key_id") == key_id:
                    reasons.append("key_revoked")

    if not reasons:
        skip.update(signed_checkers)


def _find_receipt(repo_root, packet_path, reasons):
    """Locate the receipt naming this packet_path under receipts/."""
    receipts_dir = repo_root / RECEIPTS_DIR
    found = []
    if receipts_dir.is_dir():
        for candidate in sorted(receipts_dir.glob("*.receipt.json")):
            try:
                _, payload, _, _ = decode_envelope(json.loads(
                    candidate.read_bytes().decode("utf-8")))
            except Exception:
                continue
            if payload.get("packet_path") == packet_path:
                found.append(candidate)
    if not found:
        reasons.append("receipt_missing")
        return None
    if len(found) > 1:
        reasons.append("multiple_receipts")
        return None
    return found[0]


def _check_key_ancestry(repo_root, receipt_file, entry, reasons):
    """Git-ancestry validity: the commit that first added the
    receipt must descend from the key's valid_from_commit and
    not from its retired_at_commit. Timestamps never decide."""
    if is_shallow_repo(repo_root):
        reasons.append("history_unverifiable")
        return
    try:
        rel = receipt_file.relative_to(repo_root).as_posix()
    except Exception:
        rel = receipt_file.name
    added = first_added_commit(repo_root, rel)
    if added is None:
        reasons.append("receipt_uncommitted")
        return
    valid_from = entry.get("valid_from_commit")
    anc = is_ancestor(repo_root, valid_from, added)
    if anc is None:
        reasons.append("history_unverifiable")
    elif not anc:
        reasons.append("key_not_yet_valid")
    retired_at = entry.get("retired_at_commit")
    if retired_at:
        anc = is_ancestor(repo_root, retired_at, added)
        if anc is None:
            reasons.append("history_unverifiable")
        elif anc:
            reasons.append("key_retired_before_issue")
