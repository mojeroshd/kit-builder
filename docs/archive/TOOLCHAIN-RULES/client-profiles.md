> **Superseded/missing — publication commands only.** The documented `publishing.py`, `thumbnail_contract.py` and EP2 publication example are absent from the current checkout and private release catalog; the old pack/check commands cannot be treated as available. See [publication draft and next-step backlog](../../docs/ledger/task/silver-publication-package.md). Image and editorial requirements below remain requirements, not a working implementation.

> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

# Explicit client profiles — reusable mechanics, isolated authority

Read before starting a different client, changing a delivery contract, preparing narration or importing timing. The default remains Time And Ledger. This amendment scopes client-specific settings; it does NOT waive safety, truthful evidence, source review, consent, budgets, model permissions or audiovisual acceptance.

## Existing channel
`CHANNEL_PROFILE.json` selects current audience/publication defaults. Its built-in narration is resolved by `client_profile.default()` from the actual `CHANNEL_VOICE_POLICY.json`, not a second hardcoded voice/style. `tts.py` uses that resolved policy and writes required voice/style in index/report. No style prose enters spoken text. Accepted existing audio stays frozen.

## New project / different client
Create a **complete explicit** `ledger.client-profile.v1` JSON; see `CLIENT_PROFILE.example.json` (synthetic schema example, not owner consent or a production-ready channel). Set real identity, language, audience, connection rule, narration voice/style and publication title/image count, dimensions and format. Do not copy an old episode's PROJECT, receipts, run key, master, timing, state or budget.

Canonical CLI:
```
python run.py project init NEW_PROJECT --run-key NEW_UNIQUE_RUN --client-profile /path/to/explicit-profile.json
```
Standalone role: use `python project_workflow.py init ...` with the same arguments. Omit --client-profile only to explicitly use the current bundled channel defaults. This writes a resolved `CHANNEL_PROFILE.json`, binds its SHA-256 in PROJECT.json and creates an empty-evidence CHANNEL_BRIEF. Missing/changed bound profiles block the adopted channel preflight. Existing project/profile files are never overwritten. The profile schema rejects approval, permission, memory and budget fields. A new project contains no grant or usage reset; cumulative existing account/provider limits still apply.

The bound profile takes precedence ONLY over the implemented client-specific seams: primary audience/language/US-connection requirement; narration voice/style; title/image counts; thumbnail dimensions/format; financial-disclaimer requirement. Keep general evidence/safety gates. Existing channel-only examples, display branding and research workflows are not automatically rebranded. Real new-client branding, authorized sources, language-specific content QA, reviewer/audio capabilities and provider compatibility still need actual setup. A two-profile structural test is not full multilingual or end-to-end production acceptance.

## Audio preparation and request preflight
`tts.py SCRIPT --out tts` resolves an adopted project's bound profile; standalone current-channel preparation uses the bundled policy. Standalone preparation for another client may use `--client-profile explicit-profile.json`; adopted projects reject overriding their bound profile from the CLI.

`python run.py audio init AUDIO_DIR --client-profile /path/to/resolved-profile.json` initializes a separate AudioFlow configuration with bound profile, exact voice/style and language. Copy/select the project's resolved profile, not the built-in selector template. Before a synthesis plan/transport, AudioFlow validates its profile and also the adopted PROJECT.json in the same root when present; conflicting references, blank/other style or a wrong voice block. Profile identity is included in the consent plan. Generic unadopted AudioFlow/provider adapters remain generic; they must not be represented as current-channel production without adoption. No provider or model change/paid call is authorized by a profile.

## Publication
Existing publication calls without a profile retain the bundled current-channel contract. For another client, PUBLICATION.json needs `client_profile: {"file":"metadata/client-profile.json","sha256":"<actual file hash>"}`. The fully resolved profile is included as a selected metadata member and hash-bound by the package manifest. Both image validation and the EXISTING text gate consume it. Count, index coverage, true file format and dimensions come from that profile; review identity, native/mobile/editorial declarations, truthful support and no-publication-by-code boundaries remain. Standalone image checks can use `thumbnail_contract.py --thumbnails-dir ... --client-profile resolved-profile.json`.

## Timing import — AUD-01 boundary
`tools/align_timing.py --words` produces **UNVERIFIED candidate timing only**, even for plausible, complete or hash-bound imported rows. It writes estimated=true, source/audio/raw-word identities, local timestamp diagnostics, audio_listened=false and publish_ready=false. A hash proves identity, not acoustic truth. Zero-duration/overlapping rows remain localized uncertainty and raw input is unchanged. Invalid numeric/bounds or unmatched span requirements still block as appropriate. The existing real-audio/hash-bound timing review/production guard governs any later verified artifact; no receipt or flag passed to this importer can promote its own output. Do not merely edit estimated=false to make a gate pass.

## Export reproducibility
Role ZIP members use fixed timestamps, explicit Unix file permissions, sorted paths and explicit compression. Equal source yields equal archive bytes in the same supported Python/zlib environment. Cross-version compressor equality is not promised. Payload/source changes must change exported member identities; releases remain AUDIT_REQUIRED until separately reviewed.


## rc3 normal CLI routing (AUD-03)
The actual `check.py pack PUBLISHING SCRIPT` and `check.py all SCRIPT STORYBOARD PUBLISHING` commands resolve the nearest PROJECT.json from the input-file paths, including invocation from another working directory. A bound adopted profile governs the title/image-spec counts and financial-disclaimer rule; missing or stale binding/file blocks, never falls back. Inputs from different adopted projects or outside the selected project are rejected. An explicit `--client-profile resolved-profile.json` is supported for standalone pack/all. In an adopted project it must equal the bound profile; incompatible overrides block. Standalone without adoption/override retains current channel defaults. This changes planning-text validation, not audiovisual approval or image review requirements.

## Explicit previous-project migration (AUD-06)
No silent legacy default is enabled. To continue a prior unbound rc1-shaped adopted **US/en current-channel** project:
1. Inspect PROJECT.json and CHANNEL_BRIEF.json, preserve original project/media/review files, and compute the SHA-256 of the current PROJECT.json.
2. Run `python run.py project migrate-profile PROJECT_DIR --from-project-sha256 EXACT_HASH --current-channel` (standalone role: `python project_workflow.py migrate-profile ...`). This explicit command selects current channel configuration only, not a guessed other client.
3. The command validates the supported old project/brief shape and exact hash, refuses existing profile references/contracts/files/input declarations, backs up original PROJECT bytes under `.ledger/profile-migration-HASH/PROJECT.before.json`, adds the resolved CHANNEL_PROFILE.json input/binding and commits updated PROJECT.json. A local MIGRATION.json records PREPARED/COMMITTED and changed hashes. It is not an approval or version-authenticity certificate.
4. Continue through existing preflights. Reviews/caches whose actual bindings include the changed PROJECT/source inventory/config become stale under their existing checks. Do not re-stamp them automatically. Review only genuinely affected evidence; audio, timing, source, brief, old receipts and accepted media are not rewritten or regenerated by migration. A media hash that remains unchanged is still an identity fact, not new acceptance.

Missing/stale profiles in normal rc2/rc3 projects cannot use this route; restore the original correct binding or explicitly investigate affected configuration. New rc3 projects carry an explicit binding-contract marker; actual rc2 fixtures retain their original profile input declaration. There is no cryptographic way to distinguish an old project from a manually stripped look-alike; the explicit hash-bound migration is an intentional configuration change, never an automatic inference of age. Other-client policy and non-adopted legacy conversions are outside this narrow migration. Migration is an offline maintenance operation; do not run concurrently with project writers. If interrupted, inspect PREPARED files and the byte-exact backup; no auto-retry/overwrite or silent recovery is performed.

### Consumer map
- init / channel inspect / TTS preparation / AudioFlow: project-bound profile, as documented above.
- check.py pack/all: nearest project from actual inputs; standalone explicit/default path.
- publishing.py: explicit PUBLICATION.json profile metadata binding; no automatic publication grant. Keep it consistent with the adopted project's selected contract.
- migration: explicit old current-channel shape only; no bypass for broken newer bindings.

Frozen tests/fixtures/rc1-channel-continuation and rc2-channel-profile are actual prior initializer outputs with source/file hashes. Never regenerate them with the latest initializer to make compatibility tests pass.
