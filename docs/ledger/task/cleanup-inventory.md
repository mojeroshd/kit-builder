# Cleanup inventory

## Resume here

Inventory only. No deletion is authorized outside an isolated scratch copy. Search previous hygiene markings and re-verify references, pins, contracts, the runbook and the frozen EP2 producer; classify candidates SAFE / NEEDED-BY-EP2 / UNSURE. Then run the requested scratch proof and the same-main comparison against `5a4e9377baedc60c9814dfa2a033088aaec0e3f0`. Do not delete repository files or change EP2 outputs, contracts, pins or gates. Stop for an owner decision before real deletion.

## Setup

- Sandbox restored an older checkout at `2778f94`; fetched and fast-forwarded clean main to `5a4e937`. Previous comment-collection merge is present. Bootstrap initially failed because restored ignored dependency symlinks and activation referred to the former sandbox mount. Preserved those three old items outside the checkout, restored the bootstrap-managed links and activation for the current canonical workspace, and bootstrap passed. No token contents were displayed.
