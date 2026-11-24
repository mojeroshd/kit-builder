# Comparison record — packet layout note (Gate 2 preflight binding)

The competitor comparison record of record for this episode is the sealed
`01_COMPARISON.md` in this folder, bound in `episode-state.json` (stage
`comparison`, sealed 2026-11-24, SHA-256
`55bfc47742ecc7a715a9eeb110f65a065edce366e81b7cc538a763c279a48d2d`).
That record carries the full M1 retrieval record and the M2 content
comparison (covered angles, gaps, omissions, competitor errors and our
truthful treatment difference). It is hash-bound and is not edited.

This file exists so the Gate 2 packet preflight finds the comparison
record and its bound transcripts under the packet layout it checks
(`comparison.md` + `transcripts/`). The preserved competitor transcripts
also live under `comparison/`; byte-identical copies are in
`transcripts/`. Their SHA-256 digests, as recorded in the sealed record:

- `transcripts/t1-johnny-harris.txt` — `17e0a1f01c36ef648d0ed93deda3c795eea3141c080d9d0413a96bc3a13e1b01`
- `transcripts/t2-economics-explained.txt` — `a51555b8ca9296187d209f37c16df076c3c111f3ee7ca49eb22d87afbe8b7035`
- `transcripts/t3-how-business-worked.txt` — `355de0c4eb99fa49080b4f22cd52ecee0c70f9a0848a8e3c0b9126fe226bfb53`
