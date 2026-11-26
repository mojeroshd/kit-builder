# E10 — SCENE_SAMPLE seal prep (2026-11-26)

Status: **all four seal-gate refusals fixed mechanically; the
record command was NOT run** — the coordinator records the
seal. Tree clean, everything below committed and pushed.

## The four blocks and their fixes

1. **git.dirty in the preflight receipt** — the round-3 record
   (30dba523…) carried receipt commit 23011ee + dirty=true
   because still_preflight ran before the fix-3 commit. Fixed:
   the packet gained `manifest.json` (the current 1080p
   manifest, sha256
   9ea69521c7baa2bf029682cbac631ae2f632ad61c5c01c6f472d93b49bc8a5e6)
   and every outstanding packet file was committed (commit
   **940544e**), then still_preflight was re-run on the clean
   tree (below).
2. **Preflight inputs not in packet** — fixed by the same
   manifest.json copy; the gate finds packet files by hash
   (shotlist.json was already present).
3. **+ 4. triage_sha256 missing** — computed over the final
   triage files and added to the seal records (all existing
   fields kept):
   - `seal-cold-review.json` ← sha256 of
     `cold-review-video-triage.md` =
     **e3bb04997294314f3196e21a71450fa9c7a599f31c8d000e9b50644984548123**
   - `seal-stills-review.json` ← sha256 of
     `cold-review-stills-triage.md` =
     **f6f81f2e7440e43c7890df2569656bedb7c36d96ea3715992b17adb2e55f33b2**

## Preflight re-run (clean tree, same inputs as fix round 3)

Runtime Python 3.13 + `runtime/kitdeps313` on PYTHONPATH;
`--narration` with the packet shotlist/pool/narration, runtime
cues, assets, stills, corrected ASR and voice-adjudications.
Log: `runtime/e10/scenes/preflight-sealprep.log`. **ALL
LAYERS PASS:**

```
validator PASS
layout PASS
layout PASS at 960x540 (v2.10, D3)
geometry PASS
word-sync PASS (703 words in 32 words-mode shots; 4 adjudication pairs bound)
assembly PASS (33 statement(s) re-assembled in narration order)
window-gates PASS (plate_lead, text_hold, band_draw, count_window, first_reveal)
asset-mix measured (text-page flat backing 34.0% of runtime, subject 29.4%)
stills pack PASS
band-fit crops verified (5 banded shot(s))
face-overlap PASS (44 photo shot(s), 1 subject face(s), 0 adjudicated depiction(s))
```

**New preflight record** (runtime copy + this packet,
self-hash verified with `--verify-record`):
- record_sha256
  **b218f0488abf14dfee6e67a21a6cd9dd58138527606e447ad49cdf523a4cdd77**
- receipt git: commit
  **940544e9e20b2a3b5b42adffa024df7bf6bf3e53**, **dirty=false**
- bound hashes unchanged, as required: shotlist
  9a817aebbd02a965d2a6fd003282313e267458e7d8c1e85e5754893ad8adf3cc,
  manifest
  9ea69521c7baa2bf029682cbac631ae2f632ad61c5c01c6f472d93b49bc8a5e6,
  manifest_540p
  6056fe3c7080662c7d696ad43d9a09b5c4ef8aa0d24aef83d24ec72d7940c1e8,
  pool
  6b1a857c5b5ff7addbe9f1ff8ad2769a5086022e7a4eb81e1901e2860bed1c18,
  narration
  55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8
  (= the text_lock seal hash)
- pack_sha256 unchanged:
  e86d3249afbcb40de95c3c3a5db533d47b30f41f7bbad67a0a13f6c567c6c767
  — the packet `stills-pack/` copy and
  `seal-stills-review.json`'s pack_sha256
  (fe6a33c5…, the standalone review pack) stand as committed.
- `scene-sample-record.json`'s `preflight_record.record_sha256`
  updated to the new record hash (b218f048…).

## Packages rebuilt with the new preflight record

- **Samples package**: `package-samples-fix3.zip`, sha256
  **4053394e338aa1e1ba075d365c4a058d97089f8d28298fb647cd329ef9250e38**
  (194,905,561 bytes). Its samples-record bindings are
  unchanged and `gates/preflight-record.json` inside is the
  NEW record. Republished on prerelease
  **e10-samples-fix3-20261126** via the REST API: old asset
  795415398 deleted, new asset **795550624** uploaded as
  `render-inputs-samples.zip`; download-back sha256 matches
  the local build exactly. The `e10-sample.mp4` asset
  (795416575, 497,806,925 bytes) is untouched.
- **Full-render package**:
  `runtime/e10/scenes/package-full/render-inputs-full.zip`,
  sha256
  **41ddbb5fd0e54917263e0ad9a7e8264f736e01589f36e364237bdb64fdf92813**
  — verified: `gates/` carries the NEW preflight record
  (b218f048…) and NO samples-record.json. This supersedes
  the fix-round-3 full package (1c07f543…); dispatch the
  full render with THIS hash.

## Commits

- **940544e** — packet manifest.json + the coordinator's
  seal-prep files (attestations, evidence, byte-source, both
  seal records with triage_sha256, both triage files, the
  scene-sample record, the stills pack). This is the commit
  the new preflight receipt names.
- The final commit (carrying this report, the new packet
  preflight-record.json and the updated scene-sample record)
  is HEAD of `task/e10-topic` at handoff; both commits are
  pushed.
