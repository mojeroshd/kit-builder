# Universal YouTube Claim Library Controller

**Version:** YT-CLAIM-LIBRARY-1.1  
**Purpose:** Preserve verified claims and source records across series without
silently reusing stale, mismatched, or superseded evidence.

## Inputs

- completed claim ledgers;
- validation reports;
- source records;
- calculation manifests;
- existing claim library CSV.

## Add or update rules

Store a claim only when:

- its proposition is bounded;
- its status is verified or explicitly qualified;
- its `LOW / MEDIUM / HIGH` risk tier and rationale are recorded;
- source and locator are present;
- scope, jurisdiction, population, units, and date/version are explicit;
- mutable claims have a recheck trigger;
- conflicts and superseded versions remain visible.

Never overwrite history. Create a new version and link `supersedes_claim_id`.

## Retrieval rules

Before marking a claim `REUSE`, match:

- proposition;
- scope;
- jurisdiction;
- population;
- date/version;
- unit and denominator;
- intended use;
- risk tier and consequence if wrong;
- freshness trigger.

Return:

- `REUSE` when all match and the claim remains current;
- `REFRESH` when the proposition may remain valid but mutable inputs changed;
- `NEW` when no suitable claim exists;
- `BLOCKED` when sources conflict or required evidence is missing.

Semantic similarity alone is not enough.

## Outputs

1. updated claim-library CSV;
2. retrieval manifest for the current series;
3. stale-claim report;
4. conflicts and supersessions report.

## Safety

- Do not store private user data or credentials.
- Do not convert scenario conclusions into universal facts.
- Do not reuse one jurisdiction's rule in another.
- Do not reuse a competitor claim merely because it appeared in a validated
  audit; domain verification is required.
- Risk tier and research action are separate fields.
- `HIGH` claims require exact scope and a documented authoritative verification
  window; mutable or decision-critical items require refresh when that window or
  trigger expires.
