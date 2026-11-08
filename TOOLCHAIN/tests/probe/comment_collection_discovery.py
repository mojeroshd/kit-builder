"""Characterize the currently blocked comment route, offline; not acceptance.

Run: python3 -B TOOLCHAIN/tests/probe/comment_collection_discovery.py
This intentionally asserts the current blockers and must be revised when fixed.
"""
import io
import logging
import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
def deny(*args, **kwargs):
    raise RuntimeError('Fixture forbids networking')
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.create_connection = deny
socket.getaddrinfo = deny
sys.path.insert(0, str(ROOT / 'SYSTEM/scripts/python'))
from front_research import tool
source, _ = tool()
os.environ['YOUTUBE_API_KEY'] = 'fixture-only'

class Response:
    status_code = 200
    ok = True
    content = b'{}'
    text = ''
    def json(self):
        return {'items': []}

class Session:
    def __init__(self): self.calls = 0
    def get(self, *args, **kwargs):
        self.calls += 1
        return Response()

with tempfile.TemporaryDirectory(prefix='comment-discovery-') as temp:
    scratch = Path(temp) / 'tool'
    shutil.copytree(source, scratch)
    sys.path.insert(0, str(scratch / 'src'))
    from yt_outlier.api import QuotaBudgetExceeded, YouTubeAPI
    from yt_outlier.db import Database
    from yt_outlier.quota import QuotaConfigError, SAFE_QUOTA_COSTS
    cfg = {'api_profile':'fixture', 'quota':{'search_daily_limit':100,
        'search_safety_reserve':5, 'general_daily_limit':10000,
        'general_daily_budget':1, 'general_safety_reserve':1000,
        'costs':dict(SAFE_QUOTA_COSTS)}, 'cache':{'search_ttl_hours':1,
        'metadata_ttl_hours':1, 'channel_ttl_hours':1, 'playlist_ttl_hours':1,
        'captions_ttl_hours':1}, 'runtime':{'max_retries':0,
        'backoff_base_seconds':0, 'request_timeout_seconds':1}}
    db = Database(str(Path(temp) / 'quota.db')); db.init()
    session = Session(); api = YouTubeAPI(db, cfg, session)
    try:
        api.request('commentThreads', {'part':'snippet','videoId':'fixture',
                    'maxResults':100,'order':'relevance'}, use_cache=False)
    except QuotaConfigError as exc:
        assert 'commentThreads.list' in str(exc)
    else:
        raise AssertionError('The comment endpoint unexpectedly became available; revise this probe')
    assert session.calls == 0
    buf = io.StringIO(); handler = logging.StreamHandler(buf)
    logger = logging.getLogger('yt_outlier.api'); logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    api.request('videos', {'part':'snippet','id':'fixture'}, use_cache=False)
    try:
        api.request('videos', {'part':'snippet','id':'fixture-2'}, use_cache=False)
    except QuotaBudgetExceeded:
        pass
    else:
        raise AssertionError('The fixture budget did not stop the second request')
    with db.connect() as con:
        row = con.execute("SELECT actual_units,request_count FROM quota_usage WHERE endpoint='videos.list'").fetchone()
    assert tuple(row) == (1, 1) and session.calls == 1
    assert '200' not in buf.getvalue(), 'Success status is now logged; revise this probe'
    logger.removeHandler(handler)
    print('DISCOVERY ONLY: comment endpoint rejected; metadata quota and stop PASS; HTTP 200 not logged')
