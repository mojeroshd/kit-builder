# Gate 1 verification addendum 2 — Series A chart price points (2026-12-02)

The chart-lab claim gate (AnimatedLineChart candidate, E13 Gate 4
chart track) failed Series A on exactly three points that the
claim ledger had no rows for — they existed only in
research-brief §6 marked *partially verified* from secondary
tabulations. All three are now verified against the statutes
themselves and recorded as rows C50–C52 in
`claim-ledger-supplement.csv`. The sealed `claim-ledger.csv`
is byte-unchanged — its SHA-256 is bound by the text_lock
record's evidence, so post-lock rows must live in a supplement,
never in the sealed file (the first draft of this addendum
appended them in place; the text_lock check failed on the hash
mismatch and the file was restored before anything was
committed — the supplement is the corrected route).

1. **1792 — $19.39** (C50). Coinage Act of 1792 §9 (1 Stat. 246):
   the eagle is "of the value of ten dollars or units, and to
   contain two hundred and forty-seven grains and four eighths
   of a grain of pure … gold" — so one dollar = 24.75 grains of
   pure gold, and a fine troy ounce (480 grains) = 480 ÷ 24.75 =
   **$19.39**. Statute text read in the Statutes at Large
   (Wikisource vol. 1, ch. XVI) and the FRASER coinage-laws
   volume. The brief's warning stands: the National Mining
   Association table misstates this as $19.75 — not used.
2. **1971 — $38.00** (C51). The Smithsonian devaluation was
   agreed December 18, 1971; Congress enacted it in the Par
   Value Modification Act, Pub. L. 92-268 (March 31, 1972),
   86 Stat. 116: the par value of the dollar = "one
   thirty-eighth of a fine troy ounce of gold" = **$38.00** an
   ounce. The chart's 1971 x-position marks the decision year;
   the ledger row carries both dates so the label can be checked
   against them.
3. **1973 — $42.22** (C52). The second devaluation was put into
   effect in February 1973 and enacted by Pub. L. 93-110
   (approved September 21, 1973), 87 Stat. 352: par value =
   "forty-two and two-ninths dollars per fine troy ounce of
   gold" = **$42.22**. Statute text read at govinfo
   (STATUTE-87-Pg352-2); Chairman Burns's February 27, 1973
   statement (FRASER) confirms the move "from $38.00 to $42.22
   per ounce."

Series A is now fully claim-covered: 1792 (C50), 1837 $20.67
(C14), Jan 31 1934 $35.00 (C28), 1971 $38.00 (C51), 1973 $42.22
(C52). Series B was already fully covered by C47.
