# Episode 15 — The Bank Holiday, 1933: titles, thumbnail prompts, typeset plan

Runtime prep only (Gate 5 packaging). Three title alternatives, each
paired with its own thumbnail concept, per the channel contract:
three genuinely different angles from the same episode, each title
read together with its thumbnail as one complementary promise.
Banned claims B1–B9 (packet banned-claims.json) bind titles and
thumbnail text too; qualifiers are never dropped. In particular:
the nearly-4,000 figure is the examination's count of banks that
never reopened or reopened only after reorganisation — never
"banks failed in the bank holiday" (B1); the House took no roll
call (B2); the fireside-chat audience figure appears nowhere
(B9 — estimate only, never a counted audience).

Angles:
1. The ledger — the Treasury's own count: 12,737 reopened.
2. The mechanism — the examination and its pass mark, the license.
3. The moment — the Act passed in 38 minutes from a single copy.

---

## Pair 1 — the ledger

**Title (★ Recommended):** "The Bank Holiday of 1933: 12,737 Banks Allowed to Reopen"

The episode's key figure, read in full once in the narration
(claim C22): by the end of March 1933, 5,387 member banks and
7,350 non-member state banks had reopened — 12,737 in all
(contemporary Treasury figures). The title asserts reopening
under license, nothing more; the thumbnail carries the
denominator — the more than 18,000 banks the examination read
(C28) — so the pair states the whole fraction.

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**

"YouTube Thumbnail, 16:9. A United States Treasury examination room in March 1933 in period photographic style: a long table buried under stacked bank ledgers and paper files, examiners in 1930s suits and eyeshades working through the books under hanging lamps, tall windows with blinds, somber documentary mood, dark quiet space across the top third of the frame for headline text. No readable text or lettering anywhere in the image, no modern objects, sepia-and-charcoal palette."

**Typeset plan:** lines "18,000" / "EXAMINED" — the examination's
denominator (C28: more than 18,000 banks; the card keeps the
spoken form's floor, never a false precision). Anchor top-center
(follows the picked frame's quiet zone), max_width 1000.

## Pair 2 — the mechanism

**Title:** "No License, No Opening: The 1933 Bank Examination"

The narration's own rule, stated twice in the episode: a bank no
longer needed an order to close; it needed permission to open.
The thumbnail text is the narration's next sentence — the license
was the pass mark — so the pair reads as one statement: the rule,
then what satisfied it.

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**

"YouTube Thumbnail, 16:9. A Treasury clerk in 1933 dress handing an official license document across a marble counter to a waiting banker, in period photographic style: the document held between them in the foreground, a closed bank door visible behind, shallow depth of field, dark quiet space across the top of the frame for headline text. Period clothing, furniture and paper only, no readable text or lettering on the document or anywhere else in the image, no modern objects, sepia-and-charcoal palette."

**Typeset plan:** lines "THE LICENSE" / "WAS THE PASS MARK".
Anchor top-left, max_width 800.

## Pair 3 — the moment

**Title:** "38 Minutes, One Copy: How Congress Passed the Emergency Banking Act"

Claim C15, exactly as verified: a single copy of the bill existed
in the chamber and was read aloud; after thirty-eight minutes of
debate the House passed it by acclamation, a voice vote, by
members who had never seen its text. The thumbnail text states
the two halves of that fact — read aloud, never seen — and
nothing stronger.

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**

"YouTube Thumbnail, 16:9. The chamber of the U.S. House of Representatives in March 1933 in period photographic style: a lone clerk standing at a rostrum reading a single document aloud to rows of seated congressmen in 1930s suits, high windows and hanging lights, grave stillness, dark quiet space across the top of the frame for headline text. No readable text or lettering anywhere in the image, no modern objects, sepia-and-charcoal palette."

**Typeset plan:** lines "READ ALOUD" / "NEVER SEEN". Anchor
top-right, max_width 700.

---

## Typeset method (all three pairs — E13/E14 route, standing style)

- Source images: the agent's Google Flow renders (Nano Banana 2.1,
  16:9, x4 per prompt = 12 images); pick the best of each four at
  full size; re-roll free if none fits.
- Text set afterwards, never inside the generated image:
  NotoSansDisplay-Black (/usr/share/fonts/truetype/noto/
  NotoSansDisplay-Black.ttf), white fill with black stroke
  (stroke width = font size // 10), fit from 150 pt down until
  every line fits its max_width, line height 1.04 × size, top
  margin 34 px; anchor follows the picked frame's quiet zone
  (anchors above are the plan, confirmed per pick as on E13/E14).
- Output: exact 1280×720 JPG, quality 92, one per pair
  (T1.jpg / T2.jpg / T3.jpg), each ≤ 2,000,000 bytes.
- Check the actual files at 320×180 and 160×90 before packaging:
  legibility, no clipping, no overlap with the subject.
- Typeset script: build/gate5/typeset.py (this packet), run after
  the Flow picks land in runtime/e15/package/flow/.

---

## Flow round + picks (coordinator, 2026-12-07)

Flow project "Dec 07 - 14:38" (jungelmangels, Nano Banana 2.1, 16:9,
x4; 12 images at 1376x768; generation cost 0 credits, balance 1,050
resetting Dec 15): https://flow.google.com/project/893beadf-9474-477f-8874-c0e301452b3e

Picks (one per pair, viewed at full size by the coordinator):
- Pair 1: Examiners_reviewing_bank_ledgers_07aae744.jpg
  (sha256 ac522ddc314d447285e62672235b6de216ec80de2a69dd50000574c1973893c9)
  → T1.jpg (sha256 ee0d03f740da18fdbc118e0ffd5728d3a259d8780ead45663996db5e67eb9f1c, 274,655 B, type 150 pt)
- Pair 2: Clerk_handing_document_to_banker_34080432.jpg
  (sha256 23ec5015c5feb5beeb0474ae48d617563fdb8a839e15b08edd8f916e520bd7d5)
  → T2.jpg (sha256 c96af323176e5fbd34796b308b02fc63dd6122a4c8686a2756861b71b21cf1f7, 223,742 B, type 78 pt)
- Pair 3: Clerk_reading_document_in_Congress_5b6cee4d.jpg
  (sha256 5147c252593071348166722aa7c1c2032c3253eda495a60b573b883905e8e0b1)
  → T3.jpg (sha256 fef9d4ece4a8525433b8e8ee06e6042e460981f87b6d0ed67edaf8fb478fc51d, 268,920 B, type 110 pt)

Rejected on viewing: Treasury_examiners_reviewing_ban_a8c7140a.jpg —
the eyeshades render as black blindfolds across the examiners' eyes.
All three typeset outputs checked at 1280x720 and 320x180: legible,
no clipping, no subject covered. Typeset run: typeset.py with the
three picks as argv (the packet's own route).
