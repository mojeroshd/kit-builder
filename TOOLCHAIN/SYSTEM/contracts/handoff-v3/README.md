# Handoff v3 contract

## Exact package

A ZIP contains exactly these seven case-sensitive members, each once, and no directory entries or other members:

- `manifest.json`
- `script/locked-script.md`
- `audio/narration.wav`
- `timing/timing.json`
- `timing/shots.json`
- `directing_inputs.json`
- `GAPS.json`

No plate catalogue or asset list is permitted. Studio sources, clears and verifies assets and owns `ASSETS.json`. Rendering and publication are not approved by this handoff. Producer-side Text Lock, owner listening, claim mapping and timing seal gates remain the producer's responsibility and are not duplicated in the package.

## Data and integrity

The installed v3 schemas define the complete closed objects. `manifest.json` identifies schema `timeledger.studio-handoff.v3` and integer version 3. Its `files` holds the exact six non-manifest names with byte size and SHA-256 of actual uncompressed bytes. `bindings` names the SHA-256 of the script, master, timing, shots and directing sidecar. The sidecar binds the first four and uses `timeledger.directing-inputs.v2`: its version is independent of the handoff version and it contains intent only. Each ordered sidecar shot exactly matches shot ID, narration and visual_intent in `timing/shots.json`. IDs are unique; intent is nonempty and not `none`.

`timing/timing.json` specifies fps and ordered shot frame spans. Spans and shot frames agree, are contiguous, and start at frame zero. The WAV must be uncompressed PCM, and its duration matches the final frame within one frame. `script/locked-script.md` is nonempty UTF-8. `GAPS.json` lists gaps honestly; the manifest repeats the same gaps. Status is `EXPORTED_WITH_GAPS` if gaps exist, otherwise `EXPORTED`. Manifest expected counts must match the independently counted ZIP members, shots and gaps; they are an internal check, not a consumer trust source.

Reject duplicate, unsafe, symlinked, encrypted or extra entries, oversized members, invalid or duplicate-key JSON, schema/closed-object violations, malformed hashes, mismatched sizes, bindings or counts, sidecar disagreement, missing or `none` intent, and invalid timing. Dispatch only by the exact manifest schema and version; unknown combinations fail without fallback.

## Consumer interface

Each release's `HANDOFF_SPEC.md` Consumer verification section supplies the following three lines exactly once, substituting independent release expectations and pinned paths. The verifier emits one JSON object including `status`, `files`, `shots`, `gap_count`, `directing_inputs.status` and `zip_sha256`:

```python
assert (result['status'], result['files'], result['shots'], result['gap_count']) == ('<STATUS>', <int>, <int>, <int>)
assert result['directing_inputs']['status'] == '<STATUS>'
```

```sh
python3 -B <clone>/<path>.py verify <package>
```
