> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Step 0 — Closed packets: status, E13 closure, and plain hash manifests

- Verified at main **9461d356d5719d4236b898fed649d107adb05ab9** (2026-12-08).
- Nothing was modified in the repo; manifests live only in this Step 0 folder.

## 1. docs/ledger/closed-packets.json at current main — verified

Read in full at 9461d35. It lists exactly **9 packets** (as expected):

`e1-1929`, `e3-1907`, `e4-1832`, `e5-1873`, `e6-wildcat`, `e7-central-america`,
`e8-panic-1792`, `e11-morgan-belmont`, `e12-jekyll-island`
(each as `docs/ledger/task/<slug>/episode-state.json`).

Not listed: E2, E9, E10, E13, E14, E15. The file's own comment states the rule the
manifests below serve: a closed packet "is verified by its recorded artifact hashes
ONLY … and is never re-judged against the gate code on disk today".

## 2. Plain per-packet hash manifests — generated

Folder: `step0/hash-manifests/` — one `<slug>.sha256` per packet (9 closed packets
+ E13, see §3). Format: `#` header lines (source record, commit, seal result), then
one `sha256  path` line per recorded artifact, in the packet's own stage order,
starting with the state record file itself.

How they were produced (existing verifier's own algorithm, executed directly):
- Each packet's `episode-state.json` was fetched at the pinned commit and its
  self-seal recomputed with the seal's own canonicalisation, read from
  `episode_state.py` lines 701–712 (`_encode`/`_seal`: record minus `state_sha256`,
  `json.dumps(sort_keys=True, ensure_ascii=False, indent=2)` + trailing newline,
  SHA-256).
- Each recorded stage artifact was then fetched at the same commit and its SHA-256
  compared with the hash recorded in the state record.
- The `episode_state.py` CLI itself was **not** run: it expects the full working-tree
  layout, and the fresh clone under /var/lib/hatch did not complete (first attempt
  killed by a VM restart; second abandoned once pinned-commit fetches proved faster
  and sufficient). The recomputation above is the verifier's core operation, not a
  re-judgement of any packet against gate code.

Results — **no mismatches anywhere**:

| Packet | Source commit | Self-seal recomputes | Artifacts byte-verified vs recorded hash | Recorded-only (bytes not fetched) |
|---|---|---|---|---|
| e1-1929 | main 9461d35 | YES | 6 | 1 — `e1-full.mp4` (git-external: Studio release `test-e1-full-candidate-20261122-01`) |
| e3-1907 | main 9461d35 | YES | 7 | 0 |
| e4-1832 | main 9461d35 | YES | 7 | 0 |
| e5-1873 | main 9461d35 | YES | 7 | 0 |
| e6-wildcat | main 9461d35 | YES | 5 | 2 — `e6-full.mp4`, `e6-pilot-samples.mp4` (git-external: Studio releases) |
| e7-central-america | main 9461d35 | YES | 7 | 0 |
| e8-panic-1792 | main 9461d35 | YES | 7 | 0 |
| e11-morgan-belmont | main 9461d35 | YES | 5 | 0 |
| e12-jekyll-island | main 9461d35 | YES | 5 | 0 |
| e13-eo-6102 | episode/e13 99af30c | YES | 5 | 0 |

Totals: 61 in-repo artifacts byte-verified, 3 recorded-only, 0 mismatches,
10/10 record self-seals recompute.

Notes on the recorded-only lines: three E1/E6 stage entries bind films/samples that
live as release assets in `mojeroshd/Studio`, not in this repo; their recorded
hashes are carried into the manifests verbatim and marked `# recorded-only`.
(E1's and E7's scene_sample/full_render entries also carry a `byte_source`, but
their recorded sha256 binds the in-repo record file — verified by fetching those
files: all three hash-match. Only the three .mp4 assets themselves are unverified.)

## 3. E13 — closure/publication record located

- E13's packet is **not** on main and **not** on main's closed list. It lives only
  on branch `episode/e13` @ `99af30ce07ebdf85a9b461edc71100cbb0315ff0`.
  (That branch's tree contains no `docs/ledger/closed-packets.json` at all.)
- Closure record: `docs/ledger/task/e13-eo-6102/publication-record.md` on that
  branch, with the package at `docs/ledger/task/e13-eo-6102/publication/publication-package.md`.
  It records: video **C-9568b9wqU** ("Executive Order 6102: The Day America Had to
  Hand Over Its Gold"), uploaded as a private viewing draft 2026-12-03 with the
  upload hash bound in `build/gate5/upload-record.json`, owner viewing + approval
  2026-12-03, metadata/captions (75/75 cues)/playlists read-back verified, and
  scheduling executed by hand under the Gate 5 coordinator ruling — because the
  sealed route could not run: the state record has only 5 stage entries
  (topic, comparison, text_lock, voice, scene_sample) and **no full_render or
  final_package entry** (the box run record is unsigned — the same limitation as
  E11/E12/E15). E13 published 2026-12-05 (per the channel's publication record).
- So for Step 0 purposes: E13 is published and closed **on the archive pattern**,
  its closure evidence is complete and located, but it is not yet on the
  closed-packets list, and its packet is not on main. Appending it (with its branch
  record path) is a Step 1 action, not a Step 0 one — nothing was changed here.
- A hash manifest for E13 was generated from its branch record anyway
  (`hash-manifests/e13-eo-6102.sha256`): self-seal recomputes, all 5 recorded stage
  artifacts byte-verified, 0 mismatches.

## 4. E14 and E15 — not closable yet

- **E14** (Panic of 1893, video Mps-0B6Wbnc) publishes **today, 2026-12-08,
  16:00 ET** — in the future as of this run. Not closable until publication is
  verified (the `e14-publication-verify` cron runs 16:10 ET).
- **E15** (The Bank Holiday 1933, video 8rJ3FRsYJVE) publishes **2026-12-10,
  16:00 ET**. Not closable until then.
- Both packets live on their episode branches (`episode/e14` @ a01d04b,
  `episode/e15` @ 90e89d9). No manifests were generated for them: they are open
  packets, and generating "closed" manifests now would misstate their status.

## 5. Blockers / gaps recorded

- The `episode_state.py` CLI verifier was not executed end-to-end (needs the full
  tree; the clone did not complete — see §2). The seal recomputation and artifact
  hash comparisons were executed directly with the verifier's own algorithm read
  from its source. If Step 1 wants the CLI's own output as evidence, it needs one
  completed clone or checkout of main.
- The 3 git-external film assets (E1/E6, in `mojeroshd/Studio` releases) were not
  fetched; their manifest lines carry the recorded hashes only.
