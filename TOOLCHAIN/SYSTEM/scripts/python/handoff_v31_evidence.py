"""Deterministic, non-inferential projection of the existing v2 ledger."""
from front_handoff_v3 import require

MARKER = 'exact quote: '


def project(ledger, shot_ids):
    rows, gaps = [], []
    claims = ledger['claims']
    seen = set()
    for claim in claims:
        cid = claim['claim_id']
        require(cid not in seen, 'Duplicate ledger claim')
        seen.add(cid)
        loc = claim['source']['locator']
        original = claim['original_fields'].get('source_locator')
        require(loc == ((original or '').strip() or None), 'Ledger locator differs from original row')
        require(len(claim['shot_ids']) == len(set(claim['shot_ids'])) and set(claim['shot_ids']) <= set(shot_ids), 'Invalid ledger shot mapping')
    for sid in shot_ids:
        matched = [c for c in claims if sid in c['shot_ids']]
        if not matched:
            rows.append({'shot_id':sid,'claim_id':None,'quote':None,'source_title':None,'page':None,'source':None})
            gaps.append({'claim_id':None,'field':'evidence.quote.'+sid,'reason':'No claim mapped to shot in source ledger'})
        for claim in matched:
            loc = claim['source']['locator']
            quote = loc.split(MARKER, 1)[1] if loc and MARKER in loc else None
            if not quote:
                quote = None
                gaps.append({'claim_id':claim['claim_id'],'field':'evidence.quote.'+sid,'reason':'No exact quotation recorded in source ledger'})
            rows.append({'shot_id':sid,'claim_id':claim['claim_id'],'quote':quote,
                         'source_title':claim['original_fields'].get('source_title') or None,
                         'page':claim['original_fields'].get('source_page') or claim['original_fields'].get('page') or None,
                         'source':claim['source']})
    return rows, gaps
