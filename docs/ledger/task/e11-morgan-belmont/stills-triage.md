# E11 stills cold review — consolidated triage

Stage: scene_sample (D14). Episode: E11 — The Morgan-Belmont Gold
Syndicate (1895). Dates: 2026-11-29.

## Routes and packs

- Round 1 (pre-fix pack): Duck.ai (Opus 5.5, Pro) on sampled sheets
  00, 03, 04, 07, 08, 11, 22, 24; Gemini web (standard mode) on all
  26 sheets in four batches. Raw replies and per-route triage are
  held in the episode runtime cold-review directory
  (duck-a.md, duck-b.md, gemini-b1..b4.md with triage files).
- Fix batch: seven accepted defects fixed (below); the pack was
  rebuilt — pack_sha256
  c2db9f54b62d16aaeabfa87921d44a6f415b0786a960418e90bdc93eb33e55fa.
- Confirmation round (rebuilt pack): Gemini web (standard mode) on
  the seven sheets containing the changed shots (01, 03, 05, 07,
  11, 14, 19), same verbatim prompt, muted-probe questions for the
  two changed number cards. Zero accepted defects; all seven fixes
  confirmed. (gemini-confirm.md, gemini-confirm-triage.md in the
  runtime cold-review directory.)

## Verdict lines (structured triage)

ACCEPTED: 7 defects (E11_23, E11_11, E11_36, E11_04, E11_18,
E11_59, E11_43) — all fixed and re-verified in the confirmation
round; zero ACCEPTED defects remain open.
REJECTED: every other finding, by the classes below (contact-sheet
scale, mid-count transients, mid-reveal fragments, settled design,
reviewer misreads disproven on the frames).

## Muted probe — 18 of 18 MATCH

Q-E11_11 $100,000,000 · Q-E11_20 reserve chart $100M → $64.9M,
JUL 1 1894 · Q-E11_21 $58.6M / $58.5M, FIRST · 1894 / SECOND · 1894 ·
Q-E11_22 $31,900,000 · Q-E11_23 $45,100,000 · Q-E11_37 $41,340,181 ·
Q-E11_41 3.5 M OZ · Q-E11_45 $62,315,400 · Q-E11_46 $65,116,244
(cents in the label) · Q-E11_48 $107,571,230 · Q-E11_50 $31,157,700 ·
Q-E11_52 $1,534,516 (cents in the label) · Q-E11_53 $545,259.75 ·
Q-E11_56 $4,830,000 · Q-E11_57 chart 104.49 → 112.25 · Q-E11_58
$2,492,616 · Q-E11_61 $16,127,000 · Q-E11_68 $100,000,000.
Amounts were read by the reviewers; where a reviewer declined at
contact-sheet scale (Q-E11_20, Q-E11_21, and the two confirmation
labels), the coordinator verified the reading on the full-resolution
stills. The cents "mismatch" raised in round 1 is by design: the
frozen 12-character value limit puts the cents in the card's label.

## Accepted defects (7) — all fixed and re-verified

1. E11_23 — the Treasury photograph repeated an earlier shot's
   image. Fixed: new backing (LOC stereograph crop of the Treasury
   Building, a different photograph).
2. E11_11 — the gold table's crop cut its title and right column
   mid-number. Fixed: wider crop with the full table, plus a gentle
   camera (1.0 → 1.03) so the camera no longer eats the edges.
3. E11_36 — over-zoom cut the passage's lines at the left edge.
   Fixed: wider crop + gentle camera.
4. E11_04 — the statement's focal point landed on a blank band of
   the book's contents page. Fixed: focal moved onto the
   handwriting.
5. E11_18 — the redemption table's last column was cut mid-number.
   Fixed: crop reframed to the frame's own aspect + near-static
   camera; every figure now complete.
6. E11_59 — the backing page was about Bering Sea fisheries (fur
   seals) under a line about the bond contract. Fixed: backing
   swapped to the Treasury report page that prints the contract
   passage itself. (Root cause recorded: pool descriptions are now
   written only from the viewed page.)
7. E11_43 — the contract crop cut the signature block. Fixed:
   wider crop + push-in; the complete signature block is legible in
   the opening frame. Known minor, accepted: at the landing zoom
   the two "on behalf of" lines lose their final word at the right
   edge (the page's text runs to 0.925 of its width and the frozen
   landing is centred at ≥1.5 zoom; no wider source exists).

## Rejected findings (with evidence, by class)

- Contact-sheet scale: card labels, captions and nameplates called
  unreadable — legible at full resolution (coordinator-verified on
  the 1080p stills, several by direct measurement of the frames).
- Mid-count transients: counters photographed mid-sweep read as
  "wrong figures" (E11_22, E11_23); the final values match the
  narration exactly and hold per D6.
- Mid-reveal fragments: statements photographed mid-reveal read as
  clumsy line breaks or orphan words; the word-by-word reveal is
  the settled design (one recorded minor with no clean fix:
  E11_25's orphan "coming back.").
- Settled design: per-line statement plates, the QuoteCard plate
  echoing the handwritten "Closed.", document passages carried as
  framed page regions (no derived highlight band — the frozen
  measurer cannot ground one on these letterpress scans; recorded
  in the shotlist), four document shots in a row in The Rules.
- Reviewer misreads disproven on the frames: E11_06's building is
  the Wall Street photograph, not the Treasury photo; E11_23's
  backing differs from E11_22's; E11_29's portrait damage is the
  photograph's own emulsion; E11_69's "faces" are the poster's
  printed illustrations (one depiction adjudication on record).

## Coordinator's own checklist (on the delivered stills)

No black/empty stretch; no cut-off or colliding text; counters
count and hold; no repeated image (the one repeat found was fixed);
every printed word on a backing agrees with its spoken line,
including the on-screen credits; documents never start unreadably
small. Face layer: PASS (1 depiction adjudication, E11_69).
