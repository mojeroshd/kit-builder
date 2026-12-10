> Historical record: ML.ai fix-program verification pack, 2026-12-10; active rules are in docs/RULES.md.

# Pack manifest — ML.ai fix-program verification (2026-12-10)

Repo: `mojeroshd/kit-builder` (with an S). Base commit: main
`5c6eaf892ddb75e68aacc857e31d86cb2030fe9f`. This pack lives on branch
`fix/revival-facezoom` (not merged); the files below are read at the base
commit unless marked pack-local. Byte sizes are at the base commit —
verify filename + size after fetching; a namesake stub is a failed fetch.

Pack-local (this directory):
- `PROMPT.md` — the prompt to paste into ML.ai.
- `MANIFEST.md` — this file.
- `calibration-facezoom.md` — executed face/zoom calibration evidence.

Entry files (the audit's subjects):
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/lean_contract.py` — 93308
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/face_overlap.py` — 82727
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/zoom_framing_check.py` — 40333
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/still_preflight.py` — 169852
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/render_chunks.py` — 240579
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/build_yield_ledger.py` — 23840
- `docs/DECISIONS.md` — 789198
- `docs/ledger/yield-ledger.md` — 967

Import closure of the entry tools, machine-checked 2026-12-10 by AST
walk over local imports (23 modules; the six entry tools above plus):
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/acoustic_onsets.py` — 9914
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/asset_mix.py` — 8598
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/audio_denylist.py` — 10487
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/build_stills_pack.py` — 16194
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/chart_plate_margin.py` — 6062
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/check_runner.py` — 5695
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/deliverable_spec.py` — 24315
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/endcard_check.py` — 52330
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/final_gates.py` — 50993
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/flash_check.py` — 25522
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/narration_alignment.py` — 12634
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/narration_assembly.py` — 8775
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/number_normalizer.py` — 30971
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/seal_key.py` — 4569
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/spec_parity_check.py` — 14008
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/window_gates.py` — 43446
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/word_sync_audit.py` — 84462

Standing suites to execute:
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/lean_contract_registry_tests.py` — 40306
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/root_gates_negative_tests.py` — 100738
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/fix3_face_negative_tests.py` — 8684

Control data: the calibration numbers come from the sealed preflight
records on the episode branches (`episode/e16`:
`docs/ledger/task/e16-black-friday/build/preflight-record.json`;
`episode/e17`: `docs/ledger/task/e17-panic-1837/build/preflight-record.json`).
They are not on main; if ML.ai cannot reach those branches, item 1 of
the prompt is UNVERIFIED for the counts and must be reported as such —
the code-side claims (advisory consumers, registry honesty) remain
verifiable from main alone.
