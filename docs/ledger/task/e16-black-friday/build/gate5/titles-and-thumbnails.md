# Episode 16 — Black Friday 1869: titles, thumbnail prompts, typeset plan

Runtime prep only (Gate 5 packaging). Three title alternatives, each
paired with its own thumbnail concept, per the channel contract:
three genuinely different angles from the same episode, each title
read together with its thumbnail as one complementary promise.
Banned claims B1–B12 (packet banned-claims.json) bind titles and
thumbnail text too; qualifiers are never dropped. In particular:
no peak above 162½ anywhere (B1); no Grant promise, profit or
betrayal (B2, B3); no Julia payment (B4); 162½ and 133 are the
Gold Room quote, per $100 of coin, never a per-ounce price (B5);
no Friday-morning decision (B6); no profit figure at all (B7).

Angles:
1. The arithmetic — the float the ring had to buy against the one
   supply it could not: $15 million against a $100 million vault.
2. The break — the price's own fifteen minutes: 162½ to 133.
3. The access — the President's brother-in-law, and the letter
   that broke the corner.

---

## Pair 1 — the arithmetic

**Title (★ Recommended):** "Black Friday 1869: $15 Million of Gold Against a $100 Million Vault"

Title 1 of titles.md (Gate 2), the شورا angle ("The Corner and
the Vault") carried in figures: the float (C22) against the
Treasury's supply (C04). The thumbnail text states the same two
figures as the title — the pair is the arithmetic itself.

**Thumbnail concept (Google Flow, Nano Banana 2.1, 16:9, x4):**
the 1869 New York Gold Room in panic — brokers crowding around
the chalkboard, gold coins scattered on a table in the foreground,
gaslight, period-photograph look.

**Typeset plan:** lines "15 MILLION" / "AGAINST 100 MILLION".
Anchor top-center, max_width 1000.

## Pair 2 — the break

**Title:** "Black Friday 1869: 162½ — The Price That Fell to 133 in Fifteen Minutes"

Both figures in their corrected, verified forms (C24, C25): the
peak print and the resting point after the Treasury's word
reached the floor, about fifteen minutes apart. The thumbnail
carries the vault the sale came out of — the one seller who
could break the corner — and repeats the two prints as its text.

**Thumbnail concept (Google Flow, Nano Banana 2.1, 16:9, x4):**
a massive 1869 United States Treasury vault door standing open,
gold bars and coin bags glowing inside, one beam of light across
a dark stone floor.

**Typeset plan:** lines "162½ → 133" / "IN 15 MINUTES". Anchor
top-left, max_width 820.

## Pair 3 — the access

**Title:** "Black Friday 1869: The President's Brother-in-Law and the Letter That Broke the Corner"

Corbin's marriage (C08) and Julia Grant's warning letter (C17):
the ring bought its insurance through the household, and the
household's own letter is what Gould read and answered by
selling in secret. The thumbnail text is the letter's role in
the story — it broke the corner — and nothing stronger.

**Thumbnail concept (Google Flow, Nano Banana 2.1, 16:9, x4):**
two stern 1869 financiers in frock coats facing each other
across a table covered in gold coins and paper contracts,
gaslight, dark wood panelling.

**Typeset plan:** lines "THE LETTER" / "THAT BROKE IT". Anchor
top-center, max_width 470 — narrowed from the first render: in
every financiers frame the two heads fill the top of the picture,
and 470 is the widest block that keeps both faces clear
(verified on the rendered files at full size and at 320×180).

---

## Typeset method (all three pairs — E13/E14/E15 route, standing style)

- Source images: the agent's Google Flow renders (Nano Banana
  2.1, 16:9, x4 per prompt = 12 images); pick the best of each
  four at full size; re-roll free if none fits.
- Text set afterwards, never inside the generated image:
  NotoSansDisplay-Black (/usr/share/fonts/truetype/noto/
  NotoSansDisplay-Black.ttf), white fill with black stroke
  (stroke width = font size // 10), fit from 150 pt down until
  every line fits its max_width, line height 1.04 × size, top
  margin 34 px; anchor follows the picked frame's quiet zone.
- One glyph deviation, recorded: NotoSansDisplay-Black has no
  U+2192 (→). Pair 2's arrow is drawn in DejaVuSans-Bold at the
  same size and stroke, in segments, so the specified text
  "162½ → 133" is exact; the digits stay in the standing font.
- Output: exact 1280×720 JPG, quality 92, one per pair
  (T1.jpg / T2.jpg / T3.jpg), each ≤ 2,000,000 bytes.
- Check the actual files at 320×180 and 160×90 before packaging:
  legibility, no clipping, no overlap with the subject.
- Typeset script: build/gate5/typeset.py (this packet), run after
  the Flow picks land in runtime/e16/package/flow/.

---

## Flow round + picks (2026-12-09)

Flow project "Dec 09 - 18:38" (jungelmangels, Nano Banana 2.1,
16:9, x4; 12 images at 1376×768):
https://flow.google.com/u/1/project/9e937914-0d9e-427a-9d36-49e7627a6c64
Downloaded zip 10,694,908 B; images in runtime/e16/package/flow/.

Picks (one per pair, every image of the four viewed at full size):
- Pair 1: Brokers_crowding_New_York_Gold_c599a5f5.jpg
  (sha256 a5b587ca6b56611e938f4e441b43a9f0e59638781fe71ac98e190bc215ca0ed5)
  → T1.jpg (sha256 1b351efcc56dd9663d22b8bcce0f87bdf9cf70b8d21da6694b321349b1220930, 306,999 B, type 88 pt)
- Pair 2: Treasury_vault_door_opening_945b8d7d.jpg
  (sha256 6825c0f5f068ba250aa0457b4d6b7181f1cb71686ae787f52fe0cab3774d93c0)
  → T2.jpg (sha256 959d98222654e46dbacef467dcc9cee98432dd42daac3ad2fa1c37b28cffbbb5, 312,057 B, type 110 pt)
- Pair 3: Financiers_facing_each_other_ove#U2026_00376f45.jpg
  (sha256 507e34a94ffc59d60b75aa4ba1d752bfa6d24599e647b16337f6412b67b0cb47)
  → T3.jpg (sha256 3fdde548b570fed3a71dfe84c3762f46e3b74274d433c2f3273f0e77867f470e, 254,587 B, type 64 pt)

Rejected / not picked, per set (all viewed at full size):
- Gold Room — Brokers_crowding_around_chalkboard_8f6c37c6.jpg
  REJECTED: the chalkboard carries duplicated price columns
  under a garbled header ("MAK") and a third column cut off
  mid-figure — garbled in-frame text.
- Gold Room — Brokers_crowding_chalkboard_in_1869_e004474d.jpg
  not picked: its board runs the price through the verified
  resting point, chalking 130 below the crossed-out 133; the
  pick's board carries no figure the record contradicts.
- Gold Room — Brokers_crowding_gold_chalkboard_11f4e6da.jpg
  not picked: the board's right column is truncated mid-figure
  at the board's edge amid crossed-out scribbles — the weakest
  board of the four.
- Vault — Treasury_vault_door_with_gold_114564cd.jpg REJECTED:
  garbled pseudo-lettering on the sacks inside the vault
  (misspelled "TREASURY"-like strings, readable at full size).
- Vault — Vault_door_with_gold_bars_b3120b23.jpg REJECTED:
  garbled micro-text on the maker's plate at the door's hub;
  the door also crowds the left half of the frame.
- Vault — Vault_door_with_gold_bars_dbdc89e5.jpg not picked:
  clean, but the pick's straight-on engraved header
  ("UNITED STATES TREASURY / 1869", legible and correct) and
  uncluttered interior read better at thumbnail size.
- Financiers — Financiers_facing_each_other_ove#U2026_1d3e81f9.jpg
  not picked: the men's faces sit highest in this frame; the
  first typeset render on it (max_width 640) put the text block
  across both faces — no legible top block clears them.
- Financiers — Financiers_facing_each_other_ove#U2026_2664cc3d.jpg
  not picked: the stance is calm — upright posture, one hand in
  a pocket — the confrontation the pair promises is not in the
  frame.
- Financiers — Financiers_facing_each_other_ove#U2026_a1a2618a.jpg
  not picked: the faces are the largest and highest of the
  four; no top text block clears them.

All three typeset outputs checked at 1280×720, 320×180 and
160×90: legible, no clipping, no face or subject covered (pair
3's block touches only the top of the hair on both sides; both
faces are clear). Typeset run: build/gate5/typeset.py.
