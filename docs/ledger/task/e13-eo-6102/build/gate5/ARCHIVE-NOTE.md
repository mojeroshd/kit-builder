# E13 Gate 5 — evidence archive note (2026-12-04)

Post-audit cleanup chain (item 1). This packet's `build/gate5/` was
already archived with the stage record at Gate 5 (run records, check
render outcomes for both renders, coordinator rulings, adjudications,
QC reports, upload record, frames). Verification against the runtime
tree (`runtime/e13/full-render/` and `runtime/e13/full-render-fix1/`)
found the packet's copies byte-identical to the runtime originals
(e.g. `check_render-outcomes-fix1.json` sha256 f3da9be70bd7c891…,
`run-record-fix1.json` sha256 fc14dabb0edf72eb…).

The only Gate 5 evidence that existed solely in the runtime tree is
archived here now, copied byte-for-byte from
`runtime/e13/full-render-fix1/`:

- `final-gates-local.log` — sha256 1ad0f3b6ab7a30156d9be5686fbfdbc825b7e72c1dbcbfdd600e567f0ddbf6f5
- `final-gates-local2.log` — sha256 99fda8c91bedbae288397419da9fb74506c5bf33c41be2e9c251041fd75d40e2

These are the local final_gates runs over the accepted fix-1 film
(sha256 33acd28aaf797cb8348d1fb98b9216cd7db88141a8797b6c6be3e4fbf86c8caf,
named inside the second log). Deliberately NOT archived: the films
themselves and the transfer slices/logs (`parts/`, `slices/`,
`pull-*.log` — the pull scripts and the film hashes are already in
this packet).
