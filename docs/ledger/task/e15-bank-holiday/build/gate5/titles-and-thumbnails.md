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
