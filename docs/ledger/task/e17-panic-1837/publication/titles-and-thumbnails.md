# Episode 17 — The Panic of 1837: titles, thumbnail prompts, typeset plan

Runtime prep only (Gate 5 packaging). Three title alternatives, each
paired with its own thumbnail concept, per the channel contract:
three genuinely different angles from the same episode, each title
read together with its thumbnail as one complementary promise.
Banned claims B1–B12 (packet banned-claims.json) bind titles and
thumbnail text too; qualifiers are never dropped. In particular:
no single cause crowned for the panic (B1); the certified figure
is labelled certified and never stated as delivered (B2); Van
Buren is shown acting (B3); suspension is never called closure
(B4); no unemployment figure (B5); no cotton price (B6); no date
presented as the panic's start (B7); no quotation (B8); no motive
assigned to the Bank of England (B9); no wildcats (B10); no
repudiation count (B11); no depression span claimed (B12).

Angles:
1. The certified figure — the exact surplus on paper, and the
   banks that could not carry it: $37,468,859.97 (C09).
2. The vault clock — New York's coin draining on the
   distribution's schedule: $7.2M → $1.5M (C15).
3. The divorce — Van Buren's answer: the government keeps its
   own money, no banks at all (C26–C29).

---

## Pair 1 — the certified figure

**Title (★ Recommended):** "The Panic of 1837: $37,468,859.97 — The Certified Surplus the Banks Could Not Carry"

Title 1 of titles.md (Gate 2), the شورا angle ("The Surplus")
carried in the main story number itself, labelled with its exact
status: certified (C09). "Could not carry" is the Ledger's
arithmetic — the system moved about $28.1M of it and stopped
(C10, C11) — not a claim that the surplus caused the panic (B1).
The thumbnail text states the figure with its qualifier —
certified on paper — never as what the states received (B2).

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**
"YouTube Thumbnail, 16:9 — an 1837 United States Treasury office at night: an enormous bound ledger and a tall blank paper certificate on a clerk's desk, surrounded by towers of gold coins that dwarf the desk, dramatic candlelight, deep shadows, period-photograph look, dark background with clear quiet space at the top for a title. No text, no letters, no numbers anywhere in the image."

**Typeset plan:** lines "$37,468,859.97" / "CERTIFIED ON PAPER".
Anchor top-center, max_width 1100.

## Pair 2 — the vault clock

**Title:** "The Panic of 1837: $7.2 Million to $1.5 Million — The Drain on New York's Vault"

Both endpoints are the claim's own figures (C15, Rousseau): New
York's deposit banks' specie, September 1, 1836 to May 1, 1837.
The title asserts a drain, which is the record, and no single
cause for it (B1). The thumbnail carries the vault the coin
drained out of, and repeats the two endpoints as its text.

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**
"YouTube Thumbnail, 16:9 — inside a massive 1836 New York bank vault: shelves on the left stacked high with gold coins running down to a nearly empty shelf and bare stone floor on the right, one shaft of cold light falling across the emptiness, period-photograph look, dark, clear quiet space at the top for a title. No text, no letters, no numbers anywhere in the image."

**Typeset plan:** lines "$7.2 MILLION" / "TO $1.5 MILLION".
Anchor top-left, max_width 900.

## Pair 3 — the divorce

**Title:** "The Panic of 1837: The President Who Answered a Banking Collapse by Divorcing the Government From Banks"

Act 2 as the hook: Van Buren's answer — the extra session, the
withheld instalment, and the Independent Treasury proposal of
September 4, 1837 (C26–C29). Asserts the response the record
shows; the opposite of the banned inaction story (B3). The
thumbnail text is the divorce in one line — the government keeps
its own money — and nothing stronger.

**Thumbnail prompt (Google Flow, Nano Banana 2.1, 16:9, x4):**
"YouTube Thumbnail, 16:9 — a stern 1837 American president with side whiskers in a black frock coat, seated at a desk and turning his back on a group of pleading bankers in top hats while a heavy iron Treasury vault door closes between them, gaslight, dark wood panelling, period-photograph look, clear quiet space at the top for a title. No text, no letters, no numbers anywhere in the image."

**Typeset plan:** lines "THE GOVERNMENT" / "KEEPS ITS OWN MONEY".
Anchor top-center, max_width 900.

---

## Typeset method (all three pairs — E13/E14/E15/E16 route, standing style)

- Source images: the agent's Google Flow renders (Nano Banana
  2.1, 16:9, x4 per prompt = 12 images); pick the best of each
  four at full size; re-roll free if none fits.
- Text set afterwards, never inside the generated image:
  NotoSansDisplay-Black (/usr/share/fonts/truetype/noto/
  NotoSansDisplay-Black.ttf), white fill with black stroke
  (stroke width = font size // 10), fit from 150 pt down until
  every line fits its max_width, line height 1.04 × size, top
  margin 34 px; anchor follows the picked frame's quiet zone.
- Output: exact 1280×720 JPG, quality 92, one per pair
  (T1.jpg / T2.jpg / T3.jpg), each ≤ 2,000,000 bytes.
- Check the actual files at 320×180 and 160×90 before packaging:
  legibility, no clipping, no overlap with the subject.

---

## Flow round + picks

DONE 2026-12-10 — the three prompts were entered back-to-back
in one Flow project (jungelmangels, Nano Banana 2.1, 16:9, x4 =
12 images, 1376×768 JPGs). All 12 viewed at full size; typeset
by the standing method (runtime typeset.py, the E16 script form:
NotoSansDisplay-Black, white/black stroke size//10, fit from
150 pt, line height 1.04×, top margin 34, side margin 36, exact
1280×720 JPG q92). Finished files viewed at 1280×720, 320×180
and 160×90: text crisp, fully inside the frame, over the quiet
top band, legible at both small sizes. Outputs live in the
runtime layer (~/workspace/studio-work/runtime/e17/thumbnails/).

**Pair 1 — winner: Treasury_office_at_night_4efd18b0.jpg.**
The bound ledger and the tall blank certificate stand centred
on the desk exactly as prompted, candlelit coin towers flank
both sides, and the dark vaulted ceiling gives the quietest
top-centre band of the four. Typeset 108 pt, max_width 1100.
T1.jpg — 250,101 bytes, sha256
11806b4eddc23d20fdbda8aca793976083b1deee28f2f05c288ee730df7b1e2c.
Rejected: 220fb37e (strong, but busier — chests and coin sacks
crowd the foreground); ba3e2450 (grand hall, but the top is
brighter and busier, and its certificate carries a decorative
border and red wax seal — ornament, no letters, but the busier
top loses); 2f0b7d9d (moody and close, but the coin towers rise
into the top-right where line 1 ends).

**Pair 2 — winner: Gold_coins_in_bank_vault_7807ca86.jpg.**
The prompt's exact composition: shelves stacked with coin on
the left draining to bare shelves and stone floor on the right,
one shaft of cold light across the emptiness, and a near-black
quiet band across the whole top for the top-left text. Typeset
108 pt, max_width 900. T2.jpg — 262,310 bytes, sha256
e1bd1d6dfafa78b358791f4adc9731c6539375635d8b1d0a7b671bad71d56bb2.
Rejected: b4f7efc5 (good full-to-empty recession, but the top
shelf's coins and sacks start higher, crowding the text band);
92201826 (sacks and a chest sit on the top shelf at the
top-left corner, under the anchor); af352d2b (the left shelves
are nearly empty too — the full-to-empty contrast, the whole
point of the pair, is lost).

**Pair 3 — winner:
President_closing_vault_on_bankers_fe55b99a.jpg.** The
president sits at his desk pointedly writing while the iron
vault door closes between him and the pleading top-hatted
bankers; the dark wood panelling runs uniformly across the top
for the top-centre text. Typeset 78 pt, max_width 900 (the
second line sets the size). T3.jpg — 238,663 bytes, sha256
ef6857e66a072ef2e444b0e1f6939d4aa32a32db64ea1bf4f63efda1625b8585.
Rejected: 11fb5cec (a close second — the most Van Buren-like
president — but the frame is calmer and the door's gear wheels
read busier at small size); 110f03d2 (president at the right,
bankers at the left; a lighter ceiling strip crosses the top
band); b083b707 (defect: the vault door is a round,
gear-covered, steampunk-style door — an anachronistic look —
and the president watches the door instead of turning away).

Defects noted across the round: no generated text, letters or
numbers in any of the 12 (desk papers carry only illegible
period scribble). In the winning pair-3 frame one background
banker's face, half-hidden behind the front banker's hat at
the door edge, is slightly distorted — crowd detail at
thumbnail scale, not a subject. No re-roll was needed.
