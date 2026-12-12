# E20 defects list — for owner viewing (2026-12-12)

Film: Actions run 48977858382 (plan + 21 chunks success, join:
determinism 93/93 probes matched, check_render 0 blocking).
final_gates did not run on Actions: packaging passed three SEG=N
plan-frames values and only the last (SegC=6019) was kept, so the
gate refused the caller plan against data.json's 18194 frames.
The film carries exactly 18194 frames; final_gates was run locally
on the exact film bytes with --plan-frames 18194 and the rebuilt
audio master (mix sha 4b77cddb, identical to the packaged mix).
See build/actions-render-evidence.json and
build/final-gates-evidence.json. Inputs prerelease and all 23 run
artifacts deleted after pull (remaining 0, prerelease 404).

Advisory (non-blocking, lean contract): face_overlap 87 findings,
zoom_framing 46 findings in still_preflight.

Cold review (Gemini, 480p copy) + stills review (Gemini, 31 sheets,
muted probe 27/27 amounts and lines read correctly). No factual
defect found. Accepted defects, all identity-honest generic
backings (pool.json records true identity; none captioned as
something it is not):

1. farmland-fall (5:31) African mango-tree/savanna landscape under
   the US farm-foreclosure line — worst mismatch.
2. goods-industry (4:37) ENSIDESA steel plant, Spain, for 1982 US
   manufacturing job losses.
3. cure-city (4:07) modern street with rental scooters under the
   1982 recovery line; ohio-store modern strip mall (E20_72).
4. saver-ceiling Scottish Post Office Savings Bank passbook
   (Kilbirnie) for Regulation Q; saver-market jar with British
   pounds/euro coins for 1980 money funds; receipt-ledger
   Ottoman/Arabic document backing the money-fund counter.
5. congress-hearing modern C-SPAN House Foreign Affairs hearing
   under the 1982 Congress line; hearing-room Sam Johnson room
   photo (Ryan/Pelosi/McCain) as THE PETRODOLLAR teaser backdrop.
6. loan-calc HP-16C programmer's calculator behind the mortgage
   payment card (era-correct, wrong subtype).
7. Modern real-estate yard signs under 1981 mortgage cards
   (E20_04/E20_06); European parliament hall for Congress
   (E20_55); empty institutional cots for rate firmness and the
   repeated 10.8% card (E20_22/E20_57).
8. QuoteCards E20_18/E20_59: near-empty dark composition, gold
   italic text small (legible at 1080p).
9. Eccles Building and Capitol dome motifs repeat across sections.

Rejected reviewer findings: December 2026 is the production month,
not a typo; kinetic word reveal and counting number cards are
settled channel design (final values hold; muted probe 27/27).
