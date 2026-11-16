"""Pure shared structural checks; these are not semantic review or approval."""
import re

PLACEHOLDERS = ('See mapped claims and causal roles in spec.json', 'Owner must review necessity in the stage packet')
PAYER = re.compile(r'\b(pay|paid|payments?|payer|buyer|buyers|buy|bought|purchase|purchases|purchaser|taxpayer|taxpayers)\b', re.I)


def validate_authored_policy(rows, payer_id, plan):
    sections = plan.get('sections')
    if not isinstance(sections, list) or any(not isinstance(x, dict) or any(x.get(k) in PLACEHOLDERS for k in ('new_understanding', 'loss_if_removed')) for x in sections):
        raise ValueError('Duration plan has native placeholders or invalid sections: author and bind a new revision before review')
    target = next((r.get('text', '') for r in rows if r.get('sentence_id') == payer_id), '')
    if not isinstance(target, str) or not PAYER.search(target):
        raise ValueError('Payer pointer lacks an apparent payer/payment cue; independent review required')
