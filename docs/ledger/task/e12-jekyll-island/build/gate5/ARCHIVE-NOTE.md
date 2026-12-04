# E12 Gate 5 — evidence archive note (2026-12-04)

Retroactive archival under the post-audit cleanup chain (item 1). The
E12 packet already carried its Gate 5 adjudication set in `gate5/`
(`check_render-outcomes.json`, `full-adjudication*.md`,
`shora-full-*.md`, `smoke-adjudication.md`, `upload-record.json`) —
verified against the runtime tree: the packet's
`check_render-outcomes.json` is byte-identical to
`runtime/e12/full-render/check_render-outcomes.json` (sha256
aff29d07f77a118697d4863af5290cecc58175ee2198425b9110709a77598d23), and
the packet's `manifest.json` is byte-identical to the render manifest
(sha256 09e84b379eddf86b…). The pieces that existed only in the runtime
tree are archived here, copied byte-for-byte from
`runtime/e12/full-render/`:

- `run-record.json` — sha256 0aa4303c6074a52a246a115893f066e46354f32ee3f38c099f5446c3002bcd9a
- `gemini-qc-report.json`, `gemini-qc-report-2.json`,
  `gemini-qc-report-3.json`, `gemini-qc-report-4.json`,
  `gemini-qc-retry3.log` — the P5 machine-QC attempts behind waiver W6
- `driver-full.sh`, `driver-smoke.sh`, `push.sh`, `pull_film.sh` —
  the box render drivers

Recorded plainly: the local final_gates run for E12 produced NO
output — `runtime/e12/full-render/final_gates-local.log` is 0 bytes —
so there is no local final_gates log to archive; the final_gates
verdict for E12 is recorded inside `gate5/full-adjudication.md`,
already in this packet. Deliberately NOT archived: `final.mp4`
(606,701,030 B — the published film, sha256
aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2, in
`publication-record.md`), `inputs.zip`, `mix.wav`, `toolchain.tgz`,
`parts/` and `tmp/` (transfer scratch).
