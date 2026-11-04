"""Shared channel-brief data contract; does not import Studio implementation."""
POLICY = 'ledger.commercial-motion.v1'
REFERENCE_SHA256 = '1315e1af52bb116e28db18b5412c7ce30a78eb43e7d8c1d70a224eb4afa1f747'
DIMENSIONS = ('visual_story','composition_legibility','depth_material','typography','transitions','effects_restraint','attention_payoff')

def blank():
    return {'reference_sha256': REFERENCE_SHA256, 'art_direction': {k: '' for k in DIMENSIONS}, 'beats': []}
