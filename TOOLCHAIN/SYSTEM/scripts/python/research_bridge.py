"""Offline research-to-story consistency checks. No truth, review or production certification.
Uses existing EpisodePack, Research Brief, Claim Ledger and Decision Log; no tracker.
"""
import csv_io
import hashlib
import io
import json
import math
import re
import stat
import sys
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# Standalone role tools share registered modules with their enclosing role root.
# Canonical sources keep their original import path; no environment/mode fallback.
_role_tools=Path(__file__).resolve().parent
if _role_tools.name=='TOOLS' and (_role_tools.parent/'kit.py').is_file() and (_role_tools.parent/'locked_setup.py').is_file():
    sys.path.insert(0,str(_role_tools.parent))

SCHEMA = 'ledger.research-story.v1'
DECISION_SCHEMA = 'ledger.topic-decision.v1'
SELECTION_POLICY = 'audience-selection.v1'
LABELS = {'unanswered_question', 'alleged_correction', 'personal_experience',
          'specific_endorsement', 'irrelevant_joke', 'ambiguous'}
MAX_MEMBER = 12 * 1024 * 1024
MAX_PACK = 64 * 1024 * 1024


def need(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())

def evidence_status(value):
    """UNVERIFIED and UNRESOLVED are equivalent, never SUPPORTED."""
    return 'UNRESOLVED' if value in {'UNVERIFIED', 'UNRESOLVED'} else value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def strict_json(raw):
    def pairs(items):
        out = {}
        for k, v in items:
            need(k not in out, 'Duplicate JSON key: ' + k)
            out[k] = v
        return out
    def invalid(value):
        raise ValueError('Nonfinite JSON: ' + value)
    def finite(value):
        result = float(value)
        need(math.isfinite(result), 'Nonfinite JSON numeric overflow')
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid, parse_float=finite)


def section(raw, heading):
    content = raw.decode('utf-8') if isinstance(raw, bytes) else raw
    marker = '## ' + heading
    need(content.splitlines().count(marker) == 1, 'Exactly one section required: ' + heading)
    tail = content.split(marker + '\n', 1)[1]
    match = re.match(r'\s*```json\n(.*?)\n```(?:\n|$)', tail, re.S)
    need(match is not None, 'Section requires one JSON block: ' + heading)
    result = strict_json(match.group(1))
    need(isinstance(result, dict), 'Section must be an object: ' + heading)
    return result


def review(row):
    need(isinstance(row, dict), 'Review provenance object required')
    need(row.get('status') in {'UNTESTED', 'REVIEWED', 'REVISION_NEEDED'}, 'Unknown review status')
    need(row.get('method') in {'AGENT', 'MODEL_ASSISTED', 'HUMAN', 'NOT_REVIEWED'}, 'Review method required')
    need(text(row.get('limitations')), 'Review limitations required')
    if row['status'] != 'UNTESTED':
        need(text(row.get('reviewer_id')) and row['method'] != 'NOT_REVIEWED', 'Actual declared reviewer provenance required')
    # Declared IDs/methods are not authenticated; never infer independent human review.


def unique(rows, name):
    need(isinstance(rows, list), name + ' must be a list')
    out = {}
    for row in rows:
        need(isinstance(row, dict) and text(row.get('id')), name + ' needs IDs')
        need(row['id'] not in out, 'Duplicate ' + name + ' ID')
        out[row['id']] = row
    return out


def refs(value, available, name, required=True):
    need(isinstance(value, list) and (bool(value) or not required), name + ' must be a reference list')
    need(all(isinstance(x, str) and x in available for x in value), 'Unknown ' + name)
    need(len(set(value)) == len(value), 'Duplicate ' + name)
    return value


def validate_selection(value):
    """Validate declarations, not audience relevance, predictive quality or source truth."""
    need(isinstance(value, dict) and value.get('policy') == SELECTION_POLICY, 'Current audience selection policy required')
    need(value.get('route') in {'MARKET_LED', 'EDITORIAL_TEST'}, 'Explicit selection route required')
    for key in ('audience', 'reason_to_choose', 'topic_check_topic'):
        need(text(value.get(key)), 'Selection needs ' + key)
    need(value.get('viewing_context') in {'BROWSE', 'SUGGESTED', 'SEARCH', 'MIXED', 'UNKNOWN'}, 'Declared viewing context required; not an algorithm forecast')
    proof = value.get('proof_claim_refs')
    need(isinstance(proof, list) and bool(proof) and all(text(x) for x in proof) and len(set(proof)) == len(proof), 'Selection needs distinct claim references')
    market = value.get('market_basis')
    need(isinstance(market, dict), 'Traceable market basis required')
    need(market.get('confidence') in {'SUPPORTED', 'LIMITED', 'UNKNOWN'}, 'Explicit market uncertainty required')
    need(market.get('relevance') in {'DIRECT', 'TRANSFERABLE_MECHANISM'}, 'Relevant direct or transferable demand lead required; unknown/irrelevant is not eligible')
    for key in ('reference', 'basis'):
        need(text(market.get(key)), 'Market basis needs ' + key)
    need(market.get('source_relationship') in {'SHARED', 'DISTINCT', 'UNKNOWN'}, 'Factual source relationship required separately from audience overlap')
    need(market.get('audience_overlap') in {'OBSERVED', 'UNKNOWN'}, 'Audience overlap must remain observed or unknown, not inferred independence')
    if market['audience_overlap'] == 'OBSERVED':
        need(text(market.get('overlap_reference')), 'Observed audience overlap requires a reference')
    else:
        need(market.get('overlap_reference') is None, 'Unknown overlap must not have synthetic evidence')
    if value['route'] == 'MARKET_LED':
        need(market['confidence'] == 'SUPPORTED', 'MARKET_LED requires declared supported market evidence; not proven by software')
    witnesses = market.get('witness_videos')
    minimum = 3 if value['route'] == 'MARKET_LED' else 1
    need(isinstance(witnesses, list) and len(witnesses) >= minimum, 'Market basis needs witness_videos (minimum %d)' % minimum)
    video_ids = set()
    for video in witnesses:
        need(isinstance(video, dict), 'Witness video must be an object')
        vid = video.get('video_id')
        need(isinstance(vid, str) and re.fullmatch(r'[A-Za-z0-9_-]{11}', vid), 'Invalid witness video_id')
        need(vid not in video_ids, 'Duplicate witness video_id'); video_ids.add(vid)
        need(text(video.get('channel_id')), 'Witness channel_id required')
        need(type(video.get('views')) is int and video['views'] >= 0, 'Witness views must be a nonnegative integer')
        need('subscribers' in video and (video['subscribers'] is None or (type(video['subscribers']) is int and video['subscribers'] >= 0)), 'Witness subscribers must be a nonnegative integer or null')
        published = video.get('published_at')
        need(isinstance(published, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T.+)?', published), 'Witness published_at must be an ISO date')
        if 'T' in published: datetime.fromisoformat(published.replace('Z', '+00:00'))
        else: date.fromisoformat(published)
        need(text(video.get('transferability_basis')), 'Witness transferability_basis required beyond creator fame')
    counter = market.get('counter_examples')
    need(text(counter) or (isinstance(counter, list) and bool(counter) and all(text(x) for x in counter)), 'Market counter_examples required: underperformance and packaging response')
    if value['route'] == 'EDITORIAL_TEST':
        permission = value.get('editorial_exception_permission')
        need(isinstance(permission, dict) and set(permission) == {'file', 'sha256'}, 'EDITORIAL_TEST requires specific current owner permission in existing project records')
        need(isinstance(permission.get('file'), str) and re.fullmatch(r'\.ledger/reviews/[a-f0-9]{64}\.json', permission['file']), 'Use existing project review record for editorial permission')
        need(isinstance(permission.get('sha256'), str) and re.fullmatch(r'[a-f0-9]{64}', permission['sha256']), 'Editorial permission record hash required')
    plan = value.get('test_plan')
    need(isinstance(plan, dict), 'Bounded episode test plan required')
    for key in ('resource_boundary', 'falsifier', 'post_publication_observation', 'stop_condition'):
        need(text(plan.get(key)), 'Test plan needs ' + key)
    return value


def csv_rows(raw, required, label):
    reader = csv_io.dict_reader(io.StringIO(raw.decode('utf-8-sig')), strict=True)
    fields = reader.fieldnames
    need(fields is not None and required <= set(fields) and len(fields) == len(set(fields)), label + ' missing/duplicate columns')
    rows = list(reader)
    need(bool(rows) and all(None not in row and all(v is not None for v in row.values()) for row in rows), label + ' empty/malformed rows')
    return rows


def editorial_permission(selection, run_key, project_root):
    """Use only existing unsigned current-consent/project records. No signature check.
    C.verify below validates a cooperative chat record's scope/hash/time, NOT identity
    or a digital signature. It is the kit's pre-existing unsigned consent mechanism.
    """
    need(project_root is not None, 'EDITORIAL_TEST needs project context and specific owner permission')
    import current_consent as C
    from project_workflow import safe
    root = Path(project_root).resolve(); _, project = C.project(root, True)
    need(project['run_key'] == run_key, 'Editorial permission episode mismatch')
    reference = selection['editorial_exception_permission']
    raw = safe(root, reference['file']).read_bytes()
    need(digest(raw) == reference['sha256'], 'Changed editorial permission record')
    record = strict_json(raw)
    need(isinstance(record, dict) and record.get('schema') == 'ledger.project-workflow.v1' and record.get('role') == 'user' and record.get('scope') == 'editorial-test-route' and record.get('authenticity') == C.LABEL, 'Specific chat-based user editorial permission required')
    need(record.get('media_file') is None and record.get('media_sha256') is None, 'Editorial exception is not media approval')
    document_raw = safe(root, record.get('record_file')).read_bytes()
    need(digest(document_raw) == record.get('record_sha256'), 'Changed editorial exception document')
    document = strict_json(document_raw)
    C.editorial_exception(document, run_key)
    need(document['topic_check_topic'] == selection['topic_check_topic'], 'Editorial permission topic mismatch')
    expected = {'schema': 'ledger.owner-authorization.v1', 'run_key': run_key, 'scope': 'editorial-test-route', 'artifact_sha256': record['record_sha256'], 'record_sha256': record['record_sha256'], 'source_inventory_sha256': record['source_inventory_sha256']}
    # owner_authorization is the EXISTING project schema's field name for unsigned
    # current-chat records too; never route this exception to the legacy verifier.
    chat_record = record.get('owner_authorization')
    need(isinstance(chat_record, dict) and chat_record.get('schema') == C.CONTRACT and chat_record.get('intent_reference') == document['owner_message_reference'], 'Editorial permission must reference the specific current owner message')
    # Historical editorial decision is an approval of this exact project and
    # artifact, not authorization for a new external operation. Keep its bytes.
    identity = C.verify(chat_record, expected, root, 'evidence', relocatable_editorial=True)
    need(identity == record.get('owner_authorization_id'), 'Editorial current-consent identity mismatch')
    return C.LABEL



def validate_decision(d):
    need(d.get('schema') == DECISION_SCHEMA, 'Unsupported topic decision schema')
    need(d.get('decision') in {'SELECT', 'DEFER', 'REJECT'}, 'Decision required')
    eligibility = d.get('eligibility')
    keys = {'channel_fit', 'evidence', 'permissions', 'production_feasibility'}
    need(isinstance(eligibility, dict) and set(eligibility) == keys, 'Four eligibility declarations required')
    for row in eligibility.values():
        need(isinstance(row, dict) and row.get('state') in {'PASS', 'FAIL', 'UNKNOWN'} and text(row.get('basis')), 'Eligibility state/basis required')
    if d['decision'] == 'SELECT':
        need(all(x['state'] == 'PASS' for x in eligibility.values()), 'Demand cannot compensate for eligibility failure/unknown')
    compare = d.get('comparison')
    need(isinstance(compare, dict) and set(compare) == {'demand', 'evidence_quality', 'differentiation', 'production_cost'}, 'Four comparative observations required')
    for row in compare.values():
        need(isinstance(row, dict) and row.get('state') in {'OBSERVED', 'UNKNOWN'} and text(row.get('note')), 'Comparison observation/unknown required')
        if row['state'] == 'OBSERVED':
            need(text(row.get('reference')), 'Observed comparison needs a traceable reference')
        else:
            need(row.get('value') is None, 'Unknown comparative data must remain null, not zero')
    need(isinstance(d.get('unknowns'), list) and all(text(x) for x in d['unknowns']), 'Explicit unknowns list required')
    need(text(d.get('next_material_action')), 'Bounded next material action required (none with reason allowed)')
    if 'current_project_reference' in d:
        ref=d['current_project_reference']
        need(d.get('cumulative_api_calls') is None and d.get('cumulative_budget_reference') is None and 'observation_reference' not in d,'Fresh project reference cannot replace/zero legacy accounting')
        need(isinstance(ref,dict) and set(ref)=={'schema','project_id','historical_usage','lifetime_api_calls'} and ref['schema']=='ledger.new-project-accounting.v1' and ref['historical_usage']=='UNKNOWN' and ref['lifetime_api_calls'] is None,'Explicit UNKNOWN fresh-project accounting reference required')
        import uuid
        uuid.UUID(ref['project_id'])
    elif 'observation_reference' in d:
        ref=d['observation_reference']
        need(d.get('cumulative_api_calls') is None and d.get('cumulative_budget_reference') is None, 'Scoped observation cannot assert historical cumulative totals')
        need(isinstance(ref,dict) and set(ref)=={'schema','scope_sha256','head_sha256','events','reserved_new_requests','historical_usage'} and ref.get('schema')=='ledger.observation-head.v1' and ref.get('historical_usage')=='UNKNOWN','Explicit observation head reference required')
        need(all(isinstance(ref.get(k),str) and re.fullmatch(r'[0-9a-f]{64}',ref[k]) for k in ('scope_sha256','head_sha256')), 'Observation hash identity required')
        need(type(ref.get('events')) is int and ref['events']>0 and type(ref.get('reserved_new_requests')) is int and ref['reserved_new_requests']>=0,'Numeric scoped event/request counters required')
    else:
        need(type(d.get('cumulative_api_calls')) is int and d['cumulative_api_calls']>=0, 'Numeric nonnegative cumulative API budget counter required; strings/bools are not counters')
        need(text(d.get('cumulative_budget_reference')), 'Signed external state head reference required; no reset')
    if 'selection' in d:
        validate_selection(d['selection'])
    return d


def validate_story(record, ledger_raw, files, draft=False):
    need(record.get('schema') == SCHEMA and (text(record.get('run_key')) or (draft and record.get('run_key') is None)), 'Research story schema/identity required')
    run_key = record['run_key']
    reader = csv_io.dict_reader(io.StringIO(ledger_raw.decode('utf-8-sig')))
    required = {'claim_id', 'run_key', 'source_refs', 'evidence_status', 'scope_basis', 'limitations', 'contradictions'}
    need(reader.fieldnames is not None and required <= set(reader.fieldnames), 'Claim Ledger missing bridge columns: ' + ', '.join(sorted(required)))
    need(len(reader.fieldnames) == len(set(reader.fieldnames)), 'Duplicate Claim Ledger columns')
    claims = {}
    sources = unique(record.get('sources'), 'source')
    eligible = set()
    for sid, row in sources.items():
        need(row.get('kind') in {'primary', 'secondary', 'competitor', 'viewer', 'other'}, 'Source kind required')
        need(text(row.get('reference')) and text(row.get('locator')), 'Source URL/reference and locator required')
        need(row.get('accessed') in {'full', 'excerpt', 'abstract', 'metadata', 'unavailable'}, 'Actual source access scope required')
        if row['accessed'] in {'full', 'excerpt'}:
            name = row.get('evidence_file')
            need(isinstance(name, str) and name in files, 'Captured source evidence file missing')
            need(digest(files[name]) == row.get('sha256'), 'Changed captured source evidence')
            need(text(row.get('excerpt')) and row['excerpt'] in files[name].decode('utf-8'), 'Exact excerpt absent from captured evidence')
            if row['kind'] in {'primary', 'secondary', 'other'}:
                eligible.add(sid)
        else:
            need(row.get('excerpt') is None, 'Unread source must not have a fabricated excerpt')
        need(text(row.get('limitations')), 'Source access limitations required')
    for row in reader:
        need(None not in row and text(row.get('claim_id')), 'Malformed claim row')
        cid = row['claim_id']
        need(cid not in claims and row.get('run_key') == (run_key or ''), 'Duplicate claim or wrong Run Key')
        need(evidence_status(row.get('evidence_status')) in {'SUPPORTED', 'UNRESOLVED', 'CONTRADICTED'}, 'Claim evidence status required')
        ids = [x.strip() for x in re.split(r'[|;]', row['source_refs']) if x.strip()] if row.get('source_refs') else []
        refs(ids, sources, 'claim sources', required=False)
        need(all(text(row.get(x)) for x in ('scope_basis', 'limitations', 'contradictions')), 'Claim units/date/denominator/currency/scope and limitations required; use explicit not-applicable/none-observed reasons')
        if row['evidence_status'] == 'SUPPORTED':
            need(any(x in eligible for x in ids), 'Supported claim requires accessed non-competitor/non-viewer evidence')
        claims[cid] = row
    need(bool(claims), 'Nonempty actual Claim Ledger required')
    questions = unique(record.get('questions'), 'question')
    need(bool(questions), 'Question to claim to payoff chain required')
    def supported(value, name):
        ids = refs(value, claims, name)
        need(all(claims[x]['evidence_status'] == 'SUPPORTED' for x in ids), 'Unresolved/contradicted claim cannot support a promise')
        return ids
    comments = unique(record.get('comments', []), 'comment')
    for q in questions.values():
        need(all(text(q.get(x)) for x in ('question', 'proposed_answer', 'payoff', 'placement', 'limitations')), 'Readable question/answer/payoff/placement/limits required')
        ids = refs(q.get('claim_refs'), claims, 'question claims')
        origin = q.get('origin')
        need(isinstance(origin, dict) and text(origin.get('reference')), 'Documented question origin required')
        need(origin.get('kind') in {'source', 'comment', 'creator_hypothesis', 'other'}, 'Question origin type required')
        if origin['kind'] == 'source':
            need(origin['reference'] in sources, 'Unknown question source origin')
        if origin['kind'] == 'comment':
            need(origin['reference'] in comments, 'Unknown comment question origin')
        # Unresolved questions may stay in the chain with visible limits; not in promises.
        need(bool(ids), 'Question claim linkage required')
        review(q.get('review'))
    concepts = unique(record.get('concepts'), 'concept')
    need(len(concepts) == 3, 'Exactly THREE early concepts required for the selected/proposed episode angle')
    angles, titles, visual = set(), set(), set()
    for c in concepts.values():
        need(all(text(c.get(x)) for x in ('title', 'visual_concept', 'angle', 'curiosity_gap', 'audience_promise', 'payoff_placement', 'risk')), 'Complete early concept fields required')
        need(isinstance(c.get('thumbnail_text'), str), 'Thumbnail text must be a string; empty means no text')
        norm = lambda x: re.sub(r'\W+', '', x.casefold())
        need(not c['thumbnail_text'] or norm(c['thumbnail_text']) != norm(c['title']), 'Thumbnail text must not restate title')
        for values, key in ((angles, 'angle'), (titles, 'title'), (visual, 'visual_concept')):
            value = norm(c[key]); need(value and value not in values, 'Distinct declared ' + key + ' required'); values.add(value)
        ids = supported(c.get('claim_refs'), 'concept claims')
        qr = refs(c.get('question_refs'), questions, 'concept questions')
        need(set(ids) <= {i for qid in qr for i in questions[qid]['claim_refs']}, 'Concept support not linked to its question/payoff chain')
        review(c.get('review'))
    for c in comments.values():
        need(text(c.get('excerpt')) and text(c.get('source_reference')), 'Comment ID/excerpt/source required')
        labels = c.get('labels')
        need(isinstance(labels, list) and bool(labels) and all(x in LABELS for x in labels) and len(labels) == len(set(labels)), 'Known possibly multiple comment labels required')
        need(text(c.get('sampling_method')) and text(c.get('truncation_limits')), 'Comment sampling/truncation limits required')
        for key in ('observed_at', 'video_timestamp', 'public_engagement'):
            need(key in c, 'Available comment observations must be explicit, null when unknown')
        engagement = c['public_engagement']
        need(engagement is None or (isinstance(engagement, dict) and all(type(v) is int and v >= 0 for v in engagement.values())), 'Comment engagement must be observed nonnegative counts or null')
        need(c.get('audience_prevalence') is None, 'Selected comments cannot establish audience-wide prevalence')
        need(c.get('verification') in {'UNTESTED', 'CHECKED_AGAINST_SOURCES'}, 'Comment correction remains an assertion until checked')
        vr = refs(c.get('verification_source_refs', []), sources, 'comment verification sources', required=False)
        if c['verification'] == 'CHECKED_AGAINST_SOURCES':
            need(bool(vr) and all(x in eligible for x in vr), 'Correction cannot be checked by likes, competitor, metadata or LLM interpretation')
        review(c.get('review'))
    review(record.get('review'))
    return {'schema': SCHEMA, 'result': 'STRUCTURALLY_CONSISTENT', 'claims': len(claims), 'questions': len(questions), 'concepts': 3, 'comments': len(comments),
            'semantic_diversity': 'NOT_PROVEN', 'factual_correctness': 'NOT_PROVEN', 'reviewer_authenticity': 'NOT_AUTHENTICATED', 'production_authorized': False,
            'limitations': 'References, captured excerpts, bytes and declarations only; not CTR, independent verification, source authenticity, taste, AV review or consent.'}


def footer(content, key, pattern):
    values = re.findall(r'^' + re.escape(key) + r': (.*)$', content, re.M)
    need(len(values) == 1 and re.fullmatch(pattern, values[0]) is not None, 'Missing, duplicate or invalid footer: ' + key)
    return values[0]


def validate_native_transfer(files, run_key, coverage, gate, required=True):
    """Transport original native gate bytes; verify consistency, never execution truth.
    Completeness remains the native collector's semantics, including needs_review.
    """
    names=('native/transcript_gate.json','native/TRANSCRIPT_PROVENANCE.json')
    covered,total=map(int,coverage.split('/'))
    present=[n in files for n in names]
    if not any(present):
        need(not required or total==0,'Native transcript gate/provenance missing from current handoff; recover original native evidence, never fabricate it')
        return {'status':'NOT_APPLICABLE_NO_AUDITED_VIDEOS' if total==0 else 'HISTORICAL_TRANSFER_NOT_VERIFIED','authenticity':'NOT_AUTHENTICATED'}
    need(all(present),'Incomplete native transcript evidence pair')
    doc=strict_json(files[names[0]].decode('utf-8'));p=strict_json(files[names[1]].decode('utf-8'))
    need(isinstance(doc,dict) and isinstance(p,dict),'Native evidence must be objects')
    need(p.get('origin', 'native_collection') == 'native_collection',
         'Owner-supplied transcript cannot be labelled native collection')
    need(p.get('schema')=='ledger.native-transcript-transfer.v1' and p.get('run_key')==run_key,'Native transfer/project identity mismatch')
    need(p.get('gate_sha256')==digest(files[names[0]]) and p.get('native_run_id')==doc.get('run_id') and text(doc.get('run_id')),'Native gate bytes/run identity mismatch')
    for k in ('source_reference','observed_at','privacy_review','limitations'):
        need(text(p.get(k)),'Native transfer needs '+k)
    need(text(doc.get('schema_version')) and text(doc.get('extractor_version')),'Actual native gate version identities required')
    need(type(doc.get('covered')) is int and type(doc.get('total_videos')) is int and doc['covered']==covered and doc['total_videos']==total,'Native coverage differs from handoff')
    rows=doc.get('per_video');need(isinstance(rows,list) and len(rows)==total,'Native video inventory missing')
    ids=[];observed=0;needs_review=[];missing=[]
    covered_states={'available','imported','needs_review','complete'}
    for row in rows:
        need(isinstance(row,dict) and isinstance(row.get('video_id'),str) and re.fullmatch(r'[A-Za-z0-9_-]{11}',row['video_id']),'Invalid native video identity')
        ids.append(row['video_id']);status=row.get('transcript_status')
        need(status in covered_states|{'bot_wall','no_captions','captions_disabled','private_or_removed','rate_limited','error'},'Unknown native transcript status')
        need(type(row.get('covered')) is bool and row['covered']==(status in covered_states),'Native coverage/status inconsistency')
        if row['covered']:observed+=1
        else:missing.append(row['video_id'])
        if status=='needs_review':needs_review.append(row['video_id'])
    need(len(ids)==len(set(ids)) and observed==covered,'Duplicate videos or native coverage drift')
    need(isinstance(doc.get('needs_review'),list) and set(doc['needs_review'])==set(needs_review),'Native needs_review flags must be preserved')
    native_missing=doc.get('missing');need(isinstance(native_missing,list) and all(isinstance(x,dict) for x in native_missing) and sorted(x.get('video_id','') for x in native_missing)==sorted(missing),'Native missing-video inventory differs')
    need(doc.get('gate')==gate.split(' ',1)[0] and doc['gate'] in {'COMPLETE','WAIVED'},'Native BLOCKED/different gate cannot become an accepted handoff')
    if doc['gate']=='COMPLETE':need(not missing and covered==total and doc.get('waiver') is None,'Native COMPLETE has missing videos or a waiver')
    else:
        wid,date,waived_ids=gate[8:-1].split(', ')
        w=doc.get('waiver');need(isinstance(w,dict),'Native waiver missing')
        carried=strict_json(files.get('waivers/'+wid+'.json',b'{}').decode('utf-8'))
        need(carried==w,'Carried waiver differs from original native waiver')
        need(w.get('waiver_id')==wid and w.get('run_id')==doc['run_id'] and isinstance(w.get('timestamp'),str) and w['timestamp'][:10]==date,'Native waiver identity/date mismatch')
        vids=w.get('videos');need(isinstance(vids,list) and set(vids)==set(waived_ids.split(',')) and set(missing)<=set(vids),'Native waiver/video scope mismatch')
    return {'status':'NATIVE_BYTES_AND_HANDOFF_CONSISTENT','native_run_id':doc['run_id'],'video_ids':ids,'needs_review':needs_review,'authenticity':'NOT_AUTHENTICATED','limits':'Original supplied bytes and linkage only; no fresh collector run, human consent authentication or semantic omission verification.'}


OWNER_TRANSCRIPT_PROVENANCE = 'evidence/transcripts/OWNER_TRANSCRIPT_PROVENANCE.json'
AGENT_TRANSCRIPT_PROVENANCE = 'evidence/transcripts/AGENT_TRANSCRIPT_PROVENANCE.json'


def validate_owner_transcript_transfer(files, run_key, coverage, gate, audit):
    """Validate declared owner origin against the selected, hash-bound transcript bytes."""
    need(not any(n in files for n in ('native/transcript_gate.json', 'native/TRANSCRIPT_PROVENANCE.json')),
         'Owner-supplied transcript evidence cannot also be claimed as native')
    p = strict_json(files[OWNER_TRANSCRIPT_PROVENANCE].decode('utf-8'))
    need(isinstance(p, dict) and set(p) == {'schema', 'run_key', 'origin', 'transcripts'}
         and p['schema'] == 'ledger.owner-transcript-provenance.v1'
         and p['run_key'] == run_key and p['origin'] == 'owner_supplied',
         'Owner transcript provenance identity/origin invalid')
    rows = p['transcripts']
    videos = audit['videos']
    need(isinstance(rows, list) and len(rows) == len(videos) > 0
         and coverage == f'{len(videos)}/{len(videos)}' and gate == 'COMPLETE',
         'Owner transcript coverage does not match selected videos')
    by_id = {v['video_id']: v for v in videos}
    need(all(isinstance(row, dict) for row in rows), 'Owner transcript records must be objects')
    ids = [row.get('video_id') for row in rows]
    need(all(isinstance(i, str) for i in ids), 'Owner transcript video identity required')
    need(len(set(ids)) == len(ids) and set(ids) == set(by_id), 'Owner transcript video inventory mismatch')
    common = {'video_id', 'video_url', 'title', 'retrieval_method', 'transcript_file', 'sha256'}
    legacy_fields = common | {'date'}  # Existing v1 records: date means owner supply date.
    explicit_fields = common | {'supply_date', 'original_download_date'}
    for row in rows:
        need(set(row) in (legacy_fields, explicit_fields), 'Owner transcript provenance fields missing or unexpected')
        video = by_id[row['video_id']]
        transcript = video['transcript']
        need(row['video_url'] == video['url'] and row['title'] == video['title'],
             'Owner transcript video metadata mismatch')
        need(text(row['retrieval_method']) and len(row['retrieval_method']) <= 300,
             'Owner transcript retrieval method required')
        supply_date = row['date'] if set(row) == legacy_fields else row['supply_date']
        need(isinstance(supply_date, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', supply_date),
             'Owner transcript supply date must be an ISO calendar date')
        try:
            observed = date.fromisoformat(supply_date)
        except (TypeError, ValueError):
            raise ValueError('Owner transcript supply date must be an ISO calendar date')
        need(observed <= (datetime.now(timezone.utc) + timedelta(days=1)).date(),
             'Owner transcript supply date cannot be in the future')
        if set(row) == explicit_fields:
            downloaded = row['original_download_date']
            if downloaded is not None and downloaded != 'unknown (owner-stated)':
                need(isinstance(downloaded, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', downloaded),
                     'Original download date must be ISO, unknown (owner-stated), or null')
                try:
                    date.fromisoformat(downloaded)
                except (TypeError, ValueError):
                    raise ValueError('Original download date must be ISO, unknown (owner-stated), or null')
        need(transcript['supplied_by'] == 'owner'
             and row['transcript_file'] == transcript['evidence']['file']
             and row['sha256'] == transcript['evidence']['sha256']
             and row['transcript_file'] in files
             and digest(files[row['transcript_file']]) == row['sha256'],
             'Owner transcript bytes/provenance mismatch')
    return {'status':'OWNER_TRANSCRIPT_BYTES_AND_HANDOFF_CONSISTENT',
            'origin':'owner_supplied', 'video_ids':ids, 'transcripts':rows,
            'authenticity':'NOT_AUTHENTICATED',
            'limits':'Owner declaration and byte linkage only; not transcript completeness, source truth, independent review, or production approval.'}


def validate_agent_transcript_transfer(files, run_key, coverage, gate, audit):
    """Validate declared agent retrieval against the selected, hash-bound transcript bytes."""
    need(not any(n in files for n in ('native/transcript_gate.json', 'native/TRANSCRIPT_PROVENANCE.json')),
         'Agent-fetched transcript evidence cannot also be claimed as native')
    need(OWNER_TRANSCRIPT_PROVENANCE not in files,
         'Agent-fetched and owner-supplied transcript provenance cannot be mixed')
    p = strict_json(files[AGENT_TRANSCRIPT_PROVENANCE].decode('utf-8'))
    need(isinstance(p, dict) and set(p) == {'schema', 'run_key', 'origin', 'transcripts'}
         and p['schema'] == 'ledger.agent-transcript-provenance.v1'
         and p['run_key'] == run_key and p['origin'] == 'agent_fetched',
         'Agent transcript provenance identity/origin invalid')
    rows = p['transcripts']
    videos = audit['videos']
    need(isinstance(rows, list) and len(rows) == len(videos) > 0
         and coverage == f'{len(videos)}/{len(videos)}' and gate == 'COMPLETE',
         'Agent transcript coverage does not match selected videos')
    by_id = {v['video_id']: v for v in videos}
    need(all(isinstance(row, dict) for row in rows), 'Agent transcript records must be objects')
    ids = [row.get('video_id') for row in rows]
    need(all(isinstance(i, str) for i in ids), 'Agent transcript video identity required')
    need(len(set(ids)) == len(ids) and set(ids) == set(by_id), 'Agent transcript video inventory mismatch')
    fields = {'video_id', 'video_url', 'title', 'retrieval_method', 'retrieval_date', 'transcript_file', 'sha256'}
    for row in rows:
        need(set(row) == fields, 'Agent transcript provenance fields missing or unexpected')
        video = by_id[row['video_id']]
        transcript = video['transcript']
        need(row['video_url'] == video['url'] and row['title'] == video['title'],
             'Agent transcript video metadata mismatch')
        need(text(row['retrieval_method']) and len(row['retrieval_method']) <= 300,
             'Agent transcript retrieval method required')
        need(isinstance(row['retrieval_date'], str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', row['retrieval_date']),
             'Agent transcript retrieval date must be an ISO calendar date')
        try:
            observed = date.fromisoformat(row['retrieval_date'])
        except (TypeError, ValueError):
            raise ValueError('Agent transcript retrieval date must be an ISO calendar date')
        need(observed <= (datetime.now(timezone.utc) + timedelta(days=1)).date(),
             'Agent transcript retrieval date cannot be in the future')
        need(transcript['supplied_by'] == 'agent'
             and row['transcript_file'] == transcript['evidence']['file']
             and row['sha256'] == transcript['evidence']['sha256']
             and row['transcript_file'] in files
             and digest(files[row['transcript_file']]) == row['sha256'],
             'Agent transcript bytes/provenance mismatch')
    return {'status':'AGENT_TRANSCRIPT_BYTES_AND_HANDOFF_CONSISTENT',
            'origin':'agent_fetched', 'video_ids':ids, 'transcripts':rows,
            'authenticity':'NOT_AUTHENTICATED',
            'limits':'Agent retrieval declaration and byte linkage only; not transcript completeness, source truth, independent review, or production approval.'}


def validation_header(validation):
    """Research readiness is never production permission. Legacy labels remain readable."""
    scoped = re.search(r'^(?:Validation scope|Research handoff gate|Production|Advice-distance check|Compared supplied transcripts):', validation, re.M) is not None
    if scoped:
        footer(validation, 'Validation scope', r'research-handoff\.v1')
        for key in ('Safe for production','Production gate','Advice gate','Audited competitor videos'):
            need(not re.search(r'^'+re.escape(key)+r':',validation,re.M),'Mixed research/legacy production header: '+key)
        footer(validation, 'Research handoff gate', r'OPEN \(author-scoped\)')
        footer(validation, 'Production', r'NOT GRANTED')
        footer(validation, 'Advice-distance check', r'PASS')
        count = int(footer(validation, 'Compared supplied transcripts', r'\d+'))
    else:
        for key, pattern in [('Safe for production','yes'),('Production gate','OPEN'),('Advice gate','PASS')]:
            footer(validation,key,pattern)
        count = int(footer(validation,'Audited competitor videos',r'\d+'))
    footer(validation,'Risk tier',r'LOW|MEDIUM|HIGH')
    return count


def resolve_handoff_self_size(raw):
    """Solve the generated README byte-count self-reference; no content/hash authority."""
    pattern=r'(?m)^(\| HANDOFF_README\.md \| research evidence \| )\d+( \| self \|)$'
    need(len(re.findall(pattern,raw))==1,'One generated handoff self row required')
    for _ in range(16):
        size=len(raw.encode('utf-8'))
        new=re.sub(pattern,lambda m:m[1]+str(size)+m[2],raw)
        if new==raw:return raw
        raw=new
    raise ValueError('Handoff self-size did not converge')


def inspect_payload(files, expected_run_key=None, require_native=True,project_root=None):
    from evidence_tools import validate_member_names
    validate_member_names(list(files))
    need(all('thumbnails' not in Path(n).parts for n in files), 'Research drafts must stay outside final thumbnails/')
    patterns = {
        'validation': r'Episode_Validation_([a-z0-9]+(?:-[a-z0-9]+)*)_(E\d+)\.md',
        'brief': r'Episode_Research_Brief_.*\.md', 'ledger': r'Episode_Claim_Ledger_.*\.csv',
        'decision': r'Episode_Decision_Log_.*\.md'}
    selected = {}
    for key, pat in patterns.items():
        rows = [n for n in files if re.fullmatch(pat, n)]
        need(len(rows) == 1, 'Exactly one canonical ' + key + ' required')
        selected[key] = rows[0]
    match = re.fullmatch(patterns['validation'], selected['validation']); slug, ep = match.groups()
    for key, prefix, ext in [('brief', 'Episode_Research_Brief', 'md'), ('ledger', 'Episode_Claim_Ledger', 'csv'), ('decision', 'Episode_Decision_Log', 'md')]:
        need(selected[key] == f'{prefix}_{slug}_{ep}.{ext}', 'Mixed episode filenames')
    allowed = {'REGISTRY_ROW.json','evidence/topic_check/topic_check.csv','evidence/topic_check/manifest.json','evidence/topic_check/topic_check_videos.csv','native/transcript_gate.json','native/TRANSCRIPT_PROVENANCE.json',OWNER_TRANSCRIPT_PROVENANCE,AGENT_TRANSCRIPT_PROVENANCE} | set(selected.values()) | {'HANDOFF_README.md', f'Episode_Research_{slug}_{ep}.md', f'Episode_Calculations_{slug}_{ep}.csv', f'Episode_Calculations_{slug}_{ep}.json', f'Delta_Manifest_{slug}_{ep}.csv'}
    from research_stage import refs as youtube_refs,evaluate as youtube_evaluate
    current_story=section(files[selected['brief']],'RESEARCH TO STORY')
    extra=youtube_refs(current_story.get('youtube_audit'))
    need(all(re.fullmatch(r'evidence/(?:youtube|transcripts)/[A-Za-z0-9_.-]+\.(?:json|md|txt|srt|vtt)',n) for n in extra),'Research evidence must use canonical evidence/youtube or evidence/transcripts members')
    allowed.update(extra)
    need(all(n in allowed or re.fullmatch(r'waivers/[a-zA-Z0-9_-]+\.json', n) for n in files), 'Noncanonical EpisodePack member')
    youtube=youtube_evaluate(current_story,files=files)
    need(youtube['ready_for_research_review'],youtube['status']+': '+(youtube['owner_message_fa'] or youtube['reason'] or 'Owner-supplied transcript and comparison required'))
    need('HANDOFF_README.md' in files, 'Missing HANDOFF_README')
    need(not ({f'Episode_Calculations_{slug}_{ep}.csv', f'Episode_Calculations_{slug}_{ep}.json'} <= set(files)), 'Choose one calculations representation')
    validation = files[selected['validation']].decode('utf-8')
    run_key = footer(validation, 'Run Key', r'RUN-\d{8}-[a-z0-9]+(?:-[a-z0-9]+)*-e\d+')
    need(run_key.endswith('-' + slug + '-' + ep.lower()), 'Run Key/filename identity mismatch')
    stamp = datetime.strptime(run_key.split('-')[1], '%Y%m%d').date()
    need(stamp <= (datetime.now(timezone.utc) + timedelta(days=1)).date(), 'Future Run Key')
    if expected_run_key is not None:
        need(run_key == expected_run_key, 'Research/project Run Key mismatch')
    audited = validation_header(validation)
    coverage = footer(validation, 'Transcript coverage', r'\d+/\d+')
    covered, total = map(int, coverage.split('/')); need(covered <= total, 'Invalid transcript coverage')
    need(audited == total, 'Audited competitor video count must equal transcript coverage denominator')
    gate = footer(validation, 'Transcript gate', r'COMPLETE|WAIVED \([a-zA-Z0-9_-]+, \d{4}-\d{2}-\d{2}, [a-zA-Z0-9_,-]+\)')
    if gate == 'COMPLETE':
        need(covered == total, 'COMPLETE coverage mismatch')
    else:
        wid, date, ids = gate[8:-1].split(', ')
        datetime.strptime(date, '%Y-%m-%d')
        need('waivers/' + wid + '.json' in files, 'Missing actual transcript waiver record')
        waiver = strict_json(files['waivers/' + wid + '.json'])
        need(isinstance(waiver, dict) and bool(waiver), 'Empty waiver record')
        from artifact_security import authorize_owner as verify_owner,canonical
        proof=waiver.get('owner_authorization');body={k:v for k,v in waiver.items() if k!='owner_authorization'}
        verify_owner(proof,{'schema':'ledger.owner-waiver.v1','run_key':run_key,'scope':'waive-transcripts','artifact_sha256':digest(canonical(body))},Path.cwd(),current_consent_mode='evidence')
        # This validates existence, not human consent; native gate remains authoritative.
    if total==0:
        brief_text=files[selected['brief']].decode('utf-8')
        story=section(brief_text,'RESEARCH TO STORY')
        need(audited==0 and not any(x.get('kind')=='competitor' for x in story.get('sources',[])) and not re.search(r'\bcompetitor(?:s)?\b[^\n]*(?:claim|gap|miss|omit|video|audit)',brief_text,re.I), 'Competitor claims cannot pass with 0/0 transcript coverage')
    need(total>0 and gate=='COMPLETE','Zero-video/waived transcript handoff is not supported for new YouTube episodes')
    if AGENT_TRANSCRIPT_PROVENANCE in files:
        transfer = validate_agent_transcript_transfer(files, run_key, coverage, gate, current_story['youtube_audit'])
        native = None
        for name in [selected['validation'], 'HANDOFF_README.md']:
            footer(files[name].decode('utf-8'), 'Transcript origin', 'agent_fetched')
    elif OWNER_TRANSCRIPT_PROVENANCE in files:
        transfer = validate_owner_transcript_transfer(files, run_key, coverage, gate, current_story['youtube_audit'])
        native = None
        for name in [selected['validation'], 'HANDOFF_README.md']:
            footer(files[name].decode('utf-8'), 'Transcript origin', 'owner_supplied')
    else:
        native = validate_native_transfer(files, run_key, coverage, gate, required=True)
        transfer = {**native, 'origin':'legacy_native_transfer_origin_unspecified'}
        provenance = strict_json(files['native/TRANSCRIPT_PROVENANCE.json'].decode('utf-8'))
        if provenance.get('origin') == 'native_collection':
            need(not any(v['transcript']['supplied_by'] == 'owner' for v in current_story['youtube_audit']['videos']),
                 'Owner-supplied transcript cannot be labelled native collection')
            transfer['origin'] = 'native_collection'
    need(set(transfer.get('video_ids',[]))==set(youtube['video_ids']) and total==len(youtube['video_ids']),'Transcript evidence and selected video sets differ')
    for name in [selected['brief'], selected['decision'], 'HANDOFF_README.md']:
        need(footer(files[name].decode('utf-8'), 'Run Key', re.escape(run_key)) == run_key, 'Run Key drift')
    for name in [selected['brief'], 'HANDOFF_README.md', *([f'Episode_Research_{slug}_{ep}.md'] if f'Episode_Research_{slug}_{ep}.md' in files else [])]:
        content = files[name].decode('utf-8')
        footer(content, 'Transcript coverage', re.escape(coverage)); footer(content, 'Transcript gate', re.escape(gate))
    for name in [selected['validation'], 'HANDOFF_README.md']:
        footer(files[name].decode('utf-8'), 'Research bridge', re.escape(SCHEMA))
    handoff = files['HANDOFF_README.md'].decode('utf-8'); manifest = {}
    for line in handoff.splitlines():
        cells = [x.strip().strip('`') for x in line.strip().strip('|').split('|')]
        if len(cells) == 4 and cells[0] in files:
            need(cells[0] not in manifest, 'Duplicate handoff manifest member')
            manifest[cells[0]] = cells[3]
    need(set(manifest) == set(files), 'Handoff manifest must list every member exactly once')
    for n, raw in files.items():
        need(manifest[n] == ('self' if n == 'HANDOFF_README.md' else digest(raw)), 'Handoff manifest hash mismatch: ' + n)
    for name in [selected['validation'], 'HANDOFF_README.md']:
        footer(files[name].decode('utf-8'), 'Selection policy', re.escape(SELECTION_POLICY))
    decision = validate_decision(section(files[selected['decision']], 'TOPIC DECISION'))
    selection = validate_selection(decision.get('selection'))
    from owner_state import registry_row
    expected_row=registry_row(run_key,decision,digest(files[selected['brief']]),digest(files[selected['decision']]),project_root=project_root)
    need('REGISTRY_ROW.json' in files and strict_json(files['REGISTRY_ROW.json'])==expected_row, 'Missing/stale registry-row artifact or cumulative state mismatch')
    topic_names={'evidence/topic_check/topic_check.csv','evidence/topic_check/manifest.json'}
    need(topic_names <= set(files), 'SELECT requires topic-check CSV and original manifest')
    witness_file='evidence/topic_check/topic_check_videos.csv'
    need(witness_file in files, 'Witness capture missing topic-check videos CSV')
    topic_names.add(witness_file)
    references = selection.get('topic_check_evidence')
    need(isinstance(references, dict) and set(references) == topic_names, 'Decision Log must reference exact topic-check evidence set')
    for name in topic_names:
        need(references[name] == digest(files[name]), 'Decision Log topic-check hash mismatch: ' + name)
    rows = csv_rows(files['evidence/topic_check/topic_check.csv'], {'topic', 'verdict'}, 'Topic-check CSV')
    topics = [row['topic'] for row in rows]
    need(all(text(x) for x in topics) and len(topics) == len(set(topics)), 'Topic-check topics must be nonempty and unique')
    matched = [row for row in rows if row['topic'] == selection['topic_check_topic']]
    need(len(matched) == 1, 'Selected topic_check_topic must match exactly one topic-check row')
    matched_topic_row = matched[0]; verdict = matched_topic_row['verdict']
    # A hash binds the captured values, not the truth or independence of the source.
    captured_manifest = strict_json(files['evidence/topic_check/manifest.json'])
    observed = captured_manifest.get('observed_at') if isinstance(captured_manifest, dict) else None
    try:
        when = datetime.fromisoformat(observed.replace('Z', '+00:00')) if isinstance(observed, str) else None
    except ValueError:
        when = None
    need(when is not None and when.tzinfo is not None and when.utcoffset() is not None, 'Witness capture requires a dated observation with timezone')
    captured = csv_rows(files[witness_file], {'topic', 'video_id', 'channel_id', 'views'}, 'Witness capture CSV')
    for witness in selection['market_basis']['witness_videos']:
        found = [r for r in captured if r['topic'] == selection['topic_check_topic'] and r['video_id'] == witness['video_id']]
        need(found and all(r['channel_id'] == witness['channel_id'] and re.fullmatch(r'[0-9]+', r['views']) and int(r['views']) == witness['views'] for r in found), 'Witness capture missing or mismatched: ' + witness['video_id'])
    need(verdict in {'OPEN', 'INCUMBENT-HELD', 'INSUFFICIENT', 'THIN', 'CROWDED'}, 'Unknown topic-check verdict')
    need(decision['decision'] == 'SELECT', 'Only SELECT may be an AI2 handoff; DEFER/REJECT remain research outcomes')
    if selection['route'] == 'MARKET_LED':
        # Conservative permitted policy: OPEN only; no prose-only differentiation bypass.
        if verdict != 'OPEN':
            raise ValueError(f"MARKET_LED selection blocked by topic_check verdict: {verdict}")
    permission_label = None
    if selection['route'] == 'EDITORIAL_TEST':
        permission_label = editorial_permission(selection, run_key, project_root)
    record = section(files[selected['brief']], 'RESEARCH TO STORY')
    need(record.get('run_key') == run_key, 'Research story Run Key drift')
    need(record.get('claim_ledger') == selected['ledger'], 'Use the same canonical Claim Ledger')
    result = validate_story(record, files[selected['ledger']], files)
    claims = {row['claim_id']: row for row in csv_io.dict_reader(io.StringIO(files[selected['ledger']].decode('utf-8-sig')))}
    proof = refs(selection['proof_claim_refs'], claims, 'selection proof claims')
    need(all(claims[c]['evidence_status'] == 'SUPPORTED' for c in proof), 'Selection payoff cannot rely on unresolved or contradicted claims')
    payoff_claims = {c for question in record['questions'] for c in question['claim_refs']}
    need(set(proof) <= payoff_claims, 'Selection proof must reach an existing question/payoff chain')
    result.update({'selection_policy': SELECTION_POLICY, 'selection_route': selection['route'], 'market_demand_verdict': matched_topic_row['verdict'], 'outcome_guarantee': 'NOT_PROVEN', 'learning_plan': 'DECLARED_NOT_EXECUTED', 'editorial_exception_permission': permission_label})
    result.update({'youtube_research':youtube,'run_key': run_key, 'native_transfer': native,
                   'transcript_evidence':transfer, 'transcript_origin':transfer['origin'],
                   'transcript_gate': gate, 'transcript_authenticity': 'NOT_AUTHENTICATED_BY_THIS_CHECK', 'members': len(files)})
    return result


def inspect_pack(path, expected_run_key=None, require_native=True,project_root=None):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'Actual nonsymlink EpisodePack file required')
    need(path.stat().st_size <= MAX_PACK, 'EpisodePack too large for bounded offline check')
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        need(len(entries) <= 256 and sum(i.file_size for i in entries) <= MAX_PACK, 'EpisodePack expanded limit exceeded')
        need(all(not i.is_dir() and not stat.S_ISLNK(i.external_attr >> 16) and i.file_size <= MAX_MEMBER for i in entries), 'Unsafe/oversized EpisodePack member')
        from evidence_tools import validate_member_names, validate_artifact_name
        validate_member_names([i.filename for i in entries])
        for i in entries:
            validate_artifact_name(i.filename)
        files = {i.filename: z.read(i) for i in entries}
    result = inspect_payload(files, expected_run_key, require_native=require_native,project_root=project_root)
    result['archive_sha256'] = digest(path.read_bytes())
    return result


def build_episode_pack(source,destination,project_root=None):
    """Package canonical research inputs plus emitted registry row. Never owner-state mutation."""
    folder=Path(source).resolve();destination=Path(destination).resolve()
    need(not destination.exists() and not destination.is_relative_to(folder),'New external pack destination required')
    paths=[p for p in folder.rglob('*') if p.is_file()]
    need(all(not p.is_symlink() and p.resolve().is_relative_to(folder) for p in paths),'Unsafe source tree')
    files={p.relative_to(folder).as_posix():p.read_bytes() for p in paths}
    decision_names=[n for n in files if re.fullmatch(r'Episode_Decision_Log_.*\.md',n)]
    brief_names=[n for n in files if re.fullmatch(r'Episode_Research_Brief_.*\.md',n)]
    need(len(decision_names)==len(brief_names)==1,'One decision and brief required')
    decision=validate_decision(section(files[decision_names[0]],'TOPIC DECISION'))
    run_key=section(files[brief_names[0]],'RESEARCH TO STORY')['run_key']
    from owner_state import registry_row
    row=registry_row(run_key,decision,digest(files[brief_names[0]]),digest(files[decision_names[0]]),project_root=project_root)
    files['REGISTRY_ROW.json']=(json.dumps(row,indent=2)+'\n').encode()
    raw=files['HANDOFF_README.md'].decode()
    raw=re.sub(r'\n## PACK MANIFEST\n.*', '',raw,flags=re.S)
    # Replace only an existing manifest table, never delete unrelated handoff sections.
    lines=[]
    for line in raw.splitlines():
        cells=[x.strip().strip('`') for x in line.strip().strip('|').split('|')]
        if len(cells)==4 and cells[0] in files:continue
        lines.append(line)
    raw='\n'.join(lines)+'\n\n## PACK MANIFEST\n\n| File | Role | Bytes | SHA-256 |\n| --- | --- | --- | --- |\n'
    raw+=''.join('| '+n+' | research evidence | '+str(len(b))+' | '+('self' if n=='HANDOFF_README.md' else digest(b))+' |\n' for n,b in sorted(files.items()))
    raw=resolve_handoff_self_size(raw)
    files['HANDOFF_README.md']=raw.encode();result=inspect_payload(files,run_key,project_root=project_root)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as target:
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
            for name,data in sorted(files.items()):z.writestr(name,data)
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True)
    x=s.add_parser('pack');x.add_argument('source');x.add_argument('destination');x.add_argument('--project')
    x=s.add_parser('check');x.add_argument('archive');x.add_argument('--project')
    a=p.parse_args();print(json.dumps(build_episode_pack(a.source,a.destination,project_root=a.project) if a.command=='pack' else inspect_pack(a.archive,project_root=a.project),indent=2))
