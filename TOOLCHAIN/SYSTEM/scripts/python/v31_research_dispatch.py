"""Recheck topic and plan immediately before every official research request."""
import runpy
import sys
from pathlib import Path
from front_common import load, safe, sha, require
from v31_topic import require_research_run
from yt_outlier.api import YouTubeAPI

root = Path(sys.argv[1]); receipt = sys.argv[2]; config = Path(sys.argv[3])
native = YouTubeAPI.request

def guarded(api, *args, **kwargs):
    require_research_run(root, receipt)
    plan = load(safe(root, 'FRONT/RESEARCH_PLAN.json'))
    require(safe(root, plan['config']) == config and sha(config.read_bytes()) == plan['config_sha256'], 'Research configuration changed before provider request')
    return native(api, *args, **kwargs)

YouTubeAPI.request = guarded
sys.argv = ['yt_outlier', 'research', '--config', str(config), '--yes']
runpy.run_module('yt_outlier', run_name='__main__')
