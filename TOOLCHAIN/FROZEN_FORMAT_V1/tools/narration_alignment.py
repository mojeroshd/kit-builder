#!/usr/bin/env python3
"""v2.11 Batch 5 (Class M3, item c) — the sealed narration
alignment artifact: producer + verifier.

WHY THIS EXISTS. word_sync_audit pairs a shotlist's
statement words against the ASR atom file it is handed —
the same atoms the cue builders consumed. A stale cue whose
atoms were corrupted together with it still agrees with
itself perfectly (items 25/37's common mode): the audit's
only reference was the thing under audit. This artifact is
the independent reference: the episode's alignment between
the LOCKED narration and the ASR stream, computed once at
the voice stage from the two seal-bound inputs and
hash-chained to both, so a later audit can cross-validate
against something the cue builder cannot rewrite.

THE ARTIFACT (schema narration-alignment/1):
  narration_sha256 — sha256 of the locked narration file's
    BYTES. This is the same value the episode seal binds:
    Batch 2's seal recomputes the text_lock stage's
    narration binding from the artifact file, so the
    alignment's narration hash must equal the sealed
    record's text_lock sha256 (verify --episode-state
    checks exactly that).
  asr_sha256 — sha256 of the ASR atom file's bytes.
  tokens — the narration's canonical token stream (Batch
    3's ONE normalizer is the only grammar), each token
    carrying: the narration words it consumed (`words`),
    the ASR atom span it aligned to (atom_first/atom_last,
    onset/end), or nulls when the token has no counterpart
    in the stream (an ASR mishear, a narration edit) —
    unmatched tokens are RECORDED, never silently dropped.
  atoms — the sealed stream's atom table (start/end per
    atom), so consumers can resolve spans without
    re-reading the stream the artifact is checked against.
  alignment_sha256 — sha256 of the artifact's own
    canonical bytes (the record minus this field).

"Sealed" means exactly this hash chain: artifact → both
input files → (via narration_sha256) the episode seal.
Binding the artifact's OWN hash into episode_state is the
Batch 8-F integration point (episode_state's check set is
Batch 2's surface and is not edited here); F cannot be
accepted until this deliverable's gate passes (the brief's
gate split — see the batch-05 ledger).

GRAMMAR DISCIPLINE. Tokenization and canonicalization are
the shared normalizer's, called — never copied. Spans are
recovered by REPLAY: canonical_tokens over growing word
prefixes; a canonical token's span is the word range over
which it completes (a money unit that leaves the stream
unchanged extends the previous token's span — the absorb
rule). The replay's output stream is asserted equal to
canonical_tokens(full text) on every build; a divergence
refuses the build rather than sealing a wrong artifact.

CLI (check_runner status vocabulary, exit 0/1/3):
  build  --narration F --asr F --out F
  verify --narration F --asr F --alignment F
         [--episode-state F]
"""
import argparse
import difflib
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = "narration-alignment/1"


def _normalizer():
    sibling = HERE / "number_normalizer.py"
    if sibling.is_file():
        spec = importlib.util.spec_from_file_location(
            "number_normalizer", sibling)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    import number_normalizer
    return number_normalizer


nn = _normalizer()


def canonical_spans(words):
    """[(canonical_token, first_word_idx, last_word_idx)]
    for a word list, by prefix replay over the ONE
    normalizer (see the module docstring). Also consumed by
    word_sync_audit's alignment cross-validation to group
    paired display tokens into canonical tokens."""
    spans = []
    prev = []
    for k in range(1, len(words) + 1):
        cur = list(nn.canonical_tokens(
            " ".join(words[:k])).tokens)
        if cur == prev:
            # The new word was absorbed into the last token
            # (a money unit completing a combine).
            if spans:
                spans[-1][2] = k - 1
            continue
        c = 0
        while c < min(len(prev), len(cur)) and prev[c] == cur[c]:
            c += 1
        boundary = spans[c - 1][2] + 1 if c > 0 else 0
        spans = spans[:c] + [[tok, boundary, k - 1]
                             for tok in cur[c:]]
        prev = cur
    return [(tok, a, b) for tok, a, b in spans]


def _canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True,
                      separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def build_alignment(narration_bytes, asr_bytes):
    """The artifact dict (without alignment_sha256) from
    the two input files' bytes."""
    narration_text = narration_bytes.decode("utf-8")
    asr_doc = json.loads(asr_bytes.decode("utf-8"))
    atoms = asr_doc["words"] if isinstance(asr_doc, dict) \
        else asr_doc
    narration_words = narration_text.split()
    asr_words = [str(a["word"]) for a in atoms]
    n_spans = canonical_spans(narration_words)
    a_spans = canonical_spans(asr_words)
    # The replay must reproduce the canonical streams
    # exactly — a divergence means the span recovery (not
    # the grammar) is wrong; refuse rather than seal it.
    if [t for t, _, _ in n_spans] != list(
            nn.canonical_tokens(narration_text).tokens):
        raise ValueError("narration span replay diverges "
                         "from canonical_tokens")
    if [t for t, _, _ in a_spans] != list(
            nn.canonical_tokens(" ".join(asr_words)).tokens):
        raise ValueError("ASR span replay diverges from "
                         "canonical_tokens")
    matched = {}
    sm = difflib.SequenceMatcher(
        a=[t for t, _, _ in n_spans],
        b=[t for t, _, _ in a_spans], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                matched[i1 + k] = j1 + k
    tokens = []
    for i, (tok, w0, w1) in enumerate(n_spans):
        rec = {"token": tok,
               "words": narration_words[w0:w1 + 1],
               "atom_first": None, "atom_last": None,
               "onset": None, "end": None}
        j = matched.get(i)
        if j is not None:
            _, a0, a1 = a_spans[j]
            rec["atom_first"] = a0
            rec["atom_last"] = a1
            rec["onset"] = float(atoms[a0]["start"])
            rec["end"] = float(atoms[a1]["end"])
        tokens.append(rec)
    return {
        "schema": SCHEMA,
        "narration_sha256": hashlib.sha256(
            narration_bytes).hexdigest(),
        "asr_sha256": hashlib.sha256(asr_bytes).hexdigest(),
        "token_count": len(tokens),
        "atom_count": len(atoms),
        "atoms": [{"start": float(a["start"]),
                   "end": float(a["end"])} for a in atoms],
        "tokens": tokens,
    }


def seal(artifact):
    """The artifact with its self-hash field added."""
    out = dict(artifact)
    out["alignment_sha256"] = hashlib.sha256(
        _canonical_bytes(artifact)).hexdigest()
    return out


def artifact_problems(art):
    """Internal-consistency problems of an artifact dict
    (self-hash, counts) — the checks a consumer can run
    without the input files."""
    problems = []
    if not isinstance(art, dict) or art.get("schema") != SCHEMA:
        return [f"not a {SCHEMA} record"]
    body = {k: v for k, v in art.items()
            if k != "alignment_sha256"}
    want = hashlib.sha256(_canonical_bytes(body)).hexdigest()
    if art.get("alignment_sha256") != want:
        problems.append(
            "alignment_sha256 does not match the record's "
            "own contents (the record was edited after "
            "sealing)")
    if art.get("token_count") != len(art.get("tokens") or []):
        problems.append("token_count disagrees with tokens")
    if art.get("atom_count") != len(art.get("atoms") or []):
        problems.append("atom_count disagrees with atoms")
    return problems


def verify_alignment(narration_bytes, asr_bytes, art,
                     episode_state=None):
    """Full verification: internal consistency + both input
    hashes + complete re-derivation from the inputs + the
    optional seal binding. Returns a problem list (empty =
    verified)."""
    problems = artifact_problems(art)
    if problems:
        return problems
    if art["narration_sha256"] != hashlib.sha256(
            narration_bytes).hexdigest():
        problems.append(
            "narration_sha256 does not match the narration "
            "file (the narration was edited after sealing, "
            "or this alignment belongs to another cut)")
    if art["asr_sha256"] != hashlib.sha256(
            asr_bytes).hexdigest():
        problems.append(
            "asr_sha256 does not match the ASR file (the "
            "stream was replaced after sealing)")
    if problems:
        return problems
    try:
        rebuilt = build_alignment(narration_bytes, asr_bytes)
    except (ValueError, KeyError, TypeError) as e:
        return [f"re-derivation failed: {e}"]
    if rebuilt != {k: v for k, v in art.items()
                   if k != "alignment_sha256"}:
        problems.append(
            "the record's tokens do not re-derive from its "
            "sealed inputs (a token, span or onset was "
            "edited after sealing)")
    if episode_state is not None:
        sealed = ((episode_state.get("stages") or {})
                  .get("text_lock") or {}).get("sha256")
        if sealed != art["narration_sha256"]:
            problems.append(
                "the episode seal's text_lock binding "
                f"({sealed}) does not equal the alignment's "
                f"narration_sha256 ({art['narration_sha256']})")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Sealed narration alignment (v2.11 M3).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build")
    p.add_argument("--narration", required=True)
    p.add_argument("--asr", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("verify")
    p.add_argument("--narration", required=True)
    p.add_argument("--asr", required=True)
    p.add_argument("--alignment", required=True)
    p.add_argument("--episode-state", default=None)
    args = ap.parse_args(argv)
    try:
        narration_bytes = Path(args.narration).read_bytes()
        asr_bytes = Path(args.asr).read_bytes()
    except OSError as e:
        print(f"INCOMPLETE — input unreadable: {e}")
        return 3
    if args.cmd == "build":
        try:
            art = seal(build_alignment(narration_bytes,
                                       asr_bytes))
        except (ValueError, KeyError, TypeError) as e:
            print(f"INCOMPLETE — alignment cannot be "
                  f"derived: {e}")
            return 3
        Path(args.out).write_bytes(
            json.dumps(art, indent=1, sort_keys=True,
                       ensure_ascii=False).encode("utf-8")
            + b"\n")
        matched = sum(1 for t in art["tokens"]
                      if t["atom_first"] is not None)
        print(f"sealed alignment: {art['token_count']} "
              f"narration tokens ({matched} matched to the "
              f"ASR stream), narration sha256 "
              f"{art['narration_sha256'][:12]}…, asr sha256 "
              f"{art['asr_sha256'][:12]}… -> {args.out}")
        print("PASS")
        return 0
    try:
        art = json.loads(Path(args.alignment).read_bytes()
                         .decode("utf-8"))
    except (OSError, ValueError) as e:
        print(f"INCOMPLETE — alignment record unreadable: {e}")
        return 3
    episode_state = None
    if args.episode_state:
        try:
            episode_state = json.loads(
                Path(args.episode_state).read_bytes()
                .decode("utf-8"))
        except (OSError, ValueError) as e:
            print(f"INCOMPLETE — episode state unreadable: {e}")
            return 3
    problems = verify_alignment(narration_bytes, asr_bytes,
                                art, episode_state)
    if problems:
        print(f"FAIL — {len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("PASS — the alignment re-derives from its sealed "
          "inputs and matches the record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
