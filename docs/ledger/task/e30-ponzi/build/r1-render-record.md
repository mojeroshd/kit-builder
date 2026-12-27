# E30 Render #1 record (2026-12-27)
- Commit 2a80f0f6, inputs tag e30-r1-inputs-2a80f0f6, inputs sha256 c57d4ca2f191f1b024341dca168d119e51a35d2f36d9289574f8c90d6403939b (asset digest verified live before dispatch; prerelease deleted by workflow cleanup, verified not found).
- Failed plan-only dispatch 52099642260 (zoom core FAIL, no film) preceded framing fixes; film render run 52106327219: plan + 5 render batches success, join failure on final gates only.
- Final film: runtime/e30/render/film-r1/final.mp4, 544.32s, 625,516,668 bytes, sha256 4b510b7f8c4321da5b00372d042e86af70785395ec6ecc27467650a0fbbb0ab4. Frames viewed 5/60/180/300/420/535s (hook, Colosseum, kinetic, Barron, notes, Plaza EndCard).
- Join gate outcomes: determinism FAIL 7/74 (advisory), check_render E30_22 centre-content + E30_11 map registration 45px, final_gates silence=FAIL counter_film=FAIL, loudness/eye/sync/black PASS, unexpected_text_scan INCOMPLETE timeout.
- Proxy halves 480p split 272.16s: part1 sha256 42f6e80b9600c826aa96ac4eebdf7678f2c84a62e8ec7c612492961874f02fae (272.17s), part2 sha256 0a82aae7f96ebb7ccd4d706c1e3d06eeafee4609fd3a1f159005bfe88a3cdc15 (272.16s), runtime/e30/render/proxy-r1/.
- All 7 run artifacts deleted, verified 0 remaining. NO upload. Max-r2: no further render without review/owner approval.
