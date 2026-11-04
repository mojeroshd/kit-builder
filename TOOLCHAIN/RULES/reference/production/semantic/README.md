# Semantic review (Gemini) — SHADOW MODE

Code for mechanics, Gemini for meaning and pixels, a human for publish approval.
`check.py` never reads this tool's output, and this tool cannot clear a `check.py` error.

## Run
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...            # never commit it, never paste it into chat
python3 semantic_review.py --smoke   # one tiny live call; exit 1 if the API/key/model did not answer
python3 semantic_review.py <episode_dir> --images <rendered_thumbs_or_frames_dir> [--sources <excerpts_dir>]
```
Writes `SEMANTIC_REVIEW.json`; status is one of `no_findings` / `needs_review` / `violations` / `not_reviewed`.
`no_findings` is not "clean". Shadow mode always exits 0. `--enforce` (publish step only, after evaluation)
exits 1 on `violations` or `not_reviewed`.

Images: give the RENDERED thumbnail (`thumb_1.png` … matches `Thumbnail Spec` order for the Visible-text
check) and representative frames, e.g. `npx remotion still Main frames/f0900.png --frame=900`.
Source claims: put the relevant excerpt text in `--sources`; a URL alone proves nothing.

## Before any enforcement
```bash
python3 semantic_eval.py cases_seed.jsonl my_unseen_cases.jsonl --repeats 3
```
Reports per split and per rule: miss rate and false-positive rate PER RUN (the decision metric), cases never
reported (union), flip rate, not-reviewed runs (excluded from denominators) and invalid-evidence findings
(not detections; their runs stay in the denominators and can count as misses), time and tokens. Compare with human labels. `cases_seed.jsonl` holds the auditor's v4 probes and is not
enough; decide from unseen cases written by someone who has not read the rules.

## Limits
- Structured JSON guarantees shape, not truth; code validates types, rule, modality, input id, LITERAL quote
  (offset recorded) and integer box. Invalid evidence is kept + flagged (needs_review, never violation);
  malformed output, a validator error, duplicate input ids, a missing expected deliverable or an explicitly
  requested --sources folder that is missing/empty = not_reviewed.
- Nonce-wrapped inputs reduce prompt injection; they do not prevent it.
- Cache = stable, not correct. Key covers identity, rules, prompt, schema, model, settings, input bytes.
- Not a provenance check: who made an image, with what, under which licence = asset manifest.
- Live API not exercised from the build sandbox (request shape accepted by SDK 2.29; server answered only
  "invalid key") [unverified].
