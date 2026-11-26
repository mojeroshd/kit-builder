"""pool_src.py — the asset pool's membership contract
(v2.11, Class M2, item 38).

pool-src.json is the pool's single source of truth: the
generator proposes, but membership is append-only unless a
removal is explicitly recorded. Until this module existed,
a regeneration could silently swap assets out — an
equal-count swap (drop six, add six) changed the pool
completely while every count-based check stayed green.

The contract, over pool documents of the shipped shape
({"assets": [{"asset_id": ...}, ...]}):

- additions are free — a proposal may add any assets;
- a removal stands only if the asset id is named in a
  recorded deletion entry carrying ALL of {asset_id, by,
  date, reason} — the exceptions-register pattern: a named
  decider, a date and a reason. An entry missing any field
  does not stand;
- anything else is an error, one per unrecorded removal,
  each naming the asset id.

`membership_errors(current, proposed, deletions=())`
returns the error list; an empty list means the proposal
respects the contract. Runtime generator copies adopt this
module when the episode-build helpers are promoted to the
library (Batch 9; recorded deferral, the K2a precedent) —
until then this module is the contract's library home and
its fixture is the contract's proof.
"""

DELETION_FIELDS = ('asset_id', 'by', 'date', 'reason')


def _asset_ids(pool):
    if not isinstance(pool, dict):
        return set()
    ids = set()
    for asset in pool.get('assets') or []:
        if isinstance(asset, dict) \
                and isinstance(asset.get('asset_id'), str):
            ids.add(asset['asset_id'])
    return ids


def _recorded_deletions(deletions):
    """The asset ids whose deletion entries are COMPLETE
    (every field of the register pattern present and
    non-empty). An incomplete entry does not stand."""
    recorded = set()
    for entry in deletions or ():
        if not isinstance(entry, dict):
            continue
        if all(isinstance(entry.get(f), str)
               and entry.get(f).strip()
               for f in DELETION_FIELDS):
            recorded.add(entry['asset_id'])
    return recorded


def membership_errors(current, proposed, deletions=()):
    """One error per asset the proposal removes without a
    recorded deletion, each naming the asset id."""
    removed = _asset_ids(current) - _asset_ids(proposed)
    recorded = _recorded_deletions(deletions)
    return [
        'pool membership: asset ' + asset_id + ' is removed '
        'by the proposal with no recorded deletion — a '
        'removal stands only as a deletion entry naming '
        '{asset_id, by, date, reason} (v2.11, Class M2, '
        'item 38)'
        for asset_id in sorted(removed - recorded)]
