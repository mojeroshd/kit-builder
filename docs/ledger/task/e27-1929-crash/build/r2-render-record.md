# E27 r2 render record
- Fixes (all 4 reviewers fix-first on r1 273dfea0): overlay collisions — diagram source lines moved to top-left in d301/d304/d306/d309/d310 (all bottom-source diagrams; OCR audit of 19), d215 leaked "Source: narration" line removed; wrong portraits — E27_03 Pecora->Mitchell (l113, LOC public domain), E27_66 Norbeck->Pecora c.1933 (c012, Commons PD), person-identity audit of all 84 assigned titles; tiny asset E27_45 (l036 150px) -> c004 NYSE crowd 24 Oct 1929 full-frame, low-detail audit all assets; THE HOOK -> CHARLES MITCHELL (shots 01/05).
- Narration $2,872,305.50 verified correct in ASR master (412.5s); Helium misheard, no regen.
- Preflight core PASS exit 0, record e1a6e7ef (advisories same as r1: endcard incomplete, motion checklist).
- Run GitHub Actions 51704942855 head 0151abf8, inputs sha256 0ca9225f; join failure advisory only (same pattern r1). Artifacts deleted count 0, inputs prerelease deleted.
- Film runtime/e27/render/film-r2/final.mp4 sha256 a57584ee9a576f4239c59765dcc0f860d0ca245667248950648c5169778feb11, 596.117s, 708,406,255 bytes. Frames viewed 4/19/118/313/319/407/449/574/594 on final file: all r1 defects fixed.
- Music LITE BRITE only, banned absent; -14.71 LUFS, TP -1.33 (final file). REL -13.94 as r1 (same mix).
- Proxy 480p halves split 298.059: part1 sha256 0a7bc64d2a376150dd9a6281ce8a733c33e1ad7a8c0fc70c2bfdc3fa57fca826 298.067s; part2 54f518238136c6babc9b213fc33f9ce4ad68ec3784218efb25008f3f3ec20642 298.058s offset +298.059. Path runtime/e27/render/proxy-r2/.
- Disk quota forced deletion of r1 film + proxy-r1 + voice candidates after r2 zip secured.
- Next: parent 4-reviewer post-render review. No upload yet.
