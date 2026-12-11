#!/usr/bin/env python3
"""Gating producers (lean-contract migration, 2026-12-10).

The twelve gating registry ids: the nine that had no producer after
red-team landed 1 (seventh verdict A) — their verdicts
could only be declared, so release_check read them
INCOMPLETE and no complete packet could release:

  stage.d12_samples_measurement   _d12_machine_errors
  stage.d16_fresh_eyes_factual    _factual_review_errors
  stage.a4_proof_narration        _stage_check_proof
  stage.record_integrity          load + chain/date/
                                  receipt/all-artifacts
  stage.attestation_coverage      _attestation_coverage_
                                  errors, every stage
  stage.seal_trust_bindings       _d6_machine_errors +
                                  _full_render_preflight_
                                  errors + _final_gates_
                                  binding_errors
  stage.adjudication_release      derived from the
                                  final-gates binding run
                                  (its tail IS
                                  _released_outcome_
                                  errors; see below)
  stage.m1_comparison_evidence    _comparison_evidence_
                                  errors (verifier item 8:
                                  the flipped release
                                  recompute re-derives the
                                  comparison evidence, not
                                  only the comparison seal)
  stage.x8_claim_verification     _claim_verification_
                                  errors (Batch C item 12:
                                  deciding claim_binding
                                  member from episode 19;
                                  NOT_APPLICABLE below)
  stage.production_line           _line_checklist_
                                  errors, every stage
                                  (Batch 3 carve-out from
                                  episode 19;
                                  NOT_APPLICABLE below)
  upload.package_metadata         youtube_upload.
                                  parse_publication_package
  render.preflight_binding        package_render_inputs.
                                  verify_inputs

This module invents no check: every verdict is the
existing computation's error list, mapped honestly —
errors present = FAIL, computation ran clean = PASS,
input missing / entry absent / legacy-vacuous /
closed-packet hash-only = INCOMPLETE. Absence is never
a pass, and a legacy record's vacuous [] is never
reported PASS: the seal never judged it under current
rules, so this producer cannot either.

Adjudication derivation (exact, recorded in
lean_contract.GATING_PRODUCER_IDS): _final_gates_
binding_errors validates the run record first and
returns _released_outcome_errors(...) as its tail.
So: binding run clean => every released outcome was
validated => PASS. Binding errors naming a released
entry / class binding / checker-defect ticket => the
adjudication claim itself failed => FAIL. Binding
errors of any other kind => the run record never
reached adjudication validation => INCOMPLETE, never
a guessed PASS or FAIL.

Output: ONE verdict document, kind 'gating_verdicts',
schema 1, carrying exactly the twelve ids, the packet
binding {episode, inputs_sha256, tool_commit} and the
evidence hashes of the bytes judged {state_sha256,
package_sha256, render_inputs_sha256} (null where the
input was absent — release_check refuses a PASS whose
evidence hash is missing). release_check accepts
these ids only from this document shape.

CLI:
  gating_producers.py --state episode-state.json
      --package publication-package.md
      --render-inputs inputs-tree
      --episode 18 --inputs-sha256 HEX --tool-commit SHA
      [--out gating-verdicts.json]

Every input flag is optional at the CLI so a partial
packet still gets an honest document (missing input =
INCOMPLETE for its ids); the binding flags are
required — an unbound document is declaration.
Exit: 0 all PASS, 1 any FAIL/INCOMPLETE, 2 binding
refused (no document emitted).
"""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import episode_state as E  # noqa: E402
import youtube_upload as Y  # noqa: E402

GATING_IDS = (
    'stage.d12_samples_measurement',
    'stage.d16_fresh_eyes_factual',
    'stage.a4_proof_narration',
    'stage.record_integrity',
    'stage.attestation_coverage',
    'stage.seal_trust_bindings',
    'stage.adjudication_release',
    'stage.m1_comparison_evidence',
    'stage.x8_claim_verification',
    'stage.production_line',
    'upload.package_metadata',
    'render.preflight_binding',
)
# Stages a release packet must carry before upload.
# final_package is recorded at publication, after the
# release recompute, so it is judged when present and
# not demanded here.
REQUIRED_STAGES = ('topic', 'comparison', 'text_lock',
                   'voice', 'scene_sample', 'full_render')
_ADJUDICATION_MARKERS = ('released entry',
                         'release bound into entry',
                         'checker-defect ticket',
                         'ADJUDICATED')


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _verdict(errors, incomplete_reason=None):
    """(verdict, findings) from an error list. A named
    incomplete reason outranks PASS but never hides a
    FAIL the computation actually found. Errors that
    ALL carry the seal's own cannot-judge markers
    ('INCOMPLETE: ' prefix, D12 'is BLOCKED:') read
    INCOMPLETE, not FAIL — the computation could not
    run, and release_check refuses a gating INCOMPLETE
    by name, so nothing is excused by the distinction."""
    errors = [str(e) for e in errors]
    if errors and all(
            e.startswith('INCOMPLETE: ')
            or ' is BLOCKED:' in e for e in errors):
        return 'INCOMPLETE', errors
    if errors:
        return 'FAIL', errors
    if incomplete_reason:
        return 'INCOMPLETE', [incomplete_reason]
    return 'PASS', []


def _package_render_inputs():
    tools = (HERE.parents[2] / 'FROZEN_FORMAT_V1'
             / 'tools')
    spec = importlib.util.spec_from_file_location(
        'package_render_inputs',
        tools / 'package_render_inputs.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _render_inputs_digest(inputs):
    """Digest of the exact files verify_inputs judges:
    the gate record, the bound shotlist and data.json,
    name-bound so a swap changes the digest."""
    digest = hashlib.sha256()
    found = False
    for rel in ('gates/preflight-record.json',
                'gates/samples-record.json',
                'gates/shotlist.json',
                'gates/manifest.json',
                'project/src/data.json'):
        path = Path(inputs) / rel
        if path.is_file():
            found = True
            digest.update(rel.encode())
            digest.update(b'\0')
            digest.update(path.read_bytes())
            digest.update(b'\0')
    return digest.hexdigest() if found else None


def _state_verdicts(state_path, episode):
    """The eight stage.* verdicts + state evidence hash.
    Returns ({rid: (verdict, findings)}, sha|None).
    Raises ValueError when the record's episode identity
    contradicts the binding episode — no document may
    bind verdicts to the wrong episode."""
    ids = [r for r in GATING_IDS if r.startswith('stage.')]
    if state_path is None or not Path(state_path).is_file():
        reason = ('no episode-state record supplied — '
                  'the seal computations cannot run')
        return {r: ('INCOMPLETE', [reason]) for r in ids}, None
    state_path = Path(state_path)
    evidence_sha = _sha256_bytes(state_path.read_bytes())
    base = state_path.parent
    try:
        record = E.load(str(state_path))
    except (ValueError, OSError) as exc:
        # Present but unreadable / schema / self-hash:
        # judged, and bad. Record integrity FAILs; the
        # computations that need a loaded record cannot
        # run at all.
        out = {r: ('INCOMPLETE',
                   ['episode-state record did not load: '
                    + str(exc)]) for r in ids}
        out['stage.record_integrity'] = (
            'FAIL', ['episode-state record did not load: '
                     + str(exc)])
        return out, evidence_sha
    ep_num = E._record_episode_number(record)
    if ep_num is not None and episode is not None \
            and ep_num != episode:
        raise ValueError(
            f'episode-state record is episode {ep_num}, '
            f'not the binding episode {episode} — '
            'verdicts for one episode must not bind '
            'another')
    stages = record.get('stages', {})
    if not isinstance(stages, dict):
        stages = {}
    entries = {s: stages.get(s) for s in E.STAGES}
    missing = [s for s in REQUIRED_STAGES
               if not isinstance(entries.get(s), dict)]
    legacy = not E.rules_bound(record) and not any(
        E._markerless_governed(record, e)
        for e in entries.values() if isinstance(e, dict))
    closed_list, closed_errors = E._closed_packet_paths()
    closed = bool(closed_list) and E._is_closed_packet(
        str(state_path))
    # Why a stage computation may not read PASS even
    # when its error list is empty: the [] would be
    # vacuous (legacy / closed / entry absent), and
    # vacuity is not a judgement.
    def vacuity(stage):
        if closed:
            return ('closed packet: hash-only, the stage '
                    'rules are not re-derived — no current '
                    'verdict exists to emit')
        if legacy:
            return ('legacy record: the seal never judged '
                    'it under current rules, so its empty '
                    'error list is vacuity, not a pass')
        if not isinstance(entries.get(stage), dict):
            return (f"stage '{stage}' is not recorded — "
                    'the computation has nothing to judge')
        return None

    out = {}
    # record_integrity: the hash family judges every
    # record, legacy and closed included — that is its
    # doctrine. A packet missing required stages is
    # incomplete, not intact-for-release.
    errors = []
    errors.extend(E._all_artifacts_errors(record, base))
    errors.extend(E._chain_errors(record))
    errors.extend(E._date_errors(record))
    errors.extend(E._receipt_chain_errors(record))
    if closed_errors:
        errors.extend(closed_errors)
    out['stage.record_integrity'] = _verdict(
        errors,
        'required stage(s) not recorded: '
        + ', '.join(missing) if missing else None)
    # d12 / d16 / a4: direct computations.
    entry = entries.get('scene_sample')
    out['stage.d12_samples_measurement'] = _verdict(
        E._d12_machine_errors(entry, base=base,
                              ep_num=ep_num)
        if isinstance(entry, dict) and not vacuity(
            'scene_sample') else [],
        vacuity('scene_sample'))
    out['stage.d16_fresh_eyes_factual'] = _verdict(
        E._factual_review_errors(record, entry, base=base)
        if isinstance(entry, dict) and not vacuity(
            'scene_sample') else [],
        vacuity('scene_sample'))
    entry = entries.get('text_lock')
    out['stage.a4_proof_narration'] = _verdict(
        E._stage_check_proof(record, 'text_lock', entry,
                             base,
                             record_path=str(state_path))
        if isinstance(entry, dict) and not vacuity(
            'text_lock') else [],
        vacuity('text_lock'))
    # attestation_coverage: every recorded stage, the
    # seal's own extracted computation. Missing required
    # stages read INCOMPLETE.
    errors = []
    for stage in E.STAGES:
        entry = entries.get(stage)
        if not isinstance(entry, dict):
            continue
        errors.extend(E._attestation_coverage_errors(
            record, stage, entry,
            record_path=str(state_path), ep_num=ep_num,
            d6_machine=(stage == 'scene_sample'
                        and E._is_governed(entry))))
    incomplete = vacuity('topic') if legacy or closed \
        else ('required stage(s) not recorded: '
              + ', '.join(missing) if missing else None)
    out['stage.attestation_coverage'] = _verdict(
        errors if not (legacy or closed) else [],
        incomplete)
    # m1_comparison_evidence (verifier item 8): the
    # comparison evidence recomputed for release, the
    # same computation the comparison seal runs. The seal
    # check is era-gated (episode 18+); below that era —
    # or with no episode identity — its [] is vacuity,
    # never a PASS this producer may emit.
    entry = entries.get('comparison')
    m1_vacuity = vacuity('comparison')
    if m1_vacuity is None and (
            ep_num is None
            or ep_num < E.AUDIT_SEAL_FROM_EPISODE):
        m1_vacuity = (
            'episode identity '
            + (str(ep_num) if ep_num is not None
               else 'absent')
            + ' stands below the audit-seal era (episode '
            + str(E.AUDIT_SEAL_FROM_EPISODE)
            + '+) — the comparison-evidence check does '
            'not judge it, so no current verdict exists '
            'to emit')
    out['stage.m1_comparison_evidence'] = _verdict(
        E._comparison_evidence_errors(
            entry, base=base,
            record_path=str(state_path), ep_num=ep_num)
        if isinstance(entry, dict) and not m1_vacuity
        else [],
        m1_vacuity)
    # x8_claim_verification (Batch C item 12): the
    # deciding claim-binding seal re-derived for
    # release. Below episode 19 the check does not
    # judge the episode: NOT_APPLICABLE under the
    # registry's na_allowed grandfather entry, never a
    # vacuous PASS and never an INCOMPLETE that would
    # block an E18 release X8 never governed.
    entry = entries.get('text_lock')
    x8_vacuity = vacuity('text_lock')
    if x8_vacuity is None and ep_num is not None \
            and ep_num < E.CLAIM_VERIFICATION_FROM_EPISODE:
        out['stage.x8_claim_verification'] = (
            'NOT_APPLICABLE',
            ['episode ' + str(ep_num) + ' stands below '
             'the X8 era (episode '
             + str(E.CLAIM_VERIFICATION_FROM_EPISODE)
             + '+) — never re-judged'])
    elif x8_vacuity is None and ep_num is None:
        out['stage.x8_claim_verification'] = (
            'INCOMPLETE',
            ['no episode identity — cannot prove the '
             'pre-X8 exemption'])
    else:
        out['stage.x8_claim_verification'] = _verdict(
            E._claim_verification_errors(
                entry, base=base,
                record_path=str(state_path),
                ep_num=ep_num)
            if isinstance(entry, dict) and not x8_vacuity
            else [],
            x8_vacuity)
    # production_line (Batch 3): the line checklist
    # re-derived for release, every stage. Below
    # episode 19 NOT_APPLICABLE (registry na_allowed;
    # E18 never re-judged, never retro-blocked). At
    # E19+ a missing stage is INCOMPLETE, an unticked
    # or unevidenced item FAIL — the same computation
    # set-visibility enforces at publication.
    if ep_num is not None and ep_num < \
            E.LINE_CHECKLIST_FROM_EPISODE:
        out['stage.production_line'] = (
            'NOT_APPLICABLE',
            ['episode ' + str(ep_num) + ' stands below '
             'the production-line era (episode '
             + str(E.LINE_CHECKLIST_FROM_EPISODE)
             + '+) — never re-judged'])
    elif legacy or closed:
        out['stage.production_line'] = _verdict(
            [], vacuity('topic'))
    else:
        line_errors = []
        for stage in E.STAGES:
            entry = entries.get(stage)
            if isinstance(entry, dict):
                line_errors.extend(
                    E._line_checklist_errors(
                        stage, entry, base=base,
                        record_path=str(state_path),
                        ep_num=ep_num, record=record))
        all_missing = [st for st in E.STAGES
                       if not isinstance(
                           entries.get(st), dict)]
        out['stage.production_line'] = _verdict(
            line_errors,
            'stage(s) not recorded: '
            + ', '.join(all_missing)
            if all_missing else None)
    # seal_trust_bindings + adjudication_release share
    # the full_render binding run; see module docstring
    # for the exact adjudication derivation.
    scene = entries.get('scene_sample')
    full = entries.get('full_render')
    trust_errors = []
    binding_errors = []
    if isinstance(scene, dict) and not vacuity(
            'scene_sample'):
        trust_errors.extend(E._d6_machine_errors(
            scene, base=base,
            narration_sha256=E._locked_narration_sha(
                record, base),
            record_path=str(state_path),
            episode=record.get('episode'),
            already_sealed=E._entry_already_sealed(
                record, 'scene_sample', scene)))
        # The registry note names D6/D15 resolution as
        # one trust complex; D15 also keeps its own
        # advisory registry id.
        trust_errors.extend(E._d15_machine_errors(
            scene, base=base,
            record_path=str(state_path)))
    if isinstance(full, dict) and not vacuity(
            'full_render'):
        trust_errors.extend(
            E._full_render_preflight_errors(
                record, full, base))
        binding_errors = E._final_gates_binding_errors(
            full, base, record_path=str(state_path),
            already_sealed=E._entry_already_sealed(
                record, 'full_render', full))
        trust_errors.extend(binding_errors)
    trust_incomplete = vacuity('scene_sample') \
        or vacuity('full_render')
    out['stage.seal_trust_bindings'] = _verdict(
        trust_errors, trust_incomplete)
    if vacuity('full_render'):
        out['stage.adjudication_release'] = (
            'INCOMPLETE', [vacuity('full_render')])
    elif not binding_errors:
        out['stage.adjudication_release'] = ('PASS', [])
    elif any(marker in e for e in binding_errors
             for marker in _ADJUDICATION_MARKERS):
        out['stage.adjudication_release'] = (
            'FAIL', [e for e in binding_errors
                     if any(m in e for m in
                            _ADJUDICATION_MARKERS)])
    else:
        out['stage.adjudication_release'] = (
            'INCOMPLETE',
            ['the final-gates binding run refused before '
             'adjudication validation, so no released '
             'outcome was judged: '
             + '; '.join(binding_errors)])
    return out, evidence_sha


def _package_verdict(package_path):
    if package_path is None \
            or not Path(package_path).is_file():
        return ('INCOMPLETE',
                ['no publication package supplied — '
                 'titles/description/tags unjudged']), None
    data = Path(package_path).read_bytes()
    try:
        Y.parse_publication_package(
            data.decode('utf-8'))
    except (Y.UploadError, UnicodeDecodeError) as exc:
        return ('FAIL', [str(exc)]), _sha256_bytes(data)
    return ('PASS', []), _sha256_bytes(data)


def _render_verdict(inputs_path):
    if inputs_path is None \
            or not Path(inputs_path).is_dir():
        return ('INCOMPLETE',
                ['no packaged render inputs supplied — '
                 'the preflight binding is unjudged']), None
    digest = _render_inputs_digest(inputs_path)
    mod = _package_render_inputs()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = mod.verify_inputs(str(inputs_path))
    except Exception as exc:  # malformed tree: judged, bad
        return ('FAIL',
                [f'verify_inputs crashed on the packaged '
                 f'tree: {exc!r}']), digest
    detail = buf.getvalue().strip()
    if rc == 0:
        return ('PASS', []), digest
    return ('FAIL', [detail or 'verify_inputs refused']), \
        digest


def gating_verdicts(state=None, package=None,
                    render_inputs=None, episode=None):
    """({rid: (verdict, findings)}, evidence dict) for
    exactly the twelve gating ids."""
    verdicts, state_sha = _state_verdicts(state, episode)
    verdicts['upload.package_metadata'], package_sha = \
        _package_verdict(package)
    verdicts['render.preflight_binding'], render_sha = \
        _render_verdict(render_inputs)
    evidence = {'state_sha256': state_sha,
                'package_sha256': package_sha,
                'render_inputs_sha256': render_sha}
    return {rid: verdicts[rid] for rid in GATING_IDS}, \
        evidence


def verdict_document(state=None, package=None,
                     render_inputs=None, binding=None):
    """The bound gating_verdicts document. Binding
    {episode, inputs_sha256, tool_commit} is required
    and validated; a malformed binding raises
    ValueError and no document exists."""
    if not isinstance(binding, dict):
        raise ValueError('no packet binding supplied')
    episode = binding.get('episode')
    if isinstance(episode, bool) \
            or not isinstance(episode, int) or episode <= 0:
        raise ValueError(
            f'episode {episode!r} is not a positive int')
    if not re.fullmatch(r'[0-9a-f]{64}',
                        str(binding.get('inputs_sha256',
                                        ''))):
        raise ValueError(
            'inputs_sha256 is not a SHA-256 hex digest')
    commit = binding.get('tool_commit')
    if not isinstance(commit, str) or not commit.strip():
        raise ValueError('tool_commit is missing')
    verdicts, evidence = gating_verdicts(
        state=state, package=package,
        render_inputs=render_inputs, episode=episode)
    findings, incomplete = [], []
    for rid in GATING_IDS:
        verdict, rows = verdicts[rid]
        target = findings if verdict == 'FAIL' \
            else incomplete if verdict == 'INCOMPLETE' \
            else None
        if target is not None:
            target.extend(
                {'check_id': rid,
                 'kind': 'failure' if verdict == 'FAIL'
                 else 'incomplete',
                 'text': text} for text in rows)
    return {
        'kind': 'gating_verdicts', 'schema': 1,
        'producer': 'gating_producers.py',
        'episode': episode,
        'inputs_sha256': binding['inputs_sha256'],
        'tool_commit': commit,
        'evidence': evidence,
        'verdicts': {rid: verdicts[rid][0]
                     for rid in GATING_IDS},
        'findings': findings,
        'incomplete': incomplete,
        'unmapped': [],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--state',
                    help='episode-state.json packet record')
    ap.add_argument('--package',
                    help='publication-package.md')
    ap.add_argument('--render-inputs',
                    help='packaged render inputs tree')
    ap.add_argument('--episode', type=int, required=True)
    ap.add_argument('--inputs-sha256', required=True)
    ap.add_argument('--tool-commit', required=True)
    ap.add_argument('--out',
                    help='write the document here instead '
                         'of stdout')
    args = ap.parse_args(argv)
    try:
        doc = verdict_document(
            state=args.state, package=args.package,
            render_inputs=args.render_inputs,
            binding={'episode': args.episode,
                     'inputs_sha256': args.inputs_sha256,
                     'tool_commit': args.tool_commit})
    except ValueError as exc:
        print(f'gating producers refused: {exc}',
              file=sys.stderr)
        return 2
    text = json.dumps(doc, indent=2, sort_keys=True) + '\n'
    if args.out:
        Path(args.out).write_text(text, encoding='utf-8')
    else:
        print(text, end='')
    return 0 if all(v == 'PASS'
                    for v in doc['verdicts'].values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
