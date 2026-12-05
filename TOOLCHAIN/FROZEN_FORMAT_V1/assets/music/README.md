# EBB music bed — migrated from the Studio asset bank (2026-12-05)

`EBB-Density-and-Time.mp3` is the channel's music bed ("Density &
Time" by EBB). Until 2026-12-05 its only durable copy lived in the
retired Studio repository's release `studio-channel-asset-bank-v1`;
episode builds read it from an unversioned runtime copy. It now
lives here, in kit-builder, with its provenance record intact.

- Source: GitHub release `studio-channel-asset-bank-v1` of
  `mojeroshd/Studio` (bank target commit
  `620022183f832dfceea97ec5d70abe046f820b7a`).
- sha256 of the migrated bytes:
  `107b34b0728532172f1ea42dcb57aaff12f7e99322183dd6db7c41e001cf9135`
  — verified identical to the release's own `SHA256SUMS` entry and
  to the `asset-bank-manifest.json` record at migration time.
- Provenance (from the manifest, unchanged): "Owner supplied;
  owner-transcribed YouTube Audio Library licence; owner-only
  private workspace." Duration 880.43102 s. The bank's scope line
  stands: owner-only private workspace, no public distribution of
  raw audio.
- `asset-bank-manifest.json`, `SHA256SUMS` and
  `youtube-audio-library-terms.txt` are byte-identical copies of
  the release assets, kept beside the track so the licence and
  provenance travel with the bytes.

The bank's other tracks were not migrated; they remain in the
Studio release archive. Episode builds should read the bed from
this path (or from a runtime copy made from it), never from the
Studio repo.
