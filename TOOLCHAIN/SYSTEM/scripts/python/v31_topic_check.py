"""Offline planned, topic-receipt-bound native topic check. No gate overrides."""
import contextlib
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from front_common import atomic, encode, load, project, publish_dir, require, safe, sha
from v31_gate_receipts import private_project

PLAN = 'FRONT/TOPIC_CHECK_PLAN.json'
HISTORY = 'FRONT/TOPIC_CHECK_RUNS.json'


def _relative(root, path, existing=True):
    path = Path(path)
    path = path if path.is_absolute() else root / path
    path = path.absolute()
    require(path != root and path.is_relative_to(root), 'Topic-check paths must remain inside project')
    rel = path.relative_to(root).as_posix()
    safe(root, rel, existing)
    return rel


def _config(root, path):
    import front_research as R
    from v31_quota import check_caps
    R.tool()
    from yt_outlier.config import load_config
    cfg = load_config(path)
    require(cfg['runtime']['max_retries'] == 0, 'Set runtime.max_retries to 0 before topic-check')
    require(not cfg['language']['enable_caption_language'], 'Caption acquisition must be disabled')
    check_caps(cfg)
    db = _relative(root, cfg['database_path'], False)
    _relative(root, cfg['export']['directory'], False)
    return cfg, db


def _estimate(root, cfg, db_rel, topics):
    from yt_outlier import topic_check as TC
    from yt_outlier.db import Database
    from yt_outlier.quota import search_call_cap, bucket_budget, pool_budget, search_in_pool, endpoint_cost, quota_usage_date
    estimate = TC.estimate(cfg, len(TC.read_topics(topics)))
    db = Database(str(root / db_rel)); db.init()
    with contextlib.closing(db.connect()) as con:
        rows = con.execute('SELECT bucket,COALESCE(SUM(actual_units),0),COALESCE(SUM(request_count),0) FROM quota_usage WHERE api_profile=? AND usage_date=? GROUP BY bucket', (str(cfg.get('api_profile','legacy-default')), quota_usage_date())).fetchall()
    spent = {row[0]:int(row[1]) for row in rows}; calls = {row[0]:int(row[2]) for row in rows}
    general = estimate['general_units_max']; search = estimate['search_calls']
    require(calls.get('search',0) + search <= search_call_cap(cfg), 'Topic-check estimate exceeds search-call cap')
    require(spent.get('general',0) + general <= bucket_budget(cfg,'general'), 'Topic-check estimate exceeds general bucket budget')
    in_pool = search_in_pool(cfg); search_cost = endpoint_cost(cfg,'search.list')
    pool_used = sum(v for k,v in spent.items() if k != 'search') + (calls.get('search',0)*search_cost if in_pool else 0)
    require(pool_used + general + (search*search_cost if in_pool else 0) <= pool_budget(cfg), 'Topic-check estimate exceeds shared pool')
    return estimate


def plan(root, receipt, config, topics, output):
    import front_research as R
    from v31_topic import require_topic, verify_topic_receipt
    root = private_project(root); before = require_topic(root, receipt)
    _, _, packet = verify_topic_receipt(root, receipt)
    require(packet['schema']=='timeledger.v31-topic-review.v2', 'Planning-only topic approval cannot authorize topic-check')
    config_rel = _relative(root,config); topics_rel = _relative(root,topics); output_rel = _relative(root,output,False)
    require(not (root/output_rel).exists(), 'Topic-check output must be a new path')
    cfg, db_rel = _config(root,root/config_rel)
    estimate = _estimate(root,cfg,db_rel,root/topics_rel)
    _, tool_hash = R.tool()
    doc = {'schema':'timeledger.v31-topic-check-plan.v1','context':before,'config':config_rel,'config_sha256':sha((root/config_rel).read_bytes()),'topics':topics_rel,'topics_sha256':sha((root/topics_rel).read_bytes()),'output':output_rel,'database':db_rel,'tool_sha256':tool_hash,'days':180,'estimate':estimate,'network_calls':0}
    require(require_topic(root,receipt)==before,'Topic or consent changed during planning')
    raw=encode(doc); digest=sha(raw)
    publish_dir(root/'FRONT/v31-topic-check-plans'/digest,{'plan.json':raw})
    atomic(root/PLAN,raw)
    return {'plan_sha256':digest,'estimate':estimate,'network_calls':0}


def require_plan(root, receipt, digest):
    import front_research as R
    from v31_topic import require_topic, verify_topic_receipt
    root=private_project(root); path=safe(root,PLAN); raw=path.read_bytes()
    require(isinstance(digest,str) and len(digest)==64 and all(c in '0123456789abcdef' for c in digest) and sha(raw)==digest,'Topic-check plan changed or is unbound')
    bound=safe(root,'FRONT/v31-topic-check-plans/'+digest+'/plan.json')
    require(bound.read_bytes()==raw,'Topic-check plan was not recorded by the planner')
    doc=load(path); require(doc.get('schema')=='timeledger.v31-topic-check-plan.v1','Invalid topic-check plan')
    require(require_topic(root,receipt)==doc['context'],'Topic receipt, epoch or consent changed')
    _,_,packet=verify_topic_receipt(root,receipt)
    require(packet['schema']=='timeledger.v31-topic-review.v2','Planning-only topic approval cannot authorize topic-check')
    cfg_path=safe(root,doc['config']); topic_path=safe(root,doc['topics'])
    require(sha(cfg_path.read_bytes())==doc['config_sha256'] and sha(topic_path.read_bytes())==doc['topics_sha256'],'Topic-check inputs changed')
    require(doc['days']==180 and doc['network_calls']==0,'Topic-check plan scope changed')
    output=safe(root,doc['output'],False); require(not output.exists(),'Topic-check output already exists')
    cfg,db_rel=_config(root,cfg_path);require(db_rel==doc['database'],'Topic-check database changed')
    _,tool_hash=R.tool();require(tool_hash==doc['tool_sha256'],'Topic-check tool changed')
    from yt_outlier import topic_check as TC
    require(TC.estimate(cfg,len(TC.read_topics(topic_path)))==doc['estimate'],'Topic-check estimate changed')
    return doc


def run(root,receipt,digest):
    import front_research as R
    import runlog
    root=private_project(root);doc=require_plan(root,receipt,digest)
    cfg,db_rel=_config(root,root/doc['config']);_estimate(root,cfg,db_rel,root/doc['topics'])
    require(bool(os.getenv(cfg['api_key_env'])),'Missing '+cfg['api_key_env']+' in environment')
    history_path=root/HISTORY
    with runlog.project_lock(root):
        history=load(history_path) if history_path.exists() else {'schema':'timeledger.topic-check-runs.v1','runs':[]}
        require(history.get('schema')=='timeledger.topic-check-runs.v1','Invalid topic-check run history')
        require(not any(row['plan_sha256']==digest or row['status']=='IN_PROGRESS' for row in history['runs']),'Topic-check plan already attempted or unfinished; no automatic retry')
        row={'plan_sha256':digest,'status':'IN_PROGRESS'};history['runs'].append(row);atomic(history_path,encode(history))
    doc=require_plan(root,receipt,digest)
    dest,_=R.tool();env={**os.environ,'PYTHONPATH':os.pathsep.join([str(dest/'src'),str(R.ROOT.parent/'test-deps')]),'PYTHONDONTWRITEBYTECODE':'1'}
    env.pop('YT_OUTLIER_DEBUG',None)
    launcher=Path(__file__).with_name('v31_research_dispatch.py')
    result=subprocess.run([sys.executable,'-B',str(launcher),str(root),'--topic-check',receipt,digest],cwd=str(root),env=env,capture_output=True,text=True)
    row.update(status='COMPLETE' if result.returncode==0 else 'FAILED',exit_code=result.returncode);atomic(history_path,encode(history))
    if result.returncode:
        from yt_outlier.api import redact_secrets
        message=redact_secrets(result.stderr[-5000:])
        for value in os.environ.values():
            if len(value)>=12: message=message.replace(value,'<redacted>')
        raise ValueError('Native topic-check failed, exit '+str(result.returncode)+': '+message)
    require((root/doc['output']).is_dir(),'Native topic-check output missing')
    from front_safety import finish_stage
    return finish_stage(root,'research',{'status':'COMPLETE','output':doc['output'],'plan_sha256':digest})
