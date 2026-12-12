"""Portable project status and bounded review packets. Stdlib; never renders, installs,
loads credentials, claims listening, writes approvals, or changes an authored host.
This is an orchestration preflight, NOT a replacement final-production gate.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from fractions import Fraction

VERSION = "ledger.project-workflow.v1"
from checkpoint_safety import PRIVATE, screen_bytes
ROOT_EXT = {".json", ".yaml", ".yml", ".ts", ".js", ".cjs", ".mjs", ".py", ".md", ".txt"}
SKIP = {"node_modules", ".git", ".venv", "__pycache__", ".work", "out"}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def safe(root, rel, exists=True):
    if not isinstance(rel, str) or not rel or "\\" in rel:
        raise ValueError("A nonempty project-relative path is required")
    p = Path(rel)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError("Path must stay inside this project")
    q = root / p
    if not q.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path escapes project")
    for x in [q, *q.parents]:
        if x.is_relative_to(root) and x.is_symlink():
            raise ValueError("Symlink is not allowed: " + rel)
    if exists and not q.exists():
        raise ValueError("Missing project path: " + rel)
    return q

def private(rel):
    return any(PRIVATE.fullmatch(x) for x in Path(rel).parts)

def read(p):
    return json.loads(p.read_text())

def atomic(p, raw):
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".workflow-", dir=p.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        os.replace(name, p)
    finally:
        if os.path.exists(name): os.unlink(name)

def js(d):
    return (json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()

def load_project(root):
    c = read(safe(root, "PROJECT.json"))
    if c.get("schema") != VERSION:
        raise ValueError("Unsupported PROJECT.json schema")
    if not isinstance(c.get("run_key"), str) or not c["run_key"].strip():
        raise ValueError("Run Key required")
    for k in ("host", "storyboard"):
        safe(root, c.get(k), exists=False)
    for rel in c.get("inputs", []):
        safe(root, rel, exists=False)
        if private(rel): raise ValueError("Private input is forbidden")
    if 'local_research' in c:
        if (c.get('channel_contract') != 'ledger.channel-brief.v1' or
                c.get('research_contract') != 'ledger.research-story.v1' or
                c.get('execution_contract') != 'ledger.render-execution.v1'):
            raise ValueError('Local binding cannot remove the production contracts')
        binding = c['local_research']
        if not isinstance(binding, dict):
            raise ValueError('Invalid local research binding')
        expected = local_research_binding(root, binding.get('brief'), binding.get('outline'))
        if js(binding) != js(expected):
            raise ValueError('Local research changed or metadata elevated; no silent rebind')
        if not set(expected['inputs']).issubset(c.get('inputs', [])):
            raise ValueError('Local research must remain in the declared project inputs')
    return c

def channel_module():
    import importlib.util
    path=Path(__file__).with_name("channel_contract.py")
    spec=importlib.util.spec_from_file_location("ledger_channel_contract",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def fresh_identity():
    """Single init-only producer of the existing fresh-project identity contract."""
    import uuid,time
    from current_consent import CONTRACT
    return {'authorization_contract':CONTRACT,'authorization_origin':{'project_id':str(uuid.uuid4()),'created_at':int(time.time()),'creator':'project-init-v22'}}

def init(root, host, storyboard, run_key, inputs, channel_contract=True, research_contract=True, client_profile=None):
    root = Path(root).resolve()
    if (root / "PROJECT.json").exists():
        raise ValueError("PROJECT.json already exists; never overwrite a project")
    root.mkdir(parents=True, exist_ok=True)
    c = {"schema": VERSION, "run_key": run_key, "host": host,
         "storyboard": storyboard, "inputs": inputs,
         "output": {"layout": [1920,1080], "preview": [960,540], "final": [1920,1080]},
         "policy": {"automatic_paid_calls": False, "automatic_model_retry": False,
                    "per_chapter_user_approval": False, "publication_requires_separate_consent": True}}
    if channel_contract:
        c.update(fresh_identity())
    if channel_contract:
        import client_profile as CP
        profile = CP.load(client_profile) if client_profile else CP.default()
        if (root/"CHANNEL_PROFILE.json").exists():raise ValueError("CHANNEL_PROFILE.json already exists; never overwrite client state")
        profile_bytes = js(profile)
        c["client_profile"]={"file":"CHANNEL_PROFILE.json","sha256":hashlib.sha256(profile_bytes).hexdigest()}
        c["client_profile_contract"]="ledger.client-profile-binding.v1"
        c["channel_contract"]="ledger.channel-brief.v1"
        c["render_policy"]="ledger.single-candidate.v1"
        c["routine_consent_policy"]="ledger.routine-consent.v1"
        c["visual_direction_policy"]="ledger.story-motion.v1"
        import commercial_motion_contract as CM
        c["commercial_motion_policy"]=CM.POLICY
        c["visual_quality_contract"]=CM.POLICY
        c["silent_comprehension_policy"]="ledger.silent-comprehension.v1"
        c["inputs"]=[*inputs,*([] if "CHANNEL_BRIEF.json" in inputs else ["CHANNEL_BRIEF.json"]),*([] if "CHANNEL_PROFILE.json" in inputs else ["CHANNEL_PROFILE.json"])]
        if (root/"CHANNEL_BRIEF.json").exists():
            raise ValueError("CHANNEL_BRIEF.json already exists; never overwrite a brief")
    # Validate completely before creating anything except the project directory.
    if not isinstance(run_key, str) or not run_key.strip(): raise ValueError("Run Key required")
    for rel in [host, storyboard, *inputs]:
        safe(root, rel, exists=False)
        if private(rel): raise ValueError("Private project input forbidden")
    if channel_contract and research_contract:
        c["research_contract"]="ledger.research-story.v1"
        c["execution_contract"]="ledger.render-execution.v1"
    if channel_contract:
        atomic(root / "CHANNEL_PROFILE.json", profile_bytes)
        atomic(root / "CHANNEL_BRIEF.json", js(channel_module().template(run_key, profile, commercial_motion=True)))
    atomic(root / "PROJECT.json", js(c))
    return c

def migrate_profile(root, from_project_sha256):
    """Explicit, current-channel-only rc1-shaped migration. Never a compatibility
    fallback or approval. Original bytes are backed up; current review guards remain.
    """
    import client_profile as CP
    root=Path(root).resolve();path=safe(root,'PROJECT.json');raw=path.read_bytes()
    if not isinstance(from_project_sha256,str) or not re.fullmatch(r'[0-9a-f]{64}',from_project_sha256) or sha(raw)!=from_project_sha256:
        raise ValueError('Migration requires the exact current PROJECT.json SHA-256')
    c=load_project(root)
    if c.get('channel_contract')!='ledger.channel-brief.v1':raise ValueError('Only an explicitly adopted old current-channel project can migrate')
    if 'client_profile' in c or 'client_profile_contract' in c or 'CHANNEL_PROFILE.json' in c.get('inputs',[]) or (root/'CHANNEL_PROFILE.json').exists() or (root/'CHANNEL_PROFILE.json').is_symlink():
        raise ValueError('Not an unbound rc1-shaped project; missing/stale bindings in newer projects must not be bypassed by migration')
    brief=read(safe(root,'CHANNEL_BRIEF.json'))
    if brief.get('schema')!='ledger.channel-brief.v1' or brief.get('run_key')!=c['run_key'] or brief.get('audience',{}).get('primary')!='US' or brief.get('audience',{}).get('language')!='en' or 'CHANNEL_BRIEF.json' not in c.get('inputs',[]):
        raise ValueError('Migration is limited to the previous US/en current-channel brief; no guessed different-client policy')
    profile=CP.default();profile_raw=js(profile)
    updated={**c,'client_profile':{'file':'CHANNEL_PROFILE.json','sha256':sha(profile_raw)},'client_profile_contract':'ledger.client-profile-binding.v1','inputs':[*c['inputs'],'CHANNEL_PROFILE.json']}
    new_raw=js(updated)
    folder=safe(root,'.ledger/profile-migration-'+from_project_sha256,False)
    if folder.exists():raise ValueError('Migration backup already exists; inspect interrupted/completed migration instead of overwriting')
    # This is a deliberate identity change, not a re-stamp of old review records.
    record={'schema':'ledger.profile-migration.v1','status':'PREPARED','source_shape':'rc1-shaped unbound adopted current-channel project; not cryptographic proof of version','run_key':c['run_key'],'before_project_sha256':sha(raw),'after_project_sha256':sha(new_raw),'profile':updated['client_profile'],'changed_inputs':['PROJECT.json','CHANNEL_PROFILE.json'],'review_impact':'Only reviews/caches bound to changed PROJECT/inventory/config identities need renewed verification; no automatic rebind, approval transfer or blanket media re-review. Existing hash checks remain authoritative.','accepted_media_action':'NONE; original audio, source, timing, receipts and brief are not rewritten','publish_ready':False,'approval':'NOT_GRANTED'}
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'PROJECT.before.json').write_bytes(raw)
    (folder/'MIGRATION.json').write_bytes(js(record))
    if path.read_bytes()!=raw:raise ValueError('Project changed during migration preparation; no project commit; inspect backup')
    with (root/'CHANNEL_PROFILE.json').open('xb') as f:f.write(profile_raw)
    if path.read_bytes()!=raw:raise ValueError('Project changed before migration commit; inspect prepared profile and backup')
    atomic(path,new_raw)
    record['status']='COMMITTED';atomic(folder/'MIGRATION.json',js(record))
    return record


LOCAL_RESEARCH_SCHEMA = 'ledger.local-research-binding.v1'


def local_research_binding(root, brief, outline):
    """Content identity only: no numeric history, state session, grant or pack.

    Reuse the exact provisional source/claim validator. A null source Run Key stays
    null; the enclosing project identity never rewrites the source evidence.
    """
    import offline_authoring as offline
    inputs = offline.snapshot(Path(root).resolve(), brief, outline)
    return {'schema': LOCAL_RESEARCH_SCHEMA, 'scope': 'LOCAL_RESEARCH_ONLY',
            'brief': brief, 'outline': outline, 'inputs': inputs,
            'inputs_sha256': offline.input_digest(inputs),
            'historical_usage': 'UNKNOWN', 'observed_external_requests': 0,
            'observation_scope': 'THIS_LOCAL_VALIDATION_ONLY_NOT_ACCOUNT_TOTAL',
            'permissions': {name: False for name in offline.DENIED},
            'independent_review': 'NOT_ASSESSED', 'production_authorized': False}


def attach_research(root, rel=None, *, local_brief=None, local_outline=None):
    """Bind content to an existing project; local binding cannot replace EpisodePack.

    Local mode is explicit, never a fallback after a signed/numeric gate failure.
    Its zero counts only this local validator's external requests, not history or
    provider balance. It issues no execution or independent-review receipt.
    """
    root=Path(root).resolve(); c=load_project(root)
    if not c.get('channel_contract'):
        raise ValueError('Explicit channel project required; do not migrate a frozen legacy project')
    local = local_brief is not None or local_outline is not None
    if local:
        if rel is not None or not local_brief or not local_outline:
            raise ValueError('Choose the original pack OR both local brief and outline')
        if (c.get('channel_contract') != 'ledger.channel-brief.v1' or
                c.get('research_contract') != 'ledger.research-story.v1' or
                c.get('execution_contract') != 'ledger.render-execution.v1'):
            raise ValueError('Local research requires an explicit guarded channel project')
        binding = local_research_binding(root, local_brief, local_outline)
        if c.get('local_research') is not None and c['local_research'] != binding:
            raise ValueError('Local research binding already exists; no silent replacement')
        c['local_research'] = binding
        for name in binding['inputs']:
            if name not in c['inputs']:
                c['inputs'].append(name)
        atomic(root/'PROJECT.json', js(c))
        return {'local_research': binding, 'approval': 'NOT_GRANTED',
                'formal_research_pack': 'NOT_CREATED_OR_REPLACED',
                'production_authorized': False}
    if not rel:
        raise ValueError('Original research pack required; no local fallback')
    # Reuse the shared public-artifact path screen before opening any packet.
    tools=Path(__file__).resolve().parent/'TOOLS'
    sys.path.insert(0,str(tools if tools.is_dir() else Path(__file__).resolve().parent))
    try:
        from evidence_tools import validate_artifact_name
        validate_artifact_name(rel)
    finally:
        sys.path.pop(0)
    p=safe(root,rel); result=channel_module().research_pack_check(p,c['run_key'],require_native=True,project_root=root)
    ref={'file':rel,'sha256':sha(p.read_bytes())}
    if c.get('research_pack') is not None and c['research_pack']!=ref:
        raise ValueError('Research binding already exists; no overwrite or silent source migration')
    c['research_contract']='ledger.research-story.v1';c['research_pack']=ref
    if rel not in c['inputs']:c['inputs'].append(rel)
    atomic(root/'PROJECT.json',js(c))
    return {'research_pack':ref,'result':result,'approval':'NOT_GRANTED'}


def host_files(host):
    result = {}
    if not host.is_dir(): return result
    candidates = []
    for name in ("src", "public"):
        base = host/name
        if base.is_symlink(): raise ValueError("Host tree symlink forbidden")
        if base.exists():
            for p in base.rglob("*"):
                if p.is_symlink(): raise ValueError("Host symlink forbidden")
                if p.is_file(): candidates.append(p)
    for p in host.iterdir():
        if p.is_symlink(): raise ValueError("Host root symlink forbidden")
        if p.is_file() and not (p.name.startswith("GATE_") and p.suffix==".json") and p.suffix!=".log":
            candidates.append(p)
    for p in sorted(set(candidates)):
        rel = p.relative_to(host).as_posix()
        if private(rel): raise ValueError("Private file inside captured host: " + rel)
        if any(x in SKIP for x in Path(rel).parts): continue
        result[rel] = p
    return result

def presentation_files(host,deferred_windows=()):
    from presentation_identity import inventory
    here=guard_dir() or Path(__file__).parent
    checker=here/'tools/check_presentation_imports.cjs'
    return inventory(host,host_files(host),checker,deferred_windows=deferred_windows)

def snapshot(root, c):
    host = safe(root,c["host"],False)
    files = {c["host"] + "/" + rel: sha(p.read_bytes()) for rel,p in host_files(host).items()}
    for rel in [c["storyboard"],*c.get("inputs",[])]:
        p = safe(root, rel, False)
        if p.is_file(): files[rel] = sha(p.read_bytes())
        elif p.exists(): raise ValueError("Declared inputs must be individual files: " + rel)
    # PROJECT identity is included. Operational logs and review records are not source.
    files["PROJECT.json"] = sha((root/"PROJECT.json").read_bytes())
    raw = json.dumps(files,sort_keys=True,separators=(",",":")).encode()
    return {"sha256":sha(raw),"files":files,
            "scope":"Byte inventory only; NOT presentation-import proof, provenance or approval"}

def render_identity(host, context, deferred_windows=()):
    host=Path(host).resolve()
    files={'host/'+rel:value for rel,value in presentation_files(host,deferred_windows=deferred_windows).items()}
    if not files:raise ValueError('Empty render input inventory')
    identity={'schema':'ledger.render-inputs.v1','deferred_windows':list(deferred_windows),'host_files':files,'context':{k:v for k,v in context.items() if k!='project_root'}}
    if context.get('project_root'):
        root=Path(context['project_root']).resolve();c=load_project(root)
        snap=snapshot(root,c)
        identity['project_inventory_sha256']=snap['sha256']
        if c.get('render_policy')=='ledger.single-candidate.v1':
            brief=read(safe(root,'CHANNEL_BRIEF.json'))
            # New whole-file review pointers are nonrecursive. Editorial content is not.
            identity['channel_brief_content_sha256']=sha(json.dumps({k:v for k,v in brief.items() if k!='evidence'},sort_keys=True,separators=(',',':')).encode())
        identity['project_inputs']={n:h for n,h in snap['files'].items() if not n.startswith(c['host']+'/') and n!='CHANNEL_BRIEF.json'}
    # Runtime tool identity is captured from the same complete export used for dispatch.
    here=guard_dir() or Path(__file__).parent
    identity['tools']={n:sha((here/n).read_bytes()) for n in ('project_workflow.py','channel_contract.py','production_guard.py') if (here/n).is_file()}
    identity['sha256']=sha(json.dumps(identity,sort_keys=True,separators=(',',':')).encode())
    return identity


def guard_dir():
    here = Path(__file__).resolve().parent
    candidates = [here]
    # Canonical production scripts and scanner assets are assembled by the manager;
    # never run the unassembled scripts/python/production subtree as a complete export.
    if len(here.parents) > 2:
        canonical = here.parents[2]
        if (canonical/"SYSTEM/front_build.py").is_file():
            candidates.insert(0, canonical/".work/AI2_Pipeline_Agent")
    for p in candidates:
        if (p/"production_guard.py").is_file() and (p/"tools/production-scan.cjs").is_file():
            return p
    return None

def checks(root, c, run_guard=True):
    issues = []
    def add(kind,code,detail,owner="AI2",action=""):
        issues.append({"kind":kind,"code":code,"detail":detail,"owner":owner,"next_action":action})
    if c.get("channel_contract"):
        if c["channel_contract"]!="ledger.channel-brief.v1":
            add("editorial","CHANNEL_CONTRACT_UNKNOWN","Unknown channel contract",owner="AI1",action="Recover the supported contract; do not silently ignore it")
        else:
            cm=channel_module();brief=cm.inspect(root,"plan")
            for err in brief["errors"]:
                add("editorial","CHANNEL_BRIEF_REQUIRED",err,owner="AI1",action="Complete the US-first hook/payoff/plain-language brief from research before production; the agent fills it, not the user")
            if not brief["errors"]:
                bf=cm.inspect(root,"before-final")
                for err in bf["errors"]:
                    add("evidence","CHANNEL_PHASE_RECEIPT_MISSING",err,owner="AI1" if "script_source_review" in err or "risky_visual_review" in err or "full_preview_av_review" in err else "AI2",action="Complete the ordered C11 channel phase receipt before final native gates")
    host = safe(root,c["host"],False)
    story = safe(root,c["storyboard"],False)
    if not host.is_dir(): add("engineering","HOST_MISSING",c["host"],action="Choose the explicit authored-SVG profile and exact pinned tooling; the retained skeleton is legacy compatibility, not a required cinema design")
    if not story.is_file(): add("engineering","STORYBOARD_MISSING",c["storyboard"],action="Supply the actual authored storyboard; do not invent a passing placeholder")
    expected = host.parent / "02_STORYBOARD.md"
    if story != expected:
        add("engineering","FINAL_STORYBOARD_PATH", "Current final gate reads host.parent/02_STORYBOARD.md",action="Arrange the real storyboard at that path, or implement and test an explicit path migration; do not bypass the gate")
    for rel in c.get("inputs",[]):
        if not safe(root,rel,False).is_file(): add("input","INPUT_MISSING",rel,action="Recover the declared original input")
    for name in ("package.json","props.draft.json","props.final.json","src/Root.tsx","src/Episode.tsx","src/data/timing.json","src/data/motion-plan.json","src/data/meta.json"):
        if not (host/name).is_file(): add("engineering","HOST_FILE_MISSING",name,action="Complete the final-capable host contract")
    if host.is_dir() and not any((host/n).is_file() for n in ("pnpm-lock.yaml","package-lock.json","yarn.lock")):
        add("engineering","LOCKFILE_MISSING","No lockfile",action="Restore the approved exact lockfile")
    # Detect concrete explicit final denials; not a general JS execution proof.
    if (host/"src").is_dir():
        for p in sorted((host/"src").rglob("*")):
            if p.is_file() and p.suffix in (".tsx",".ts",".js",".jsx"):
                text=p.read_text()
                if re.search(r"if\s*\(final\)\s*throw",text):
                    add("engineering","HOST_REJECTS_FINAL",p.relative_to(host).as_posix(),action="Implement and test a real final audio/presentation path; do not remove the throw without its replacement")
    meta_file=host/"src/data/meta.json"
    if meta_file.is_file():
        meta=read(meta_file)
        if meta.get("run_key")!=c["run_key"]:
            add("engineering","RUN_KEY_MISMATCH","PROJECT.json and host meta differ",action="Recover the correct project identity; do not relabel evidence")
        if (meta.get("width"),meta.get("height"))!=(1920,1080):
            add("engineering","LAYOUT_MISMATCH","Main layout must remain 1920x1080",action="Restore the canonical layout; use render scale for previews")
    g = guard_dir()
    reports = {}
    if run_guard and g and host.is_dir():
        sys.path.insert(0,str(g))
        try:
            import production_guard
            reports["diagnostic"] = production_guard.inspect(host,"diagnostic")
            reports["rollout"] = production_guard.inspect(host,"rollout")
            for err in reports["diagnostic"].get("errors",[]):
                add("hard_diagnostic","DIAGNOSTIC_GATE",err,action="Repair the specific source/data error before preview rendering")
            for err in reports["rollout"].get("rollout_blockers",[]):
                owner="AI1" if "Independent review" in err or "anchor not verified" in err or "alignment evidence" in err.lower() else "AI2"
                add("evidence","ROLLOUT_GATE",err,owner, "Collect current-source evidence within its actual scope; do not manufacture VERIFIED or reuse stale approval")
        finally:
            sys.path.pop(0)
    elif run_guard:
        add("engineering","GUARD_UNAVAILABLE","Shipped production guard not available",action="Run from the complete canonical toolchain or the complete exported AI2 package")
    return issues,reports

def cue_rows(host):
    p=host/"src/data/motion-plan.json"
    if not p.is_file(): return []
    plan=read(p)
    rows=[]
    for win,data in plan.get("windows",{}).items():
        for cue in data.get("quantity_cues",[]):
            rows.append({"window":win,"cue_id":cue.get("id"),"span_id":cue.get("span_id"),
                         "spoken_quote":cue.get("spoken_quote"),"display":cue.get("display"),
                         "candidate_master_seconds":cue.get("spoken_anchor_seconds"),
                         "recorded_anchor_status":cue.get("anchor_status"),
                         "review_result":None})
    return rows

def review_records(root,current,consent_mode):
    if consent_mode not in ("dispatch","evidence"):
        raise ValueError("Explicit current-consent verification mode required")
    records=[]
    folder=safe(root,".ledger/reviews",False)
    if folder.exists():
        if folder.is_symlink(): raise ValueError("Review directory symlink forbidden")
        for p in sorted(folder.glob("*.json")):
            p=safe(root,p.relative_to(root).as_posix())
            d=read(p)
            recordfile=safe(root,d["record_file"],False)
            authenticated=False;authorization=None
            if d.get('role')=='user':
                try:
                    from artifact_security import authorize_owner as verify_owner,authorization_kind
                    expected={'schema':'ledger.owner-authorization.v1','run_key':load_project(root)['run_key'],'scope':d['scope'],'artifact_sha256':d['source_inventory_sha256'] if d['scope'] in ('final-render-consent','candidate-render-consent') else (d.get('media_sha256') or d['record_sha256']),'record_sha256':d['record_sha256'],'source_inventory_sha256':d['source_inventory_sha256']}
                    authorization=verify_owner(d.get('owner_authorization'),expected,root,current_consent_mode=consent_mode)
                    authenticated=authorization==d.get('owner_authorization_id',d.get('owner_key_sha256'))
                except (OSError,ValueError,KeyError,TypeError):pass
            records.append({"id":p.stem,"role":d.get("role"),"scope":d.get("scope"),
                "current_source":d.get("source_inventory_sha256")==current,
                "record_integrity":recordfile.is_file() and sha(recordfile.read_bytes())==d.get("record_sha256") and (d.get("role")!="user" or authenticated),
                "media_sha256":d.get("media_sha256"),
                "media_integrity":(not d.get("media_file")) or (safe(root,d["media_file"],False).is_file() and sha(safe(root,d["media_file"]).read_bytes())==d.get("media_sha256")),
                "authenticity":authorization_kind(authorization) if authenticated else "UNVERIFIED_BY_CODE",
                "grants_final_gate_approval":False})
    return records

def status(root,run_guard=True,write=True):
    root=Path(root).resolve()
    # Status is informational and stage-aware. It never substitutes for load_project
    # in packet/delivery/record, nor falls back from malformed production state.
    project=safe(root,"PROJECT.json",False)
    if not project.exists():
        import offline_authoring as offline
        if safe(root,offline.CONFIG,False).exists():
            result=offline.resume_local(root) if offline.load(root)['schema']==offline.LOCAL_SCHEMA else offline.check(root)
            return {**result,"stage":"LOCAL_PROVISIONAL","next_owner":"ASSISTANT","next_action":"Follow the actual current chat task; prepare/revise local text only within that instruction. Formal entry remains separate.","final_render_approved":False,"publish_ready":False,"issues":[],"source_inventory":{},"guard_reports":{}}
        return {"schema":VERSION,"stage":"NOT_INITIALIZED","run_key":None,"next_owner":"ASSISTANT","next_action":"Read the actual task and retained inputs; choose local preparation or explicit official initialization. Do not request account state for unrelated local work.","final_render_approved":False,"publish_ready":False,"issues":[],"source_inventory":{},"guard_reports":{}}
    c=load_project(root)
    if safe(root,"OFFLINE_AUTHORING.json",False).exists():raise ValueError('Conflicting local/production identities; resolve explicitly, no fallback')
    snap=snapshot(root,c);issues,reports=checks(root,c,run_guard)
    try:
        from module_acceptance import current as accepted_modules
        module_rows=accepted_modules(root)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        module_rows=[{'module':'toolchain','accepted':False,'reason':str(exc)}]

    engineering=[i for i in issues if i["kind"] in ("engineering","input")]
    diag=[i for i in issues if i["kind"]=="hard_diagnostic"]
    evidence=[i for i in issues if i["kind"]=="evidence"]
    if any(i["kind"]=="editorial" for i in issues): stage="CHANNEL_BRIEF_REQUIRED"
    elif engineering: stage="ENGINEERING_BLOCKED_BEFORE_FINAL"
    elif diag: stage="SOURCE_REPAIR_REQUIRED"
    elif evidence: stage="REVIEW_EVIDENCE_REQUIRED"
    else: stage="FINAL_NATIVE_CHECKS_REQUIRED"
    priority = {"CHANNEL_BRIEF_REQUIRED": ("editorial",),
                "ENGINEERING_BLOCKED_BEFORE_FINAL": ("engineering", "input"),
                "SOURCE_REPAIR_REQUIRED": ("hard_diagnostic",),
                "REVIEW_EVIDENCE_REQUIRED": ("evidence",)}.get(stage, ())
    current_issue = next((i for i in issues if i["kind"] in priority), None)
    # Inventory is NOT the existing presentation baseline. Distinct names prevent false claims.
    d={"schema":VERSION,"run_key":c["run_key"],"stage":stage,
       "source_inventory":snap,"issues":issues,"guard_reports":reports,
       "review_records":review_records(root,snap["sha256"],"evidence"),
       "final_render_approved":False,"publish_ready":False,
       "not_run":["native final props/typecheck/build","final check.py remotion --final","render","listening","publication"],
       "next_owner":current_issue["owner"] if current_issue else "AI2",
       "next_action":current_issue["next_action"] if current_issue else "Run the unchanged native and final gates; this preflight alone is not a render permit"}
    import current_consent as CC
    if CC.project(root):d['authorization_mode']={'contract':CC.CONTRACT,'authentication':CC.LABEL,'limits':'Current scoped intent recorded by operator, not cryptographic identity or platform approval; no old scope/session transfer'}
    else:
        from manual_chat import mode,MODE,LABEL
        if mode()==MODE:d['authorization_mode']={'mode':MODE,'authentication':LABEL,'limits':'Chat provenance recorded by operator; human speaker NOT cryptographically authenticated; no malicious-agent containment'}
    d['production_module_acceptance']=module_rows
    d['unaccepted_production_modules']=[x['module'] for x in module_rows if not x['accepted']]
    delivered = safe(root,".ledger/DELIVERY.json",False)
    if delivered.is_file():
        valid=False;receipt={}
        try:
            receipt=read(delivered)
            if not isinstance(receipt,dict):raise ValueError('Malformed saved delivery')
            host=safe(root,c['host']);execution=receipt.get('render_execution_id','')
            if not isinstance(execution,str) or not re.fullmatch(r'[a-f0-9]{32}',execution):raise ValueError('Saved delivery execution identity missing')
            attempt_rel=c['host']+'/out/render-receipts/'+execution+'.json'
            if receipt.get('gate_file')!=attempt_rel:raise ValueError('Saved delivery must bind its original attempt, not the latest alias')
            g=safe(root,attempt_rel);raw=g.read_bytes();gate=json.loads(raw);e=gate.get('execution',{})
            media_rel=c['host']+'/out/guarded-episode.mp4';m=safe(root,media_rel)
            if (receipt.get('source_inventory_sha256')!=snap['sha256'] or receipt.get('media_file')!=media_rel
                    or receipt.get('gate_sha256')!=sha(raw) or receipt.get('media_sha256')!=sha(m.read_bytes())
                    or receipt.get('full_decode_passed') is not True or e.get('execution_id')!=execution
                    or e.get('output_file')!='out/guarded-episode.mp4' or e.get('output_sha256')!=receipt.get('media_sha256')
                    or gate.get('errors')!=[] or gate.get('result')!=('RENDERED_AWAITING_FULL_REVIEW' if c.get('render_policy')=='ledger.single-candidate.v1' else 'RECORDED_ROLLOUT_READY')
                    or gate.get('output_profile',{}).get('kind')!=('candidate' if c.get('render_policy')=='ledger.single-candidate.v1' else 'final')
                    or gate.get('render_output',{}).get('dimensions_verified') is not True):
                raise ValueError('Saved delivery source, final gate or media binding changed')
            refs=validate_render_completion(host,g)
            if receipt.get('terminal_evidence')!=refs:raise ValueError('Saved terminal evidence missing or changed; historical delivery is unverified')
            if c.get('render_policy')=='ledger.single-candidate.v1':
                verified=channel_module().inspect(root,'before-final')
                if verified['errors'] or receipt.get('acceptance_state')!='ACCEPTED_EXACT_CANDIDATE_BYTES':raise ValueError('Current whole-candidate acceptance missing')
                owner_record=receipt.get('owner_acceptance_record')
                if not isinstance(owner_record,dict):raise ValueError('Saved mode-verified owner record missing')
                channel_module().candidate_owner_acceptance(root,c,read(safe(root,'CHANNEL_BRIEF.json'))['evidence'],required_record=owner_record)
            valid=True
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
            d['delivery_receipt_state']='HISTORICAL_UNVERIFIED' if isinstance(receipt,dict) and 'terminal_evidence' not in receipt else 'STALE_OR_UNVERIFIED'
            issues.append({'kind':'evidence','code':'DELIVERY_TERMINAL_UNVERIFIED','detail':str(exc),'owner':'AI2',
                           'next_action':'Inspect the specific delivery validation failure and retained exclusion; do not upgrade history, unlock or retry automatically'})
            if not current_issue:
                stage=d['stage']='REVIEW_EVIDENCE_REQUIRED';d['next_owner']='AI2';d['next_action']=issues[-1]['next_action']
        d["delivery_receipt_current"]=valid
        if valid:d['delivery_receipt_state']='CURRENT_TERMINAL_VERIFIED'
        if valid and not issues:
            accepted=any(v.get("role")=="user" and v.get("scope")=="final-acceptance"
                         and v.get("current_source") and v.get("record_integrity")
                         and v.get("media_integrity") and v.get("media_sha256")==receipt["media_sha256"]
                         for v in d["review_records"])
            stage="ARCHIVE_READY_UNPUBLISHED" if accepted else "FINAL_MEDIA_REVIEW_REQUIRED"
            d["stage"]=stage
            d["next_owner"]="AI2" if accepted else "user/AI1"
            d["next_action"]="Archive the current source/media/review receipts; publication still needs separate consent" if accepted else "Review the delivered final media; retain the actual scope and media identity"
    if write:
        atomic(safe(root,".ledger/STATUS.json",False),js(d))
        lines=["# CONTINUE HERE — read PROJECT.json and .ledger/STATUS.json first", "",
               "Run Key: "+c["run_key"],"Stage: "+stage,"Source inventory: "+snap["sha256"],
               "Next owner: "+d["next_owner"],"Next action: "+d["next_action"],"",
               "Do not depend on chat memory. Recompute status after changes; this file is derived.",
               "Do not ask the user for technical timestamps, per-chapter approval, or repeated audit routing.",
               "No model retry, installation, paid call, final render or publication is authorized by this file.",
               "User acceptance, independent media review, source binding, exact word measurement and publication consent are different scopes.",
               "A reported review is not authentic just because a reviewer name appears in JSON.","","## Issues (fix engineering before requesting more listening)"]
        for i in issues: lines.append("- ["+i["kind"]+"] "+i["code"]+": "+i["detail"]+" | owner="+i["owner"]+" | "+i["next_action"])
        atomic(safe(root,"CONTINUE_HERE.md",False),("\n".join(lines)+"\n").encode())
    return d

def record(root,record_file,role,scope,media=None,intent_reference=None):
    root=Path(root).resolve();c=load_project(root)
    p=safe(root,record_file)
    if not p.is_file() or private(record_file): raise ValueError("A nonprivate review document is required")
    if role not in ("user","AI1","AI2"): raise ValueError("Unknown role")
    allowed={"user":{"preview-acceptance","final-acceptance","final-render-consent","candidate-render-consent","publication-consent","editorial-test-route"},
             "AI1":{"media-review","source-review","alignment-review"},"AI2":{"self-test"}}
    if scope not in allowed[role]: raise ValueError("Role/scope mismatch")
    if scope == 'editorial-test-route':
        import current_consent as C
        C.project(root, True) # Do not migrate legacy projects or use signature fallback.
        from research_bridge import strict_json
        document = C.editorial_exception(strict_json(p.read_bytes()), c['run_key'])
        if media or document['owner_message_reference'] != intent_reference:
            raise ValueError('Editorial exception needs its exact current owner message, not media approval')
    identity=snapshot(root,c)["sha256"]
    raw=p.read_bytes()
    d={"schema":VERSION,"role":role,"scope":scope,"record_file":record_file,
       "record_sha256":sha(raw),"source_inventory_sha256":identity,
       "media_sha256":None,"media_file":media,"authenticity":"UNVERIFIED_BY_CODE",
       "note":"Record of supplied evidence only; never edits motion-plan, approvals or guard status"}
    if media:
        m=safe(root,media)
        if m.suffix.lower() not in (".mp4",".webm",".mov",".mkv"): raise ValueError("Review media must be a video file")
        d["media_sha256"]=sha(m.read_bytes())
    elif scope in ("preview-acceptance","final-acceptance","media-review","publication-consent"):
        raise ValueError("Actual local media bytes are required for this review scope")
    if role=='user':
        from artifact_security import authorize_owner as verify_owner,authorization_kind
        expected={'schema':'ledger.owner-authorization.v1','run_key':c['run_key'],'scope':scope,'artifact_sha256':identity if scope in ('final-render-consent','candidate-render-consent') else (d['media_sha256'] or d['record_sha256']),'record_sha256':d['record_sha256'],'source_inventory_sha256':identity}
        import current_consent as C
        if C.project(root):
            if not intent_reference:raise ValueError('Current user intent reference required; no digital signature or old session needed')
            proof=C.make(expected,root,intent_reference)
        else:proof=read(safe(root,record_file+'.owner.json'))
        d['owner_authorization']=proof
        authorization=verify_owner(proof,expected,root,current_consent_mode="dispatch")
        d['authenticity']=authorization_kind(authorization)
        d['owner_authorization_id' if d['authenticity']!='OWNER_SIGNATURE_VERIFIED' else 'owner_key_sha256']=authorization
    # Exact same record is idempotent; no overwriting earlier records.
    key=sha(js(d)); dest=safe(root,".ledger/reviews/"+key+".json",False)
    if dest.exists() and dest.read_bytes()!=js(d): raise ValueError("Review record collision")
    if not dest.exists(): atomic(dest,js(d))
    if role=='user' and scope=='preview-acceptance':production_state_acceptance(root,'OPENING_SAMPLE_ACCEPTED',[dest.relative_to(root).as_posix()])
    return d

def production_state_acceptance(root,state,evidence):
    import workflow_state as W
    if W.read(root) is None:return  # Legacy project: no automatic migration.
    v=W.verify(root)
    if not v['consistent']:raise ValueError('Acceptance record retained, but STATE.json mismatch; repair before checkpoint')
    prior=list((W.read(root).get('evidence') or {}).keys())
    ev=list(dict.fromkeys(prior+list(evidence)))
    W.transition(root,state,'project acceptance checkpoint',ev)

def validate_render_completion(host,gate_path,allow_locked=False):
    """COMPLETED observations are not authority without a committed byte binding.
    No historical receipt upgrade, journal-state fallback or acceptance inference.
    """
    host=Path(host).resolve();gate_path=Path(gate_path)
    if not allow_locked and (host/'out/.render.lock').exists():raise ValueError('Render exclusion requires inspected recovery before media consumption')
    rel=gate_path.relative_to(host).as_posix();raw=safe(host,rel).read_bytes();gate=json.loads(raw);e=gate.get('execution',{})
    execution=e.get('execution_id','')
    if not isinstance(execution,str) or not re.fullmatch(r'[a-f0-9]{32}',execution) or e.get('schema')!='ledger.render-execution.v1' or e.get('status')!='COMPLETED' or e.get('completion_protocol')!='ledger.render-terminal.v1':
        raise ValueError('Committed terminal protocol required; historical COMPLETED is not authority')
    aliases={'out/guarded-episode.mp4':'out/GATE_PRODUCTION_READINESS.json','out/guarded-full-preview.mp4':'out/GATE_FULL_PREVIEW.json','out/guarded-diagnostic.mp4':'out/GATE_PRODUCTION_READINESS.json'}
    output=e.get('output_file');expected_attempt='out/render-receipts/'+execution+'.json'
    if output not in aliases or rel not in (expected_attempt,aliases[output]):raise ValueError('Unexpected terminal observation path')
    journal_rel='out/.render-promotion-'+execution+'.json'
    if e.get('promotion_journal')!=journal_rel:raise ValueError('Terminal journal reference mismatch')
    journal_path=safe(host,journal_rel);journal_raw=journal_path.read_bytes();j=json.loads(journal_raw);receipt_sha=sha(raw)
    if (j.get('schema')!='ledger.render-promotion.v2' or j.get('state')!='COMMITTED' or j.get('execution_id')!=execution
            or j.get('receipt_sha256')!=receipt_sha or j.get('output')!=output
            or j.get('candidate_sha256')!=e.get('output_sha256') or j.get('output_bytes')!=e.get('output_bytes')
            or j.get('launch_sha256')!=e.get('launch_sha256')
            or not isinstance(e.get('launch_sha256'),str) or not re.fullmatch(r'[a-f0-9]{64}',e['launch_sha256'])
            or j.get('receipt_files')!={'attempt':expected_attempt,'alias':aliases[output]}):
        raise ValueError('Uncommitted, aborted, or rebound terminal execution')
    attempt=safe(host,expected_attempt);media=safe(host,output)
    if (sha(attempt.read_bytes())!=receipt_sha or type(e.get('output_bytes')) is not int or e['output_bytes']<=0
            or media.stat().st_size!=e['output_bytes'] or sha(media.read_bytes())!=e.get('output_sha256')):
        raise ValueError('Committed render receipt/media bytes changed')
    # Decode and hash the SAME captured bytes. Revalidate at the consumer boundary;
    # the second observation is only a stability check, never replacement authority.
    if read(journal_path)!=j or journal_path.read_bytes()!=journal_raw or gate_path.read_bytes()!=raw or attempt.read_bytes()!=raw:
        raise ValueError('Terminal evidence changed during validation')
    if not allow_locked and (host/'out/.render.lock').exists():raise ValueError('Render exclusion changed during validation')
    return [{'file':journal_rel,'sha256':sha(journal_raw)},{'file':expected_attempt,'sha256':receipt_sha}]


def delivery(root, media, gate_file):
    """Check an existing final file. Never renders or grants publication permission."""
    root=Path(root).resolve();c=load_project(root)
    m=safe(root,media);g=safe(root,gate_file)
    if not m.is_file() or m.suffix.lower() not in (".mp4",".webm",".mov",".mkv"):
        raise ValueError("An existing final video is required")
    gate_sha=sha(g.read_bytes());gate=read(g)
    candidate=c.get("render_policy")=="ledger.single-candidate.v1"
    expected_result="RENDERED_AWAITING_FULL_REVIEW" if candidate else "RECORDED_ROLLOUT_READY"
    expected_kind="candidate" if candidate else "final"
    if candidate and gate.get("candidate_policy")!="ledger.single-candidate.v1":raise ValueError("Historical/diagnostic executions cannot be promoted")
    if gate.get("errors")!=[] or gate.get("result")!=expected_result or gate.get("output_profile",{}).get("kind")!=expected_kind or gate.get("render_output",{}).get("dimensions_verified") is not True:
        raise ValueError("A successful existing final guard receipt is required")
    d=status(root)
    if d["issues"] or d.get("guard_reports",{}).get("rollout",{}).get("result")!="RECORDED_ROLLOUT_READY":
        raise ValueError("Current source is not rollout-ready; old delivery records cannot waive current gates")
    before=sha(m.read_bytes());identity=d["source_inventory"]["sha256"]
    execution=gate.get('execution')
    if not isinstance(execution,dict) or execution.get('schema')!='ledger.render-execution.v1' or execution.get('status')!='COMPLETED':
        raise ValueError('Final delivery needs a completed exact render-execution binding; historical gates are not silently upgraded')
    if not re.fullmatch(r'[0-9a-f]{32}',execution.get('execution_id','')):
        raise ValueError('Render execution identity missing')
    host=safe(root,c['host'])
    attempt_rel=c['host']+'/out/render-receipts/'+execution['execution_id']+'.json'
    original_attempt=safe(root,attempt_rel)
    if not original_attempt.is_file() or sha(original_attempt.read_bytes())!=gate_sha:
        raise ValueError('Final gate differs from retained original per-attempt execution receipt')
    terminal_evidence=validate_render_completion(host,original_attempt)
    # The mutable latest-attempt alias is never the durable delivery authority.
    gate_file=attempt_rel;g=original_attempt
    expected_media=c['host']+'/out/guarded-episode.mp4'
    if media!=expected_media or execution.get('output_file')!='out/guarded-episode.mp4' or execution.get('output_sha256')!=before:
        raise ValueError('Final media does not match the exact guarded render output')
    context=channel_module().render_context(host,'before-final')
    if candidate:
        channel_module().candidate_execution_check(root,c,read(safe(root,'CHANNEL_BRIEF.json'))['evidence'])
        from module_acceptance import require as require_modules
        require_modules(root)
        # Recheck actual final engineering and timing, without calling any renderer.
        here=guard_dir()
        if here is None:raise ValueError('Prepared canonical production tools required')
        final_check=subprocess.run([sys.executable,str(here/'check.py'),'remotion',str(host),str(host.parent/'02_STORYBOARD.md'),'--final','--report-dir',str(host/'out')],cwd=host)
        if final_check.returncode:raise ValueError('Current final engineering gate failed')
        current=execution['input_scope'] # exact source/tool identity separately validated above; only review pointers may change
    else:current=render_identity(host,context)
    if execution.get('inputs_sha256')!=current['sha256'] or execution.get('renderer_exit')!=0:
        raise ValueError('Final render inputs changed or renderer did not complete')
    result=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(m)],text=True,capture_output=True,timeout=120)
    if result.returncode: raise ValueError("Final media probe failed")
    probe=json.loads(result.stdout);videos=[x for x in probe.get("streams",[]) if x.get("codec_type")=="video"];audios=[x for x in probe.get("streams",[]) if x.get("codec_type")=="audio"]
    if len(videos)!=1 or (videos[0].get("width"),videos[0].get("height"))!=(1920,1080) or not audios:
        raise ValueError("Final output must contain one 1920x1080 video and actual audio")
    timing=read(safe(root,c["host"]+"/src/data/timing.json"))
    fps=float(Fraction(videos[0].get("avg_frame_rate","0")))
    if abs(fps-float(timing["fps"]))>0.001: raise ValueError("Final FPS differs from authoritative timing")
    duration=float(probe.get("format",{}).get("duration",0));expected=float(timing["audio"]["duration_seconds"])
    if abs(duration-expected)>2/fps: raise ValueError("Final duration differs by more than two video frames")
    decode=subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(m),"-map","0:v:0","-map","0:a:0","-f","null","-"],text=True,capture_output=True,timeout=max(120,int(duration*6)))
    if decode.returncode or decode.stderr.strip(): raise ValueError("Full final decode failed")
    if before!=sha(m.read_bytes()) or gate_sha!=sha(g.read_bytes()) or identity!=snapshot(root,c)["sha256"]:
        raise ValueError("Source/media changed during final validation")
    if validate_render_completion(host,original_attempt)!=terminal_evidence:raise ValueError('Terminal decision changed during final validation')
    if candidate:channel_module().candidate_execution_check(root,c,read(safe(root,'CHANNEL_BRIEF.json'))['evidence'])
    receipt={"schema":VERSION,"source_inventory_sha256":identity,"media_file":media,
             "media_sha256":before,"gate_file":gate_file,"gate_sha256":sha(g.read_bytes()),
             "probe":probe,"full_decode_passed":True,"listening":"NOT_PERFORMED_BY_THIS_COMMAND",
             "source_to_render_execution_authenticity":"LOCAL_EXECUTION_HASH_BOUND_NOT_TAMPER_PROOF",
             "render_execution_id":execution["execution_id"],"terminal_evidence":terminal_evidence,"publish_ready":False,
             "acceptance_state":"ACCEPTED_EXACT_CANDIDATE_BYTES" if candidate else "ACCEPTED_EXISTING_FINAL",
             "whole_review_evidence":read(safe(root,"CHANNEL_BRIEF.json")).get("evidence",{}) if candidate else {}}
    if candidate:receipt["owner_acceptance_record"]=channel_module().candidate_owner_acceptance(root,c,receipt["whole_review_evidence"])
    dest=safe(root,".ledger/DELIVERY.json",False)
    if dest.exists():
        if read(dest)!=receipt: raise ValueError("Preserve the existing delivery receipt; use a new project revision for another final")
    else: atomic(dest,js(receipt))
    if candidate:production_state_acceptance(root,'CANDIDATE_COMMITTED',['.ledger/DELIVERY.json'])
    return receipt


def packet(root,out,media=None,review_phase=None,execution_receipt=None):
    root=Path(root).resolve();c=load_project(root)
    out=Path(out).resolve()
    if out.exists(): raise ValueError("Packet destination already exists")
    if out.is_relative_to(root): raise ValueError("Write packets outside the project to avoid recursive identities")
    s=status(root)
    payload={}
    for rel in s["source_inventory"]["files"]:
        p=safe(root,rel)
        if not p.is_file() or private(rel): raise ValueError("Unsafe packet member")
        raw=p.read_bytes()
        if sha(raw)!=s["source_inventory"]["files"][rel]: raise ValueError("Source changed during packet creation")
        payload["PROJECT/"+rel]=raw
    # Keep existing recorded evidence, but never convert it into approval.
    for p in (root/".ledger").rglob("*"):
        if p.is_symlink(): raise ValueError("Symlink in project state")
        if p.is_file():
            rel=p.relative_to(root).as_posix()
            if private(rel): raise ValueError("Private state file")
            payload["PROJECT/"+rel]=p.read_bytes()
    payload["PROJECT/CONTINUE_HERE.md"]=(root/"CONTINUE_HERE.md").read_bytes()
    media_sha=None
    if media:
        m=safe(root,media)
        if not m.is_file() or m.suffix.lower() not in (".mp4",".webm",".mov",".mkv"):
            raise ValueError("Existing local video is required")
        raw=m.read_bytes();media_sha=sha(raw);payload["PROJECT/"+media]=raw
    # Include the original supplied review documents referenced by state records.
    for p in (root/".ledger/reviews").glob("*.json") if (root/".ledger/reviews").is_dir() else []:
        d=read(p);rel=d["record_file"];q=safe(root,rel)
        if private(rel) or sha(q.read_bytes())!=d["record_sha256"]: raise ValueError("Review document changed")
        payload["PROJECT/"+rel]=q.read_bytes()
        if d.get('role')=='user':
            from current_consent import CONTRACT
            embedded=d.get('owner_authorization')
            if isinstance(embedded,dict) and embedded.get('schema')==CONTRACT:
                # Embedded proof is already carried in the original .ledger record.
                # Revalidate through the shared consumer; never invent a legacy sidecar.
                rows=review_records(root,s['source_inventory']['sha256'],"evidence")
                row=next((v for v in rows if v['id']==p.stem),None)
                if not row or not row['record_integrity'] or not row['media_integrity']:
                    raise ValueError('Embedded current-consent proof invalid or expired')
            else:
                # Legacy records retain their original supplied sidecar requirement.
                proof=safe(root,rel+'.owner.json')
                if read(proof)!=embedded:raise ValueError('Owner proof changed')
                payload['PROJECT/'+rel+'.owner.json']=proof.read_bytes()
        if d.get("media_file"):
            rel=d["media_file"];q=safe(root,rel)
            if private(rel) or sha(q.read_bytes())!=d["media_sha256"]:
                raise ValueError("Recorded review media changed")
            payload["PROJECT/"+rel]=q.read_bytes()
    # Carry the bounded explicit evidence closure, not arbitrary output/workspace trees.
    def include_bound(ref,label):
        if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:
            raise ValueError('Invalid bound packet evidence: '+label)
        rel=ref['file'];q=safe(root,rel)
        if private(rel) or not q.is_file():raise ValueError('Unsafe packet evidence: '+label)
        raw=q.read_bytes()
        if sha(raw)!=ref['sha256']:raise ValueError('Changed packet evidence: '+label)
        key='PROJECT/'+rel
        if key in payload and payload[key]!=raw:raise ValueError('Packet input identity collision: '+label)
        payload[key]=raw
        return q
    for name,ref in c.get('authoritative',{}).items():include_bound(ref,'authoritative '+name)
    if c.get('research_pack'):include_bound(c['research_pack'],'original research pack')
    if c.get('channel_contract'):
        brief=read(safe(root,'CHANNEL_BRIEF.json'))
        for name,ref in brief.get('evidence',{}).items():
            receipt=read(include_bound(ref,name))
            visual_raw=None;visual_normalized=None
            if name=='risky_visual_review' and c.get('render_policy')=='ledger.single-candidate.v1':
                visual_normalized={c['host']+'/'+n:h for n,h in presentation_files(safe(root,c['host'])).items()}
                visual_normalized[c['storyboard']]=sha(safe(root,c['storyboard']).read_bytes())
                visual_raw=receipt.get('raw_input_hashes')
                if (receipt.get('covered_input_hashes')!=visual_normalized or not isinstance(visual_raw,dict)
                        or visual_raw!={n:sha(safe(root,n).read_bytes()) for n in visual_normalized}):
                    raise ValueError('Exact raw and normalized visual review bindings required; do not migrate old receipts')
            for item in receipt.get('inputs',[]):
                if visual_raw is not None and item['file'] in visual_raw:
                    if item['sha256']!=visual_normalized[item['file']]:raise ValueError('Changed normalized visual review input')
                    # Use the explicit RAW hash already recorded in the supplied review.
                    # include_bound itself remains strict for every copied evidence byte.
                    include_bound({'file':item['file'],'sha256':visual_raw[item['file']]},name+' exact raw input')
                else:include_bound(item,name+' input')
                if item['file'].startswith(c['host']+'/out/render-receipts/'):
                    # Preserve original sample/candidate terminal decision, not just JSON claims.
                    for terminal in validate_render_completion(safe(root,c['host']),safe(root,item['file'])):
                        include_bound({'file':c['host']+'/'+terminal['file'],'sha256':terminal['sha256']},name+' terminal')
        if any(name in brief.get('evidence',{}) for name in ('full_preview_av_review','owner_preview_acceptance')):
            gate_rel=c['host']+'/out/GATE_FULL_PREVIEW.json';gate_path=safe(root,gate_rel,False)
            if gate_path.is_file():
                payload['PROJECT/'+gate_rel]=gate_path.read_bytes()
                for ref in validate_render_completion(safe(root,c['host']),gate_path):
                    include_bound({'file':c['host']+'/'+ref['file'],'sha256':ref['sha256']},'preview terminal decision')
            elif c.get('execution_contract')=='ledger.render-execution.v1':raise ValueError('Missing original preview execution evidence')
    if c.get('render_policy')=='ledger.single-candidate.v1' and media==c['host']+'/out/guarded-episode.mp4':
        # Whole AV review needs original completion evidence BEFORE acceptance exists.
        host=safe(root,c['host']);candidate_gate=safe(host,'out/GATE_PRODUCTION_READINESS.json')
        observed=read(candidate_gate)
        if observed.get('candidate_policy')!='ledger.single-candidate.v1' or observed.get('result')!='RENDERED_AWAITING_FULL_REVIEW':raise ValueError('Actual pending single-candidate execution required for review packet')
        include_bound({'file':c['host']+'/out/GATE_PRODUCTION_READINESS.json','sha256':sha(candidate_gate.read_bytes())},'candidate alias')
        for terminal in validate_render_completion(host,candidate_gate):
            include_bound({'file':c['host']+'/'+terminal['file'],'sha256':terminal['sha256']},'candidate terminal')
    delivered=safe(root,'.ledger/DELIVERY.json',False)
    if delivered.is_file():
        receipt=read(delivered)
        include_bound({'file':receipt['gate_file'],'sha256':receipt['gate_sha256']},'final execution')
        terminal=validate_render_completion(safe(root,c['host']),safe(root,receipt['gate_file']))
        if receipt.get('terminal_evidence')!=terminal:raise ValueError('Final delivery terminal evidence changed or missing')
        for ref in terminal:
            include_bound({'file':c['host']+'/'+ref['file'],'sha256':ref['sha256']},'final terminal decision')
        if media and receipt.get('media_file')==media:
            include_bound({'file':media,'sha256':receipt['media_sha256']},'final delivery media')
    host=safe(root,c['host'],False);prefix=c['host']+'/'
    queue=[];seen={}
    def host_ref(ref,label):
        if not isinstance(ref,dict) or set(ref)!={'file','sha256'}:raise ValueError('Hash-bound active '+label+' evidence required')
        queue.append(({'file':prefix+ref['file'],'sha256':ref['sha256']},label))
    planpath=safe(root,prefix+'src/data/motion-plan.json',False)
    plan=read(planpath) if planpath.is_file() else {}
    alignment=plan.get('production_readiness',{}).get('alignment')
    if alignment:host_ref(alignment,'alignment')
    approval=plan.get('sample_approval')
    if approval:
        host_ref({'file':approval.get('sample_file'),'sha256':approval.get('sample_sha256')},'sample media')
        review=approval.get('independent_review')
        if review:host_ref({'file':review.get('record_file'),'sha256':review.get('record_sha256')},'sample review')
    policy=safe(root,prefix+'render-policy.json',False)
    if policy.is_file():
        config=read(policy)
        if config.get('mode')=='reviewed-estimate@1':
            record_path=safe(root,prefix+config['record_file'])
            record=read(record_path)
            host_ref({'file':config['record_file'],'sha256':sha(record_path.read_bytes())},'reviewed-estimate record')
            for key in ('reviewed_video','review_report','provider_response','owner_consent','source_delta'):host_ref(record.get(key),'reviewed-estimate '+key)
    metapath=safe(root,prefix+'src/data/meta.json',False)
    meta=read(metapath) if metapath.is_file() else {};exception=meta.get('runtime_exception')
    if isinstance(exception,dict):host_ref(exception.get('owner_consent'),'short-runtime consent')
    for name in ('01_SCRIPT.text-lock.json','01_SCRIPT.listen-lock.json','01_SCRIPT.short-plan.json'):
        p=safe(root,name,False)
        if p.is_file():
            queue.append(({'file':name,'sha256':sha(p.read_bytes())},'script lock'))
            d=read(p)
            # Adaptive Text Lock is unusable after restore without its hash-bound
            # plan. Preserve original bytes; do not regenerate a planning record.
            if name=='01_SCRIPT.text-lock.json' and d.get('duration_plan_sha256'):
                queue.append(({'file':'01_SCRIPT.duration-plan.json','sha256':d['duration_plan_sha256']},'Text Lock duration plan'))
            for key in ('audit','receipt'):
                if d.get(key):queue.append((d[key],'script '+key))
    while queue:
        ref,label=queue.pop(0);name=ref['file']
        if name in seen:
            if seen[name]!=ref['sha256']:raise ValueError('Conflicting active evidence hashes: '+name)
            continue
        seen[name]=ref['sha256'];p=include_bound(ref,label)
        if p.suffix=='.json':
            data=read(p)
            # These are the known schemas with nested artifact references, not arbitrary JSON paths.
            if data.get('schema') in ('time-and-ledger.prelisten.v1','time-and-ledger.listen.v1'):
                base=p.parent.relative_to(root)
                for key in ('audio','review_report','synthesis_settings'):
                    item=data.get(key)
                    if item:queue.append(({'file':(base/item['path']).as_posix(),'sha256':item['sha256']},'listening '+key))
            def nested(value):
                if isinstance(value,dict):
                    if set(value)=={'file','sha256'}:
                        # Active host policy/review records use host-relative refs;
                        # project script/review receipts use project-relative refs.
                        scope=prefix if name.startswith(prefix) else ''
                        queue.append(({'file':scope+value['file'],'sha256':value['sha256']},'nested active evidence'))
                    else:
                        for child in value.values():nested(child)
                elif isinstance(value,list):
                    for child in value:nested(child)
            nested(data)
            for item in data.get('evidence_refs',[]):
                if not isinstance(item,dict) or set(item)!={'file','sha256'}:raise ValueError('Invalid nested evidence reference')
                queue.append(({'file':prefix+item['file'],'sha256':item['sha256']},'declared nested evidence'))
    from continuation_state import acquisition_state,review_request
    operational=acquisition_state(root,c,payload,safe,private)
    missing=[rel for rel in [c['storyboard'],*c.get('inputs',[])] if not safe(root,rel,False).is_file()]
    if not host.is_dir():missing.append(c['host'])
    if not planpath.is_file():missing.append(prefix+'src/data/motion-plan.json')
    if not metapath.is_file():missing.append(prefix+'src/data/meta.json')
    phase=review_phase or ('whole-candidate' if media==prefix+'out/guarded-episode.mp4' else 'opening' if media==prefix+'out/guarded-diagnostic.mp4' else 'source' if planpath.is_file() and not media else 'checkpoint')
    if phase not in ('checkpoint','source','opening','whole-candidate'):raise ValueError('Unknown packet review phase')
    keys=list(plan.get('windows',{}));scope='source' if phase=='source' else None;attempt=None
    if phase in ('opening','whole-candidate'):
        expected_media=prefix+('out/guarded-diagnostic.mp4' if phase=='opening' else 'out/guarded-episode.mp4')
        if media!=expected_media:raise ValueError('Review phase requires the exact existing media path')
        candidates=[safe(root,execution_receipt)] if execution_receipt else list((host/'out/render-receipts').glob('*.json'))
        matches=[]
        for candidate in candidates:
            record=read(candidate);e=record.get('execution',{})
            if e.get('output_file')==media[len(prefix):] and e.get('output_sha256')==media_sha and e.get('status')=='COMPLETED':matches.append(candidate)
        if len(matches)!=1:raise ValueError('Select exactly one original immutable execution receipt for this media')
        attempt=matches[0];record=read(attempt)
        include_bound({'file':attempt.relative_to(root).as_posix(),'sha256':sha(attempt.read_bytes())},'review immutable execution')
        for terminal in validate_render_completion(host,attempt):include_bound({'file':prefix+terminal['file'],'sha256':terminal['sha256']},'review terminal')
        if phase=='opening':
            cmd=record['execution'].get('command',[]);ranges=[x.split('=',1)[1] for x in cmd if isinstance(x,str) and x.startswith('--frames=')]
            fps=read(safe(root,prefix+'src/data/timing.json'))['fps']
            if len(ranges)!=1 or not re.fullmatch(r'0-\d+',ranges[0]) or int(ranges[0].split('-')[1])+1>float(fps)*60:raise ValueError('Opening packet requires actual frame-zero <=60s execution')
            keys=record.get('production_profile',{}).get('coverage',{}).get('checked_windows')
            if c.get('silent_comprehension_policy') and (not isinstance(keys,list) or not keys or keys!=list(plan.get('windows',{}))[:len(keys)]):raise ValueError('Actual opening checked-window coverage required, not future-window inference')
            keys=keys or [];scope='opening-sample'
        else:scope='whole-candidate'
    identity={'source_inventory_sha256':s['source_inventory']['sha256'],'media_file':media,'media_sha256':media_sha,
              'execution_receipt':{'file':attempt.relative_to(root).as_posix(),'sha256':sha(attempt.read_bytes())} if attempt else None,'publish_ready':False}
    request,rubric=review_request(phase,keys,scope,identity,bool(c.get('silent_comprehension_policy')))
    payload['REVIEW/REQUEST.json']=js(request);payload['REVIEW/REQUEST.md']=rubric.encode()
    payload['REVIEW/ACQUISITION_STATE.json']=js(operational)
    payload['REVIEW/CONTINUATION.json']=js({'evidence_closure':'ALL_ACTIVE_REFERENCES_RESOLVED','continuation_complete':False,
        'project_inventory_complete':True,'continuation_kind':'BOUNDED_CHECKPOINT_EXTERNAL_REQUIREMENTS_DECLARED',
        'evidence_files':sorted(seen),'missing_or_pending':sorted(set(missing+operational['missing_inputs'])),
        'next_action':s['next_action'],'external_requirements':(['Actual current scoped user intent; packet is not permission and cannot authenticate its human origin','Prepared runtime and local alignment model when selected'] if c.get('authorization_contract')=='ledger.current-chat-consent.v1' else ['Current applicable owner/session/usage-head and module records','Prepared runtime and local alignment model when selected']),
        'acquisition_workspaces':operational['workspaces'],'authorization':'NO_NEW_GRANTS'})
    payload['REVIEW/CUES.json']=js(cue_rows(host))
    payload['REVIEW/IDENTITY.json']=js(identity)
    # Operational state must remain stable across the collection, not just presentation source.
    again={};after=acquisition_state(root,c,again,safe,private)
    if after!=operational:raise ValueError('Acquisition state changed during checkpoint; no packet committed')
    # Check again at the end. Snapshotting is not a hostile concurrent-writer sandbox.
    if snapshot(root,c)["sha256"]!=s["source_inventory"]["sha256"]: raise ValueError("Source changed while collecting packet")
    # A file excluded by acquisition selection cannot sneak in via declared inputs/evidence.
    for item in operational['workspaces']:
        for rel in item['excluded_files']:
            if 'PROJECT/'+rel in payload:raise ValueError('Excluded operational artifact selected through another packet path: '+rel)
    # Every PROJECT payload route is screened before ZIP commit, including active evidence.
    # Original bytes/hashes are never redacted or rewritten to bypass this boundary.
    for name,raw in payload.items():
        if name.startswith('PROJECT/'):screen_bytes(name[len('PROJECT/'):],raw)
    manifest={n:{"bytes":len(b),"sha256":sha(b)} for n,b in sorted(payload.items())}
    payload["MANIFEST.json"]=js({"format":1,"files":manifest,"self_excluded":True})
    out.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".packet-",dir=out.parent);os.close(fd)
    try:
        with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
            for n,b in sorted(payload.items()): z.writestr(n,b)
        with zipfile.ZipFile(tmp) as z:
            if z.testzip(): raise ValueError("Packet CRC failure")
        os.replace(tmp,out)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return {"packet":str(out),"files":len(payload),"source_inventory_sha256":s["source_inventory"]["sha256"],"media_included":bool(media),"publish_ready":False}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    q=sub.add_parser("init");q.add_argument("root");q.add_argument("--host",default="04_REMOTION_EPISODE");q.add_argument("--storyboard",default="02_STORYBOARD.md");q.add_argument("--run-key",required=True);q.add_argument("--input",action="append",default=[]);q.add_argument("--legacy-workflow",action="store_true",help="Explicit compatibility import only; new channel projects require the brief")
    q.add_argument("--client-profile",help="Explicit validated client profile JSON; default is current Time And Ledger contract")
    q=sub.add_parser("migrate-profile",help="Explicit rc1-shaped current-channel profile migration; no media changes or approval transfer")
    q.add_argument("root");q.add_argument("--from-project-sha256",required=True);q.add_argument("--current-channel",action="store_true",required=True,help="Explicitly select current-channel policy; no other-client inference")
    q=sub.add_parser("status");q.add_argument("root");q.add_argument("--details",action="store_true")
    q=sub.add_parser("delivery");q.add_argument("root");q.add_argument("--media",required=True);q.add_argument("--gate",required=True)
    q=sub.add_parser("record");q.add_argument("root");q.add_argument("--file",required=True);q.add_argument("--role",required=True);q.add_argument("--scope",required=True);q.add_argument("--media");q.add_argument("--intent-ref")
    q=sub.add_parser("packet");q.add_argument("root");q.add_argument("--out",required=True);q.add_argument("--media");q.add_argument("--review-phase",choices=["checkpoint","source","opening","whole-candidate"]);q.add_argument("--execution-receipt")
    q=sub.add_parser('attach-research');q.add_argument('root');q.add_argument('--pack');q.add_argument('--local-brief');q.add_argument('--local-outline')
    q=sub.add_parser("init-local",help="Create/resume local research and artifacts only; no official identity or grant");q.add_argument("root");q.add_argument("--brief",required=True);q.add_argument("--outline",required=True);q.add_argument("--script",required=True);q.add_argument("--visual-treatment",required=True)
    q=sub.add_parser("resume-local",help="Read-only restart from the exact registered local artifacts");q.add_argument("root")
    q=sub.add_parser("prepare-offline",help="Ledger-independent provisional preparation, not formal production");q.add_argument("root");q.add_argument("--brief",required=True);q.add_argument("--outline",required=True)
    q=sub.add_parser("check-offline");q.add_argument("root")
    q=sub.add_parser("record-offline-draft");q.add_argument("root");q.add_argument("--file",required=True)
    a=p.parse_args(argv)
    try:
        root=Path(a.root).resolve()
        if a.command in ("prepare-offline","check-offline","record-offline-draft","init-local","resume-local"):
            import offline_authoring as offline
            if a.command=="init-local": d=offline.init_local(root,a.brief,a.outline,a.script,a.visual_treatment)
            elif a.command=="resume-local": d=offline.resume_local(root)
            elif a.command=="prepare-offline": d=offline.prepare(root,a.brief,a.outline)
            elif a.command=="check-offline": d=offline.check(root)
            else: d=offline.record_draft(root,a.file)
        elif a.command=="init": d=init(root,a.host,a.storyboard,a.run_key,a.input,channel_contract=not a.legacy_workflow,client_profile=a.client_profile)
        elif a.command=="migrate-profile": d=migrate_profile(root,a.from_project_sha256)
        elif a.command=="attach-research": d=attach_research(root,a.pack,local_brief=a.local_brief,local_outline=a.local_outline)
        elif a.command=="status":
            full=status(root,write=False);d=full if a.details else {k:v for k,v in full.items() if k not in ("source_inventory","guard_reports","issues")}
            d["issues_count"]=len(full["issues"])
            d["details_command"]="python run.py project status PROJECT --details";d["read_only"]=True
        elif a.command=="delivery": d=delivery(root,a.media,a.gate)
        elif a.command=="record": d=record(root,a.file,a.role,a.scope,a.media,a.intent_ref)
        else: d=packet(root,a.out,a.media,a.review_phase,a.execution_receipt)
        print(json.dumps(d,ensure_ascii=False,indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError,AttributeError,UnicodeError,zipfile.BadZipFile,subprocess.SubprocessError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr);return 1

if __name__=="__main__": raise SystemExit(main())
