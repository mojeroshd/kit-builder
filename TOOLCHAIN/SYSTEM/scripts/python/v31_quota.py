"""Keep the official v3.1 route within shipped free-tier configuration caps."""
from pathlib import Path
from front_common import ROOT, require


def check_caps(cfg):
    import yaml
    template = ROOT / 'SYSTEM/config/research/TOOLS/youtube-outlier-research-v1.10.1/config.example.yaml'
    limits = yaml.safe_load(template.read_text(encoding='utf-8'))['quota']
    quota = cfg['quota']
    for name in ('search_daily_limit', 'general_daily_limit'):
        require(type(quota[name]) is int and 0 < quota[name] <= limits[name], 'Configured quota exceeds shipped free-tier cap: '+name)
