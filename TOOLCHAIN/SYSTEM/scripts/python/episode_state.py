"""One hash-bound stage record per episode (owner decision, 2026-11-19).

The record (``episode-state.json``) lives with the episode's packet
or project state so it survives checkpoint/restore. Each stage
entry binds an artifact by SHA-256; an entry is valid only while
the artifact on disk still matches. The hard transitions verify
the previous stage before running:

    text_lock     requires comparison
    voice         requires text_lock
    full_render   requires scene_sample (enforced on the Studio side)
    final_package requires full_render

Gates check existence and integrity of evidence only, never
quality. Discovery walks up from a starting path; when no record
exists the episode predates the system and gates stay inactive
(kit AGENTS.md forbids presenting off-pipeline work for new
episodes). Canonical form: the record without ``state_sha256``,
JSON with sorted keys, two-space indent, UTF-8, trailing newline;
``state_sha256`` is the SHA-256 of that encoding. Artifact paths
are relative to the record's directory and must stay inside it.

Stage rules (owner decision, 2026-11-20): a record created by this
tooling carries the top-level marker ``stage_rules`` and is
*rules-bound*. Sealing or verifying a stage of a rules-bound
record fails closed on the stage's hard rules
(``docs/STAGE_RULES.md``): the machine-checkable rules are read
from the stage entry itself (voice: ``checks.synthesis_requests``
— the planned main takes — must be present and at most
``MAX_SYNTHESIS_REQUESTS``, and ``checks.repair_requests`` must
be present; repairs of acoustically proven defects are counted
separately from the cap, and when any occurred
``checks.repair_log`` must reference the voice record file that
logs each repair with its defect proof and post-repair
verification — rule [K06] under the owner's counting ruling of
2026-11-20, docs/DECISIONS.md); every other hard rule of the stage must carry an
attestation line in the entry (``attestations``: one entry per
rule id in ``ATTESTATION_RULES``, status ``done``, or ``na`` with
a non-empty reason). Records without the marker predate the
system (E2–E5) and are grandfathered: their entries are checked
for existence and integrity only, exactly as before.

Rule effective dates (owner decision, 2026-11-22): a hard rule
adopted after a stage entry was sealed does not retroactively
invalidate that entry. ``RULE_EFFECTIVE_DATES`` records the
adoption date of such a rule; the rule binds a stage entry only
when the entry's own date is on or after that date (an
unparseable entry date fails closed and the rule binds). An
entry recorded earlier may still carry the attestation — early
compliance is not an error.

Waivers (owner decision, 2026-11-22): an attestation may instead
be answered ``waived``, naming a row of the exceptions register
(``docs/exceptions-register.json``; the same rows are rendered
for humans in docs/STAGE_RULES.md). The gate loads the register
and fails closed unless the named row exists, covers the same
rule, and is unexpired on the stage entry's own date; a
structurally defective register (an empty field, an unparseable
expiry, a duplicated id, or more than one renewal row for one
rule+path) fails every waiver claim. Legacy is hard-defined by
``LEGACY_CUTOFF``: a markerless record may present a waiver at
all only when every stage entry predates the cutoff — a newer
record cannot claim legacy to dodge the register. The register
path may be overridden with the ``EPISODE_STATE_EXCEPTIONS_REGISTER``
environment variable (the test suite uses fixture registers).

Cold review (owner decision, 2026-11-22): a scene_sample or
full_render entry dated on or after ``COLD_REVIEW_CUTOFF`` must
carry a structured ``cold_review`` record — {file_sha256, routes,
triage_ref} — proving a cold first-viewer review of the exact
delivered file ran before delivery to the owner: file_sha256 must
equal the entry's own recorded artifact hash (a re-render
invalidates the review), routes must include ``gemini-web`` (the
mandatory sound+vision route), and triage_ref must reference the
recorded triage of every finding. Entries dated before the cutoff
verify exactly as before, as do markerless legacy records.
"""
import hashlib
import json
import os
from datetime import date
from pathlib import Path

SCHEMA = 'timeledger.episode-state.v1'
STATE_NAME = 'episode-state.json'
STAGES = ('topic', 'comparison', 'text_lock', 'voice', 'scene_sample',
          'full_render', 'final_package')
PREVIOUS = {'comparison': 'topic', 'text_lock': 'comparison',
            'voice': 'text_lock', 'scene_sample': 'voice',
            'full_render': 'scene_sample', 'final_package': 'full_render'}
TRANSITIONS = ('text_lock', 'voice', 'full_render', 'final_package')
MAX_WALK = 6

RULES_MARKER = 'stage-rules.v1'
# Records created before this date are legacy (see the header);
# the date also hard-defines which markerless records may present
# a waiver at all (owner decision, 2026-11-22).
LEGACY_CUTOFF = '2026-11-20'
REGISTER_ENV = 'EPISODE_STATE_EXCEPTIONS_REGISTER'
MAX_SYNTHESIS_REQUESTS = 2
# The cold-review gate applies to scene_sample / full_render
# entries dated on or after this date (owner decision, 2026-11-22);
# earlier entries verify exactly as before.
COLD_REVIEW_CUTOFF = '2026-11-22'
COLD_REVIEW_STAGES = ('scene_sample', 'full_render')
COLD_REVIEW_RULES = {'scene_sample': 'D13', 'full_render': 'F7'}
COLD_REVIEW_ROUTE = 'gemini-web'
# Machine-checked hard rules per stage (docs/STAGE_RULES.md ids).
MACHINE_RULES = {'voice': ('V1',), 'scene_sample': ('D13',),
                 'full_render': ('F7',)}
# Attested hard rules per stage: every other hard rule of the stage.
# This table mirrors docs/STAGE_RULES.md exactly; the episode-state
# tests parse the document and fail if the two drift apart.
ATTESTATION_RULES = {
    'topic': ('T1', 'T2', 'T3', 'T4'),
    'comparison': ('M1', 'M2', 'M3'),
    'text_lock': ('X1', 'X2', 'X3', 'X4', 'X5', 'X6'),
    'voice': ('V2', 'V3', 'V4', 'V5', 'V6', 'V7'),
    'scene_sample': ('D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8',
                     'D9', 'D10', 'D11', 'D12'),
    'full_render': ('F1', 'F2', 'F3', 'F4', 'F5', 'F6'),
    'final_package': ('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'),
}
# Rules adopted after the stage-rules system already held sealed
# records: a rule listed here binds only stage entries recorded on
# or after its adoption date (judged on the entry's own date, like
# waivers). A rule absent here binds every rules-bound entry.
RULE_EFFECTIVE_DATES = {('text_lock', 'X6'): '2026-11-22'}


def _rule_binds(stage, rule, entry_date):
    """Whether `rule` binds a stage entry recorded on `entry_date`.

    Rules without an adoption date bind every entry. For a dated
    rule, an unparseable entry date fails closed (the rule binds).
    """
    since = RULE_EFFECTIVE_DATES.get((stage, rule))
    if since is None:
        return True
    if entry_date is None:
        return True
    return entry_date >= _parse_date(since)


def _digest(b):
    return hashlib.sha256(b).hexdigest()


def _encode(d):
    return (json.dumps(d, sort_keys=True, ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n').encode()


def _seal(record):
    return _digest(_encode({k: v for k, v in record.items()
                             if k != 'state_sha256'}))


def load(path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError('Episode state record missing or unsafe: ' + str(path))
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError('Episode state record unreadable: ' + str(path) + ': ' + str(exc))
    if not isinstance(record, dict) or record.get('schema') != SCHEMA:
        raise ValueError('Unknown episode state schema: ' + str(path))
    if record.get('state_sha256') != _seal(record):
        raise ValueError('Episode state record has been altered since it was sealed: ' + str(path))
    return record


def _artifact_path(base, rel):
    p = (Path(base) / rel).resolve()
    if not p.is_relative_to(Path(base).resolve()):
        raise ValueError('Stage artifact escapes the episode directory: ' + str(rel))
    return p


def stage_valid(record, base, stage):
    entry = record.get('stages', {}).get(stage)
    if not entry:
        return False
    p = _artifact_path(base, entry['artifact'])
    return p.is_file() and _digest(p.read_bytes()) == entry['sha256']


def rules_bound(record):
    return record.get('stage_rules') == RULES_MARKER


def _parse_date(value):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _register_path():
    override = os.environ.get(REGISTER_ENV)
    if override:
        return Path(override)
    return (Path(__file__).resolve().parents[4] / 'docs'
            / 'exceptions-register.json')


def _load_register():
    """The exceptions register, structurally validated.

    Returns (rows_by_id, errors). The register is a gate file: a
    malformed row must fail closed, never silently weaken a
    waiver check, so every structural defect is an error.
    """
    path = _register_path()
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        return None, ['the exceptions register is unreadable: ' +
                      str(path) + ': ' + str(exc)]
    rows = data.get('exceptions') if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return None, ['the exceptions register holds no exceptions list: ' +
                      str(path)]
    errors = []
    by_id = {}
    groups = {}
    for row in rows:
        if not isinstance(row, dict):
            errors.append('exceptions register row is not an object: ' +
                          json.dumps(row, ensure_ascii=False, sort_keys=True))
            continue
        rid = row.get('id')
        label = rid if isinstance(rid, str) and rid else '<no id>'
        for field in ('id', 'rule', 'path', 'reason', 'owner'):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append('exceptions register row ' + label +
                              ' has an empty ' + field +
                              ' (no owner, no waiver)')
        if _parse_date(row.get('expires')) is None:
            errors.append('exceptions register row ' + label +
                          ' has a missing or unparseable expires' +
                          ' (no expiry, no waiver)')
        if isinstance(rid, str) and rid:
            if rid in by_id:
                errors.append('exceptions register id ' + rid +
                              ' is duplicated')
            by_id[rid] = row
        key = (row.get('rule'), row.get('path'))
        groups[key] = groups.get(key, 0) + 1
    for (rule, path), count in sorted(groups.items(), key=str):
        if count > 2:
            errors.append(
                'exceptions register holds ' + str(count) + ' rows for rule ' +
                str(rule) + ' at ' + str(path) + '; at most one renewal row ' +
                'per (rule, path) — fix the underlying item instead')
    return by_id, errors


def _waiver_errors(stage, rule, item, entry):
    """A 'waived' attestation stands only on a matching register row."""
    wid = item.get('waiver')
    if not isinstance(wid, str) or not wid.strip():
        return ["stage '" + stage + "' attestation " + rule +
                " is 'waived' without naming an exceptions register row" +
                " ('waiver': <row id>)"]
    by_id, errors = _load_register()
    if errors:
        return ["stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                wid + ' but the exceptions register is defective: ' +
                '; '.join(errors)]
    row = by_id.get(wid)
    if row is None:
        return ["stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                wid + ', which has no row in the exceptions register' +
                ' (docs/exceptions-register.json)']
    out = []
    if row.get('rule') != rule:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ', which covers rule ' + str(row.get('rule')) +
                   ', not ' + rule)
    entry_date = _parse_date(entry.get('date'))
    if entry_date is None:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ' but the stage entry carries no parseable date' +
                   " to test the waiver's expiry against")
    elif _parse_date(row['expires']) < entry_date:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ', which expired ' + row['expires'] +
                   ", before the stage entry's date " + str(entry.get('date')) +
                   ' — an expired waiver is a red check, not a historical note')
    return out


def _uses_waiver(entry):
    got = entry.get('attestations') if isinstance(entry, dict) else None
    if isinstance(got, list):
        for item in got:
            if isinstance(item, dict) and item.get('status') == 'waived':
                return True
    return False


def _cold_review_errors(stage, entry):
    """The cold-review gate (owner decision, 2026-11-22).

    A scene_sample / full_render entry dated on or after
    COLD_REVIEW_CUTOFF stands only with a structured cold_review
    record of the exact delivered file. An entry whose date cannot
    be parsed cannot prove it predates the gate, so the gate
    applies (fail closed).
    """
    rule = COLD_REVIEW_RULES[stage]
    entry_date = _parse_date(entry.get('date'))
    if (entry_date is not None
            and entry_date < _parse_date(COLD_REVIEW_CUTOFF)):
        return []
    review = entry.get('cold_review')
    if not isinstance(review, dict):
        return ["stage '" + stage + "' must carry a cold_review record "
                '{file_sha256, routes, triage_ref}: a cold review of the '
                'exact delivered file is required before the file is '
                'delivered to the owner (docs/STAGE_RULES.md, ' + rule + ')']
    errors = []
    if review.get('file_sha256') != entry.get('sha256'):
        errors.append(
            "stage '" + stage + "' cold_review.file_sha256 does not match "
            "the stage artifact's recorded SHA-256 — the review must be "
            'of the exact delivered file, and a re-render invalidates it '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    routes = review.get('routes')
    if (not isinstance(routes, list)
            or any(not isinstance(r, str) for r in routes)
            or COLD_REVIEW_ROUTE not in routes):
        errors.append(
            "stage '" + stage + "' cold_review.routes must list the "
            'routes that ran and include ' + "'" + COLD_REVIEW_ROUTE + "'"
            ' (the Gemini web route is mandatory) '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    triage = review.get('triage_ref')
    if not isinstance(triage, str) or not triage.strip():
        errors.append(
            "stage '" + stage + "' cold_review.triage_ref must reference "
            'the recorded triage of every cold-review finding '
            '(accepted / rejected-with-evidence / sample-context) '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    return errors


def stage_rule_errors(record, stage, entry=None):
    """Hard-rule violations of one stage entry (docs/STAGE_RULES.md).

    Returns a list of human-readable violations. Legacy records
    (no ``stage_rules`` marker) are grandfathered and always
    return []. An absent entry is the caller's existence check,
    not a rule violation, and also returns [].
    """
    if not rules_bound(record):
        # Hard legacy definition (owner decision, 2026-11-22):
        # grandfathering covers records created before LEGACY_CUTOFF.
        # A markerless record may present a waiver at all only when
        # every stage entry predates the cutoff; a newer record
        # cannot claim legacy to dodge the exceptions register.
        # Records that present no waiver verify exactly as before.
        entries = record.get('stages', {})
        if isinstance(entries, dict) and any(
                _uses_waiver(e) for e in entries.values()):
            dates = [_parse_date(e.get('date')) for e in entries.values()
                     if isinstance(e, dict)]
            cutoff = _parse_date(LEGACY_CUTOFF)
            if (not dates or any(d is None for d in dates)
                    or any(d >= cutoff for d in dates)):
                return [
                    'the record presents a waived attestation without the '
                    'stage-rules marker and its entries do not all predate ' +
                    LEGACY_CUTOFF + '; a newer record cannot claim legacy — ' +
                    'the waiver must stand on a row of the exceptions ' +
                    'register (docs/STAGE_RULES.md)']
        return []
    if entry is None:
        entry = record.get('stages', {}).get(stage)
    if not entry:
        return []
    errors = []
    if stage == 'voice':
        checks = entry.get('checks')
        if not isinstance(checks, dict):
            checks = {}
        count = checks.get('synthesis_requests')
        if not isinstance(count, int) or isinstance(count, bool):
            errors.append(
                "stage '" + stage + "' must carry checks.synthesis_requests "
                "(the audio plan's planned main-take count) in its record entry [K06]")
        elif count < 0 or count > MAX_SYNTHESIS_REQUESTS:
            errors.append(
                "stage '" + stage + "' synthesis_requests is " + str(count) +
                '; the cap is at most ' + str(MAX_SYNTHESIS_REQUESTS) + ' [K06]')
        repairs = checks.get('repair_requests')
        if not isinstance(repairs, int) or isinstance(repairs, bool):
            errors.append(
                "stage '" + stage + "' must carry checks.repair_requests "
                '(the proven-defect repair-generation count, 0 when none) '
                'in its record entry [K06]')
        elif repairs < 0:
            errors.append(
                "stage '" + stage + "' repair_requests is " + str(repairs) +
                '; it cannot be negative [K06]')
        elif repairs > 0:
            log = checks.get('repair_log')
            if not isinstance(log, str) or not log.strip():
                errors.append(
                    "stage '" + stage + "' carries repair_requests > 0 but no "
                    'checks.repair_log reference to the repair log (the voice '
                    'record file logging each repair with its defect proof '
                    'and post-repair verification) [K06]')
    if stage in COLD_REVIEW_STAGES:
        errors.extend(_cold_review_errors(stage, entry))
    full = ATTESTATION_RULES[stage]
    entry_date = _parse_date(entry.get('date'))
    want = [rule for rule in full
            if _rule_binds(stage, rule, entry_date)]
    got = entry.get('attestations')
    if not isinstance(got, list):
        errors.append(
            "stage '" + stage + "' must carry an attestations list covering " +
            ', '.join(want) + ' (docs/STAGE_RULES.md)')
    else:
        seen = []
        for item in got:
            if not isinstance(item, dict) or not isinstance(item.get('rule'), str):
                errors.append("stage '" + stage + "' has a malformed attestation entry: " +
                              json.dumps(item, ensure_ascii=False, sort_keys=True))
                continue
            rule = item['rule']
            seen.append(rule)
            if item.get('status') not in ('done', 'na', 'waived'):
                errors.append(
                    "stage '" + stage + "' attestation " + rule +
                    " must have status 'done', 'na' or 'waived'")
            elif item['status'] == 'na':
                reason = item.get('reason')
                if not isinstance(reason, str) or not reason.strip():
                    errors.append(
                        "stage '" + stage + "' attestation " + rule +
                        " is 'na' without a reason")
            elif item['status'] == 'waived':
                errors.extend(_waiver_errors(stage, rule, item, entry))
        unknown = [rule for rule in seen if rule not in full]
        if unknown or len(seen) != len(set(seen)) or \
                any(rule not in seen for rule in want):
            errors.append(
                "stage '" + stage + "' attestations must cover exactly " +
                ', '.join(want) + '; got ' +
                (', '.join(sorted(seen)) if seen else 'none'))
    return errors


def verify_stage(path, stage):
    """Raise ValueError unless `stage` is recorded, intact and rule-clean."""
    if stage not in STAGES:
        raise ValueError('Unknown episode stage: ' + str(stage))
    record = load(path)
    base = Path(path).parent
    entry = record.get('stages', {}).get(stage)
    if not entry:
        raise ValueError(
            "Stage rules: stage '" + stage + "' is not recorded in the episode "
            'state record (' + str(path) + ').')
    p = _artifact_path(base, entry['artifact'])
    if not p.is_file() or _digest(p.read_bytes()) != entry['sha256']:
        raise ValueError(
            "Stage rules: the recorded '" + stage + "' artifact is missing or "
            'has changed since it was recorded: ' + str(p))
    errors = stage_rule_errors(record, stage, entry)
    if errors:
        raise ValueError(
            "Stage rules: stage '" + stage + "' violates hard rules: " +
            '; '.join(errors))
    return stage


def status(path):
    record = load(path)
    base = Path(path).parent
    out = {}
    for stage in STAGES:
        if stage not in record.get('stages', {}):
            out[stage] = 'missing'
        else:
            out[stage] = 'recorded' if stage_valid(record, base, stage) else 'STALE'
    return out


def verify_previous(path, transition):
    """Raise ValueError unless the stage before `transition` is recorded and intact."""
    if transition not in PREVIOUS:
        raise ValueError('Unknown gated transition: ' + str(transition))
    record = load(path)
    base = Path(path).parent
    prev = PREVIOUS[transition]
    entry = record.get('stages', {}).get(prev)
    if not entry:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the previous stage '" + prev +
            "' is not recorded in the episode state record (" + str(path) +
            '). Record it first; off-pipeline work is invalid (AGENTS.md).')
    p = _artifact_path(base, entry['artifact'])
    if not p.is_file():
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded " + prev +
            ' artifact is missing: ' + str(p))
    if _digest(p.read_bytes()) != entry['sha256']:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded " + prev +
            ' artifact has changed since it was recorded (SHA-256 mismatch): ' + str(p))
    errors = stage_rule_errors(record, prev, entry)
    if errors:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded '" + prev +
            "' stage violates hard rules (docs/STAGE_RULES.md): " + '; '.join(errors))
    return prev


def record_stage(path, stage, artifact, recorded_by, on=None,
                 checks=None, attestations=None, cold_review=None):
    if stage not in STAGES:
        raise ValueError('Unknown episode stage: ' + str(stage))
    path = Path(path)
    base = path.parent
    if path.exists():
        record = load(path)
    else:
        record = {'schema': SCHEMA, 'episode': base.name, 'stages': {},
                  'stage_rules': RULES_MARKER}
    art = _artifact_path(base, artifact)
    if not art.is_file():
        raise ValueError('Stage artifact missing: ' + str(art))
    prev = PREVIOUS.get(stage)
    if prev and not stage_valid(record, base, prev):
        raise ValueError(
            "Cannot record stage '" + stage + "': the previous stage '" + prev +
            "' is missing or its artifact no longer matches its recorded SHA-256.")
    if not rules_bound(record) and (checks is not None
                                    or attestations is not None
                                    or cold_review is not None):
        # New-format data on a legacy record opts that record into the
        # stage-rules system from this stage on (explicit, recorded here).
        record['stage_rules'] = RULES_MARKER
    entry = {
        'artifact': artifact,
        'sha256': _digest(art.read_bytes()),
        'date': on or date.today().isoformat(),
        'recorded_by': recorded_by}
    if checks is not None:
        entry['checks'] = checks
    if attestations is not None:
        entry['attestations'] = attestations
    if cold_review is not None:
        entry['cold_review'] = cold_review
    if rules_bound(record):
        errors = stage_rule_errors(record, stage, entry)
        if errors:
            raise ValueError(
                "Cannot record stage '" + stage + "': hard-rule violations "
                '(docs/STAGE_RULES.md): ' + '; '.join(errors))
    record.setdefault('stages', {})[stage] = entry
    record['state_sha256'] = _seal(record)
    path.write_bytes(_encode(record))
    return record


def discover(start):
    p = Path(start)
    if p.is_file():
        p = p.parent
    for depth, candidate in enumerate((p, *p.parents)):
        if depth > MAX_WALK:
            break
        f = candidate / STATE_NAME
        if f.is_file():
            return f
    return None


def enforce_near(starts, transition):
    """Verify `transition`'s gate against the first state record found near
    any start path. Returns the record path, or None when no record exists
    nearby (legacy episode; gates inactive)."""
    for start in starts:
        found = discover(start)
        if found is not None:
            verify_previous(found, transition)
            return found
    return None
