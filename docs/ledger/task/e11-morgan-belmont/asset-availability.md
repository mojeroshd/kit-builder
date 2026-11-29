# Episode 11 — Pre-Text-Lock asset availability (Gate 2)

Checked 2026-11-29, per RUNBOOK "Pre-Text-Lock asset availability":
the Studio tool (`scripts/asset_availability.py`, Studio checkout)
ran first on a 12-shot draft (`asset-availability-draft.json` in
this packet); every NOT_FOUND and every narration-implied asset was
then verified directly against its archive link. Per the RUNBOOK
rule, a direct verification of source URL, span, resolution and
licence resolves a tool NOT_FOUND. Raw tool output:
`/tmp/e11-availability-raw.json` (this session).

**Result: every visual the narration implies is available. No asset
failed outright; no substitution was made or needed.** Three items
carry flags (F1–F3) that Studio must honour at Gate 4.

| # | Asset (narration use) | Source | Status |
| --- | --- | --- | --- |
| 1 | Syndicate books — gold account + account-closed page (The Exhibit, The Ledger) | Morgan Library ARC 108 scan, **held locally**: `runtime/e11/morgan-syndicate-books-vol1-ARC108.pdf`, 123,017,308 bytes, sha256 `353dd584…b62a` — matches source-map S8 exactly | AVAILABLE (local). See F1 |
| 2 | Contract text, House Report 53-1824 (The Break) | GovInfo PDF (brief §6 link): HTTP 206 on range GET; local copy `runtime/e11/sources/housereport-53-1824.pdf` (3,849,206 B) | AVAILABLE |
| 3 | Treasury Annual Report 1895 tables (reserve figures) | FRASER `AR_TREASURY_1895.pdf`: HTTP 200; local copy (33,463,532 B). AR 1896 also held locally | AVAILABLE |
| 4 | Stone House speech, Cong. Record Aug 23 1893 (The Warning) | FRASER `mq53c_v5hr_0067.pdf`: HTTP 200; local copy `stone-speech-1893.pdf` (823,535 B) | AVAILABLE |
| 5 | New-York Tribune, February 9, 1895, page 1 (The Break) | LOC resource `sn83030214/1895-02-09/ed-1`: item JSON 200; page-1 JP2 at tile.loc.gov storage-services: HTTP 206 `image/jp2`; IIIF JPG derivatives listed in the same record | AVAILABLE (via JP2/IIIF). See F2 |
| 6 | Grover Cleveland portrait (The Rules / The Machine) | LOC item 14458474: JSON 200, rights "No known restrictions on publication", image files HTTP 206. Studio tool also returned a Commons candidate (LOC cph.3a53297, dated 1892-08-09) | AVAILABLE |
| 7 | J. P. Morgan photograph (The Exhibit / The Break) | LOC item 2004676426: JSON 200, rights "No known restrictions", images HTTP 206. Studio tool candidate dated 1901 (LCCN2002706140) | AVAILABLE |
| 8 | August Belmont Jr. portrait (The Break) | **Primary:** Pach Brothers portrait, Wikimedia Commons — original 2510×3226, GET HTTP 206; public domain per Commons record (Studio tool concurs: AVAILABLE, PD). **Backup:** LOC Bain item 2014698211 (LC-DIG-ggbain-18174), service JPG HTTP 206, "No known restrictions" | AVAILABLE (two sources). See F3 |
| 9 | John G. Carlisle portrait (The Break) | Studio tool: NOT_FOUND. **Direct verification (RUNBOOK rule):** Commons "Portrait of John G. Carlisle.jpg" 1249×1825, GET HTTP 206; also BEP engraved portrait 7200×9264, GET HTTP 206 | AVAILABLE (direct-verified) |
| 10 | 1890 Treasury note (The Rules) | Studio tool: NOT_FOUND. **Direct verification:** Commons 1890 Treasury Note series (Smithsonian-sourced), e.g. US-$100-TN-1890-Fr-377, 4500×3790, GET HTTP 206 | AVAILABLE (direct-verified) |
| 11 | William Jennings Bryan photograph (The Echo) | LOC item 2001697076: JSON 200, rights "No known restrictions", images HTTP 206; Studio tool candidate c.1896 | AVAILABLE |
| 12 | "16 to 1" campaign poster, 1896 (The Echo) | LOC item 93500896: JSON 200, rights "No known restrictions", images HTTP 206; Studio tool concurs | AVAILABLE |
| 13 | London prospectus page (syndicate books item 21.2) | Inside asset #1 (held locally) | AVAILABLE (local) |

## Flags (not failures)

- **F1 — Morgan Library catalogue page returns HTTP 403** to an
  automated fetch (`themorgan.org/archives/180137`). The scan
  itself is already held locally with a sha256 matching the Gate 1
  source map, so the asset is available; the 403 is recorded here
  exactly: the catalogue *page* is bot-blocked, the *asset* is in
  hand. No download is owed.
- **F2 — Tribune PDF variant returns HTTP 403**; the page-1 JP2
  and IIIF JPG routes work (HTTP 206). Studio should pull the JP2
  (or a full-resolution IIIF JPG), not the PDF derivative.
- **F3 — Belmont Jr. dating discrepancy in the records:** the
  Commons/LOC record for the Pach portrait carries a "Copyright
  1904" line, while the Gate 1 found-note records the Wikipedia
  caption dating of c.1890. The sitter is August Belmont Jr. either
  way (Gate 1 identity check stands: not the Brady portrait of his
  father). Studio must not caption a specific year for this image
  without resolving the discrepancy; the Bain 1915 backup shows him
  at ~62 and must never be captioned as 1895.

## Tool NOT_FOUNDs, resolved

The Studio tool's bounded LOC/Commons search returned NOT_FOUND for
the syndicate book, the Treasury note, the Treasury AR 1895, the
Stone speech, the contract, the Tribune page and the Carlisle
portrait. Of these, six are held locally or verified live above;
the Carlisle portrait and the 1890 Treasury note were resolved by
direct Commons verification (items 9–10). Nothing the narration
implies is missing.
