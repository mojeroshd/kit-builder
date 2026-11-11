"""Recheck topic and plan immediately before every official research request."""
import runpy
import sys
from pathlib import Path
from front_common import load, safe, sha, require
from v31_topic import require_research_run
from yt_outlier.api import YouTubeAPI

root = Path(sys.argv[1]); receipt = sys.argv[2]
legacy = receipt == '--legacy'
discovery = receipt == '--discovery'
topic_check = receipt == '--topic-check'
if topic_check:
    topic_receipt, topic_plan = sys.argv[3], sys.argv[4]
    from v31_topic_check import require_plan
    topic_doc = require_plan(root, topic_receipt, topic_plan)
    config = safe(root, topic_doc['config'])
elif discovery:
    discovery_hash, grant_hash, config = sys.argv[3], sys.argv[4], Path(sys.argv[5])
elif legacy:
    from front_safety import require_legacy_plan
    plan_hash, grant_hash, config = sys.argv[3], sys.argv[4], Path(sys.argv[5])
else:
    config = Path(sys.argv[3])
native = YouTubeAPI.request

def guarded(api, *args, **kwargs):
    if topic_check:
        from v31_topic_check import require_plan
        require_plan(root, topic_receipt, topic_plan)
        endpoint = args[0] if args else kwargs.get('endpoint')
        require(endpoint in {'search','videos','channels'} and not kwargs.get('authorized',False), 'Topic-check endpoint forbidden')
    elif discovery:
        from front_research import require_discovery
        context = require_discovery(root, discovery_hash)
        require(context['config'] == config and context['grant_sha256'] == grant_hash, 'Discovery config or consent changed')
        endpoint = args[0] if args else kwargs.get('endpoint')
        require(endpoint in {'search','videos','channels','playlistItems'} and not kwargs.get('authorized',False), 'Discovery endpoint forbidden')
    elif legacy:
        from front_common import encode
        require(sha(safe(root, 'FRONT/RESEARCH_PLAN.json').read_bytes()) == plan_hash and sha(encode(require_legacy_plan(root, plan_hash))) == grant_hash, 'Owner consent or research plan changed before provider request')
    else:
        require_research_run(root, receipt)
    if not topic_check:
        plan = load(safe(root, 'FRONT/RESEARCH_PLAN.json'))
        require(safe(root, plan['config']) == config and sha(config.read_bytes()) == plan['config_sha256'], 'Research configuration changed before provider request')
    return native(api, *args, **kwargs)

YouTubeAPI.request = guarded
sys.argv = (['yt_outlier', 'topic-check', str(safe(root, topic_doc['topics'])), '--config', str(config), '--days', '180', '--out', str(safe(root, topic_doc['output'], False)), '--yes'] if topic_check else ['yt_outlier', 'research', '--config', str(config), '--yes'])
runpy.run_module('yt_outlier', run_name='__main__')
