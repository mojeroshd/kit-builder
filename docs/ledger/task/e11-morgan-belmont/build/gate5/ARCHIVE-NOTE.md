# E11 Gate 5 — evidence archive note (2026-12-04)

Retroactive archival under the post-audit cleanup chain (item 1). Until
today the E11 packet carried only `gate5-owner-ruling.md` and
`publication-record.md`; the Gate 5 (full render) working evidence
lived only in the runtime tree at `runtime/e11/full-render/`. It is
archived here, copied byte-for-byte from that directory:

- `check_render-outcomes.json` — sha256 ad7978fd68a14e8b118d2cafdf216df8c3846006a87baec88f8e339e0ba036f3
- `run-record.json` — sha256 7847fce66eb15c524ef81e932d0d1dacf89ec1561d0c6e84447222ff85b63431
- `segments.json`, `gates-adjudication.md` (the check_render +
  final_gates adjudication), `shora-gate5-prompt.md` and `shora-gate5/`
  (the council record and replies, incl. the prompt PDF)
- `driver.sh`, `push.sh`, `pull_loop.sh` — the box render drivers
- `flash_scan.py`, `flash-scan-film.log`, `scan-windows.log`, `scan510/`
  — the flash-leg scan evidence
- `final-check/` — the 179-file final-check set (per-shot a/b frames,
  contact-sheet indexes, `final-check.md`)
- `probe-*.jpg` — the four probe frames named in the gate record
- `postmortem-attempt1.md`, `postmortem-attempt2-hang.md`

Deliberately NOT archived: `final.mp4` (611,022,892 B — the published
film; its sha256 1618b198e2c1cc29e2a86c2e534c9398d0e10e3bed8a9724d84992b7bb175e6f
is recorded in `publication-record.md` and `gate5-owner-ruling.md`),
`toolchain.tgz` (the toolchain snapshot, reproducible from the repo),
and `parts/` (transfer slices of the film pull). Nothing else in the
runtime directory was Gate 5 evidence; the rest is Gate 1–4 material.
