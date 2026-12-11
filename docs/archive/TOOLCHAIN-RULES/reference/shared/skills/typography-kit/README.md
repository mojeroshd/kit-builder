> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Current local typography activation — Inter only

The latest V30.2 owner decision supersedes the old two-family static direction for new work. No locked episode is migrated automatically. No font listing grants render or publication acceptance.

1. Copy public/fonts/InterVariable.woff2 and OFL.txt from this role kit into the new host public/fonts; copy src/fonts.ts and src/typographyRoles.ts into host src. Existing compatible skeleton Inter assets may remain. Use pinned @remotion/fonts and Remotion4.0.534; no install, upgrade or network font request.
2. All roles (display, numeric, body, sans, mono aliases) use Inter. Numeric role enables tabular-nums, not a promise of universal monospacing. Pass the explicit family to text primitives.
3. Import fonts.ts before measuring/rendering; await fontReady for DOM bounds. Missing assets/readiness cancel rendering. No silent system font fallback.
4. Measure actual glyphs, currencies, languages, loaded weight, effective transforms and safe reading boxes. English/Latin does not authorize missing-glyph substitution for another script. Stable screen-space reading and actual-media review remain required.
5. Locked legacy projects keep their own actual font assets/hashes until an explicit scoped migration and current-media acceptance. Old alternative font binaries/licenses are maintenance-only, not active production dependencies.

Read explanatory-motion/typography-contract.md and semantic-shot-contract.md. This is a thin local loader/roles interface, not a competing renderer or consent gate.
