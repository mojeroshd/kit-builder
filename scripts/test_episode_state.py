#!/usr/bin/env python3
"""Episode state record + hard transition gates (owner decision, 2026-11-19).

Covers: record order enforcement, seal tampering, per-transition
blocked-when-missing / blocked-when-changed / passes-when-valid,
and the live wiring at Text Lock (script_locks.text_lock) and at
the final package step (scripts/publication_step.py).
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(NATIVE))
import episode_state as E  # the native core module, not scripts/episode_state.py (CLI)


@contextmanager
def pinned_clock(iso='2026-12-04T23:59:59+00:00'):
    """Pin the episode-state module clock around a block
    (the _set_clock_for_tests mechanism, v2.12 item 2).

    Fixture-repair note (root-fix round 3, 2026-12-05):
    the gate repair made the zoom-framing / EndCard
    bindings MANDATORY for scene_sample entries dated
    on/after ROOTFIX_BINDING_FROM (2026-12-05), judged on
    the entry's first seal — the module clock. Fixture
    chains authored in the pre-binding era (their shared
    preflight record is the v2.2 writer's shape, which
    predates those layers) sealed clean every day until
    the boundary date arrived, then failed on the
    calendar alone — the wall-clock bomb the injectable
    clock exists to defuse. Tests whose subject is
    ANOTHER gate pin their scene_sample seals to the
    last moment of the era their fixtures were authored
    in (governed — after GOVERNANCE_CUTOFF — and before
    ROOTFIX_BINDING_FROM). The binding machinery's own
    era tests (RootFixEraBindings) drive the check
    directly on explicit dates and stay unpinned."""
    from datetime import datetime
    moment = datetime.fromisoformat(iso)
    prev = E._set_clock_for_tests(lambda: moment)
    try:
        yield
    finally:
        E._set_clock_for_tests(prev)


def attest(stage, episode=None, **overrides):
    """A complete attestation block for `stage` from the code table.

    With `episode`, converted rules (deleted from E18)
    and line-covered + advisory rules (deleted from
    E19) are stripped exactly as the seal demands."""
    skip = set()
    if episode is not None:
        skip.update(
            rule for rule in
            E.CONVERTED_ATTESTATION_RULES.get(stage, ())
            if episode >=
            E.converted_attestation_from_episode(
                stage, rule))
    if episode is not None and episode >= \
            E.LINE_COVERED_ATTESTATION_FROM_EPISODE:
        skip.update(E.LINE_COVERED_ATTESTATION_RULES.get(
            stage, ()))
        # Batch 3: advisory rules are notes, not
        # attestation lines, from E19 — zero
        # [attestation] blocking.
        skip.update(E.ADVISORY_ATTESTATION_RULES.get(
            stage, ()))
    out = []
    for rule in E.ATTESTATION_RULES[stage]:
        if rule in skip:
            continue
        item = {'rule': rule, 'status': 'done'}
        item.update(overrides.get(rule, {}))
        out.append(item)
    if stage == 'scene_sample':
        # D6 is a machine rule for governed entries (post-E8 fix
        # build) but stays an attestation for grandfathered ones;
        # the helper carries the legacy line and governed-entry
        # fixtures strip it explicitly.
        item = {'rule': 'D6', 'status': 'done'}
        item.update(overrides.get('D6', {}))
        out.insert(5, item)
        # D12 likewise (v2.12 item 6 remainder): a machine rule
        # for entries dated on/after 2026-12-04, an attestation
        # before; the helper carries the line and measurement-
        # era fixtures strip it explicitly.
        item = {'rule': 'D12', 'status': 'done'}
        item.update(overrides.get('D12', {}))
        out.append(item)
    return out


def typed_line_checklist(packet, stage, entry,
                         episode=19, create_derived=True):
    """A fully ticked production-line checklist for
    `stage` (Batch 3): each item binds its producer /
    read-back artifact written into `packet` (no
    agent-authored line receipt exists), derived items
    bind the entry's own T6/M1/X8/D12/D16/F7 record
    (created here when create_derived and absent).
    One generic file for every item ticks nothing."""
    packet = Path(packet)
    entry_sha = entry.get('sha256') or 'a' * 64
    day = '2026-12-10'

    def write(name, doc):
        raw = doc if isinstance(doc, bytes) else (
            json.dumps(doc) + '\n').encode()
        path = packet / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {'status': 'done',
                'evidence': {
                    'artifact': name,
                    'sha256': hashlib.sha256(
                        raw).hexdigest()}}

    def png(width=1280, height=720, tag=b''):
        return (b'\x89PNG\r\n\x1a\n'
                + (13).to_bytes(4, 'big') + b'IHDR'
                + width.to_bytes(4, 'big')
                + height.to_bytes(4, 'big')
                + b'\x08\x02\x00\x00\x00' + tag)

    def binding_tick(binding):
        return {'status': 'done', 'evidence': binding}

    ticks = {}
    for item in E.LINE_CHECKLIST_ITEMS[stage]:
        if item == 'demand_evidence':
            evidence = entry.get('demand_evidence')
            if not isinstance(evidence, dict) \
                    and create_derived:
                evidence = {'query': 'what were greenbacks'}
                for kind, schema, field in (
                        ('autocomplete',
                         'timeledger.gate1-autocomplete.v1',
                         'suggestions'),
                        ('trends',
                         'timeledger.gate1-trends.v1',
                         'values'),
                        ('outlier',
                         'timeledger.gate1-outlier.v1',
                         'videos')):
                    doc = {'schema': schema, 'date': day,
                           'query': 'what were'
                           if kind == 'autocomplete'
                           else 'what were greenbacks',
                           field: []}
                    if kind == 'trends':
                        doc['direction'] = 'flat'
                    if kind == 'outlier':
                        doc['small_channel_outliers'] = []
                    tick = write('line-demand-' + kind
                                 + '.json', doc)
                    evidence[kind] = tick['evidence']
                entry['demand_evidence'] = evidence
            bound = None
            if isinstance(evidence, dict):
                for kind in ('trends', 'autocomplete',
                             'outlier'):
                    if isinstance(evidence.get(kind), dict):
                        bound = evidence[kind]
                        break
            ticks[item] = binding_tick(bound) if bound \
                else write('line-demand-unbound.json',
                           {'schema':
                            'timeledger.gate1-trends.v1',
                            'date': day, 'query': 'x',
                            'direction': 'flat',
                            'values': []})
        elif item == 'competitor_transcripts_comments':
            bound = None
            evidence = entry.get('comparison_evidence')
            if isinstance(evidence, dict):
                for row in evidence.get('competitors') or []:
                    if isinstance(row, dict):
                        for kind in ('comments',
                                     'transcript'):
                            if isinstance(row.get(kind),
                                          dict):
                                bound = row[kind]
                                break
                    if bound:
                        break
            if bound is None and create_derived:
                transcript = write(
                    'line-transcripts/competitor1.txt',
                    b'transcript of competitor1\n')
                comments = write(
                    'line-comments/competitor1.json',
                    {'schema': 'timeledger.comments.v1',
                     'date': day,
                     'video_id': 'competitor1',
                     'source': 'YouTube Data API v3 '
                               'commentThreads.list '
                               'order=relevance',
                     'comments': [{'text': 'why?'}]})
                entry['comparison_evidence'] = {
                    'competitors': [{
                        'video_id': 'competitor1',
                        'transcript': dict(
                            transcript['evidence'],
                            origin='agent_fetched',
                            method='yt-dlp captions',
                            date=day),
                        'comments': dict(
                            comments['evidence'], count=1,
                            route='commentThreads.list '
                                  '(scripts/'
                                  'comment_mining.py)')}]}
                bound = comments['evidence']
            ticks[item] = binding_tick(bound) if bound \
                else write('line-comments-unbound.json',
                           {'schema':
                            'timeledger.comments.v1',
                            'date': day,
                            'video_id': 'competitor1',
                            'comments': []})
        elif item == 'claims_verified':
            binding = entry.get('claim_verification')
            if not isinstance(binding, dict) \
                    and create_derived:
                ledger_raw = (
                    'claim_id,claim,source,status\n'
                    'C01,"63 million in 1778",'
                    '"https://www.loc.gov/item/123/",'
                    'verified\n').encode()
                ledger_tick = write('line-claim-ledger.csv',
                                    ledger_raw)
                snapshot_tick = write(
                    'line-source-loc.txt',
                    b'The emissions reached sixty-three '
                    b'million dollars in the year 1778, '
                    b'as the account book records.\n')
                tick = write('line-claim-verification.json', {
                    'schema':
                        'timeledger.claim-verification.v1',
                    'date': day,
                    'narration_sha256': entry_sha,
                    'claim_ledger':
                        ledger_tick['evidence'],
                    'sources': [{
                        'id': 'S1',
                        'locator':
                            'https://www.loc.gov/item/123/',
                        'snapshot':
                            snapshot_tick['evidence'],
                        'pinpoint':
                            'emissions reached sixty-three '
                            'million dollars in the year '
                            '1778'}],
                    'claims': [{
                        'id': 'C01', 'verdict': 'supported',
                        'source':
                            'https://www.loc.gov/item/123/',
                        'source_evidence': 'S1'}],
                    'unresolved': []})
                entry['claim_verification'] = \
                    tick['evidence']
                binding = tick['evidence']
            ticks[item] = binding_tick(binding) if binding \
                else write('line-claims-unbound.json',
                           {'schema': 'timeledger.'
                            'claim-verification.v1'})
        elif item == 'sample_built':
            tick = write('line-samples-manifest.json', {
                'schema': 'timeledger.samples-completion-'
                          'manifest.v1',
                'windows': [{'label': 'beginning',
                             'start_s': 0, 'end_s': 20}],
                'outputs': {'samples': {
                    'file': 'samples.mp4',
                    'sha256': entry_sha}}})
            if create_derived:
                entry.setdefault('deliverable', {})[
                    'completion_manifest'] = {
                        'file': 'line-samples-manifest.json',
                        'sha256':
                            tick['evidence']['sha256']}
            ticks[item] = tick
        elif item in ('factual_pass', 'cold_review'):
            key = 'factual_review' \
                if item == 'factual_pass' else 'cold_review'
            tick = write('line-' + item + '-triage.md',
                         ('# triage\n- ACCEPTED: none\n'
                          '- REJECTED: none\n').encode())
            if create_derived:
                entry[key] = {
                    'file_sha256': entry_sha,
                    'routes': ['test-route'],
                    'triage_ref':
                        tick['evidence']['artifact'],
                    'triage_sha256':
                        tick['evidence']['sha256']}
            ticks[item] = tick
        elif item == 'catalogue_updated':
            ticks[item] = write(
                'line-catalogue-snapshot.json', {
                    'record': 'series-catalogue',
                    'in_production': {
                        'n': episode,
                        'topic': 'greenbacks'},
                    'queue': [{
                        'topic': 'panic of 1873',
                        'card_title': 'Panic of 1873'}],
                    'published': [], 'scheduled': []})
        elif item == 'titles_3':
            ticks[item] = write(
                'line-titles.md',
                ('1. "What Were Greenbacks?"\n'
                 '2. "Greenbacks Explained"\n'
                 '3. "The Greenback Story"\n').encode())
        elif item == 'thumbnails_3':
            ticks[item] = {
                'status': 'done',
                'evidence': [
                    write('line-thumbnail-%d.png' % i,
                          png(tag=bytes([i])))['evidence']
                    for i in (1, 2, 3)]}
        elif item == 'quotes_verified':
            tick = write('line-quotes-plan.json', [])
            if create_derived:
                entry.setdefault('evidence', {}) \
                    .setdefault('files', {})[
                        'quotes_plan'] = tick['evidence']
            ticks[item] = tick
        elif item == 'single_take':
            rows = [
                {'take': 'main', 'part': 1,
                 'status': 'DISPATCH',
                 'model': 'gemini-3.8-flash-tts',
                 'voice': 'Charon',
                 'style': 'Investigative, '
                          'conversational'},
                {'take': 'main', 'part': 1,
                 'status': 'OK'}]
            tick = write(
                'line-tts-journal.jsonl',
                ''.join(json.dumps(r) + '\n'
                        for r in rows).encode())
            if create_derived:
                entry.setdefault('checks', {})[
                    'tts_journal'] = tick['evidence']
            ticks[item] = tick
        elif item == 'alignment_checked':
            tick = write(
                'line-narration-alignment.json', {
                    'schema': 'narration-alignment/1',
                    'narration_sha256': entry_sha,
                    'words': []})
            if create_derived:
                entry.setdefault('checks', {})[
                    'narration_alignment'] = \
                    tick['evidence']
            ticks[item] = tick
        elif item == 'images_licences':
            tick = write('line-pool.json', {
                'assets': {'doc1': {
                    'license': 'PD',
                    'license_provenance':
                        'https://www.loc.gov/item/456/'}},
                'arkivism_searched': 'Y'})
            entry['_pool_sha256'] = \
                tick['evidence']['sha256']
            ticks[item] = tick
        elif item == 'scenes_built':
            doc = {'tool': 'still_preflight.py',
                   'layers': {'validator': 'PASS',
                              'endcard': 'PASS'},
                   'shotlist_sha256': 'd' * 64,
                   'pool_sha256': entry.get(
                       '_pool_sha256', 'e' * 64),
                   'cues_sha256': 'f' * 64}
            canon = (json.dumps(
                doc, sort_keys=True,
                ensure_ascii=False, indent=2,
                allow_nan=False) + '\n').encode()
            doc['record_sha256'] = hashlib.sha256(
                canon).hexdigest()
            tick = write('line-preflight-record.json',
                         doc)
            if create_derived:
                entry['preflight'] = tick['evidence']
            ticks[item] = tick
        elif item == 'render_complete':
            run = write('line-run-record.json', {
                'gate_outcomes': [{
                    'gate': 'final_gates',
                    'check_id': 'final_gates:final',
                    'outcome': 'PASS',
                    'file_sha256': entry_sha}]})
            entry['_run_record'] = run['evidence']
            tick = write('line-full-render.json', {
                'deliverable': {'sha256': entry_sha},
                'run_record': run['evidence']})
            if create_derived:
                # The stage entry binds the full-render
                # record itself; film hash stays the
                # deliverable hash inside it. Keep the
                # entry artifact/sha pointing at the
                # record, as production does.
                entry['artifact'] = \
                    tick['evidence']['artifact']
                entry['sha256'] = \
                    tick['evidence']['sha256']
                entry['_film_sha256'] = entry_sha
            ticks[item] = tick
        elif item == 'final_checks':
            bound = entry.get('_run_record')
            if bound is not None:
                ticks[item] = binding_tick(bound)
            else:
                ticks[item] = write(
                    'line-run-record.json', {
                        'gate_outcomes': [{
                            'gate': 'final_gates',
                            'check_id':
                                'final_gates:final',
                            'outcome': 'PASS',
                            'file_sha256': entry_sha}]})
        elif item == 'owner_viewing_approval':
            ticks[item] = write(
                'line-owner-approval.json', {
                    'schema':
                        'timeledger.owner-approval.v1',
                    'episode': episode,
                    'owner_message':
                        'تاییده، اسکجول کن',
                    'date': day,
                    'film_sha256': entry_sha,
                    'defects': []})
        elif item == 'publish_scheduled':
            ticks[item] = write(
                'line-upload-record.json', {
                    'kind': 'youtube_upload_record',
                    'video_id': 'vid12345678',
                    'video_sha256': entry_sha,
                    'checked_sha256': entry_sha,
                    'privacyStatus': 'private',
                    'captions_sha256': '9' * 64})
        elif item == 'studio_order':
            ticks[item] = write(
                'line-studio-readback.json', {
                    'kind': 'youtube_studio_readback',
                    'video_id': 'vid12345678',
                    'title': 'What Were Greenbacks?',
                    'privacyStatus': 'private',
                    'thumbnails': {
                        'default': {'url': 'https://'
                                    'i.ytimg.com/x.jpg'}},
                    'captions': [{
                        'id': 'cap1', 'language': 'en',
                        'trackKind': 'standard',
                        'isDraft': False}]})
        else:  # pragma: no cover - table drift guard
            raise AssertionError('no typed fixture for '
                                 + item)
    return ticks




def register_row(rid, rule='X2', path='fixture text_lock record',
                 reason='fixture reason', owner='Nikita',
                 expires='2999-01-01'):
    # The row SHAPE mirrors the shipped register's; the
    # horizon does not: fixture records are sealed against
    # the real wall clock and rows are judged on the seal
    # date, so a shipped-style 2027 horizon would make every
    # fixture chain a calendar bomb. Shipped rows keep their
    # real horizons and are judged on stored historical seals.
    return {'id': rid, 'rule': rule, 'path': path, 'reason': reason,
            'owner': owner, 'expires': expires}


class EpisodeStateFixture(unittest.TestCase):
    def setUp(self):
        # v2.9 (C-F7): fixture registers are selected through
        # EPISODE_STATE_EXCEPTIONS_REGISTER, which the gate
        # honours only with the test sentinel set — set it for
        # every fixture test and restore it afterwards.
        self._old_sentinel = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.TEST_SENTINEL_ENV] = '1'
        self.addCleanup(self._restore_sentinel)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        # v2.11 Batch 15 migration (CE-B15-B1): record_stage
        # seals with the real clock, so the fixtures'
        # historical declared dates are backfills unless
        # they name a register row — the production
        # mechanism, exercised here through a fixture
        # register carrying every real row (waivers cited
        # against shipped records keep resolving) plus one
        # BACKFILL row, W-BF, which historical-chain setups
        # name. Classes with their own registers replace
        # this env in their own setUp, as before.
        self._old_register_env = os.environ.get(E.REGISTER_ENV)
        real_rows = json.loads(
            (ROOT / 'docs/exceptions-register.json')
            .read_text(encoding='utf-8'))['exceptions']
        self.register_path = self.dir / 'exceptions-register.json'
        # v2.11 Batch 17 migration (B17-2): register rows are
        # record-scoped for every consumer now, so the W-BF
        # row names this fixture record by its true
        # register-relative path (the Waivers class pattern).
        record_rel = (self.dir / 'episode-state.json').resolve(
            ).relative_to(
                self.register_path.resolve().parents[1]).as_posix()
        self.register_path.write_text(json.dumps(
            {'version': 1,
             'exceptions': real_rows + [register_row(
                 'W-BF', rule='BACKFILL', path=record_rel)]}),
            encoding='utf-8')
        os.environ[E.REGISTER_ENV] = str(self.register_path)
        self.addCleanup(self._restore_register_env)
        # Hermetic catalogue (audit fix 2026-12-10): the round-8
        # era check reads the canonical catalogue; fixtures must
        # not inherit the real production marking (E18 in
        # production broke 12 tests). Classes modelling a marked
        # production override _canonical_catalogue_path themselves.
        self._fixture_catalogue = self.dir / 'series-catalogue.json'
        self._fixture_catalogue.write_text(json.dumps(
            {'published': [], 'queue': [
                {'topic': 'Fixture Topic',
                 'card_title': 'FIXTURE'}]}), encoding='utf-8')
        self._orig_canon_fixture = E._canonical_catalogue_path
        E._canonical_catalogue_path = \
            lambda: self._fixture_catalogue
        self._old_catalogue_env = os.environ.get(E.CATALOGUE_ENV)
        os.environ[E.CATALOGUE_ENV] = str(self._fixture_catalogue)
        self.addCleanup(self._restore_canon_fixture)
        self.state = self.dir / 'episode-state.json'
        for name in ('plan.md', 'comparison.md', 'lock.json', 'voice.mp3',
                     'sample.mp4', 'full.mp4', 'package.zip'):
            (self.dir / name).write_bytes((name + '-bytes').encode())
        # Governed-chain kits (Batch 15 migration): a record
        # sealed by the current tooling is governed at the
        # seal, so a stepping-stone record must carry what a
        # production record carries. The text_lock artifact
        # is the narration the A4 proof reads — clean prose,
        # not the generic byte blob.
        (self.dir / 'lock.json').write_text(
            'The bank organized the silver pool. '
            'The window stayed shut.\n', encoding='utf-8')
        (self.dir / 'claim-ledger.csv').write_text(
            'id,claim\nC1,The bank organized the silver '
            'pool.\n', encoding='utf-8')
        (self.dir / 'review.md').write_text(
            'Review verdicts\nX1 PASS\nX2 PASS\n',
            encoding='utf-8')
        (self.dir / 'quotes-plan.json').write_text('[]')
        (self.dir / 'tts-journal.jsonl').write_text(
            json.dumps({'part': 1, 'take': 'main',
                        'status': 'OK'}) + '\n')
        self._write_alignment()
        sl = json.dumps({'shots': []}).encode()
        mf = json.dumps({'shots': []}).encode()
        pool = json.dumps({}).encode()
        (self.dir / 'shotlist.json').write_bytes(sl)
        (self.dir / 'manifest.json').write_bytes(mf)
        (self.dir / 'pool.json').write_bytes(pool)
        sec = {'status': 'pass', 'violations': []}
        # Batch 16 era evidence: _pre_receipt_evidenced
        # requires the v2.2 writer's FULL characteristic
        # shape (every key, correctly typed) — the bare
        # version stamp this fixture once carried no
        # longer proves the era. Only the hashes the
        # binding legs resolve are real; the rest are
        # inert 64-hex values the legs never open.
        pf = {'version': '2.2', 'tool': 'still_preflight.py',
              'created': '2026-11-19T00:00:00+00:00', 'fps': 30,
              'pack_dir': 'stills-pack', 'stills_dir': 'stills',
              'shotlist_sha256': hashlib.sha256(sl).hexdigest(),
              'manifest_sha256': hashlib.sha256(mf).hexdigest(),
              'pool_sha256': hashlib.sha256(pool).hexdigest(),
              'adjudications_sha256': '0' * 64,
              'asr_words_sha256': '0' * 64,
              'cues_sha256': '0' * 64,
              'pack_sha256': '0' * 64,
              'probes': [], 'stills': {},
              'layers': {name: dict(sec) for name in (
                  'geometry', 'layout', 'stills_pack', 'validator',
                  'window_gates', 'word_sync')},
              'window_gates': {
                  'text_hold': {'status': 'pass',
                                'min_margin_s': 0.42,
                                'violations': []},
                  'plate_lead': dict(sec),
                  'first_reveal': dict(sec),
                  'count_window': dict(sec),
                  'band_draw': dict(sec)},
              'asset_mix': {'text_flat_pct': 0.0}}
        canon = (json.dumps(pf, sort_keys=True,
                            ensure_ascii=False, indent=2,
                            allow_nan=False) + '\n').encode()
        pf['record_sha256'] = hashlib.sha256(canon).hexdigest()
        (self.dir / 'preflight-record.json').write_text(
            json.dumps(pf), encoding='utf-8')
        (self.dir / 'triage.md').write_text(
            '# triage\n- Q route reads fine — ACCEPTED.\n',
            encoding='utf-8')
        (self.dir / 'stills-pack.json').write_text(
            '{"sheets": ["sheet-00.jpg"], "questions": 2}\n',
            encoding='utf-8')

    def _write_alignment(self):
        """A real narration-alignment/1 artifact over the
        fixture narration, built by the alignment module
        itself (the voice kit's sealed-alignment binding)."""
        import importlib.util
        tool = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' \
            / 'tools' / 'narration_alignment.py'
        spec = importlib.util.spec_from_file_location(
            'narration_alignment_fixture', tool)
        na = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(na)
        narr = (self.dir / 'lock.json').read_bytes()
        words = narr.decode().replace('.', ' ').split()
        asr = {'words': [{'word': w, 'start': i * 0.4,
                          'end': i * 0.4 + 0.35}
                         for i, w in enumerate(words)]}
        art = na.seal(na.build_alignment(
            narr, json.dumps(asr).encode()))
        (self.dir / 'alignment.json').write_text(
            json.dumps(art), encoding='utf-8')

    def _sha(self, name):
        return hashlib.sha256(
            (self.dir / name).read_bytes()).hexdigest()

    def pin_clock(self, iso='2026-12-04T23:59:59+00:00'):
        """Pin the module clock for the whole test (see
        pinned_clock's fixture-repair note). The pin must
        cover the test's WHOLE chain: first seals are
        non-decreasing along the stage chain, so pinning
        one stage's seal below its predecessors' breaks
        the chain order (v2.11, Class DATE)."""
        from datetime import datetime
        moment = datetime.fromisoformat(iso)
        E._set_clock_for_tests(lambda: moment)
        self.addCleanup(E._set_clock_for_tests, None)

    def evidence_kit(self):
        """The governed text_lock evidence binding."""
        return {'claim_ledger': 'claim-ledger.csv',
                'independent_review': 'review.md',
                'quotes_plan': 'quotes-plan.json',
                'reviewer': 'test'}

    def voice_checks(self, count=1, repairs=0, log=None):
        """Governed voice checks: the counts plus the V1
        journal binding (a journal written for exactly
        `count` takes, so the counts and the journal agree)
        and the Class F sealed-alignment binding. The default
        count is 1: a fixture sealed by the current tooling is
        governed and, from SINGLE_TAKE_FROM (era-rule شورا
        decision, 2026-12-02), carries exactly one planned
        main; multi-take shapes belong to hand-built legacy
        entries of their era."""
        (self.dir / 'tts-journal.jsonl').write_text(
            ''.join(json.dumps({'part': i + 1, 'take': 'main',
                                'status': 'OK'}) + '\n'
                    for i in range(count))
            + ''.join(json.dumps({'part': 1,
                                  'take': f'r{i + 1}',
                                  'status': 'OK'}) + '\n'
                      for i in range(repairs)))
        checks = {'synthesis_requests': count,
                  'repair_requests': repairs,
                  'tts_journal': {
                      'artifact': 'tts-journal.jsonl',
                      'sha256': self._sha('tts-journal.jsonl')},
                  'narration_alignment': {
                      'artifact': 'alignment.json',
                      'sha256': self._sha('alignment.json')}}
        if log is not None:
            checks['repair_log'] = log
        return checks

    def repair_evidence(self, repairs=1):
        """A Decision-3-compliant governed voice evidence kit
        (v2.12 item 6): a journal whose repair takes stand on
        DEFECTIVE-DISCARDED adjudication rows for the takes
        they replace, with the final take ACCEPTED, and a
        hash-bound repair log holding exactly one Repair
        section per repair, each carrying its defect proof
        and post-repair verification."""
        rows = [{'part': 1, 'take': 'main', 'status': 'DISPATCH'},
                {'part': 1, 'take': 'main', 'status': 'OK'}]
        for k in range(1, repairs + 1):
            rows.append({'part': 1, 'take': f'r{k}',
                         'status': 'DISPATCH'})
            rows.append({'part': 1, 'take': f'r{k}',
                         'status': 'OK'})
        for take in ['main'] + [f'r{k}'
                                for k in range(1, repairs)]:
            rows.append({'part': 1, 'take': take,
                         'status': 'DEFECTIVE-DISCARDED'})
        if repairs:
            rows.append({'part': 1, 'take': f'r{repairs}',
                         'status': 'ACCEPTED'})
        (self.dir / 'tts-journal.jsonl').write_text(
            ''.join(json.dumps(r) + '\n' for r in rows),
            encoding='utf-8')
        sections = ['# Voice record\n']
        for k in range(1, repairs + 1):
            sections.append(
                f'\n### Repair {k} — whole-take regeneration\n\n'
                f'**Defect proof.** Proven defect {k}: the take '
                'misread a locked word, proven by two '
                'independent ASR passes.\n\n'
                '**Post-repair verification.** Replacement take '
                f'r{k} was adjudicated end to end with zero '
                'genuine deviations.\n')
        (self.dir / 'voice.md').write_text(''.join(sections),
                                           encoding='utf-8')
        return {'synthesis_requests': 1,
                'repair_requests': repairs,
                'tts_journal': {
                    'artifact': 'tts-journal.jsonl',
                    'sha256': self._sha('tts-journal.jsonl')},
                'narration_alignment': {
                    'artifact': 'alignment.json',
                    'sha256': self._sha('alignment.json')},
                'repair_log': {
                    'artifact': 'voice.md',
                    'sha256': self._sha('voice.md')}}

    def cold_kit(self, artifact):
        return {'file_sha256': self._sha(artifact),
                'routes': ['gemini-web'],
                'triage_ref': 'triage.md',
                'triage_sha256': self._sha('triage.md')}

    def stills_kit(self):
        return {'pack_ref': 'stills-pack.json',
                'pack_sha256': self._sha('stills-pack.json'),
                'routes': ['gemini-web'],
                'triage_ref': 'triage.md',
                'triage_sha256': self._sha('triage.md'),
                'muted_probe': {'questions': 2, 'results': [
                    {'qid': 'Q-G5', 'verdict': 'match'},
                    {'qid': 'Q-G4', 'verdict': 'mismatch',
                     'note': 'triage note'}]}}

    def _restore_sentinel(self):
        if self._old_sentinel is None:
            os.environ.pop(E.TEST_SENTINEL_ENV, None)
        else:
            os.environ[E.TEST_SENTINEL_ENV] = self._old_sentinel

    def _restore_register_env(self):
        if self._old_register_env is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_register_env

    def _restore_canon_fixture(self):
        E._canonical_catalogue_path = self._orig_canon_fixture
        if self._old_catalogue_env is None:
            os.environ.pop(E.CATALOGUE_ENV, None)
        else:
            os.environ[E.CATALOGUE_ENV] = self._old_catalogue_env

    def record_all(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test', '2026-11-19',
                       attestations=attest('topic'),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'comparison', 'comparison.md', 'test', '2026-11-19',
                       attestations=attest('comparison'),
                       backfill_register='W-BF')


class RecordAndVerify(EpisodeStateFixture):
    def test_record_order_enforced(self):
        with self.assertRaisesRegex(ValueError, "previous stage 'topic'"):
            E.record_stage(self.state, 'comparison', 'comparison.md', 'test')
        self.record_all()
        rec = E.load(self.state)
        self.assertEqual(rec['stages']['topic']['recorded_by'], 'test')
        self.assertEqual(rec['stages']['comparison']['date'], '2026-11-19')

    def test_verify_missing_stage_blocks(self):
        # Date pinned (date-bomb repair, 2026-12-06): an
        # undated topic record inherits the run date, and
        # from 2026-12-06 the catalogue-pair mandate (round
        # 4, E-F) fires on it before the leg under test.
        # The fixture models a pre-mandate record, so it
        # carries its date explicitly, like record_all.
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF')
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_changed_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_missing_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').unlink()
        with self.assertRaisesRegex(ValueError, 'artifact is missing'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_valid_passes(self):
        self.record_all()
        self.assertEqual(E.verify_previous(self.state, 'text_lock'), 'comparison')

    def test_tampered_record_blocks(self):
        self.record_all()
        text = self.state.read_text()
        self.state.write_text(text.replace('plan.md', 'forged.md'))
        with self.assertRaisesRegex(ValueError, 'altered since it was sealed'):
            E.load(self.state)

    def test_status_reports_stale(self):
        self.record_all()
        (self.dir / 'plan.md').write_bytes(b'changed')
        st = E.status(self.state)
        self.assertEqual(st['topic'], 'STALE')
        self.assertEqual(st['comparison'], 'recorded')
        self.assertEqual(st['voice'], 'missing')

    def test_enforce_near_legacy_is_inactive(self):
        # Only an explicit legacy marker keeps a record-less
        # episode's gates inactive (audit 2026-11-22, finding 2).
        (self.dir / E.LEGACY_MARKER).write_text(
            '{"episode": "legacy", "reason": "predates the record system"}',
            encoding='utf-8')
        self.assertIsNone(E.enforce_near([self.dir], 'voice'))

    def test_enforce_near_without_record_or_marker_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'fails closed'):
            E.enforce_near([self.dir], 'voice')

    def test_enforce_near_malformed_marker_fails_closed(self):
        (self.dir / E.LEGACY_MARKER).write_text('{}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'malformed'):
            E.enforce_near([self.dir], 'voice')


class LibraryPin(EpisodeStateFixture):
    """Architecture migration step 6 (synthesis §5/§10): an
    episode's record names its pinned library version at the
    top level; the pin is set at creation, preserved by
    later records, covered by the seal, and immutable —
    re-pinning mid-episode is refused."""

    def test_pin_recorded_preserved_and_checkable(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF',
                       library_version='lib-2.12')
        rec = E.load(self.state)
        self.assertEqual(rec['library_version'], 'lib-2.12')
        E.record_stage(self.state, 'comparison', 'comparison.md',
                       'test', '2026-11-19',
                       attestations=attest('comparison'),
                       backfill_register='W-BF')
        rec = E.load(self.state)
        self.assertEqual(rec['library_version'], 'lib-2.12')
        E.verify_stage(self.state, 'comparison')

    def test_pin_immutable_mid_episode(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF',
                       library_version='lib-2.12')
        with self.assertRaisesRegex(ValueError, 'pinned to library'):
            E.record_stage(self.state, 'comparison',
                           'comparison.md', 'test', '2026-11-19',
                           attestations=attest('comparison'),
                           backfill_register='W-BF',
                           library_version='lib-2.13')

    def test_pin_tamper_breaks_the_seal(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF',
                       library_version='lib-2.12')
        text = self.state.read_text()
        self.state.write_text(text.replace('lib-2.12', 'lib-9.99'))
        with self.assertRaisesRegex(ValueError, 'altered since it was sealed'):
            E.load(self.state)

    def test_no_pin_stays_absent(self):
        # Date pinned (date-bomb repair, 2026-12-06): see
        # test_verify_missing_stage_blocks — a pre-mandate
        # fixture carries its date explicitly.
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF')
        rec = E.load(self.state)
        self.assertNotIn('library_version', rec)


class TextLockWiring(EpisodeStateFixture):
    def test_text_lock_blocked_without_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        # Date pinned (date-bomb repair, 2026-12-06): see
        # test_verify_missing_stage_blocks.
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-19', attestations=attest('topic'),
                       backfill_register='W-BF')
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            text_lock(script, 'a' * 64)

    def test_text_lock_blocked_on_changed_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            text_lock(script, 'a' * 64)

    def test_text_lock_gate_passes_with_valid_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        # The gate passes; the lock itself then fails for its own reasons
        # (no front lock/audit fixtures here) with a non-stage-gate error.
        with self.assertRaises(Exception) as ctx:
            text_lock(script, 'a' * 64)
        self.assertNotIn('Stage gate', str(ctx.exception))


class VoiceWiring(unittest.TestCase):
    def test_audioflow_run_enforces_voice_gate(self):
        source = (NATIVE / 'audioflow/workflow.py').read_text()
        self.assertIn("enforce_near([project['root']],'voice')", source)


class TtsJournalCli(EpisodeStateFixture):
    """v2.10 (lab F-VOICE-1): the CLI wrapper gains
    --tts-journal. A governed voice entry must bind
    checks.tts_journal {artifact, sha256}; before this flag
    the wrapper could not set it, so the documented CLI
    path could not seal a voice stage at all (the lab
    sealed through the core API instead)."""

    def _setup_through_text_lock(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        (self.dir / 'voice.mp3').write_bytes(b'voice-bytes')
        journal = (self.dir / 'tts-journal.jsonl')
        journal.write_text(
            json.dumps({'part': 1, 'take': 'main',
                        'status': 'OK'}) + '\n')
        att = self.dir / 'voice-attestations.json'
        att.write_text(json.dumps(attest('voice')))
        return journal, att

    def _run_cli(self, *extra):
        # Batch 15 migration: the CLI seals with the real
        # clock — the declared date names the fixture
        # backfill row, and a governed voice entry also
        # binds the sealed alignment (Class F), which the
        # base setUp built over the fixture narration.
        return subprocess.run(
            [sys.executable, '-B',
             str(ROOT / 'scripts/episode_state.py'),
             'record', str(self.state), 'voice', 'voice.mp3',
             '--by', 'test', '--date', '2026-11-25',
             '--backfill-register', 'W-BF',
             '--narration-alignment', 'alignment.json',
             '--synthesis-requests', '1',
             '--repair-requests', '0', *extra],
            capture_output=True, text=True, cwd=self.dir)

    def test_cli_binds_tts_journal_and_seals(self):
        journal, att = self._setup_through_text_lock()
        r = self._run_cli('--tts-journal', 'tts-journal.jsonl',
                          '--attestations', str(att))
        self.assertEqual(r.returncode, 0, r.stderr)
        entry = E.load(self.state)['stages']['voice']
        self.assertEqual(
            entry['checks']['tts_journal'],
            {'artifact': 'tts-journal.jsonl',
             'sha256': hashlib.sha256(
                 journal.read_bytes()).hexdigest()})
        # v2.11 (Class M1, F-21): without the record's
        # directory the TTS-journal check cannot run and says
        # so; with it, the CLI-sealed entry verifies clean.
        errs = E.stage_rule_errors(E.load(self.state), 'voice')
        self.assertTrue(
            any(e.startswith('INCOMPLETE: ') for e in errs),
            errs)
        # v2.11 Batch 17 migration (B17-2): the clean verify
        # also passes the record's path, as production does.
        self.assertEqual(
            E.stage_rule_errors(E.load(self.state), 'voice',
                                base=self.dir,
                                record_path=self.state),
            [])

    def test_cli_without_tts_journal_cannot_seal_voice(self):
        _journal, att = self._setup_through_text_lock()
        r = self._run_cli('--attestations', str(att))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('tts_journal', r.stderr + r.stdout)


class RepairLogCli(EpisodeStateFixture):
    """v2.12 item 6 (remainder): the CLI wrapper gains the
    hash-bound --repair-log. Decision 3 made checks.repair_log
    a {artifact, sha256} binding for governed-era seals; the
    wrapper passed the bare string, so the documented CLI
    path could not seal a governed voice entry WITH repairs
    at all — E13's voice entry was recorded through the core
    API instead. These tests record a governed voice entry
    with one proven-defect repair through the CLI, exactly
    the shape that used to be impossible."""

    def _setup_with_repair(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        (self.dir / 'voice.mp3').write_bytes(b'voice-bytes')
        # The Decision-3 evidence kit: a journal whose repair
        # take stands on a DEFECTIVE-DISCARDED row for the main
        # it replaces with the final take ACCEPTED, and a
        # repair log with one Repair section carrying its
        # defect proof + post-repair verification.
        self.repair_evidence(1)
        att = self.dir / 'voice-attestations.json'
        att.write_text(json.dumps(attest('voice')))
        return att

    def _run_cli(self, *extra):
        return subprocess.run(
            [sys.executable, '-B',
             str(ROOT / 'scripts/episode_state.py'),
             'record', str(self.state), 'voice', 'voice.mp3',
             '--by', 'test', '--date', '2026-11-25',
             '--backfill-register', 'W-BF',
             '--narration-alignment', 'alignment.json',
             '--synthesis-requests', '1',
             '--repair-requests', '1', *extra],
            capture_output=True, text=True, cwd=self.dir)

    def test_cli_binds_repair_log_and_seals(self):
        att = self._setup_with_repair()
        r = self._run_cli('--tts-journal', 'tts-journal.jsonl',
                          '--repair-log', 'voice.md',
                          '--attestations', str(att))
        self.assertEqual(r.returncode, 0, r.stderr)
        entry = E.load(self.state)['stages']['voice']
        self.assertEqual(
            entry['checks']['repair_log'],
            {'artifact': 'voice.md',
             'sha256': hashlib.sha256(
                 (self.dir / 'voice.md').read_bytes()).hexdigest()})
        self.assertEqual(
            E.stage_rule_errors(E.load(self.state), 'voice',
                                base=self.dir,
                                record_path=self.state),
            [])

    def test_cli_repairs_without_repair_log_cannot_seal(self):
        att = self._setup_with_repair()
        r = self._run_cli('--tts-journal', 'tts-journal.jsonl',
                          '--attestations', str(att))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('repair_log', r.stderr + r.stdout)


class PublicationWiring(EpisodeStateFixture):
    def run_step(self):
        return subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts/publication_step.py'),
             '--handoff', str(self.dir / 'handoff.json'), '--ledger', str(self.dir / 'ledger.json'),
             '--authored-json', str(self.dir / 'authored.json'), '--srt', str(self.dir / 'captions.srt'),
             '--srt-sha256', 'a' * 64, '--studio-release', 'fixture',
             '--studio-checksums', str(self.dir / 'SHA256SUMS'), '--checksums-sha256', 'b' * 64,
             '--fixture', '--out', str(self.dir / 'out')],
            capture_output=True, text=True)

    def test_publication_blocked_without_full_render(self):
        self.record_all()
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'full_render' is not recorded", result.stderr + result.stdout)

    def test_publication_gate_fails_closed_without_record(self):
        # Audit 2026-11-22, finding 2: a missing record used to
        # disable this gate silently; it now blocks, by design.
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('no episode state record found',
                      result.stderr + result.stdout)


class StageRules(EpisodeStateFixture):
    """Stage hard rules (owner decision, 2026-11-20; docs/STAGE_RULES.md)."""

    def record_through_text_lock(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')

    def record_voice(self, count=1, repairs=0, log=None):
        # 2026-11-21: the first date the [K06] machine check binds
        # (MACHINE_RULE_EFFECTIVE_DATES); earlier entries predate it.
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test', '2026-11-21',
                       checks=self.voice_checks(count, repairs, log),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def test_new_record_is_rules_bound(self):
        self.record_all()
        self.assertEqual(E.load(self.state)['stage_rules'], E.RULES_MARKER)

    def test_record_without_attestations_blocks(self):
        # Clock pinned (date-bomb repair, 2026-12-06): the
        # call under test carries no date, so it seals at
        # the module clock; unpinned, the catalogue-pair
        # mandate (round 4, E-F) fires ahead of the
        # attestation leg from 2026-12-06. The pin holds
        # the pre-mandate era the assertion models (see
        # pinned_clock).
        with pinned_clock(), self.assertRaisesRegex(
                ValueError, 'attestations list covering'):
            E.record_stage(self.state, 'topic', 'plan.md', 'test')

    def test_incomplete_attestations_block(self):
        # Clock pinned (date-bomb repair, 2026-12-06): see
        # test_record_without_attestations_blocks.
        with pinned_clock(), self.assertRaisesRegex(
                ValueError, 'must cover exactly'):
            E.record_stage(self.state, 'topic', 'plan.md', 'test',
                           attestations=attest('topic')[:-1])

    def test_rule_adopted_later_does_not_bind_earlier_entries(self):
        # X6 (the locked story format, docs/STORY_FORMAT.md) was
        # adopted 2026-11-22: a text_lock entry recorded before that
        # date verifies without an X6 attestation, and one recorded
        # earlier that carries it anyway (early compliance) is not
        # an error either. Batch 15 migration (CE-B15-B1): a NEW
        # record seals at the real clock and is governed, so the
        # pre-adoption shape can only be exercised as a sealed
        # entry of its era — hand-built with a pre-adoption,
        # pre-governance seal, the corpus's own shape.
        import hashlib
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        for atts in ([i for i in attest('text_lock')
                      if i['rule'] != 'X6'],
                     attest('text_lock')):
            entry = {'artifact': 'lock.json',
                     'sha256': hashlib.sha256(
                         (self.dir / 'lock.json')
                         .read_bytes()).hexdigest(),
                     'date': '2026-11-21', 'recorded_by': 'test',
                     'sealed_on': '2026-11-21T09:00:00+00:00',
                     'attestations': atts}
            self.assertEqual(
                E.stage_rule_errors(record, 'text_lock', entry,
                                    base=self.dir), [])

    def test_rule_adopted_later_binds_entries_from_adoption(self):
        self.record_all()
        att = [i for i in attest('text_lock') if i['rule'] != 'X6']
        with self.assertRaisesRegex(ValueError, 'must cover exactly'):
            E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                           '2026-11-22', attestations=att,
                           evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-22', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        # v2.11 Batch 17 migration (B17-2): the verify call
        # passes the record's path, as production does —
        # register scoping fails closed without it.
        self.assertEqual(
            E.stage_rule_errors(E.load(self.state), 'text_lock',
                                base=self.dir,
                                record_path=self.state), [])

    def test_na_attestation_needs_a_reason(self):
        # An 'na' attestation must carry its justification.
        # Batch 15 migration (CE-B15-B1): every new record is
        # governed, and on a governed entry an 'na' ALSO needs
        # a register row (the NaRestriction matrix below) — so
        # both halves refuse here: without a reason, and with
        # a reason but no row.
        bad = attest('topic', T1={'status': 'na'})
        with self.assertRaisesRegex(ValueError, "'na' without"):
            E.record_stage(self.state, 'topic', 'plan.md', 'test',
                           '2026-11-19', attestations=bad,
                       backfill_register='W-BF')
        good = attest('topic', T1={'status': 'na', 'reason': 'no narration claim'})
        with self.assertRaisesRegex(ValueError,
                                    'without naming an exceptions '
                                    'register row'):
            E.record_stage(self.state, 'topic', 'plan.md', 'test',
                           '2026-11-19', attestations=good,
                           backfill_register='W-BF')

    def test_voice_record_requires_synthesis_count(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.synthesis_requests'):
            E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                           attestations=attest('voice'))

    def test_voice_record_over_cap_blocks(self):
        # Governed entry (sealed by the current tooling): from
        # SINGLE_TAKE_FROM the binding ceiling is exactly one
        # planned main (era-rule شورا decision, 2026-12-02);
        # the legacy five-request cap is exercised on hand-built
        # era entries in EraVoiceCeiling below.
        self.record_through_text_lock()
        with self.assertRaisesRegex(
                ValueError, 'the single-take rule allows exactly 1'):
            self.record_voice(count=6)

    def test_voice_record_within_cap_passes_and_verifies(self):
        self.record_through_text_lock()
        self.record_voice(count=1)
        self.assertEqual(E.verify_stage(self.state, 'voice'), 'voice')
        self.assertEqual(E.verify_previous(self.state, 'scene_sample'), 'voice')

    def test_voice_mains_and_repairs_with_log_pass(self):
        # Owner counting ruling, 2026-11-20: the [K06] cap counts the
        # planned main takes; proven-defect repairs count separately
        # when the repair log is referenced. Under the single-take
        # tier the one planned main plus seven repairs still passes —
        # with the repairs standing on the Decision-3 evidence
        # (adjudicated journal rows, hash-bound repair log) the
        # fixture builds (v2.12 item 6).
        self.record_through_text_lock()
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-21',
                       checks=self.repair_evidence(7),
                       attestations=attest('voice'),
                       backfill_register='W-BF')
        self.assertEqual(E.verify_stage(self.state, 'voice'), 'voice')
        self.assertEqual(E.verify_previous(self.state, 'scene_sample'), 'voice')

    def test_voice_main_takes_over_cap_block_even_with_repairs(self):
        # Updated to the tiered expectation (era-rule شورا
        # decision, 2026-12-02): a governed entry is bound by
        # the single-take ceiling, and repairs do not raise it.
        self.record_through_text_lock()
        with self.assertRaisesRegex(
                ValueError, 'the single-take rule allows exactly 1'):
            self.record_voice(count=6, repairs=7, log='voice.md')

    def test_voice_repairs_without_log_reference_block(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.repair_log'):
            self.record_voice(count=1, repairs=3)

    def test_voice_missing_repair_count_blocks(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(ValueError, 'checks.repair_requests'):
            E.record_stage(self.state, 'voice', 'voice.mp3', 'test', '2026-11-21',
                           checks={'synthesis_requests': 1},
                           attestations=attest('voice'),
                       backfill_register='W-BF')

    def test_verify_blocks_a_resealed_rule_violation(self):
        self.record_through_text_lock()
        self.record_voice(count=1)
        record = E.load(self.state)
        record['stages']['voice']['checks']['synthesis_requests'] = 6
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(ValueError, 'violates hard rules'):
            E.verify_previous(self.state, 'scene_sample')
        with self.assertRaisesRegex(ValueError, 'violates hard rules'):
            E.verify_stage(self.state, 'voice')

    def test_comparison_and_scene_sample_are_transitions(self):
        # Scatter-audit Batch B: every stage with a
        # previous stage is an explicit transition target,
        # so verify_previous can gate starting comparison
        # (previous: topic) and scene_sample (previous:
        # voice) — and a missing/failed previous stage
        # blocks each.
        self.assertEqual(
            E.TRANSITIONS,
            ('comparison', 'text_lock', 'voice',
             'scene_sample', 'full_render',
             'final_package'))
        # No topic recorded yet: comparison may not start.
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {}}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(
                ValueError, "previous stage 'topic'"):
            E.verify_previous(self.state, 'comparison')
        with self.assertRaisesRegex(
                ValueError, "previous stage 'voice'"):
            E.verify_previous(self.state, 'scene_sample')
        # A recorded-but-violating previous stage blocks
        # scene_sample too (voice resealed with a count
        # over the cap), not only a missing one.
        self.record_through_text_lock()
        self.record_voice(count=1)
        record = E.load(self.state)
        record['stages']['voice']['checks'][
            'synthesis_requests'] = 6
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(
                ValueError, 'violates hard rules'):
            E.verify_previous(self.state, 'scene_sample')
        # And a clean previous stage lets each transition
        # through the CLI's own choice list.
        result = subprocess.run(
            [sys.executable, '-B',
             str(ROOT / 'scripts/episode_state.py'),
             'verify', str(self.state), 'comparison'],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0,
                         result.stderr)

    def test_legacy_record_without_marker_is_grandfathered(self):
        # A record in the pre-2026-11-20 format: no marker, no checks,
        # no attestations. Existence and integrity checks only.
        record = {'schema': E.SCHEMA, 'episode': 'legacy', 'stages': {}}
        import hashlib
        for stage, name in (('topic', 'plan.md'), ('comparison', 'comparison.md')):
            record['stages'][stage] = {
                'artifact': name,
                'sha256': hashlib.sha256((name + '-bytes').encode()).hexdigest(),
                'date': '2026-11-19', 'recorded_by': 'test'}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        loaded = E.load(self.state)
        self.assertEqual(E.stage_rule_errors(loaded, 'topic'), [])
        self.assertEqual(E.verify_previous(self.state, 'text_lock'), 'comparison')
        # Recording a further stage without new-format data keeps it legacy.
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test')
        self.assertNotIn('stage_rules', E.load(self.state))

    def test_real_legacy_episode_records_still_verify(self):
        for packet in ('e3-1907', 'e4-1832', 'e5-1873'):
            state = (ROOT / 'docs/ledger/task' / packet / 'episode-state.json')
            with self.subTest(packet=packet):
                record = E.load(state)
                self.assertNotIn('stage_rules', record)
                for stage in E.STAGES:
                    self.assertEqual(E.stage_rule_errors(record, stage), [])
                for transition in E.TRANSITIONS:
                    self.assertEqual(E.verify_previous(state, transition),
                                     E.PREVIOUS[transition])

    def test_stage_rules_doc_matches_code_tables(self):
        import re
        text = (ROOT / 'docs/STAGE_RULES.md').read_text(encoding='utf-8')
        doc = {}
        stage = None
        for line in text.splitlines():
            head = re.match(r'^## .*\(state stage: (\w+)\)', line)
            if head:
                stage = head.group(1)
                doc[stage] = {'machine': [], 'attestation': [],
                              'line': [], 'advisory': []}
                continue
            rule = re.match(r'^- ([A-Z]\d+) — .*\[(machine|attestation|line|advisory)\]', line)
            if rule and stage:
                doc[stage][rule.group(2)].append(rule.group(1))
        self.assertEqual(sorted(doc), sorted(E.STAGES))
        for stage in E.STAGES:
            with self.subTest(stage=stage):
                converted = set(
                    E.CONVERTED_ATTESTATION_RULES.get(
                        stage, ()))
                line_covered = set(
                    E.LINE_COVERED_ATTESTATION_RULES.get(
                        stage, ()))
                self.assertEqual(
                    set(doc[stage]['machine']),
                    set(E.MACHINE_RULES.get(stage, ()))
                    | converted)
                self.assertEqual(set(doc[stage]['line']),
                                 line_covered)
                self.assertEqual(
                    set(doc[stage]['attestation']), set())
                self.assertEqual(
                    set(doc[stage]['advisory']),
                    set(E.ADVISORY_ATTESTATION_RULES.get(
                        stage, ())))
        # Batch 3: converted / line-covered / advisory
        # partition the attestation table exactly,
        # every advisory rule named with its reason;
        # zero [attestation] blocking at E19+.
        att = {r for v in E.ATTESTATION_RULES.values()
               for r in v}
        conv = {r for v in
                E.CONVERTED_ATTESTATION_RULES.values()
                for r in v}
        line_cov = {r for v in
                    E.LINE_COVERED_ATTESTATION_RULES.values()
                    for r in v}
        kept = set(E.ADVISORY_ATTESTATION_REASONS)
        self.assertEqual(att, conv | line_cov | kept)
        self.assertFalse(conv & line_cov)
        self.assertFalse(conv & kept)
        self.assertFalse(line_cov & kept)
        self.assertTrue(all(
            reason.strip() for reason in
            E.ADVISORY_ATTESTATION_REASONS.values()))

    def test_cli_record_and_check(self):
        import json
        for stage in ('topic', 'comparison', 'text_lock'):
            att = self.dir / ('att-' + stage + '.json')
            att.write_text(json.dumps(attest(stage)), encoding='utf-8')
        def run(*args):
            return subprocess.run(
                [sys.executable, '-B', str(ROOT / 'scripts/episode_state.py'), *args],
                capture_output=True, text=True, cwd=str(self.dir))
        art = {'topic': 'plan.md', 'comparison': 'comparison.md',
               'text_lock': 'lock.json'}
        # Pin the entry date: 2026-11-22 is on/after the voice count
        # check's binding date (2026-11-21, so the blocked attempt
        # below still fails on synthesis_requests) and before
        # EVIDENCE_FROM (2026-11-23), so this happy-path fixture does
        # not fall under the text-lock evidence-binding rule, which
        # has its own dedicated tests. An unpinned 'today' made the
        # test calendar-bound: it started failing on 2026-11-23.
        # Batch 15 migration (CE-B15-B1): the CLI seals with
        # the real clock, so the pinned 2026-11-22 declared
        # date is a backfill and names the fixture register's
        # BACKFILL row (the base setUp's register env reaches
        # the subprocess by inheritance). A governed
        # text_lock binds its evidence and a governed voice
        # its journal + alignment — the base setUp's kit
        # files, passed here through the CLI's own flags.
        ev_file = self.dir / 'evidence.json'
        ev_file.write_text(json.dumps(self.evidence_kit()),
                           encoding='utf-8')
        for stage in ('topic', 'comparison', 'text_lock'):
            extra = ('--evidence', str(ev_file)) \
                if stage == 'text_lock' else ()
            result = run('record', str(self.state), stage, art[stage],
                         '--by', 'test', '--date', '2026-11-22',
                         '--backfill-register', 'W-BF', *extra,
                         '--attestations',
                         str(self.dir / ('att-' + stage + '.json')))
            self.assertEqual(result.returncode, 0, result.stderr)
        att = self.dir / 'att-voice.json'
        att.write_text(json.dumps(attest('voice')), encoding='utf-8')
        blocked = run('record', str(self.state), 'voice', 'voice.mp3',
                      '--by', 'test', '--date', '2026-11-22',
                      '--backfill-register', 'W-BF',
                      '--attestations', str(att))
        self.assertEqual(blocked.returncode, 2)
        self.assertIn('synthesis_requests', blocked.stderr)
        ok = run('record', str(self.state), 'voice', 'voice.mp3', '--by', 'test',
                 '--date', '2026-11-22',
                 '--backfill-register', 'W-BF',
                 '--synthesis-requests', '1', '--repair-requests', '0',
                 '--tts-journal', 'tts-journal.jsonl',
                 '--narration-alignment', 'alignment.json',
                 '--attestations', str(att))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        checked = run('check', str(self.state), 'voice')
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn('Stage rules OK', checked.stdout)


class EraVoiceCeiling(EpisodeStateFixture):
    """Era-rule شورا decision (2026-12-02): the [K06] voice
    ceiling is tiered by era. Entries the 2026-11-21 binding date
    does not reach keep no count check (E1/E6 shapes); bound
    entries before SINGLE_TAKE_FROM keep the legacy ceiling of
    five planned mains (E7/E8 shapes, and the branch-held
    E9/E10/lab voice records first sealed 2026-11-24/25); from
    SINGLE_TAKE_FROM a governed entry carries exactly one
    planned main, with repairs counted separately. Era shapes
    are hand-built sealed entries of their era (the Batch 15
    migration pattern): a record sealed by the current tooling
    is governed at the real clock and cannot pose as legacy."""

    def era_entry(self, declared, sealed_on, checks):
        """stage_rule_errors for a hand-built voice entry of an era."""
        entry = {'artifact': 'voice.mp3',
                 'sha256': self._sha('voice.mp3'),
                 'date': declared, 'recorded_by': 'test',
                 'sealed_on': sealed_on,
                 'checks': checks,
                 'attestations': attest('voice')}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'voice', entry,
                                   base=self.dir)

    def plain_checks(self, count, repairs=0, log=None):
        checks = {'synthesis_requests': count,
                  'repair_requests': repairs}
        if log is not None:
            checks['repair_log'] = log
        return checks

    def journal_checks(self, count, repairs=0):
        # A governed era entry binds its TTS journal (V1); the
        # sealed-alignment binding postdates these eras
        # (ALIGNMENT_FROM 2026-11-26), so it is absent here.
        checks = self.voice_checks(count, repairs)
        del checks['narration_alignment']
        return checks

    def test_pre_binding_entry_keeps_no_count_check(self):
        # E6's shape: declared 2026-11-20, ten section takes —
        # the [K06] date does not bind it, so no ceiling applies.
        errs = self.era_entry('2026-11-20', '2026-11-22',
                              self.plain_checks(10, 3, 'voice.md'))
        self.assertEqual(errs, [])

    def test_legacy_entry_at_binding_date_with_five_passes(self):
        errs = self.era_entry('2026-11-21', '2026-11-23',
                              self.plain_checks(5))
        self.assertEqual(errs, [])

    def test_e7_shape_five_mains_with_repairs_passes(self):
        errs = self.era_entry('2026-11-23', '2026-11-23',
                              self.plain_checks(5, 3, 'voice.md'))
        self.assertEqual(errs, [])

    def test_e8_shape_at_governance_cutoff_passes(self):
        # A date-only seal exactly at GOVERNANCE_CUTOFF is a
        # legacy seal; five mains stay under the legacy ceiling
        # and must NOT be caught by the single-take tier.
        errs = self.era_entry('2026-11-24', '2026-11-24',
                              self.plain_checks(5))
        self.assertEqual(errs, [])

    def test_branch_e9_shape_passes(self):
        # task/e9-topic's voice record: synth 5, first sealed
        # 2026-11-24 — the legacy ceiling tier when it merges.
        errs = self.era_entry('2026-11-24', '2026-11-24',
                              self.plain_checks(5))
        self.assertEqual(errs, [])

    def test_branch_e10_shape_passes(self):
        # task/e10-topic's voice record: synth 5, first sealed
        # 2026-11-25. Governed (seal after the cutoff), so it
        # binds its journal — but its era is the legacy ceiling.
        errs = self.era_entry('2026-11-25', '2026-11-25',
                              self.journal_checks(5))
        self.assertEqual(errs, [])

    def test_branch_lab_shape_passes(self):
        # task/lab-v29's voice record: synth 4, first sealed
        # 2026-11-25 — legacy ceiling tier when it merges.
        errs = self.era_entry('2026-11-25', '2026-11-25',
                              self.journal_checks(4))
        self.assertEqual(errs, [])

    def test_legacy_entry_over_five_blocks(self):
        errs = self.era_entry('2026-11-21', '2026-11-23',
                              self.plain_checks(6))
        self.assertTrue(
            any('the cap is at most 5' in e for e in errs), errs)

    def record_through_text_lock(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')

    def record_governed_voice(self, count, repairs=0, log=None):
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-21',
                       checks=self.voice_checks(count, repairs, log),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def test_governed_entry_with_two_mains_blocks(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(
                ValueError, 'the single-take rule allows exactly 1'):
            self.record_governed_voice(2)

    def test_governed_entry_with_zero_mains_blocks(self):
        self.record_through_text_lock()
        with self.assertRaisesRegex(
                ValueError, 'the single-take rule allows exactly 1'):
            self.record_governed_voice(0)

    def test_governed_entry_one_main_one_repair_passes(self):
        # E11's shape under the current evidence rules: one
        # planned main plus one proven-defect whole-take
        # repair, counted separately — the repair standing on
        # the adjudicated journal and the hash-bound repair
        # log (v2.12 item 6, Decision 3).
        self.record_through_text_lock()
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-21',
                       checks=self.repair_evidence(1),
                       attestations=attest('voice'),
                       backfill_register='W-BF')
        self.assertEqual(E.verify_stage(self.state, 'voice'),
                         'voice')

    def test_sealed_records_have_no_voice_ceiling_error(self):
        # Every sealed record on main keeps passing the [K06]
        # count check under the tiers (other stages' bindings
        # are judged by their own tests; only ceiling errors
        # are asserted here).
        self._restore_register_env()
        for name in ('e1-1929', 'e6-wildcat', 'e7-central-america',
                     'e8-panic-1792', 'e11-morgan-belmont',
                     'e12-jekyll-island'):
            state = (ROOT / 'docs/ledger/task' / name
                     / 'episode-state.json')
            record = E.load(state)
            errs = E.stage_rule_errors(
                record, 'voice', record['stages']['voice'],
                base=state.parent, record_path=state)
            ceiling = [e for e in errs
                       if 'synthesis_requests is' in e]
            self.assertEqual(ceiling, [], (name, errs))

    def duplicate_main_detected(self, date):
        """Whether a journal with two OK 'main' rows for part 1
        is caught against a record claiming one planned main —
        at record time or at check time, either is detection."""
        self.record_through_text_lock()
        (self.dir / 'tts-journal.jsonl').write_text(
            json.dumps({'part': 1, 'take': 'main',
                        'status': 'OK'}) + '\n'
            + json.dumps({'part': 1, 'take': 'main',
                          'status': 'OK'}) + '\n')
        checks = {'synthesis_requests': 1, 'repair_requests': 0,
                  'tts_journal': {
                      'artifact': 'tts-journal.jsonl',
                      'sha256': self._sha('tts-journal.jsonl')},
                  'narration_alignment': {
                      'artifact': 'alignment.json',
                      'sha256': self._sha('alignment.json')}}
        try:
            E.record_stage(self.state, 'voice', 'voice.mp3',
                           'test', date, checks=checks,
                           attestations=attest('voice'),
                           backfill_register='W-BF')
        except ValueError as exc:
            return 'tts_journal' in str(exc)
        record = E.load(self.state)
        errs = E.stage_rule_errors(record, 'voice',
                                   base=self.dir,
                                   record_path=self.state)
        return any('tts_journal' in e for e in errs)

    def test_journal_duplicate_main_rows_are_detected(self):
        # FINDING (Notion's audit point, era draft 2026-12-02),
        # FIXED in v2.12 item 6 (Decision 2): _tts_journal_errors
        # used to collect completed main parts into a SET, so
        # two OK 'main' rows for part 1 collapsed into {1} and
        # verified against a record claiming one planned main.
        # The checker now counts rows: exactly one completed
        # main per part. This control was committed as an
        # expected failure while the hole stood; the marker
        # came off in the same commit as the fix.
        self.assertTrue(self.duplicate_main_detected('2026-11-25'))

    def test_journal_duplicate_main_rows_detected_single_take(self):
        # The twin at the single-take tier (dated >= 2026-11-29,
        # Hark's amendment): the same duplicate-main journal
        # against a single-take-era record is detected too.
        self.assertTrue(self.duplicate_main_detected('2026-11-30'))


class Waivers(EpisodeStateFixture):
    """Structured waivers (owner decision, 2026-11-22): an attestation
    answered 'waived' stands only on a matching exceptions-register row."""

    def setUp(self):
        super().setUp()
        self.register = self.dir / 'exceptions-register.json'
        self._old_env = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(self.register)
        self.addCleanup(self._restore_env)
        # v2.6 (red-team C4): waiver scoping no longer skips
        # fixture registers, so fixture rows must name the
        # fixture record by its true register-relative path —
        # the same computation the gate itself performs.
        self.record_rel = self.state.resolve().relative_to(
            self.register.resolve().parents[1]).as_posix()
        self.write_register([
            register_row('W-OK'),
            register_row('W-OLD', expires='2026-11-01'),
            register_row('W-WRONGRULE', rule='X3'),
            # Batch 15 migration (CE-B15-B1): the setup
            # chains are historical; they name this row
            # as their backfill row.
            register_row('W-BF', rule='BACKFILL'),
        ])

    def _restore_env(self):
        if self._old_env is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_env

    def write_register(self, rows):
        import json
        rows = [dict(r, path=self.record_rel) for r in rows]
        self.register.write_text(
            json.dumps({'version': 1, 'exceptions': rows}),
            encoding='utf-8')

    def record_text_lock(self, x2):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19',
                       attestations=attest('text_lock', X2=x2),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')

    def test_registered_waiver_seals_and_verifies(self):
        self.record_text_lock({'status': 'waived', 'waiver': 'W-OK'})
        self.assertEqual(E.verify_stage(self.state, 'text_lock'), 'text_lock')
        self.assertEqual(E.verify_previous(self.state, 'voice'), 'text_lock')

    def test_one_renewal_row_is_allowed(self):
        self.write_register([
            register_row('W-OK'),
            # No explicit horizon (date-bomb repair,
            # 2026-12-06): a governed entry's waiver is
            # judged on its first seal — the run date — so
            # the shipped-style 2027-05-01 horizon this row
            # once carried expired under it on that date.
            # The renewal row takes register_row's
            # never-expiring default, like W-OK.
            register_row('W-RENEW', reason='renewed reason'),
            register_row('W-BF', rule='BACKFILL'),
        ])
        self.record_text_lock({'status': 'waived', 'waiver': 'W-RENEW'})
        self.assertEqual(E.verify_stage(self.state, 'text_lock'), 'text_lock')

    def test_waiver_without_row_id_blocks(self):
        with self.assertRaisesRegex(ValueError,
                                    'without naming an exceptions register row'):
            self.record_text_lock({'status': 'waived'})

    def test_unregistered_waiver_blocks(self):
        with self.assertRaisesRegex(ValueError,
                                    'no row in the exceptions register'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-MISSING'})

    def test_waiver_for_another_rule_blocks(self):
        with self.assertRaisesRegex(ValueError, 'covers rule X3, not X2'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-WRONGRULE'})

    def test_expired_waiver_blocks(self):
        with self.assertRaisesRegex(ValueError, 'expired 2026-11-01'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-OLD'})

    def test_ownerless_register_row_blocks(self):
        self.write_register([register_row('W-OK'),
                             register_row('W-NOOWNER', owner='')])
        with self.assertRaisesRegex(ValueError, 'empty owner'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-OK'})

    def test_third_row_for_same_rule_and_path_blocks(self):
        self.write_register([register_row('W-A'), register_row('W-B'),
                             register_row('W-C')])
        with self.assertRaisesRegex(ValueError, 'at most one renewal row'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-A'})

    def test_unreadable_register_blocks(self):
        os.environ[E.REGISTER_ENV] = str(self.dir / 'missing-register.json')
        with self.assertRaisesRegex(ValueError,
                                    'exceptions register is unreadable'):
            self.record_text_lock({'status': 'waived', 'waiver': 'W-OK'})

    def markerless_record(self, day):
        return {'schema': E.SCHEMA, 'episode': 'handmade', 'stages': {
            'topic': {'date': day, 'attestations': attest('topic')},
            'text_lock': {'date': day, 'attestations': attest(
                'text_lock', X2={'status': 'waived', 'waiver': 'W-OK'})}}}

    def test_markerless_post_cutoff_record_cannot_claim_legacy(self):
        record = self.markerless_record('2026-11-21')
        errors = E.stage_rule_errors(record, 'text_lock')
        self.assertTrue(any('cannot claim legacy' in e for e in errors),
                        errors)

    def test_markerless_pre_cutoff_record_stays_grandfathered(self):
        record = self.markerless_record('2026-11-19')
        self.assertEqual(E.stage_rule_errors(record, 'text_lock'), [])


class ExceptionsRegisterDocs(unittest.TestCase):
    """docs/exceptions-register.json is the single source
    (Batch A, 2026-12-10): STAGE_RULES.md carries a pointer,
    not a markdown copy of the rows."""

    def test_register_json_is_single_source(self):
        old = os.environ.pop(E.REGISTER_ENV, None)
        try:
            by_id, errors = E._load_register()
        finally:
            if old is not None:
                os.environ[E.REGISTER_ENV] = old
        self.assertEqual(errors, [])
        self.assertTrue(by_id)
        text = (ROOT / 'docs/STAGE_RULES.md').read_text(encoding='utf-8')
        section = text.split('## Exceptions register', 1)[1]
        self.assertIn('docs/exceptions-register.json', section)
        self.assertIn('single source', section)
        rows = [line for line in section.splitlines()
                if line.startswith('| W')]
        self.assertEqual([], rows)


class ClosedPacketsHashOnly(EpisodeStateFixture):
    """Closed packets (architecture-audit synthesis, 2026-12-03;
    migration step 2): a published episode's packet is verified
    by its recorded artifact hashes ONLY — never re-judged
    against the gate code on disk today. These tests are the
    standing form of the D6 attack that broke CI: edit a gate
    tool and every sealed packet re-opens. Against a closed
    packet that attack must change nothing."""

    def setUp(self):
        super().setUp()
        # Judged against the REAL closed list and the REAL
        # register anchoring (the record paths are
        # repository-relative; a fixture register would
        # re-anchor them out of the repository).
        self._restore_register_env()
        old = os.environ.pop(E.CLOSED_PACKETS_ENV, None)
        if old is not None:
            self.addCleanup(
                lambda: os.environ.__setitem__(
                    E.CLOSED_PACKETS_ENV, old))

    def test_closed_list_names_real_records(self):
        # Absence is never a pass: the list must be non-empty,
        # structurally clean, and every path it names must be
        # a real record in this tree.
        closed, errors = E._closed_packet_paths()
        self.assertEqual(errors, [])
        self.assertTrue(closed)
        for rel in sorted(closed):
            self.assertTrue((ROOT / rel).is_file(), rel)
            self.assertTrue(E._is_closed_packet(ROOT / rel), rel)

    def test_every_closed_packet_verifies_hash_only(self):
        closed, errors = E._closed_packet_paths()
        self.assertEqual(errors, [])
        for rel in sorted(closed):
            state = ROOT / rel
            record = E.load(state)
            for stage in record.get('stages', {}):
                self.assertEqual(
                    E.verify_stage(state, stage), stage,
                    (rel, stage))

    def test_closed_verdict_never_consults_the_rule_set(self):
        # The planted attack, in standing form: with the rule
        # re-derivation rigged to explode, a closed packet's
        # verdict must still pass — the verdict path may not
        # consult today's gate code at all. (The branch
        # experiment behind this test — a comment edited into
        # tools/still_preflight.py, the ledger self-check
        # re-run, no closed packet changing state — is
        # recorded in docs/DECISIONS.md, 2026-12-03.)
        def boom(*args, **kwargs):
            raise AssertionError(
                'gate code consulted for a closed packet')
        original = E.stage_rule_errors
        E.stage_rule_errors = boom
        self.addCleanup(setattr, E, 'stage_rule_errors', original)
        e11 = (ROOT / 'docs/ledger/task/e11-morgan-belmont'
               / 'episode-state.json')
        e12 = (ROOT / 'docs/ledger/task/e12-jekyll-island'
               / 'episode-state.json')
        self.assertEqual(
            E.verify_stage(e11, 'scene_sample'), 'scene_sample')
        self.assertEqual(E.verify_stage(e12, 'voice'), 'voice')

    def test_hash_only_still_catches_tampering(self):
        # Hash-only is not no-checking: a changed artifact
        # hash and a broken seal chain are both caught by the
        # hash family verify_stage composes.
        state = (ROOT / 'docs/ledger/task/e12-jekyll-island'
                 / 'episode-state.json')
        record = E.load(state)
        record['stages']['voice']['sha256'] = '0' * 64
        errors = E._all_artifacts_errors(record, state.parent)
        self.assertTrue(
            any("stage 'voice'" in e and 'changed' in e
                for e in errors), errors)
        self.assertTrue(E._chain_errors(record))

    def test_recording_into_a_closed_packet_is_refused(self):
        state = (ROOT / 'docs/ledger/task/e11-morgan-belmont'
                 / 'episode-state.json')
        before = state.read_bytes()
        record = E.load(state)
        artifact = record['stages']['scene_sample']['artifact']
        with self.assertRaisesRegex(ValueError, 'is closed'):
            E.record_stage(state, 'full_render', artifact,
                           'test', '2026-12-03')
        self.assertEqual(state.read_bytes(), before)

    def _copied_e17_packet(self, closed):
        # Batch D2 lifecycle proof on a byte-copy of the real
        # frozen E17 packet: the SAME bytes judged closed
        # (listed in the closed-packets override) vs open
        # (not listed). The fixture register anchors the
        # record's repository-relative path inside the tmp
        # tree; the closed override is honoured only with
        # the test sentinel the fixture already sets.
        import shutil
        src = ROOT / 'docs/ledger/task/e17-panic-1837'
        dst = self.dir / 'e17copy'
        shutil.copytree(src, dst)
        closed_list = self.dir / 'closed-packets.json'
        rel = (dst / 'episode-state.json').resolve().relative_to(
            self.register_path.resolve().parents[1]).as_posix()
        closed_list.write_text(json.dumps({'version': 1, 'closed': (
            [rel] if closed else [])}), encoding='utf-8')
        for env, value in (
                (E.REGISTER_ENV, str(self.register_path)),
                (E.CLOSED_PACKETS_ENV, str(closed_list))):
            old = os.environ.get(env)
            os.environ[env] = value
            self.addCleanup(
                lambda env=env, old=old: os.environ.pop(env, None)
                if old is None else os.environ.__setitem__(env, old))
        return dst / 'episode-state.json'

    def test_closed_copy_verifies_then_corruption_fails(self):
        # Hash-only is still a check, end to end through
        # verify_stage: the listed copy passes every stage,
        # one corrupted artifact byte fails it.
        state = self._copied_e17_packet(closed=True)
        self.assertTrue(E._is_closed_packet(state))
        for stage in E.load(state)['stages']:
            self.assertEqual(E.verify_stage(state, stage), stage)
        artifact = state.parent / 'narration.md'
        artifact.write_bytes(artifact.read_bytes() + b'tampered')
        with self.assertRaisesRegex(ValueError, 'changed|missing'):
            E.verify_stage(state, 'text_lock')

    def test_same_packet_open_is_judged_by_current_rules(self):
        # The lifecycle boundary itself: unlisted, the same
        # frozen bytes are an OPEN record and today's rules
        # judge them — E17's text_lock evidence files live
        # outside the frozen packet, so it blocks. Closed
        # membership, and only that, selects hash-only.
        state = self._copied_e17_packet(closed=False)
        self.assertFalse(E._is_closed_packet(state))
        with self.assertRaisesRegex(ValueError, 'violates hard rules'):
            E.verify_stage(state, 'text_lock')

    def test_closed_list_requires_proof_not_hand_edit(self):
        # Batch 4: appending a path to closed-packets.json
        # closes nothing by itself — the real list must prove
        # seal chain + publication record on every read.
        import json as _json
        rows = _json.loads(
            (ROOT / 'docs/ledger/closed-packets.json')
            .read_text(encoding='utf-8'))['closed']
        self.assertEqual(
            E.closed_packet_proof_errors(rows, root=ROOT), [])
        # In-production E19 cannot be closed by hand-edit
        # (E18 closed legitimately 2026-12-11, scheduled
        # with publish_date — its proof passes above).
        errs = E.closed_packet_proof_errors(
            rows + ['docs/ledger/task/e19-greenbacks/'
                    'episode-state.json'], root=ROOT)
        self.assertTrue(any('no publication record' in e
                            for e in errs), errs)
        # A foreign path and a fabricated episode refuse.
        for bad in ('scripts/episode_state.py',
                    'docs/ledger/task/e99-fake/episode-state.json'):
            self.assertTrue(
                E.closed_packet_proof_errors([bad], root=ROOT),
                bad)

    def test_closed_proof_rejects_tampered_seal(self):
        # Same packet bytes, one stage entry altered after
        # sealing: the record seal no longer verifies, so
        # the packet cannot be listed closed.
        import json as _json, shutil
        src = ROOT / 'docs/ledger/task/e17-panic-1837'
        root = self.dir / 'proofroot'
        dst = root / 'docs/ledger/task/e17-panic-1837'
        dst.parent.mkdir(parents=True)
        shutil.copytree(src, dst)
        (root / 'docs/series-catalogue.json').write_text(
            _json.dumps({'published': [], 'scheduled': [
                {'n': 17, 'publish_date': '2026-12-15'}]}),
            encoding='utf-8')
        row = ('docs/ledger/task/e17-panic-1837/'
               'episode-state.json')
        self.assertEqual(
            E.closed_packet_proof_errors([row], root=root), [])
        state = dst / 'episode-state.json'
        record = _json.loads(state.read_text(encoding='utf-8'))
        record['stages']['topic']['date'] = '2026-01-01'
        state.write_text(_json.dumps(record), encoding='utf-8')
        errs = E.closed_packet_proof_errors([row], root=root)
        self.assertTrue(any('seal does not verify' in e
                            for e in errs), errs)

    def test_fixture_records_are_never_closed(self):
        # The carve-out is keyed to the listed repository
        # paths only: an unlisted record (every fixture, every
        # open packet) keeps the full check set.
        self.assertFalse(E._is_closed_packet(self.state))
        self.assertFalse(E._is_closed_packet(None))


class RealRecordsUnchanged(EpisodeStateFixture):
    """Existing sealed records verify exactly as before the waiver
    mechanics landed (baseline captured 2026-11-22, pre-change)."""

    def setUp(self):
        super().setUp()
        # These tests judge REAL records against the REAL
        # register (its rows are path-scoped to the repo);
        # the base fixture register would re-scope them.
        self._restore_register_env()
    def test_real_rules_bound_e1_record_unchanged(self):
        state = (ROOT / 'docs/ledger/task/e1-1929/episode-state.json')
        record = E.load(state)
        self.assertEqual(record.get('stage_rules'), E.RULES_MARKER)
        # v2.6 fixture adjustment (red-team C4): waiver claims
        # fail closed without a record path, so the baseline is
        # read through the production-shaped call — the record's
        # own path passed, as every verify flow passes it. E1's
        # W1 citation stands on its own row exactly as before.
        self.assertEqual(
            E.stage_rule_errors(record, 'text_lock',
                                record_path=state), [])
        for transition in ('text_lock', 'voice', 'full_render'):
            self.assertEqual(E.verify_previous(state, transition),
                             E.PREVIOUS[transition])

    def test_real_e6_record_current_baseline(self):
        # Re-pinned 2026-11-22 (audit-fix build): the old test's
        # premise — E6's record is markerless — was falsified when
        # the E6 pilot/file closure sealed scene_sample and
        # full_render under the stage-rules system. The record's
        # current baseline: rules-bound, every stage rule-clean,
        # the early transitions open, and the two media-bound
        # stages carrying byte_source prereleases (their gitignored
        # MP4s are absent on a fresh checkout by design).
        state = (ROOT / 'docs/ledger/task/e6-wildcat/episode-state.json')
        record = E.load(state)
        self.assertEqual(record.get('stage_rules'), E.RULES_MARKER)
        # v2.6 fixture adjustment (red-team C4): as in the E1
        # baseline above — the record's own path is passed, and
        # E6's W3 citation stands on its own row as before.
        for stage in E.STAGES:
            self.assertEqual(
                E.stage_rule_errors(record, stage,
                                    record_path=state), [],
                stage)
        for transition in ('text_lock', 'voice', 'scene_sample'):
            self.assertEqual(E.verify_previous(state, transition),
                             E.PREVIOUS[transition])
        if not (state.parent / 'e6-full.mp4').is_file():
            self.assertEqual(E.status(state)['scene_sample'],
                             'in-release')
            self.assertEqual(E.status(state)['full_render'],
                             'in-release')
            with self.assertRaisesRegex(ValueError, 'byte_source'):
                E.verify_previous(state, 'final_package')


class ColdReviewGate(EpisodeStateFixture):
    """Cold-review gate (owner decision, 2026-11-22; rules D13/F7):
    a scene_sample / full_render entry dated on or after the cutoff
    must carry a cold_review record of the exact delivered file."""

    TRIAGE_TEXT = ('# Cold-review triage (fixture)\n\n'
                   '- 00:01 caption clipped — ACCEPTED: fixed in the '
                   'template.\n'
                   '- 00:07 claimed seam — REJECTED: frame evidence '
                   'shows a designed cut.\n')

    def setUp(self):
        super().setUp()
        # This class's subject is the cold-review gate,
        # not the root-fix bindings: its chains seal in
        # the pre-binding era (see pinned_clock).
        self.pin_clock()
        (self.dir / 'cold-review-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')

    def record_through_voice(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-19',
                       checks=self.voice_checks(),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def review(self, name, routes=('gemini-web', 'chatgpt-web')):
        import hashlib
        return {'file_sha256': hashlib.sha256(
                    (name + '-bytes').encode()).hexdigest(),
                'routes': list(routes),
                'triage_ref': 'cold-review-triage.md',
                'triage_sha256': hashlib.sha256(
                    self.TRIAGE_TEXT.encode()).hexdigest()}

    def record_sample(self, day='2026-11-22', **kw):
        kw.setdefault('stills_review', self.stills_kit())
        kw.setdefault('preflight', 'preflight-record.json')
        # Governed entries cannot attest the D6 machine
        # rule (the attest() helper carries the legacy
        # line; governed fixtures strip it, per its note).
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        E.record_stage(self.state, 'scene_sample', 'sample.mp4', 'test',
                       day, attestations=atts, backfill_register='W-BF', **kw)

    def test_sample_after_cutoff_without_cold_review_blocks(self):
        self.record_through_voice()
        with self.assertRaisesRegex(ValueError, 'cold_review record'):
            self.record_sample()

    def test_sample_with_cold_review_passes_and_verifies(self):
        self.record_through_voice()
        self.record_sample(cold_review=self.review('sample.mp4'))
        self.assertEqual(E.verify_stage(self.state, 'scene_sample'),
                         'scene_sample')
        self.assertEqual(E.verify_previous(self.state, 'full_render'),
                         'scene_sample')

    def test_cold_review_hash_mismatch_blocks(self):
        self.record_through_voice()
        bad = self.review('sample.mp4')
        bad['file_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'does not match'):
            self.record_sample(cold_review=bad)

    def test_cold_review_without_gemini_web_blocks(self):
        self.record_through_voice()
        with self.assertRaisesRegex(ValueError, 'gemini-web'):
            self.record_sample(
                cold_review=self.review('sample.mp4',
                                        routes=('chatgpt-web',)))

    def test_cold_review_without_triage_ref_blocks(self):
        self.record_through_voice()
        bad = self.review('sample.mp4')
        del bad['triage_ref']
        with self.assertRaisesRegex(ValueError, 'triage_ref'):
            self.record_sample(cold_review=bad)

    def write_render_chain(self):
        """The Batch 15–17 full-render chain, minted the
        only legitimate way: the real recorder
        (render_chunks) signs a run record with a
        throwaway key (INV-3), and the render record
        binds it by hash — the shape the final_gates
        binding demands of a governed full_render entry
        (a bare 'full.mp4' artifact is not a readable
        render record and refuses at item A before the
        cold-review check this class exists to test)."""
        import hashlib
        import importlib.util
        key = self.dir / 'throwaway-seal-key.txt'
        key.write_text('episode-state-fixture-key\n',
                       encoding='utf-8')
        old = os.environ.get('TAL_SEAL_HMAC_KEY_FILE')
        os.environ['TAL_SEAL_HMAC_KEY_FILE'] = str(key)
        self.addCleanup(self._restore_seal_env, old)
        tools = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
        spec = importlib.util.spec_from_file_location(
            'render_chunks', tools / 'render_chunks.py')
        rc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rc)
        film_sha = hashlib.sha256(b'full.mp4-bytes').hexdigest()
        checker_sha = hashlib.sha256(
            (tools / 'check_render.py').read_bytes()).hexdigest()
        rc.record_gate_outcomes(self.dir / 'run-record.json', [{
            'gate': 'final_gates',
            'check_id': 'final_gates:final', 'section': '',
            'outcome': 'PASS', 'file_sha256': film_sha,
            'spec_sha256': E._in_force_spec_sha256()}, {
            'gate': 'check_render',
            'check_id': 'check_render:checker', 'section': '',
            'outcome': 'PASS', 'checker_sha256': checker_sha,
            'film_sha256': film_sha,
            'detail': 'checker identity bound by the driver '
                      '(fixture, v2.12 hardening fix 9)'}])
        run_raw = (self.dir / 'run-record.json').read_bytes()
        (self.dir / 'full-render-record.json').write_text(
            json.dumps({'deliverable': {'file': 'full.mp4',
                                         'sha256': film_sha},
                        'run_record': {
                            'artifact': 'run-record.json',
                            'sha256': hashlib.sha256(
                                run_raw).hexdigest()}}),
            encoding='utf-8')

    @staticmethod
    def _restore_seal_env(old):
        if old is None:
            os.environ.pop('TAL_SEAL_HMAC_KEY_FILE', None)
        else:
            os.environ['TAL_SEAL_HMAC_KEY_FILE'] = old

    def test_full_render_after_cutoff_without_cold_review_blocks(self):
        self.record_through_voice()
        self.record_sample(cold_review=self.review('sample.mp4'))
        self.write_render_chain()
        with self.assertRaisesRegex(ValueError, 'cold_review record'):
            E.record_stage(self.state, 'full_render',
                           'full-render-record.json', 'test',
                           '2026-11-22',
                           attestations=attest('full_render'),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'full_render',
                       'full-render-record.json', 'test',
                       '2026-11-22', attestations=attest('full_render'),
                       cold_review=self.review('full.mp4'),
                       stills_review=self.stills_kit(),
                       preflight='preflight-record.json',
                       backfill_register='W-BF')
        self.assertEqual(E.verify_stage(self.state, 'full_render'),
                         'full_render')
        self.assertEqual(E.verify_previous(self.state, 'final_package'),
                         'full_render')

    def test_sample_before_cutoff_needs_no_cold_review(self):
        # Batch 15 migration (CE-B15-B1): a NEW record is
        # governed at its real seal, so the pre-cutoff
        # behaviour survives only on genuinely legacy
        # entries — a date-only seal before the governance
        # cutoff, declared before the cold-review cutoff
        # (2026-11-22). The assertion is the same: no
        # cold_review error attaches to such an entry.
        import hashlib
        entry = {'artifact': 'sample.mp4',
                 'sha256': hashlib.sha256(
                     b'sample.mp4-bytes').hexdigest(),
                 'date': '2026-11-21', 'recorded_by': 'test',
                 'sealed_on': '2026-11-21',
                 'attestations': attest('scene_sample')}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        errs = E.stage_rule_errors(record, 'scene_sample', entry,
                                   base=self.dir)
        self.assertFalse(any('cold_review' in e for e in errs),
                         errs)

    def test_markerless_legacy_record_unaffected(self):
        # No stage-rules marker: existence and integrity only —
        # for a record whose own evidence genuinely predates
        # LEGACY_CUTOFF (2026-11-20). Batch 15 (H10/CE-B15-B3):
        # markerless is no longer an exemption by itself; a
        # markerless record dated at/after the cutoff is judged
        # by the current rules, so the legacy shape here is
        # dated 2026-11-19, before the checklist existed.
        import hashlib
        record = {'schema': E.SCHEMA, 'episode': 'legacy', 'stages': {}}
        for stage, name in (('topic', 'plan.md'),
                            ('comparison', 'comparison.md'),
                            ('text_lock', 'lock.json'),
                            ('voice', 'voice.mp3'),
                            ('scene_sample', 'sample.mp4'),
                            ('full_render', 'full.mp4'),
                            ('final_package', 'package.zip')):
            record['stages'][stage] = {
                'artifact': name,
                'sha256': hashlib.sha256(
                    (self.dir / name).read_bytes()).hexdigest(),
                'date': '2026-11-19', 'recorded_by': 'test'}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        loaded = E.load(self.state)
        for stage in E.STAGES:
            self.assertEqual(E.stage_rule_errors(loaded, stage), [])
        self.assertEqual(E.verify_previous(self.state, 'full_render'),
                         'scene_sample')
        self.assertEqual(E.verify_previous(self.state, 'final_package'),
                         'full_render')


class FactualReviewGate(EpisodeStateFixture):
    """Factual-review gate (root-fix batch 2, 2026-12-04; rule
    D16): a scene_sample entry of an episode whose TOPIC entry
    is dated on or after 2026-12-05 must carry a factual_review
    record — the fresh-eyes factual viewer pass, hash-bound
    with the cold review's mechanism. Episodes begun before
    the date (E14, topic 2026-12-04) are never retro-blocked.

    The post-effective cases cannot be minted through
    record_stage today (a declared date in the future is
    refused — postdating is closed), so they drive the rule
    leg directly: a real sealed chain whose topic date is
    moved in memory to the post-effective era, judged by
    stage_rule_errors. The pre-effective case runs the full
    record path."""

    TRIAGE_TEXT = ('# Factual-pass triage (fixture)\n\n'
                   '- Reserve figure on the chart — ACCEPTED: '
                   'matches the claim ledger at the displayed '
                   'precision.\n'
                   '- EndCard promise — REJECTED as a finding: '
                   'the card names the queue head.\n')

    def setUp(self):
        super().setUp()
        # This class's subject is the D16 factual-review
        # gate (keyed to the TOPIC date, moved in memory
        # by the tests), not the root-fix bindings: its
        # chains seal in the pre-binding era (see
        # pinned_clock).
        self.pin_clock()
        (self.dir / 'factual-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')
        (self.dir / 'cold-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')

    def record_chain(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-19',
                       checks=self.voice_checks(),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def factual(self, sha=None):
        import hashlib
        return {'file_sha256': sha or hashlib.sha256(
                    b'sample.mp4-bytes').hexdigest(),
                'routes': ['fresh-eyes-agent'],
                'triage_ref': 'factual-triage.md',
                'triage_sha256': hashlib.sha256(
                    self.TRIAGE_TEXT.encode()).hexdigest()}

    def record_sample(self, **kw):
        import hashlib
        kw.setdefault('cold_review', {
            'file_sha256': hashlib.sha256(
                b'sample.mp4-bytes').hexdigest(),
            'routes': ['gemini-web'],
            'triage_ref': 'cold-triage.md',
            'triage_sha256': hashlib.sha256(
                self.TRIAGE_TEXT.encode()).hexdigest()})
        kw.setdefault('stills_review', self.stills_kit())
        kw.setdefault('preflight', 'preflight-record.json')
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        E.record_stage(self.state, 'scene_sample', 'sample.mp4',
                       'test', '2026-11-22', attestations=atts,
                       backfill_register='W-BF', **kw)

    def post_effective_errors(self):
        record = E.load(self.state)
        record['stages']['topic']['date'] = '2026-12-05'
        entry = record['stages']['scene_sample']
        errors = E.stage_rule_errors(
            record, 'scene_sample', entry, base=self.dir,
            record_path=self.state)
        return [e for e in errors if 'factual' in e]

    def test_post_effective_topic_without_factual_review_blocks(self):
        self.record_chain()
        self.record_sample()
        errors = self.post_effective_errors()
        self.assertTrue(
            any('factual_review record' in e for e in errors),
            errors)

    def test_post_effective_topic_with_factual_review_passes(self):
        self.record_chain()
        self.record_sample(factual_review=self.factual())
        self.assertEqual(self.post_effective_errors(), [])

    def test_factual_review_hash_mismatch_blocks(self):
        self.record_chain()
        self.record_sample(
            factual_review=self.factual(sha='0' * 64))
        errors = self.post_effective_errors()
        self.assertTrue(
            any('factual_review.file_sha256' in e
                for e in errors), errors)

    def test_pre_effective_topic_needs_no_factual_review(self):
        self.record_chain()
        self.record_sample()
        self.assertEqual(E.verify_stage(self.state,
                                        'scene_sample'),
                         'scene_sample')


class StillsReviewGate(EpisodeStateFixture):
    """Stills-review gate (owner decision, 2026-11-23; rules
    D14/F8): a scene_sample / full_render entry dated on or after
    the cutoff must carry a stills_review record of the assembled
    stills pack — pack hash bound to the pack file, gemini-web
    mandatory, structured triage, and one muted-probe reading per
    key-frame question with a note on every mismatch."""

    TRIAGE_TEXT = ('# Stills-review triage (fixture)\n\n'
                   '- E7_13 route reads as overland — ACCEPTED: '
                   'route redrawn along the coast.\n'
                   '- E7_02 plate texture — REJECTED: period '
                   'engraving, frame evidence.\n')
    PACK_TEXT = '{"sheets": ["sheet-00.jpg"], "questions": 2}\n'

    def setUp(self):
        super().setUp()
        (self.dir / 'stills-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')
        (self.dir / 'stills-pack.json').write_text(
            self.PACK_TEXT, encoding='utf-8')

    def stills(self, **overrides):
        import hashlib
        rec = {'pack_ref': 'stills-pack.json',
               'pack_sha256': hashlib.sha256(
                   self.PACK_TEXT.encode()).hexdigest(),
               'routes': ['gemini-web'],
               'triage_ref': 'stills-triage.md',
               'triage_sha256': hashlib.sha256(
                   self.TRIAGE_TEXT.encode()).hexdigest(),
               'muted_probe': {
                   'questions': 2,
                   'results': [
                       {'qid': 'Q-G5', 'verdict': 'match'},
                       {'qid': 'Q-G4', 'verdict': 'mismatch',
                        'note': 'route redrawn; re-probe recorded '
                                'in the triage'}]}}
        rec.update(overrides)
        return rec

    def entry(self, stage, day='2026-11-24', **kw):
        import hashlib
        name = 'sample.mp4' if stage == 'scene_sample' else 'full.mp4'
        e = {'artifact': name,
             'sha256': hashlib.sha256(
                 (name + '-bytes').encode()).hexdigest(),
             'date': day, 'recorded_by': 'test', 'sealed_on': day,
             'attestations': attest(stage),
             'cold_review': {
                 'file_sha256': hashlib.sha256(
                     (name + '-bytes').encode()).hexdigest(),
                 'routes': ['gemini-web'],
                 'triage_ref': 'stills-triage.md',
                 'triage_sha256': hashlib.sha256(
                     self.TRIAGE_TEXT.encode()).hexdigest()}}
        e.update(kw)
        return e

    def errors(self, stage, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, stage, entry, base=self.dir)

    def test_sample_after_cutoff_without_stills_blocks(self):
        errs = self.errors('scene_sample', self.entry('scene_sample'))
        self.assertTrue(any('stills_review record' in e for e in errs),
                        errs)

    def test_sample_with_valid_stills_passes(self):
        e = self.entry('scene_sample',
                       stills_review=self.stills())
        self.assertEqual(self.errors('scene_sample', e), [])

    def test_full_render_after_cutoff_without_stills_blocks(self):
        errs = self.errors('full_render', self.entry('full_render'))
        self.assertTrue(any('stills_review record' in e for e in errs),
                        errs)

    def test_full_render_with_valid_stills_passes(self):
        e = self.entry('full_render', stills_review=self.stills())
        self.assertEqual(self.errors('full_render', e), [])

    def test_pack_hash_mismatch_blocks(self):
        e = self.entry('scene_sample',
                       stills_review=self.stills(pack_sha256='0' * 64))
        errs = self.errors('scene_sample', e)
        self.assertTrue(any('pack_sha256' in e for e in errs), errs)

    def test_pack_ref_unresolvable_blocks(self):
        e = self.entry('scene_sample',
                       stills_review=self.stills(
                           pack_ref='no-such-pack.json'))
        errs = self.errors('scene_sample', e)
        self.assertTrue(any('pack_ref' in e for e in errs), errs)

    def test_routes_without_gemini_web_blocks(self):
        e = self.entry('scene_sample',
                       stills_review=self.stills(routes=['chatgpt-web']))
        errs = self.errors('scene_sample', e)
        self.assertTrue(any('gemini-web' in e for e in errs), errs)

    def test_probe_reading_count_mismatch_blocks(self):
        probe = {'questions': 2,
                 'results': [{'qid': 'Q-G5', 'verdict': 'match'}]}
        e = self.entry('scene_sample',
                       stills_review=self.stills(muted_probe=probe))
        errs = self.errors('scene_sample', e)
        self.assertTrue(any('muted_probe' in e for e in errs), errs)

    def test_probe_mismatch_without_note_blocks(self):
        probe = {'questions': 1,
                 'results': [{'qid': 'Q-G4', 'verdict': 'mismatch'}]}
        e = self.entry('scene_sample',
                       stills_review=self.stills(muted_probe=probe))
        errs = self.errors('scene_sample', e)
        self.assertTrue(any('triage note' in e for e in errs), errs)

    def test_before_cutoff_no_stills_needed(self):
        e = self.entry('scene_sample', day='2026-11-23')
        self.assertEqual(self.errors('scene_sample', e), [])

    def test_record_before_cutoff_with_stills_roundtrips(self):
        # Voluntary early adoption: a 2026-11-23 sample may carry
        # the record; it is stored and verifies clean.
        # Pinned seals: the chain is authored in the
        # pre-rootfix-binding era — see pinned_clock's
        # fixture-repair note.
        with pinned_clock():
            self._record_before_cutoff_with_stills()

    def _record_before_cutoff_with_stills(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       '2026-11-19',
                       checks=self.voice_checks(),
                       attestations=attest('voice'),
                       backfill_register='W-BF')
        import hashlib
        cold = {'file_sha256': hashlib.sha256(
                    b'sample.mp4-bytes').hexdigest(),
                'routes': ['gemini-web'],
                'triage_ref': 'stills-triage.md',
                'triage_sha256': hashlib.sha256(
                    self.TRIAGE_TEXT.encode()).hexdigest()}
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        E.record_stage(self.state, 'scene_sample', 'sample.mp4', 'test',
                       '2026-11-23', attestations=atts,
                       cold_review=cold, stills_review=self.stills(),
                       preflight='preflight-record.json',
                       backfill_register='W-BF')
        self.assertEqual(E.verify_stage(self.state, 'scene_sample'),
                         'scene_sample')


class AuditFixes(EpisodeStateFixture):
    """Audit 2026-11-22 fixes: chain digests, date monotonicity,
    the shared previous-stage validation (item G), the triage
    receipt (item H), waiver path matching, the na ban for
    numeric rules (item M), the rules-vacuous status (item N),
    byte_source, and text-lock evidence binding."""

    def record_through_voice(self, voice_day='2026-11-19'):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                       voice_day,
                       checks=self.voice_checks(),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def test_record_seals_chain_and_sealed_on(self):
        self.record_through_voice()
        record = E.load(self.state)
        topic = record['stages']['topic']
        # First-seal governance (2026-11-24): the seal is a full
        # timestamp. v2.11 Batch 15 (CE-B15-B1, Hark C2): the
        # seal is the REAL clock, never the declared production
        # date — the declared date (2026-11-19, named as a
        # backfill through W-BF) survives only as entry['date'],
        # and the git cross-check polices the claim at verify
        # time.
        from datetime import datetime, timezone
        today = datetime.now(timezone.utc).date().isoformat()
        self.assertTrue(topic['sealed_on'].startswith(today + 'T'),
                        topic['sealed_on'])
        self.assertEqual(topic['date'], '2026-11-19')
        self.assertIsNone(topic['prev_digest'])
        self.assertEqual(record['stages']['comparison']['prev_digest'],
                         E._entry_digest(topic))
        # Tampering with an early entry (re-sealed) breaks the chain.
        record['stages']['topic']['recorded_by'] = 'forged'
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(ValueError, 'breaks the record chain'):
            E.verify_previous(self.state, 'text_lock')

    def forge_stage_date(self, stage, new_date):
        """Hand-edit a sealed entry's date and re-seal the record, so
        only the verify-side date discipline can catch it."""
        record = E.load(self.state)
        record['stages'][stage]['date'] = new_date
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))

    def test_verify_rejects_forged_future_stage_date(self):
        # Round-1 finding 5 closed future dates on the write path;
        # the verify path must refuse them too (audit round 2, 7b).
        self.record_all()
        self.forge_stage_date('comparison', '2999-01-01')
        # The fixture record is identity-less, so the forged
        # line-era date also trips the production-line
        # fail-closed check (Batch B), which surfaces first;
        # either refusal proves the verify path rejects it.
        with self.assertRaisesRegex(
                ValueError, 'in the future|production line'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_rejects_forged_non_monotone_stage_date(self):
        self.record_all()
        self.forge_stage_date('comparison', '2026-11-18')
        with self.assertRaisesRegex(ValueError, 'precedes the previous'):
            E.verify_previous(self.state, 'text_lock')

    def test_record_rejects_backdated_and_future_stage_dates(self):
        self.record_all()
        with self.assertRaisesRegex(ValueError, 'precedes the previous stage'):
            E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                           '2026-11-18', attestations=attest('text_lock'))
        with self.assertRaisesRegex(ValueError, 'in the future'):
            E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                           '2999-01-01', attestations=attest('text_lock'))

    def test_record_rejects_rule_violating_previous_stage(self):
        # Item G: recording used to check only the previous stage's
        # hash; a rule-violating (but hash-intact) previous entry
        # must block the next record exactly as it blocks the gate.
        self.record_through_voice()
        record = E.load(self.state)
        record['stages']['text_lock']['attestations'] = []
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        with self.assertRaisesRegex(ValueError, "previous stage 'text_lock'"):
            E.record_stage(self.state, 'voice', 'voice.mp3', 'test',
                           '2026-11-19',
                           checks={'synthesis_requests': 2,
                                   'repair_requests': 0},
                           attestations=attest('voice'),
                       backfill_register='W-BF')

    def test_waiver_path_must_match_the_record(self):
        # Judged against the REAL register (W1 is E1's own
        # path-scoped row), like its sibling below.
        old = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(
            ROOT / 'docs/exceptions-register.json')
        self.addCleanup(lambda: os.environ.__setitem__(
            E.REGISTER_ENV, old) if old is not None
            else os.environ.pop(E.REGISTER_ENV, None))
        entry = {'artifact': 'narration.md', 'sha256': 'x' * 64,
                 'date': '2026-11-20', 'recorded_by': 'test',
                 'attestations': attest(
                     'text_lock',
                     X2={'status': 'waived', 'waiver': 'W1'})}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {'text_lock': entry}}
        e6 = ROOT / 'docs/ledger/task/e6-wildcat/episode-state.json'
        e1 = ROOT / 'docs/ledger/task/e1-1929/episode-state.json'
        errors = E.stage_rule_errors(record, 'text_lock',
                                     record_path=e6)
        self.assertTrue(any('not this record' in e for e in errors),
                        errors)
        # W1 is E1's own row: on E1's path the waiver stands.
        self.assertEqual(
            E.stage_rule_errors(record, 'text_lock', record_path=e1), [])

    def test_waiver_scoping_survives_the_register_env_override(self):
        # v2.6 (red-team C4): with EPISODE_STATE_EXCEPTIONS_REGISTER
        # set — even pointing at the REAL register — waiver
        # scoping used to vanish entirely: W1 (E1's row, text_lock
        # stage only) validated for any record at any stage.
        # Scoping must be identical with and without the override.
        entry = {'artifact': 'narration.md', 'sha256': 'x' * 64,
                 'date': '2026-11-20', 'recorded_by': 'test',
                 'attestations': attest(
                     'text_lock',
                     X2={'status': 'waived', 'waiver': 'W1'})}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {'text_lock': entry}}
        e1 = ROOT / 'docs/ledger/task/e1-1929/episode-state.json'
        e9 = (ROOT / 'docs/ledger/task/e9-1971-gold-window'
              / 'episode-state.json')
        real_register = ROOT / 'docs/exceptions-register.json'
        old = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(real_register)
        try:
            # (1) e9 citing W1 at text_lock -> BLOCKED (wrong record)
            errors = E.stage_rule_errors(record, 'text_lock',
                                         record_path=e9)
            self.assertTrue(any('not this record' in e
                                for e in errors), errors)
            # (2) W1 claimed at final_package -> BLOCKED (stage
            # scope), judged at the waiver check itself.
            errs = E._waiver_errors(
                'final_package', 'X2', {'waiver': 'W1'},
                {'date': '2026-11-20'}, record_path=e1)
            self.assertTrue(any('scoped to the text_lock stage only'
                                in e for e in errs), errs)
            # (3) the legitimate citation is unchanged: E1's own
            # record, text_lock, W1 stands — override or not.
            self.assertEqual(
                E.stage_rule_errors(record, 'text_lock',
                                    record_path=e1), [])
            # (4) no record path -> the claim fails closed.
            errs = E._waiver_errors(
                'text_lock', 'X2', {'waiver': 'W1'},
                {'date': '2026-11-20'}, record_path=None)
            self.assertTrue(any('fails closed' in e for e in errs),
                            errs)
        finally:
            if old is None:
                os.environ.pop(E.REGISTER_ENV, None)
            else:
                os.environ[E.REGISTER_ENV] = old

    def test_na_forbidden_for_numeric_rules_from_binding_date(self):
        base_entry = {'artifact': 'sample.mp4', 'sha256': 'x' * 64,
                      'recorded_by': 'test',
                      'cold_review': {
                          'file_sha256': 'x' * 64,
                          'routes': ['gemini-web'],
                          'triage_ref': 'cold-review-triage.md'},
                      'attestations': attest(
                          'scene_sample',
                          D12={'status': 'na', 'reason': 'fixture'})}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        entry = dict(base_entry, date='2026-11-23')
        errors = E.stage_rule_errors(record, 'scene_sample', entry)
        self.assertTrue(any('not-applicable' in e for e in errors),
                        errors)
        # The documented old practice (E1/E6, 2026-11-21/22) is
        # grandfathered: the same entry a day earlier is clean.
        entry = dict(base_entry, date='2026-11-22')
        errors = E.stage_rule_errors(record, 'scene_sample', entry)
        self.assertFalse(any('not-applicable' in e for e in errors),
                         errors)

    def test_status_names_legacy_and_release_states(self):
        import hashlib
        record = {'schema': E.SCHEMA, 'episode': 'legacy', 'stages': {
            'topic': {'artifact': 'plan.md',
                      'sha256': hashlib.sha256(
                          b'plan.md-bytes').hexdigest(),
                      'date': '2026-11-19', 'recorded_by': 'test'}}}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        self.assertEqual(E.status(self.state)['topic'],
                         'legacy-recorded')
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       byte_source={'repo': 'mojeroshd/Studio',
                                    'tag': 'test-fixture-01',
                                    'asset': 'lock.json'},
                       backfill_register='W-BF')
        (self.dir / 'lock.json').unlink()
        self.assertEqual(E.status(self.state)['text_lock'],
                         'in-release')
        # In-release defers the INTEGRITY question, not the
        # content checks: the artifact is absent but its
        # byte_source names where the sealed bytes live, and
        # the gate's boundary (R5-#5, post-E8 fix build)
        # verifies those bytes at the publication boundary
        # instead of raising 'missing or has changed' here —
        # the same treatment _all_artifacts_errors gives
        # every stage. Batch 15 migration (CE-B15-B1): the
        # entry is governed, so the narration proof and
        # quotes_plan checks bind, and per verify_stage's own
        # contract they BLOCK as INCOMPLETE when the bytes
        # they must read are absent — never as an integrity
        # failure.
        with self.assertRaisesRegex(ValueError, 'INCOMPLETE'):
            E.verify_stage(self.state, 'text_lock')
        try:
            E.verify_stage(self.state, 'text_lock')
        except ValueError as exc:
            self.assertNotIn('missing or has changed', str(exc))

    def test_absent_artifact_without_byte_source_fails_closed(self):
        # The in-release boundary is not a hole: an absent
        # artifact with NO byte_source still fails verify.
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        (self.dir / 'lock.json').unlink()
        with self.assertRaisesRegex(ValueError, 'missing or '
                                    'has changed'):
            E.verify_stage(self.state, 'text_lock')

    def test_changed_artifact_with_byte_source_still_fails(self):
        # A PRESENT artifact whose bytes changed fails even
        # when a byte_source is recorded — the boundary covers
        # absence, never alteration.
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       byte_source={'repo': 'mojeroshd/Studio',
                                    'tag': 'test-fixture-01',
                                    'asset': 'lock.json'},
                       backfill_register='W-BF')
        (self.dir / 'lock.json').write_bytes(b'tampered-bytes')
        with self.assertRaisesRegex(ValueError, 'missing or '
                                    'has changed'):
            E.verify_stage(self.state, 'text_lock')

    def test_triage_receipt_must_resolve_and_match(self):
        # Pinned seals: the chain is authored in the
        # pre-rootfix-binding era — see pinned_clock's
        # fixture-repair note. (This class also carries
        # the real-clock seal test, so the pin is scoped
        # to this test only.)
        with pinned_clock():
            self._triage_receipt_must_resolve_and_match()

    def _triage_receipt_must_resolve_and_match(self):
        (self.dir / 'cold-review-triage.md').write_text(
            ColdReviewGate.TRIAGE_TEXT, encoding='utf-8')
        self.record_through_voice()
        import hashlib
        good = {'file_sha256': hashlib.sha256(
                    b'sample.mp4-bytes').hexdigest(),
                'routes': ['gemini-web'],
                'triage_ref': 'cold-review-triage.md',
                'triage_sha256': hashlib.sha256(
                    ColdReviewGate.TRIAGE_TEXT.encode()).hexdigest()}
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        E.record_stage(self.state, 'scene_sample', 'sample.mp4',
                       'test', '2026-11-22',
                       attestations=atts,
                       cold_review=good,
                       stills_review=self.stills_kit(),
                       preflight='preflight-record.json',
                       backfill_register='W-BF')
        bad = dict(good, triage_sha256='0' * 64)
        with self.assertRaisesRegex(ValueError, 'triage_sha256'):
            E.record_stage(self.state, 'scene_sample', 'sample.mp4',
                           'test', '2026-11-22',
                           attestations=atts,
                           cold_review=bad,
                           stills_review=self.stills_kit(),
                           preflight='preflight-record.json',
                       backfill_register='W-BF')
        missing = dict(good, triage_ref='no-such-triage.md')
        with self.assertRaisesRegex(ValueError, 'does not resolve'):
            E.record_stage(self.state, 'scene_sample', 'sample.mp4',
                           'test', '2026-11-22',
                           attestations=atts,
                           cold_review=missing,
                           stills_review=self.stills_kit(),
                           preflight='preflight-record.json',
                       backfill_register='W-BF')

    def test_text_lock_evidence_binding(self):
        # Evidence keys are ROLE names (the production shape,
        # per EVIDENCE_ROLE_SCHEMAS); the artifact field names
        # the file. v2.11: the role-keyed shape also exercises
        # the content schemas the filename-keyed shape never
        # reached.
        (self.dir / 'review.md').write_text('review sheet\nPASS\n')
        (self.dir / 'ledger.csv').write_text('claim,status\nC01,SUPPORTED\n')
        self.record_all()
        import hashlib
        files = {role: {'artifact': name,
                        'sha256': hashlib.sha256(
                            (self.dir / name).read_bytes()).hexdigest()}
                 for role, name in (('independent_review', 'review.md'),
                                    ('claim_ledger', 'ledger.csv'))}
        entry = {'artifact': 'lock.json',
                 'sha256': hashlib.sha256(
                     b'lock.json-bytes').hexdigest(),
                 'date': '2026-11-23', 'recorded_by': 'test',
                 'attestations': attest('text_lock'),
                 'evidence': {'files': files,
                              'reviewer': 'Fixture Reviewer'}}
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {'text_lock': entry}}
        self.assertEqual(
            E._evidence_errors(self.dir, 'text_lock', entry), [])
        (self.dir / 'ledger.csv').write_text('claim,status\nC01,WRONG\n')
        errors = E._evidence_errors(self.dir, 'text_lock', entry)
        self.assertTrue(any('evidence' in e for e in errors), errors)
        no_evidence = dict(entry)
        del no_evidence['evidence']
        errors = E._evidence_errors(self.dir, 'text_lock', no_evidence)
        self.assertTrue(any('must bind its evidence' in e
                            for e in errors), errors)
        # v2.11 (Class M1, F-18): a role with no registered
        # content schema is INCOMPLETE, not silently unchecked.
        (self.dir / 'ledger.csv').write_text(
            'claim,status\nC01,SUPPORTED\n')
        mystery = dict(entry)
        mystery['evidence'] = {'files': {
            'unregistered_role': files['claim_ledger']},
            'reviewer': 'Fixture Reviewer'}
        errors = E._evidence_errors(self.dir, 'text_lock', mystery)
        self.assertTrue(any(e.startswith('INCOMPLETE: ')
                            for e in errors), errors)


class DateGovernance(EpisodeStateFixture):
    """Date governance (شورا decision, 2026-11-24; R5-#12/#29):
    applicability keys to the FIRST seal; a declared date more
    than 24 hours earlier than the first seal is refused without
    a register row; re-recording preserves the first seal;
    pre-cutoff entries keep the practice of their date."""

    def governed_entry(self, stage='topic', day='2026-11-25',
                       seal='2026-11-25T09:00:00+00:00', **kw):
        import hashlib
        name = 'plan.md'
        e = {'artifact': name,
             'sha256': hashlib.sha256(
                 (name + '-bytes').encode()).hexdigest(),
             'date': day, 'recorded_by': 'test', 'sealed_on': seal,
             'attestations': attest(stage)}
        e.update(kw)
        return e

    def errors(self, stage, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        # v2.11 Batch 17 migration (B17-2): production callers
        # always pass the record's path (register rows are
        # record-scoped for the backfill check now too).
        return E.stage_rule_errors(record, stage, entry,
                                   base=self.dir,
                                   record_path=self.state)

    def test_rerecord_preserves_first_seal(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-24', attestations=attest('topic'),
                       backfill_register='W-BF')
        first = E.load(self.state)['stages']['topic']['sealed_on']
        self.assertIn('T', first)
        E.record_stage(self.state, 'topic', 'plan.md', 'test',
                       '2026-11-24', attestations=attest('topic'),
                       backfill_register='W-BF')
        self.assertEqual(
            E.load(self.state)['stages']['topic']['sealed_on'], first)

    def test_backfilled_date_refused_for_governed_entry(self):
        e = self.governed_entry(day='2026-11-20')
        errs = self.errors('topic', e)
        self.assertTrue(any('more than 24 hours earlier' in x
                            for x in errs), errs)

    def test_backfill_with_register_row_passes(self):
        register = self.dir / 'exceptions-register.json'
        import json
        # v2.11 Batch 17 migration (B17-2): the row names this
        # record by its true register-relative path.
        record_rel = self.state.resolve().relative_to(
            register.resolve().parents[1]).as_posix()
        register.write_text(json.dumps({'version': 1, 'exceptions': [
            register_row('W-BF', rule='BACKFILL', path=record_rel,
                         expires='2027-02-20')]}), encoding='utf-8')
        old = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(register)
        try:
            e = self.governed_entry(day='2026-11-20',
                                    backfill_register='W-BF')
            self.assertFalse(any('more than 24 hours' in x
                                 for x in self.errors('topic', e)))
            e2 = self.governed_entry(day='2026-11-20',
                                     backfill_register='W-NOPE')
            self.assertTrue(any('does not exist' in x
                                for x in self.errors('topic', e2)))
        finally:
            if old is None:
                os.environ.pop(E.REGISTER_ENV, None)
            else:
                os.environ[E.REGISTER_ENV] = old

    def test_within_24h_of_seal_passes(self):
        e = self.governed_entry(day='2026-11-24')
        self.assertFalse(any('more than 24 hours' in x
                             for x in self.errors('topic', e)))

    def test_pre_cutoff_entry_keeps_declared_date_practice(self):
        # A legacy date-only seal before the cutoff: applicability
        # keys to the declared date, and no backfill refusal —
        # the E1–E8 grandfathering.
        e = self.governed_entry(day='2026-11-20', seal='2026-11-23')
        self.assertFalse(any('more than 24 hours' in x
                             for x in self.errors('topic', e)))
        self.assertEqual(E._applicability_date(e).isoformat(),
                         '2026-11-20')
        self.assertFalse(E._is_governed(e))

    def test_cutoff_day_date_only_seal_is_grandfathered(self):
        # E8's shape: sealed_on is a bare date at the cutoff.
        e = self.governed_entry(day='2026-11-24', seal='2026-11-24')
        self.assertFalse(E._is_governed(e))

    def test_governed_applicability_keys_to_first_seal(self):
        e = self.governed_entry(day='2026-11-25',
                                seal='2026-11-26T09:00:00+00:00',
                                backfill_register='W-BF')
        self.assertEqual(E._applicability_date(e).isoformat(),
                         '2026-11-26')


class NaRestriction(EpisodeStateFixture):
    """The na restriction (شورا decision, 2026-11-24; R5-#6):
    governed entries — na invalid for X1–X6/P1–P7; every other
    na must name an exceptions-register row."""

    def setUp(self):
        super().setUp()
        self.register = self.dir / 'exceptions-register.json'
        self._old_env = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(self.register)
        self.addCleanup(self._restore_env)
        import json
        # v2.11 Batch 17 migration (B17-2): register rows are
        # record-scoped for the 'na' check now too — the rows
        # name this fixture record by its true path.
        record_rel = self.state.resolve().relative_to(
            self.register.resolve().parents[1]).as_posix()
        self.register.write_text(json.dumps({'version': 1, 'exceptions': [
            register_row('W-NA-T', rule='T1', path=record_rel),
            register_row('W-NA-X', rule='X1', path=record_rel)]}),
            encoding='utf-8')

    def _restore_env(self):
        if self._old_env is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_env

    def entry(self, stage, atts, day='2026-11-25',
              seal='2026-11-25T09:00:00+00:00'):
        import hashlib
        name = {'topic': 'plan.md', 'text_lock': 'lock.json',
                'final_package': 'package.zip'}[stage]
        return {'artifact': name,
                'sha256': hashlib.sha256(
                    (name + '-bytes').encode()).hexdigest(),
                'date': day, 'recorded_by': 'test', 'sealed_on': seal,
                'attestations': atts}

    def errors(self, stage, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        # v2.11 Batch 17 migration (B17-2): pass the record's
        # path, as production callers do.
        return E.stage_rule_errors(record, stage, entry,
                                   base=self.dir,
                                   record_path=self.state)

    def test_na_for_x_rule_invalid_even_with_register_row(self):
        e = self.entry('text_lock', attest(
            'text_lock', X1={'status': 'na', 'reason': 'r',
                             'register': 'W-NA-X'}))
        errs = self.errors('text_lock', e)
        self.assertTrue(any("cannot be inapplicable" in x for x in errs),
                        errs)

    def test_na_for_p_rule_invalid(self):
        e = self.entry('final_package', attest(
            'final_package', P3={'status': 'na', 'reason': 'r'}))
        errs = self.errors('final_package', e)
        self.assertTrue(any("cannot be inapplicable" in x for x in errs),
                        errs)

    def test_na_other_rule_without_register_row_blocks(self):
        e = self.entry('topic', attest(
            'topic', T1={'status': 'na', 'reason': 'r'}))
        errs = self.errors('topic', e)
        self.assertTrue(any('without naming an exceptions register row'
                            in x for x in errs), errs)

    def test_na_other_rule_with_register_row_passes(self):
        e = self.entry('topic', attest(
            'topic', T1={'status': 'na', 'reason': 'r',
                         'register': 'W-NA-T'}))
        self.assertEqual(self.errors('topic', e), [])

    def test_na_register_row_for_wrong_rule_blocks(self):
        e = self.entry('topic', attest(
            'topic', T1={'status': 'na', 'reason': 'r',
                         'register': 'W-NA-X'}))
        errs = self.errors('topic', e)
        self.assertTrue(any('covers rule X1, not T1' in x for x in errs),
                        errs)

    def test_pre_cutoff_na_with_bare_reason_still_passes(self):
        e = self.entry('text_lock', attest(
            'text_lock', X1={'status': 'na', 'reason': 'r'}),
            day='2026-11-23', seal='2026-11-23')
        self.assertFalse(any('inapplicable' in x or 'register row' in x
                             for x in self.errors('text_lock', e)))


class D6Machine(EpisodeStateFixture):
    """D6 machine rule (شورا decision, 2026-11-24; R5-#8):
    governed scene_sample entries read the hold verdict from
    the bound preflight record's window_gates.text_hold;
    grandfathered entries keep the D6 attestation."""

    def setUp(self):
        super().setUp()
        (self.dir / 'stills-triage.md').write_text(
            StillsReviewGate.TRIAGE_TEXT, encoding='utf-8')
        (self.dir / 'stills-pack.json').write_text(
            StillsReviewGate.PACK_TEXT, encoding='utf-8')

    def write_preflight(self, gates_marker='pass'):
        import hashlib, json
        if gates_marker == 'pass':
            # v2.7 (C-RT04 + Group H): a passing record must be
            # verifiable — declared inputs present in the
            # packet by hash, the full required-gate manifest,
            # and an intact self-hash. A hand-written record
            # with only the right shape is refused by design.
            sl = json.dumps({'shots': []}).encode()
            mf = json.dumps({'shots': []}).encode()
            (self.dir / 'shotlist.json').write_bytes(sl)
            (self.dir / 'manifest.json').write_bytes(mf)
            section = {'status': 'pass', 'violations': []}
            data = {
                # Batch 15 migration (CE-B15-B2), hardened by
                # Batch 16: a governed entry's bound record
                # must prove an era in one direction or the
                # other. This record models the pre-receipt
                # writer (E9's shape): since Batch 16 the
                # positive pre-receipt evidence is the FULL
                # v2.2 characteristic shape (every key of
                # _V22_CHARACTERISTIC_KEYS, correctly typed)
                # at a version below the receipt floor — a
                # bare stamp no longer proves anything — and
                # the stored window-gate verdicts are read
                # exactly as the binding-level path reads
                # them. asset_mix rides along because the
                # errors() path also runs the D15 check.
                'version': '2.2',
                'tool': 'still_preflight.py',
                'created': '2026-11-25T00:00:00+00:00',
                'fps': 30,
                'pack_dir': 'stills-pack',
                'stills_dir': 'stills',
                'shotlist_sha256':
                    hashlib.sha256(sl).hexdigest(),
                'manifest_sha256':
                    hashlib.sha256(mf).hexdigest(),
                'pool_sha256': '0' * 64,
                'adjudications_sha256': '0' * 64,
                'asr_words_sha256': '0' * 64,
                'cues_sha256': '0' * 64,
                'pack_sha256': '0' * 64,
                'probes': [], 'stills': {},
                'layers': {name: dict(section) for name in (
                    'geometry', 'layout', 'stills_pack',
                    'validator', 'window_gates', 'word_sync')},
                'asset_mix': {'text_flat_pct': 0.0},
                'window_gates': {
                    'text_hold': {'status': 'pass',
                                  'min_margin_s': 0.42,
                                  'violations': []},
                    'plate_lead': dict(section),
                    'first_reveal': dict(section),
                    'count_window': dict(section),
                    'band_draw': dict(section)}}
            body = {k: v for k, v in data.items()
                    if k != 'record_sha256'}
            canon = (json.dumps(body, sort_keys=True,
                                ensure_ascii=False, indent=2,
                                allow_nan=False) + '\n').encode()
            data['record_sha256'] = hashlib.sha256(
                canon).hexdigest()
        elif gates_marker == 'fail':
            data = {'window_gates': {'text_hold': {
                'status': 'fail', 'min_margin_s': -0.3,
                'violations': ['E9_01 hold 0.9s < 1.2s']}}}
        else:
            data = {'tool': 'still_preflight.py'}
        text = json.dumps(data)
        (self.dir / 'preflight-record.json').write_text(
            text, encoding='utf-8')
        return {'artifact': 'preflight-record.json',
                'sha256': hashlib.sha256(text.encode()).hexdigest()}

    def entry(self, day='2026-11-25', seal='2026-11-25T09:00:00+00:00',
              with_d6_line=False, **kw):
        import hashlib
        atts = [a for a in attest('scene_sample') if a['rule'] != 'D6']
        if with_d6_line:
            atts.insert(5, {'rule': 'D6', 'status': 'done'})
        e = {'artifact': 'sample.mp4',
             'sha256': hashlib.sha256(b'sample.mp4-bytes').hexdigest(),
             'date': day, 'recorded_by': 'test', 'sealed_on': seal,
             'attestations': atts,
             'cold_review': {
                 'file_sha256': hashlib.sha256(
                     b'sample.mp4-bytes').hexdigest(),
                 'routes': ['gemini-web'],
                 'triage_ref': 'stills-triage.md',
                 'triage_sha256': hashlib.sha256(
                     StillsReviewGate.TRIAGE_TEXT.encode()).hexdigest()},
             'stills_review': {
                 'pack_ref': 'stills-pack.json',
                 'pack_sha256': hashlib.sha256(
                     StillsReviewGate.PACK_TEXT.encode()).hexdigest(),
                 'routes': ['gemini-web'],
                 'triage_ref': 'stills-triage.md',
                 'triage_sha256': hashlib.sha256(
                     StillsReviewGate.TRIAGE_TEXT.encode()).hexdigest(),
                 'muted_probe': {
                     'questions': 2,
                     'results': [
                         {'qid': 'Q-G5', 'verdict': 'match'},
                         {'qid': 'Q-G4', 'verdict': 'mismatch',
                          'note': 'triage note'}]}}}
        e.update(kw)
        return e

    def errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'scene_sample', entry,
                                   base=self.dir)

    def test_governed_without_preflight_binding_blocked(self):
        errs = self.errors(self.entry())
        self.assertTrue(any('D6 is BLOCKED' in x for x in errs), errs)

    def test_governed_preflight_without_window_gates_blocked(self):
        e = self.entry(preflight=self.write_preflight('none'))
        errs = self.errors(e)
        self.assertTrue(any('no window_gates.text_hold' in x
                            for x in errs), errs)

    def test_governed_preflight_pass_passes(self):
        e = self.entry(preflight=self.write_preflight('pass'))
        self.assertFalse(any('D6' in x for x in self.errors(e)),
                         self.errors(e))

    def test_governed_preflight_fail_blocks(self):
        e = self.entry(preflight=self.write_preflight('fail'))
        errs = self.errors(e)
        self.assertTrue(any('text_hold gate reports fail' in x
                            for x in errs), errs)

    def test_governed_d6_attestation_line_rejected(self):
        e = self.entry(preflight=self.write_preflight('pass'),
                       with_d6_line=True)
        errs = self.errors(e)
        self.assertTrue(any('attestation D6 is not accepted' in x
                            for x in errs), errs)

    def test_preflight_hash_mismatch_blocks(self):
        binding = self.write_preflight('pass')
        binding['sha256'] = '0' * 64
        errs = self.errors(self.entry(preflight=binding))
        self.assertTrue(any('changed since it was bound' in x
                            for x in errs), errs)

    def test_grandfathered_entry_keeps_d6_attestation(self):
        e = self.entry(day='2026-11-23', seal='2026-11-23',
                       with_d6_line=True)
        self.assertFalse(any('D6' in x for x in self.errors(e)),
                         self.errors(e))

    def test_pre_checklist_entry_needs_no_d6_line(self):
        # Dated 2026-11-19 — before the stage-rules checklist
        # itself was adopted (2026-11-20): the D6 attestation
        # does not bind (RULE_EFFECTIVE_DATES), the shape the
        # youtube-upload suite's fixtures record.
        e = self.entry(day='2026-11-19', seal='2026-11-19')
        self.assertFalse(any('D6' in x for x in self.errors(e)),
                         self.errors(e))


class D15Machine(EpisodeStateFixture):
    """D15 machine rule (owner ruling, 2026-11-24; W2): governed
    scene_sample entries read text_flat_pct from the bound
    preflight record's asset_mix; over 40% fails unless a valid
    exceptions-register row waives D15; grandfathered entries
    are untouched by the rule."""

    def setUp(self):
        super().setUp()
        (self.dir / 'stills-triage.md').write_text(
            StillsReviewGate.TRIAGE_TEXT, encoding='utf-8')
        (self.dir / 'stills-pack.json').write_text(
            StillsReviewGate.PACK_TEXT, encoding='utf-8')
        self.register = self.dir / 'exceptions-register.json'
        self._old_env = os.environ.get(E.REGISTER_ENV)
        os.environ[E.REGISTER_ENV] = str(self.register)
        self.addCleanup(self._restore_env)
        # v2.6 (red-team C4): waiver scoping no longer skips
        # fixture registers or pathless checks, so the fixture
        # rows name the fixture record by its true
        # register-relative path and errors() passes the record
        # path, exactly as the production verify flow does.
        self.record_rel = self.state.resolve().relative_to(
            self.register.resolve().parents[1]).as_posix()
        self.write_register([register_row('W-OTHER')])

    def _restore_env(self):
        if self._old_env is None:
            os.environ.pop(E.REGISTER_ENV, None)
        else:
            os.environ[E.REGISTER_ENV] = self._old_env

    def write_register(self, rows):
        import json
        rows = [dict(r, path=self.record_rel) for r in rows]
        self.register.write_text(
            json.dumps({'version': 1, 'exceptions': rows}),
            encoding='utf-8')

    def write_preflight(self, flat='pass'):
        import hashlib, json
        data = {'window_gates': {'text_hold': {
            'status': 'PASS', 'min_margin_s': 0.42,
            'violations': []}}}
        if flat == 'pass':
            flat = 12.5
        if flat != 'none':
            # v2.9 (item 12): D15 re-derives the mix from the
            # bound shotlist + pool, so the fixture binds REAL
            # inputs whose derived text_flat_pct is exactly the
            # stored one: a document page under a non-DocPage
            # template (TEXT_PAGES_FLAT) for `flat` seconds
            # against a graphics-only statement for the rest.
            pct = float(flat)
            sl = json.dumps({'shots': [
                {'shot_id': 'F1', 'template': 'PhotoCard',
                 'asset_id': 'doc1', 'duration_s': pct},
                {'shot_id': 'G1', 'template': 'KineticStatement',
                 'duration_s': 100.0 - pct}]}).encode()
            pool = json.dumps({'assets': {'doc1': {
                'file': 'doc.jpg',
                'content_class': 'document'}}}).encode()
            (self.dir / 'shotlist.json').write_bytes(sl)
            (self.dir / 'pool.json').write_bytes(pool)
            data['shotlist_sha256'] = hashlib.sha256(
                sl).hexdigest()
            data['pool_sha256'] = hashlib.sha256(
                pool).hexdigest()
            data['asset_mix'] = {'text_flat_pct': pct,
                                 'text_subject_pct': 0.0,
                                 'total_seconds': 100.0}
        text = json.dumps(data)
        (self.dir / 'preflight-record.json').write_text(
            text, encoding='utf-8')
        return {'artifact': 'preflight-record.json',
                'sha256': hashlib.sha256(text.encode()).hexdigest()}

    def entry(self, day='2026-11-25',
              seal='2026-11-25T09:00:00+00:00', **kw):
        import hashlib
        atts = [a for a in attest('scene_sample') if a['rule'] != 'D6']
        if day < '2026-11-24':
            atts.insert(5, {'rule': 'D6', 'status': 'done'})
        e = {'artifact': 'sample.mp4',
             'sha256': hashlib.sha256(b'sample.mp4-bytes').hexdigest(),
             'date': day, 'recorded_by': 'test', 'sealed_on': seal,
             'attestations': atts,
             'cold_review': {
                 'file_sha256': hashlib.sha256(
                     b'sample.mp4-bytes').hexdigest(),
                 'routes': ['gemini-web'],
                 'triage_ref': 'stills-triage.md',
                 'triage_sha256': hashlib.sha256(
                     StillsReviewGate.TRIAGE_TEXT.encode()).hexdigest()},
             'stills_review': {
                 'pack_ref': 'stills-pack.json',
                 'pack_sha256': hashlib.sha256(
                     StillsReviewGate.PACK_TEXT.encode()).hexdigest(),
                 'routes': ['gemini-web'],
                 'triage_ref': 'stills-triage.md',
                 'triage_sha256': hashlib.sha256(
                     StillsReviewGate.TRIAGE_TEXT.encode()).hexdigest(),
                 'muted_probe': {
                     'questions': 2,
                     'results': [
                         {'qid': 'Q-G5', 'verdict': 'match'},
                         {'qid': 'Q-G4', 'verdict': 'mismatch',
                          'note': 'triage note'}]}}}
        e.update(kw)
        return e

    def errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'scene_sample', entry,
                                   base=self.dir,
                                   record_path=self.state)

    def test_governed_flat_41_without_waiver_fails(self):
        e = self.entry(preflight=self.write_preflight(41.0))
        errs = self.errors(e)
        self.assertTrue(any('D15:' in x and '41%' in x
                            for x in errs), errs)

    def test_governed_flat_41_with_valid_register_row_passes(self):
        self.write_register([
            register_row('W-D15', rule='D15',
                         path='fixture scene_sample record')])
        e = self.entry(preflight=self.write_preflight(41.0))
        self.assertFalse(any('D15' in x for x in self.errors(e)),
                         self.errors(e))

    def test_governed_flat_41_with_named_waiver_passes(self):
        self.write_register([
            register_row('W-D15', rule='D15',
                         path='fixture scene_sample record')])
        e = self.entry(preflight=self.write_preflight(41.0),
                       d15_waiver='W-D15')
        self.assertFalse(any('D15' in x for x in self.errors(e)),
                         self.errors(e))

    def test_governed_flat_41_with_expired_row_fails(self):
        self.write_register([
            register_row('W-D15OLD', rule='D15',
                         path='fixture scene_sample record',
                         expires='2026-11-01')])
        e = self.entry(preflight=self.write_preflight(41.0),
                       d15_waiver='W-D15OLD')
        errs = self.errors(e)
        self.assertTrue(any('D15:' in x for x in errs), errs)

    def test_governed_flat_39_passes(self):
        e = self.entry(preflight=self.write_preflight(39.0))
        self.assertFalse(any('D15' in x for x in self.errors(e)),
                         self.errors(e))

    def test_governed_without_preflight_binding_blocked(self):
        errs = self.errors(self.entry())
        self.assertTrue(any('D15 is BLOCKED' in x for x in errs),
                        errs)

    def test_governed_preflight_without_asset_mix_blocked(self):
        e = self.entry(preflight=self.write_preflight('none'))
        errs = self.errors(e)
        self.assertTrue(any('D15 is BLOCKED' in x
                            and 'asset_mix' in x for x in errs), errs)

    def test_pre_cutoff_flat_90_grandfathered(self):
        e = self.entry(day='2026-11-23', seal='2026-11-23',
                       preflight=self.write_preflight(90.0))
        self.assertFalse(any('D15' in x for x in self.errors(e)),
                         self.errors(e))

    def test_e8_real_mix_fails_unwaivered_passes_waivered(self):
        # The regression pair on E8's REAL mix: computed from
        # the sealed packet shotlist+pool by tools/asset_mix.py
        # and carried by a GOVERNED synthetic entry (E8's own
        # sealed record is grandfathered and is not modified).
        import importlib.util, json
        spec = importlib.util.spec_from_file_location(
            'asset_mix', ROOT / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
            / 'asset_mix.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        packet = ROOT / 'docs/ledger/task/e8-panic-1792'
        mix = mod.compute_mix(
            json.loads((packet / 'shotlist.json').read_text()),
            json.loads((packet / 'pool.json').read_text()))['asset_mix']
        self.assertTrue(61.7 <= mix['text_flat_pct'] <= 67.7,
                        mix['text_flat_pct'])
        import hashlib
        # v2.9 (item 12): the record must bind the inputs the
        # mix is re-derived from — copy E8's real shotlist +
        # pool into the fixture packet and name their hashes.
        sl_b = (packet / 'shotlist.json').read_bytes()
        pool_b = (packet / 'pool.json').read_bytes()
        (self.dir / 'shotlist.json').write_bytes(sl_b)
        (self.dir / 'pool.json').write_bytes(pool_b)
        data = {'window_gates': {'text_hold': {
                    'status': 'PASS', 'min_margin_s': 0.42,
                    'violations': []}},
                'shotlist_sha256': hashlib.sha256(
                    sl_b).hexdigest(),
                'pool_sha256': hashlib.sha256(
                    pool_b).hexdigest(),
                'asset_mix': mix}
        text = json.dumps(data)
        (self.dir / 'preflight-record.json').write_text(
            text, encoding='utf-8')
        binding = {'artifact': 'preflight-record.json',
                   'sha256': hashlib.sha256(
                       text.encode()).hexdigest()}
        errs = self.errors(self.entry(preflight=binding))
        self.assertTrue(any('D15:' in x for x in errs), errs)
        self.write_register([
            register_row('W-D15', rule='D15',
                         path='fixture scene_sample record')])
        self.assertFalse(
            any('D15' in x
                for x in self.errors(self.entry(preflight=binding))),
            self.errors(self.entry(preflight=binding)))


class X5Repair(EpisodeStateFixture):
    """X5 repair (R5-#7/#28): real quotation parsing and a
    case-insensitive corpus. The E8 false positives were
    narration prose captured between short quoted terms.

    v2.11 (Class C, CE-7C-3/4): X5 no longer discovers
    quotations by pairing punctuation — the quotations of
    a text lock are the passages its quotes_plan declares.
    The two fixtures below were re-shaped to declare their
    quotation in a bound plan; their assertions (a
    fabricated declared quotation fails, a real one in a
    lowercase-named corpus passes) are unchanged."""

    def packet(self, narration, corpus_files):
        (self.dir / 'narration.md').write_text(narration,
                                              encoding='utf-8')
        for name, text in corpus_files.items():
            (self.dir / name).write_text(text, encoding='utf-8')
        return {'artifact': 'narration.md'}

    def declared(self, plan_texts):
        import json as _json
        (self.dir / 'quotes-plan.json').write_text(
            _json.dumps([{'text': t, 'source': 'fixture'}
                         for t in plan_texts]),
            encoding='utf-8')
        return {'artifact': 'narration.md', 'date': '2026-11-27',
                'evidence': {'reviewer': 'test', 'files': {
                    'quotes_plan': {
                        'artifact': 'quotes-plan.json',
                        'sha256': 'x'}}}}

    def test_prose_between_quoted_terms_is_not_a_quotation(self):
        entry = self.packet(
            'The workhorse issue was the "sixes": bonds paying six '
            'percent interest. Beside them sat the "threes," at '
            'three percent, and the "deferreds," which would not '
            'pay interest until 1801.\n',
            {'source-map.md': 'no quotations here\n'})
        self.assertEqual(E._quote_errors(self.dir, entry), [])

    def test_fabricated_quotation_still_fails(self):
        self.packet(
            'He wrote: "this sentence was never written by anyone '
            'in the sources" and moved on.\n',
            {'source-map.md': 'unrelated source text\n'})
        entry = self.declared(
            ['this sentence was never written by anyone '
             'in the sources'])
        errs = E._quote_errors(self.dir, entry)
        self.assertEqual(len(errs), 1)
        self.assertIn('never written by anyone', errs[0])

    def test_real_quotation_in_lowercase_named_corpus_passes(self):
        # The corpus file is the research brief under its
        # real lowercase name (R5-#7/#28: the case-sensitive
        # glob used to drop it silently).
        quote = 'I am now secure from my enemies and I defy the world'
        self.packet(
            'He wrote: "' + quote + '". The next day came.\n',
            {'research-brief.md': 'He wrote: "' + quote + '"\n'})
        entry = self.declared([quote])
        self.assertEqual(E._quote_errors(self.dir, entry), [])

    def test_quotation_only_in_claim_ledger_fails(self):
        # v2.11 Batch 15 (CE-B15-B5): X5's corpus excludes
        # the claim ledger — the author's own claim is not
        # a source. A quote whose ONLY corpus occurrence
        # is the ledger is unverified and fails.
        quote = 'I am now secure from my enemies and I defy the world'
        self.packet(
            'He wrote: "' + quote + '". The next day came.\n',
            {'claim-ledger.csv': 'id,text\nC1,"' + quote + '"\n',
             'research-brief.md': 'brief\n'})
        entry = self.declared([quote])
        errs = E._quote_errors(self.dir, entry)
        self.assertEqual(len(errs), 1)
        self.assertIn('not found verbatim', errs[0])

    def test_e8_sealed_text_lock_x5_is_clean(self):
        # Proof obligation of the repair: E8's sealed record
        # (read-only) must come back with the known false errors
        # gone.
        state = (ROOT / 'docs/ledger/task/e8-panic-1792'
                 / 'episode-state.json')
        record = E.load(state)
        self.assertEqual(
            E._quote_errors(state.parent,
                            record['stages']['text_lock']), [])
        self.assertEqual(E.verify_stage(state, 'text_lock'),
                         'text_lock')


class A4ProofWiring(EpisodeStateFixture):
    """Item 17 (v2.9; audit-3 #12): the A4 proof runs in the
    seal path for text_lock entries dated on/after
    PROOF_FROM; earlier entries verify exactly as before."""

    def packet(self, narration, date='2026-11-27', allow=None):
        import json as _json
        (self.dir / 'narration.md').write_text(narration,
                                              encoding='utf-8')
        entry = {'artifact': 'narration.md', 'date': date}
        if allow is not None:
            (self.dir / 'allow.json').write_text(
                _json.dumps(allow), encoding='utf-8')
            entry['evidence'] = {'reviewer': 'test', 'files': {
                'proof_allowlist': {'artifact': 'allow.json',
                                    'sha256': 'x'}}}
        return entry

    def test_typo_fails_a_current_text_lock(self):
        entry = self.packet('The bank recieved the gold.\n')
        errs = E._proof_errors(self.dir, entry)
        self.assertTrue(any('recieved' in e for e in errs), errs)

    def test_clean_narration_passes(self):
        entry = self.packet('The bank received the gold.\n')
        self.assertEqual(E._proof_errors(self.dir, entry), [])

    def test_allowlist_carries_proper_nouns(self):
        entry = self.packet('Duer held the gold.\n',
                            allow=['duer'])
        self.assertEqual(E._proof_errors(self.dir, entry), [])

    def test_pre_cutoff_entry_is_not_retro_proofed(self):
        # v2.11 (Class DATE, CE-B2-2): PROOF_FROM derives from
        # the v2.9 release date, 2026-11-25 — a pre-release
        # entry is now 2026-11-24 (the fixture previously used
        # the release day itself, which the hand-typed
        # '2026-11-26' cutoff had left unbound).
        entry = self.packet('The bank recieved the gold.\n',
                            date='2026-11-24')
        self.assertEqual(E._proof_errors(self.dir, entry), [])

    def _record_with_allowlist(self, allowlist_text):
        """A governed text_lock recording whose evidence binds
        a proof_allowlist file with the given content."""
        self.record_all()
        (self.dir / 'proof-allowlist.txt').write_text(
            allowlist_text, encoding='utf-8')
        ev = self.evidence_kit()
        ev['proof_allowlist'] = 'proof-allowlist.txt'
        return E.record_stage(self.state, 'text_lock',
                              'lock.json', 'test', '2026-11-19',
                              attestations=attest('text_lock'),
                              evidence=ev,
                              backfill_register='W-BF')

    def test_bound_allowlist_records_clean(self):
        # Post-freeze repair, 2026-11-29 (E11, the first v2.11
        # text lock): _proof_errors reads the allowlist from
        # the evidence role 'proof_allowlist', but the role had
        # no EVIDENCE_ROLE_SCHEMAS entry, so F-18 marked every
        # governed lock that bound it INCOMPLETE while omitting
        # it failed the A4 proof — the seal path was
        # unsatisfiable. Registered as 'word-list', an honest
        # word list now records and verifies clean.
        self._record_with_allowlist("syndicate's\n"
                                    'participations\n')
        E.verify_stage(self.state, 'text_lock')

    def test_prose_allowlist_fails_content_check(self):
        # The registered schema has teeth: a prose file bound
        # under the allowlist role fails its content check
        # (R5-#14), it does not merely record INCOMPLETE.
        with self.assertRaises(Exception) as ctx:
            self._record_with_allowlist(
                'this is a prose file, not a word list\n')
        self.assertIn('word list', str(ctx.exception))


class QuotePlanWiring(EpisodeStateFixture):
    """v2.10 (lab F-QUOTE-1): X7 + its mechanical half. A
    planned QuoteCard whose text is not a contiguous passage
    of the locked narration fails at TEXT LOCK — the lab's
    designed quotes failed A3 only at scene stage, after
    text_lock and voice were already sealed."""

    NARRATION = ('The committee wrote the sentence into the '
                 'report. Not one American bank failed that '
                 'year. The window stayed shut.\\n')

    def packet(self, plan, date='2026-11-27', raw=None,
               narration=None):
        import json as _json
        (self.dir / 'narration.md').write_text(
            self.NARRATION if narration is None else narration,
            encoding='utf-8')
        (self.dir / 'quotes-plan.json').write_text(
            raw if raw is not None else _json.dumps(plan),
            encoding='utf-8')
        return {'artifact': 'narration.md', 'date': date,
                'evidence': {'reviewer': 'test', 'files': {
                    'quotes_plan': {
                        'artifact': 'quotes-plan.json',
                        'sha256': 'x'}}}}

    def test_passage_quote_passes(self):
        entry = self.packet([{
            'text': 'Not one American bank failed that year.',
            'source': 'committee report'}])
        self.assertEqual(E._quote_plan_errors(self.dir, entry),
                         [])

    def test_quote_the_narration_never_speaks_fails_here(self):
        entry = self.packet([{
            'text': 'The Treasury will reopen the window '
                    'on Monday.',
            'source': 'committee report'}])
        errs = E._quote_plan_errors(self.dir, entry)
        self.assertTrue(
            any('not a contiguous passage' in e for e in errs),
            errs)

    def test_negation_dropping_quote_fails(self):
        entry = self.packet([{
            'text': 'one American bank failed',
            'source': 'committee report'}])
        errs = E._quote_plan_errors(self.dir, entry)
        self.assertTrue(
            any('negation' in e for e in errs), errs)

    def test_other_clause_negation_passes(self):
        # v2.12 (X7-A3 narrowing): the E10 shape — the
        # negation belongs to the main clause, the planned
        # quote sits in a subordinate reason phrase the
        # comma closes, so the negation does not govern the
        # quote (adjudicated a checker false positive in the
        # 2026-12-02 verification round, DECISIONS).
        narration = ('The Treasury said that, because of '
                     '"administrative problems," it could not '
                     'meet the call within twenty-four hours. '
                     'The window stayed shut.\n')
        entry = self.packet([{
            'text': 'administrative problems',
            'source': 'committee report'}],
            narration=narration)
        self.assertEqual(E._quote_plan_errors(self.dir, entry),
                         [])

    def test_malformed_plan_fails_closed(self):
        entry = self.packet(None, raw='{"not": "a list"}')
        errs = E._quote_plan_errors(self.dir, entry)
        self.assertTrue(any('malformed' in e for e in errs),
                        errs)

    def test_unreadable_plan_fails_closed(self):
        entry = self.packet(None, raw='not json')
        errs = E._quote_plan_errors(self.dir, entry)
        self.assertTrue(any('cannot be read' in e
                            for e in errs), errs)

    def test_no_plan_bound_is_incomplete(self):
        # v2.11 (Class M1, F-28): inside the governed era, no
        # bound plan means the machine half of X7 did not run
        # — INCOMPLETE, not the v2.10 silent no-error.
        entry = {'artifact': 'narration.md',
                 'date': '2026-11-27'}
        (self.dir / 'narration.md').write_text(self.NARRATION,
                                              encoding='utf-8')
        errs = E._quote_plan_errors(self.dir, entry)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(errs[0].startswith('INCOMPLETE: '),
                        errs)

    def test_pre_cutoff_entry_is_not_retro_checked(self):
        # v2.11 (Class DATE, CE-B2-2): the quote-plan era keys
        # to the same derived PROOF_FROM (2026-11-25), so the
        # pre-era fixture date moves to 2026-11-24.
        entry = self.packet([{
            'text': 'The Treasury will reopen the window '
                    'on Monday.',
            'source': 'committee report'}],
            date='2026-11-24')
        self.assertEqual(E._quote_plan_errors(self.dir, entry),
                         [])

    def _entry(self, atts, date):
        return {'artifact': 'lock.json', 'sha256': 'x' * 64,
                'date': date, 'attestations': atts,
                'recorded_by': 'test'}

    def test_x7_binds_from_its_adoption_date(self):
        # Unit level (stage_rule_errors on a synthetic entry):
        # record_stage rightly refuses future dates, and X7's
        # adoption is one — the X6 pattern, judged on the
        # entry's own date. v2.11 (Class DATE, CE-B2-2): the
        # adoption date DERIVES from the v2.10 release date,
        # 2026-11-25 (the hand-typed '2026-11-26' left the
        # release day unbound), so the boundary pair is now
        # 2026-11-24 (unbound) / 2026-11-25 (bound).
        self.record_all()
        record = E.load(self.state)
        att = [i for i in attest('text_lock')
               if i['rule'] != 'X7']
        errs = E.stage_rule_errors(
            record, 'text_lock', self._entry(att, '2026-11-24'),
            base=self.dir)
        self.assertFalse(
            any('must cover exactly' in e for e in errs), errs)
        errs = E.stage_rule_errors(
            record, 'text_lock', self._entry(att, '2026-11-25'),
            base=self.dir)
        self.assertTrue(
            any('must cover exactly' in e and 'X7' in e
                for e in errs), errs)

    def test_x7_na_is_never_valid(self):
        self.record_all()
        record = E.load(self.state)
        att = attest('text_lock', X7={'status': 'na',
                                      'reason': 'no quotes'})
        errs = E.stage_rule_errors(
            record, 'text_lock', self._entry(att, '2026-11-26'),
            base=self.dir)
        self.assertTrue(
            any('X7' in e and "'na'" in e for e in errs), errs)


class TtsJournalBinding(EpisodeStateFixture):
    """V1 evidence binding (R3-(c)/R4-G/R5-#1+#2): a governed
    voice entry's counts stand on the TTS journal's contents."""

    JOURNAL = (
        '{"ts": "2026-11-25T09:00:00Z", "part": 1, "take": "main", '
        '"status": "OK", "sha256": "a"}\n'
        '{"ts": "2026-11-25T09:01:00Z", "part": 2, "take": "main", '
        '"status": "OK", "sha256": "b"}\n'
        '{"ts": "2026-11-25T09:02:00Z", "part": 2, "take": "main", '
        '"status": "DEFECTIVE-DISCARDED", "defect": "misread"}\n'
        '{"ts": "2026-11-25T09:03:00Z", "part": 2, "take": "r1", '
        '"status": "OK", "sha256": "c"}\n'
        '{"ts": "2026-11-25T09:04:00Z", "part": 2, "take": "r1", '
        '"status": "ACCEPTED", "adjudication": "fixed"}\n')

    def setUp(self):
        super().setUp()
        (self.dir / 'tts-journal.jsonl').write_text(
            self.JOURNAL, encoding='utf-8')

    def entry(self, mains=2, repairs=1, journal=True, sha=None):
        import hashlib
        checks = {'synthesis_requests': mains,
                  'repair_requests': repairs,
                  'repair_log': 'voice.md'}
        if journal:
            checks['tts_journal'] = {
                'artifact': 'tts-journal.jsonl',
                'sha256': sha or hashlib.sha256(
                    self.JOURNAL.encode()).hexdigest()}
        return {'artifact': 'voice.mp3',
                'sha256': hashlib.sha256(
                    b'voice.mp3-bytes').hexdigest(),
                'date': '2026-11-25', 'recorded_by': 'test',
                'sealed_on': '2026-11-25T09:30:00+00:00',
                'checks': checks,
                'attestations': attest('voice')}

    def errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'voice', entry,
                                   base=self.dir)

    def test_matching_journal_passes(self):
        self.assertEqual(self.errors(self.entry()), [])

    def test_missing_journal_binding_blocks(self):
        errs = self.errors(self.entry(journal=False))
        self.assertTrue(any('tts_journal' in x for x in errs), errs)

    def test_recorded_zero_repairs_but_journal_shows_one_blocks(self):
        errs = self.errors(self.entry(repairs=0))
        self.assertTrue(any('repair' in x and 'journal shows 1' in x
                            for x in errs), errs)

    def test_incomplete_journal_blocks(self):
        # Claims 3 mains; the journal covers only parts 1-2.
        errs = self.errors(self.entry(mains=3))
        self.assertTrue(any('must cover every synthesized piece' in x
                            for x in errs), errs)

    def test_journal_hash_mismatch_blocks(self):
        errs = self.errors(self.entry(sha='0' * 64))
        self.assertTrue(any('changed since it was bound' in x
                            for x in errs), errs)

    def test_pre_cutoff_voice_needs_no_journal(self):
        e = self.entry(journal=False)
        e['date'] = '2026-11-23'
        e['sealed_on'] = '2026-11-23'
        self.assertFalse(any('tts_journal' in x
                             for x in self.errors(e)))

    # v2.12 item 6 (Decision 2): row-level counting and the
    # closed take vocabulary.

    def custom_errors(self, journal_text, mains=1, repairs=0):
        import hashlib
        (self.dir / 'tts-journal.jsonl').write_text(
            journal_text, encoding='utf-8')
        entry = self.entry(
            mains=mains, repairs=repairs,
            sha=hashlib.sha256(
                journal_text.encode()).hexdigest())
        return self.errors(entry)

    @staticmethod
    def row(part, take, status):
        return json.dumps({'part': part, 'take': take,
                           'status': status}) + '\n'

    def test_unknown_take_value_blocks(self):
        errs = self.custom_errors(
            self.row(1, 'main', 'OK') + self.row(1, 'mani', 'OK'),
            repairs=1)
        self.assertTrue(any('closed take vocabulary' in x
                            for x in errs), errs)

    def test_alias_takes_are_not_repairs(self):
        journal = (self.row(1, 'main', 'OK')
                   + self.row(1, 'alias1', 'OK')
                   + self.row(1, 'alias2', 'OK'))
        self.assertEqual(self.custom_errors(journal, repairs=0),
                         [])
        errs = self.custom_errors(journal, repairs=1)
        self.assertTrue(any('journal shows 0' in x for x in errs),
                        errs)

    def test_repair_spellings_count_as_repairs(self):
        journal = (self.row(1, 'main', 'OK')
                   + self.row(1, 'repair1', 'OK'))
        self.assertEqual(self.custom_errors(journal, repairs=1),
                         [])

    def test_second_main_dispatch_blocks(self):
        journal = (self.row(1, 'main', 'DISPATCH')
                   + self.row(1, 'main', 'DISPATCH')
                   + self.row(1, 'main', 'OK'))
        errs = self.custom_errors(journal)
        self.assertTrue(any('dispatches take' in x for x in errs),
                        errs)

    def test_dispatch_without_ok_counts_as_nothing(self):
        # A refused/failed attempt is logged as DISPATCH (and
        # FAIL) rows with no OK: an attempt, not a synthesis.
        journal = (self.row(1, 'main', 'DISPATCH')
                   + self.row(1, 'main', 'OK')
                   + self.row(1, 'r1', 'DISPATCH')
                   + self.row(1, 'r1', 'FAIL'))
        self.assertEqual(self.custom_errors(journal, repairs=0),
                         [])


class AbsoluteBindingRefusal(EpisodeStateFixture):
    """v2.12 item 6, root fix (شورا Decision 1, 2026-12-02):
    _artifact_path used to resolve (base / rel) and test
    containment, so an ABSOLUTE binding whose path happened
    to sit inside the sealing machine's base passed there and
    failed on every other machine (the E12 voice defect).
    Absolute bindings are now refused outright — by the
    checker at verify time and by the recorder at record
    time, across all bound fields."""

    def governed_entry(self, artifact):
        return {'artifact': 'voice.mp3',
                'sha256': self._sha('voice.mp3'),
                'date': '2026-11-25', 'recorded_by': 'test',
                'sealed_on': '2026-11-25T09:30:00+00:00',
                'checks': {'synthesis_requests': 1,
                           'repair_requests': 0,
                           'tts_journal': {
                               'artifact': artifact,
                               'sha256': self._sha(
                                   'tts-journal.jsonl')}},
                'attestations': attest('voice')}

    def test_absolute_binding_inside_the_base_is_refused(self):
        # The sealing-machine case: the absolute path EXISTS
        # and sits inside the record's own directory, so the
        # old containment test passed it. It must now fail.
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        entry = self.governed_entry(
            str(self.dir / 'tts-journal.jsonl'))
        errs = E.stage_rule_errors(record, 'voice', entry,
                                   base=self.dir)
        self.assertTrue(
            any('tts_journal' in x and 'escapes' in x
                for x in errs), errs)

    def test_recorder_refuses_absolute_binding(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        checks = self.voice_checks(1)
        checks['tts_journal'] = {
            'artifact': str(self.dir / 'tts-journal.jsonl'),
            'sha256': self._sha('tts-journal.jsonl')}
        with self.assertRaisesRegex(
                ValueError, 'absolute binding path'):
            E.record_stage(self.state, 'voice', 'voice.mp3',
                           'test', '2026-11-21', checks=checks,
                           attestations=attest('voice'),
                           backfill_register='W-BF')


class VoiceRelocation(EpisodeStateFixture):
    """v2.12 item 6, Decision 1: the coded relocation exception.
    A voice entry first sealed before the root fix, whose two
    bindings were sealed as absolute paths, verifies when a
    register row scoped to this exact record + voice stage
    names both bindings with their recorded hashes and the
    packet-relative replacements — resolution inside the
    packet is by hash, and every other shape stays blocked."""

    def setUp(self):
        super().setUp()
        self.register = self.dir / 'exceptions-register.json'
        self.record_rel = self.state.resolve().relative_to(
            self.register.resolve().parents[1]).as_posix()
        self.journal_abs = str(self.dir / 'tts-journal.jsonl')
        self.alignment_abs = str(self.dir / 'alignment.json')
        self.write_register([self.bf_row(), self.relocation_row()])

    def bf_row(self):
        return register_row('W-BF', rule='BACKFILL',
                            path=self.record_rel)

    def relocation_row(self, **overrides):
        # Verifier item 6: the register names bindings by
        # repository-relative artifact path (a whole-component
        # suffix of the sealed absolute string), never by one
        # machine's absolute path, and carries a real expiry.
        row = {'id': 'W-REL', 'rule': 'RELOCATION',
               'path': self.record_rel + ' (voice stage only)',
               'reason': 'fixture relocation reason',
               'owner': 'Nikita', 'expires': '2027-03-02',
               'bindings': [
                   {'field': 'tts_journal',
                    'artifact': '/'.join(
                        Path(self.journal_abs).parts[-2:]),
                    'sha256': self._sha('tts-journal.jsonl'),
                    'path': 'tts-journal.jsonl'},
                   {'field': 'narration_alignment',
                    'artifact': '/'.join(
                        Path(self.alignment_abs).parts[-2:]),
                    'sha256': self._sha('alignment.json'),
                    'path': 'alignment.json'}]}
        row.update(overrides)
        return row

    def write_register(self, rows):
        self.register.write_text(json.dumps(
            {'version': 1, 'exceptions': rows}),
            encoding='utf-8')

    def entry(self, **check_overrides):
        checks = {'synthesis_requests': 1, 'repair_requests': 0,
                  'tts_journal': {
                      'artifact': self.journal_abs,
                      'sha256': self._sha('tts-journal.jsonl')},
                  'narration_alignment': {
                      'artifact': self.alignment_abs,
                      'sha256': self._sha('alignment.json')}}
        checks.update(check_overrides)
        return {'artifact': 'voice.mp3',
                'sha256': self._sha('voice.mp3'),
                'date': '2026-11-30', 'recorded_by': 'test',
                'sealed_on': '2026-11-30T22:15:32+00:00',
                'checks': checks,
                'attestations': attest('voice')}

    def errors(self, entry):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        record = E.load(self.state)
        return E.stage_rule_errors(record, 'voice', entry,
                                   base=self.dir,
                                   record_path=self.state)

    def test_relocation_passes_and_is_visible(self):
        entry = self.entry()
        self.assertEqual(self.errors(entry), [])
        record = E.load(self.state)
        record['stages']['voice'] = entry
        notes = E.public_waiver_notes(record, 'voice', self.dir,
                                      self.state)
        self.assertEqual(len(notes), 2)
        self.assertTrue(all(n.startswith('WAIVED W-REL')
                            for n in notes), notes)

    def test_no_row_stays_blocked(self):
        self.write_register([self.bf_row()])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)
        self.assertTrue(any('narration_alignment' in x
                            and 'escapes' in x for x in errs), errs)

    def test_wrong_hash_in_row_stays_blocked(self):
        row = self.relocation_row()
        row['bindings'][0]['sha256'] = '0' * 64
        self.write_register([self.bf_row(), row])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_unnamed_field_gets_no_exception(self):
        row = self.relocation_row()
        row['bindings'] = row['bindings'][:1]
        self.write_register([self.bf_row(), row])
        errs = self.errors(self.entry())
        self.assertFalse(any('tts_journal' in x for x in errs),
                         errs)
        self.assertTrue(any('narration_alignment' in x
                            and 'escapes' in x for x in errs), errs)

    def test_wrong_stage_scope_stays_blocked(self):
        self.write_register([self.bf_row(), self.relocation_row(
            path=self.record_rel + ' (scene_sample stage only)')])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_wrong_record_path_stays_blocked(self):
        self.write_register([self.bf_row(), self.relocation_row(
            path='docs/ledger/task/other/episode-state.json '
                 '(voice stage only)')])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_missing_replacement_file_stays_blocked(self):
        entry = self.entry()
        (self.dir / 'tts-journal.jsonl').unlink()
        errs = self.errors(entry)
        self.assertTrue(any('tts_journal' in x for x in errs),
                        errs)

    def test_symlink_escape_stays_blocked(self):
        import tempfile
        entry = self.entry()
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        outside = Path(td.name) / 'journal.jsonl'
        outside.write_bytes(
            (self.dir / 'tts-journal.jsonl').read_bytes())
        (self.dir / 'tts-journal.jsonl').unlink()
        (self.dir / 'tts-journal.jsonl').symlink_to(outside)
        errs = self.errors(entry)
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_post_fix_seal_gets_no_exception(self):
        entry = self.entry()
        entry['sealed_on'] = '2026-12-05T10:00:00+00:00'
        errs = self.errors(entry)
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_wrong_relative_artifact_stays_blocked(self):
        # A relative artifact that is not a whole-component
        # suffix of the sealed absolute string names a
        # different file and confers no exception.
        row = self.relocation_row()
        row['bindings'][0]['artifact'] = (
            'other-episode/tts-journal.jsonl')
        self.write_register([self.bf_row(), row])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)

    def test_duplicate_field_binding_gets_no_exception(self):
        # H1 (migration step 4): the row's bindings list is
        # a binding list — a row naming the same field twice
        # is malformed and confers no exception, even when
        # the duplicate is byte-identical (pre-fix the first
        # matching entry won and the exception stood).
        row = self.relocation_row()
        row['bindings'].append(dict(row['bindings'][0]))
        self.write_register([self.bf_row(), row])
        errs = self.errors(self.entry())
        self.assertTrue(any('tts_journal' in x and 'escapes' in x
                            for x in errs), errs)


class D6StalenessWaiver(unittest.TestCase):
    """W7 (v2.12 chart re-landing; شورا ruling 2026-12-03,
    remedy (a)): the D6 register-waiver path. A rule-D6 row
    waives a record's receipt staleness only when it binds the
    FULL four-file staleness surface (validate_shotlist.py,
    limits.json, build_stills_pack.py, layout.mjs) and every
    bound identity re-verifies at check time — the records and
    their sealed preflight bindings, the causing commits, the
    receipts' recorded before-hashes, the on-disk after-hashes,
    no other staleness anywhere in the receipt's surface, and
    the evidence bundle at its registered digest. A row
    binding only a subset is inert, exactly as if absent."""

    PRE = 'f' * 64
    # Never-expiring (date-bomb repair, 2026-12-06): the
    # staleness waiver is judged against date.today() at
    # check time (_d6_staleness_waiver_row), so the
    # shipped W7 row's 2027-03-03 horizon this fixture
    # once mirrored became a fuse — every no-`today`
    # test in this class died the day the calendar
    # crossed it. The boundary tests below pass their
    # own `today`, derived from this constant.
    # Round 8: the fixture's expiry is NEAR-TERM
    # (2026-12-31, inside WAIVER_HORIZON of the class's
    # today, 2026-12-03). It was '2999-01-01' — an
    # eternal expiry, which is exactly the G-NEW shape
    # the horizon now makes inert.
    EXPIRES = '2026-12-31'
    RECORD_REL = 'docs/ledger/task/fx-ep/episode-state.json'
    BUNDLE_REL = 'docs/ledger/waivers/W7'

    def setUp(self):
        self._old_sentinel = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.TEST_SENTINEL_ENV] = '1'
        self.addCleanup(self._restore, E.TEST_SENTINEL_ENV,
                        self._old_sentinel)
        self._old_register = os.environ.get(E.REGISTER_ENV)
        self.addCleanup(self._restore, E.REGISTER_ENV,
                        self._old_register)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self._build_tree()
        self._build_receipt()
        self._build_bundle()
        self.record_path = self.root / self.RECORD_REL
        self.record_path.parent.mkdir(parents=True, exist_ok=True)
        self.record_path.write_text('{}', encoding='utf-8')
        self.entry = {'preflight': {'artifact': 'preflight.json',
                                    'sha256': self.PRE}}
        self.register = self.root / 'docs' / 'exceptions-register.json'
        os.environ[E.REGISTER_ENV] = str(self.register)
        self.write_register([self.row()])

    def _restore(self, name, value):
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value

    # -- fixture construction ------------------------------------
    def _disk(self, rel):
        return (self.root / rel).read_bytes()

    def _build_tree(self):
        tools = self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
        src = self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1/src'
        tools.mkdir(parents=True)
        src.mkdir(parents=True)
        self.after = {}
        for name in E.D6_GATE_MANIFEST['receipt_tools']:
            d = src if name.endswith('.mjs') else tools
            (d / name).write_bytes((name + ' after').encode())
            self.after[name] = self._sha_bytes(
                (name + ' after').encode())
        (src / 'limits.json').write_bytes(b'limits after')
        self.after['limits.json'] = self._sha_bytes(b'limits after')
        (src / 'deliverable-spec.json').write_bytes(b'spec after')
        self.after['deliverable-spec.json'] = self._sha_bytes(
            b'spec after')
        (tools / 'face_overlap.py').write_bytes(b'face after')
        self.after['face_overlap.py'] = self._sha_bytes(b'face after')
        (tools / 'deliverable_spec.py').write_bytes(b'dspec after')
        self.after['deliverable_spec.py'] = self._sha_bytes(
            b'dspec after')
        self.before = {}
        for path, name in list(E.D6_STALENESS_TOOL_NAMES.items()) + [
                (E.D6_STALENESS_CONFIG_PATH, 'limits.json')]:
            self.before[path] = self._sha_bytes(
                (name + ' before').encode())

    @staticmethod
    def _sha_bytes(b):
        return hashlib.sha256(b).hexdigest()

    def _build_receipt(self):
        tools = {}
        for name in E.D6_GATE_MANIFEST['receipt_tools']:
            tools[name] = self.after[name]
        for path, name in E.D6_STALENESS_TOOL_NAMES.items():
            tools[name] = self.before[path]
        tools['deliverable_spec.py'] = self.after[
            'deliverable_spec.py']
        tools['face_overlap.py'] = self.after['face_overlap.py']
        self.receipt = {
            'tools': tools,
            'config_sha256': self.before[
                E.D6_STALENESS_CONFIG_PATH],
            'spec_sha256': self.after['deliverable-spec.json'],
            'exit_status': 'complete', 'git': {'dirty': False}}

    def _build_bundle(self):
        bundle = self.root / self.BUNDLE_REL
        bundle.mkdir(parents=True)
        (bundle / 'README.md').write_bytes(b'fixture bundle')
        (bundle / 'revisions.json').write_bytes(b'{}')
        self.bundle_digest = E._bundle_digest(bundle)

    def row(self, **overrides):
        files = [{'path': p,
                  'before_sha256': self.before[p],
                  'after_sha256': self._after_for(p)}
                 for p in sorted(E.D6_STALENESS_FILE_PATHS)]
        row = {'id': 'W7', 'rule': 'D6',
               'path': self.RECORD_REL + ' (scene_sample stage only)',
               'reason': 'fixture W7 reason', 'owner': 'Nikita',
               'expires': self.EXPIRES,
               'd6_staleness': {
                   'records': [{'state_record': self.RECORD_REL,
                                'stage': 'scene_sample',
                                'episode': 'fx-ep',
                                'preflight_sha256': self.PRE}],
                   'causing_commits': ['a' * 40, 'b' * 40],
                   'files': files,
                   'evidence_bundle': self.BUNDLE_REL,
                   'evidence_digest': self.bundle_digest}}
        row.update(overrides)
        return row

    def _after_for(self, path):
        if path == E.D6_STALENESS_CONFIG_PATH:
            return self.after['limits.json']
        return self.after[E.D6_STALENESS_TOOL_NAMES[path]]

    def write_register(self, rows):
        self.register.write_text(json.dumps(
            {'version': 1, 'exceptions': rows}), encoding='utf-8')

    # -- the calls under test --------------------------------------
    def waive(self, **kw):
        import datetime
        kw.setdefault('episode', 'fx-ep')
        kw.setdefault('today', datetime.date(2026, 12, 3))
        return E._d6_register_waiver(self.entry, self.receipt,
                                     self.record_path, **kw)

    def blocked_pairs(self):
        return [('stale_tool', 'gate code changed since the '
                 'preflight ran (validate_shotlist.py) — the '
                 'receipt is stale'),
                ('stale_config', 'the gate config (limits.json) '
                 'changed since the preflight ran — the receipt '
                 'is stale')]

    def waive_blocked(self, blocked):
        return E._d6_waive_staleness(
            blocked, self.entry, {'receipt': self.receipt},
            self.record_path, 'fx-ep')

    # -- positive ---------------------------------------------------
    def test_full_binding_waives(self):
        found = self.waive()
        self.assertIsNotNone(found)
        row, match = found
        self.assertEqual(row['id'], 'W7')
        self.assertEqual(match['episode'], 'fx-ep')
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, [])
        self.assertIn('W7', note)
        self.assertIn('stale, not fresh', note)

    def test_expiry_day_itself_still_waives(self):
        import datetime
        self.assertIsNotNone(self.waive(
            today=datetime.date.fromisoformat(self.EXPIRES)))

    def test_far_future_expiry_is_inert(self):
        # Round 8 (re-attack 4, G-NEW): the report's
        # exact shape — a fully-bound row expiring
        # 2027-06-01 waiving a stale_config block in
        # December 2026. Beyond WAIVER_HORIZON the row
        # is inert: the waiver does not fire and both
        # blocked pairs stand.
        self.write_register([self.row(expires='2027-06-01')])
        self.assertIsNone(self.waive())
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, self.blocked_pairs())
        self.assertIsNone(note)

    def test_non_target_blocked_items_stand(self):
        pairs = self.blocked_pairs() + [
            ('layers', 'the bound preflight record carries no '
             'layers section')]
        kept, note = self.waive_blocked(pairs)
        self.assertEqual(kept, [pairs[2]])
        self.assertIsNotNone(note)

    def test_stale_tool_for_unbound_tool_stands(self):
        pairs = [('stale_tool', 'gate code changed since the '
                  'preflight ran (window_gates.py) — the '
                  'receipt is stale')]
        kept, note = self.waive_blocked(pairs)
        self.assertEqual(kept, pairs)
        self.assertIsNone(note)

    # -- negatives: the binding itself ------------------------------
    def test_subset_binding_is_inert(self):
        row = self.row()
        row['d6_staleness']['files'] = \
            row['d6_staleness']['files'][:2]
        self.assertIsNone(E._d6_staleness_binding(row))
        self.write_register([row])
        self.assertIsNone(self.waive())
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, self.blocked_pairs())
        self.assertIsNone(note)

    def test_foreign_path_in_binding_is_inert(self):
        row = self.row()
        row['d6_staleness']['files'].append({
            'path': 'TOOLCHAIN/FROZEN_FORMAT_V1/src/other.json',
            'before_sha256': '0' * 64, 'after_sha256': '1' * 64})
        self.assertIsNone(E._d6_staleness_binding(row))

    def test_missing_binding_is_inert(self):
        row = self.row()
        del row['d6_staleness']
        self.write_register([row])
        self.assertIsNone(self.waive())

    # -- negatives: verification legs --------------------------------
    def test_tampered_bundle_byte_no_waive(self):
        bundle = self.root / self.BUNDLE_REL
        (bundle / 'README.md').write_bytes(b'fixture bundle!')
        self.assertIsNone(self.waive())

    def test_wrong_after_hash_no_waive(self):
        row = self.row()
        row['d6_staleness']['files'][0]['after_sha256'] = '0' * 64
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_wrong_before_hash_no_waive(self):
        row = self.row()
        row['d6_staleness']['files'][0]['before_sha256'] = '0' * 64
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_expired_no_waive(self):
        import datetime
        self.assertIsNone(self.waive(
            today=datetime.date.fromisoformat(self.EXPIRES)
            + datetime.timedelta(days=1)))

    def test_wrong_episode_scope_no_waive(self):
        row = self.row()
        row['d6_staleness']['records'][0]['episode'] = 'other-ep'
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_wrong_record_path_no_waive(self):
        row = self.row()
        row['d6_staleness']['records'][0]['state_record'] = \
            'docs/ledger/task/other/episode-state.json'
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_wrong_preflight_binding_no_waive(self):
        row = self.row()
        row['d6_staleness']['records'][0]['preflight_sha256'] = \
            'e' * 64
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_extra_staleness_beyond_bound_set_no_waive(self):
        p = (self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
             / 'window_gates.py')
        p.write_bytes(b'window_gates.py edited later')
        self.assertIsNone(self.waive())

    def test_entry_removed_blocked_returns(self):
        self.write_register([])
        self.assertIsNone(self.waive())
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, self.blocked_pairs())
        self.assertIsNone(note)


class BindingListHardening(D6StalenessWaiver):
    """Migration step 4 (architecture-audit synthesis §2
    and §10 step 4; شورا decision 2026-12-03): hardenings
    H1/H2 as PERMANENT regression tests, generalised
    beyond the D6 waiver surface to every binding list
    episode_state.py maintains. H1: a binding list rejects
    duplicate path entries — the list is never collapsed
    through a set/dict that silently keeps one of two
    contradictory entries. H2: waiver validation and the
    trust loop resolve every bound tool through ONE
    canonical resolver (tools-dir-first); a resolved path
    that differs from the registered path BLOCKS. Both
    constructions are the Codex attack-check's, reproduced
    against the pre-fix code (the constructions WAIVED
    there): runtime/lab-fix-2026-12/d6-codex-answer.md."""

    # -- H1: the duplicate-path construction ----------------
    def test_duplicate_file_entry_with_wrong_hash_is_inert(self):
        # Codex construction 1: prepend a duplicate of a
        # bound file carrying after_sha256 = '0'*64, leaving
        # the correct entry later. Pre-fix, the binding
        # validator's set and the surface check's dict each
        # kept only the correct entry and the row waived.
        row = self.row()
        dup = dict(row['d6_staleness']['files'][0])
        dup['after_sha256'] = '0' * 64
        row['d6_staleness']['files'] = \
            [dup] + row['d6_staleness']['files']
        self.assertIsNone(E._d6_staleness_binding(row))
        self.write_register([row])
        self.assertIsNone(self.waive())
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, self.blocked_pairs())
        self.assertIsNone(note)

    def test_duplicate_file_entry_identical_is_inert(self):
        # Even a byte-identical duplicate is rejected: the
        # binding list names each bound path exactly once.
        row = self.row()
        row['d6_staleness']['files'].append(
            dict(row['d6_staleness']['files'][0]))
        self.assertIsNone(E._d6_staleness_binding(row))

    def test_duplicate_record_entry_is_inert(self):
        row = self.row()
        row['d6_staleness']['records'].append(
            dict(row['d6_staleness']['records'][0]))
        self.assertIsNone(E._d6_staleness_binding(row))
        self.write_register([row])
        self.assertIsNone(self.waive())

    def test_duplicate_register_id_fails_closed(self):
        # The register's own binding list (rows by id) has
        # always rejected duplicates structurally; pin it —
        # a duplicated id is an error and waives nothing.
        self.write_register([self.row(), self.row()])
        _by_id, errors = E._load_register()
        self.assertTrue(any('duplicated' in e for e in errors),
                        errors)
        self.assertIsNone(self.waive())

    # -- H2: the shadow-file construction -------------------
    def test_tools_shadow_of_bound_src_tool_no_waive(self):
        # Codex construction 2: plant tools/layout.mjs. The
        # trust loop resolves tools-dir-first and hashes the
        # shadow; pre-fix the surface check hashed the
        # registered src/layout.mjs and skipped the name in
        # its every-other-tool loop, so the shadow escaped
        # and the row waived. Post-fix the surface check
        # resolves the bound name canonically and requires
        # the resolved path to BE the registered path.
        shadow = (self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1'
                  / 'tools' / 'layout.mjs')
        shadow.write_bytes(b'layout.mjs shadow')
        self.assertIsNone(self.waive())
        kept, note = self.waive_blocked(self.blocked_pairs())
        self.assertEqual(kept, self.blocked_pairs())
        self.assertIsNone(note)

    def test_canonical_resolver_prefers_tools_dir(self):
        tools = self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
        src = self.root / 'TOOLCHAIN/FROZEN_FORMAT_V1/src'
        # The fixture tree: validate_shotlist.py only in
        # tools/, layout.mjs only in src/.
        self.assertEqual(
            E._resolve_receipt_tool(tools, src,
                                    'validate_shotlist.py'),
            tools / 'validate_shotlist.py')
        self.assertEqual(
            E._resolve_receipt_tool(tools, src, 'layout.mjs'),
            src / 'layout.mjs')
        # A planted shadow wins the resolution — for EVERY
        # consumer, which is exactly why the surface check
        # can require resolved == registered.
        (tools / 'layout.mjs').write_bytes(b'shadow')
        self.assertEqual(
            E._resolve_receipt_tool(tools, src, 'layout.mjs'),
            tools / 'layout.mjs')
        self.assertIsNone(E._resolve_receipt_tool(
            tools, src, 'no_such_tool.py'))


class RepairLogBinding(EpisodeStateFixture):
    """v2.12 item 6, Decision 3: the repair log is hash-bound
    for new seals and verified structurally — journal
    adjudications plus one Repair section per counted repair,
    each with a defect-proof and a post-repair-verification
    block. E11's sealed narrative form passes the compatible
    verification against its real record; E12 (0 repairs)
    passes on count only."""

    JOURNAL = (
        '{"part": 1, "take": "main", "status": "DISPATCH"}\n'
        '{"part": 1, "take": "main", "status": "OK"}\n'
        '{"part": 1, "take": "main", '
        '"status": "DEFECTIVE-DISCARDED"}\n'
        '{"part": 1, "take": "r1", "status": "DISPATCH"}\n'
        '{"part": 1, "take": "r1", "status": "OK"}\n'
        '{"part": 1, "take": "r1", "status": "ACCEPTED"}\n')

    LOG = (
        '# Voice record\n\n'
        '### Repair 1 — whole-take regeneration\n\n'
        '**Defect proof.** The take misread a locked word, '
        'proven by two independent ASR passes.\n\n'
        '**Post-repair verification.** The replacement take '
        'was adjudicated end to end: zero genuine '
        'deviations.\n')

    def new_seal_entry(self, journal=None, log=None, repairs=1,
                       log_shape='bound', log_sha=None):
        (self.dir / 'tts-journal.jsonl').write_text(
            self.JOURNAL if journal is None else journal,
            encoding='utf-8')
        checks = {'synthesis_requests': 1,
                  'repair_requests': repairs,
                  'tts_journal': {
                      'artifact': 'tts-journal.jsonl',
                      'sha256': self._sha('tts-journal.jsonl')},
                  'narration_alignment': {
                      'artifact': 'alignment.json',
                      'sha256': self._sha('alignment.json')}}
        if log_shape != 'absent':
            (self.dir / 'voice.md').write_text(
                self.LOG if log is None else log,
                encoding='utf-8')
            if log_shape == 'bound':
                checks['repair_log'] = {
                    'artifact': 'voice.md',
                    'sha256': log_sha or self._sha('voice.md')}
            else:
                checks['repair_log'] = 'voice.md'
        return {'artifact': 'voice.mp3',
                'sha256': self._sha('voice.mp3'),
                'date': '2026-11-30', 'recorded_by': 'test',
                'sealed_on': '2026-12-05T10:00:00+00:00',
                'checks': checks,
                'attestations': attest('voice'),
                'backfill_register': 'W-BF'}

    def errors(self, entry):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        record = E.load(self.state)
        return E.stage_rule_errors(record, 'voice', entry,
                                   base=self.dir,
                                   record_path=self.state)

    def test_new_seal_bound_log_passes(self):
        self.assertEqual(self.errors(self.new_seal_entry()), [])

    def test_new_seal_bare_string_fails_closed(self):
        errs = self.errors(self.new_seal_entry(log_shape='bare'))
        self.assertTrue(any('hash-bound binding' in x
                            for x in errs), errs)

    def test_new_seal_tampered_log_fails(self):
        errs = self.errors(self.new_seal_entry(log_sha='0' * 64))
        self.assertTrue(any('repair_log has changed' in x
                            for x in errs), errs)

    def test_new_seal_missing_section_fails(self):
        errs = self.errors(self.new_seal_entry(
            log='# Voice record\n\nNo repairs logged.\n'))
        self.assertTrue(any('Repair sections' in x for x in errs),
                        errs)

    def test_new_seal_section_without_proof_fails(self):
        log = ('# Voice record\n\n'
               '### Repair 1 — whole-take regeneration\n\n'
               '**Post-repair verification.** Verified.\n')
        errs = self.errors(self.new_seal_entry(log=log))
        self.assertTrue(any('no defect-proof block' in x
                            for x in errs), errs)

    def test_sections_with_zero_repairs_fail(self):
        journal = ('{"part": 1, "take": "main", '
                   '"status": "OK"}\n')
        errs = self.errors(self.new_seal_entry(
            journal=journal, repairs=0))
        self.assertTrue(any('Repair sections' in x for x in errs),
                        errs)

    def test_repair_without_discard_row_fails(self):
        journal = self.JOURNAL.replace(
            '{"part": 1, "take": "main", '
            '"status": "DEFECTIVE-DISCARDED"}\n', '')
        errs = self.errors(self.new_seal_entry(journal=journal))
        self.assertTrue(any('DEFECTIVE-DISCARDED' in x
                            for x in errs), errs)

    def test_repair_without_accepted_row_fails(self):
        journal = self.JOURNAL.replace(
            '{"part": 1, "take": "r1", "status": "ACCEPTED"}\n',
            '')
        errs = self.errors(self.new_seal_entry(journal=journal))
        self.assertTrue(any('no ACCEPTED' in x for x in errs),
                        errs)

    def test_e11_real_record_passes_compatible_verification(self):
        # The synthesis's standing test: E11's sealed record —
        # bare 'voice.md' reference, narrative Repair 1 form —
        # passes against the REAL register and packet.
        self._restore_register_env()
        state = (ROOT / 'docs/ledger/task/e11-morgan-belmont'
                 / 'episode-state.json')
        record = E.load(state)
        self.assertEqual(
            E.stage_rule_errors(record, 'voice',
                                base=state.parent,
                                record_path=state), [])

    def test_e12_real_record_passes_on_count_only(self):
        # Migrated 2026-12-03 (architecture-audit synthesis,
        # migration step 2): this test used to assert the raw
        # rule set passed E12's voice entry — true only on the
        # W5 RELOCATION register row, which stood in for the
        # absolute binding paths sealed into the entry. W5 is
        # retired and E12's packet is CLOSED
        # (docs/ledger/closed-packets.json): its verdict path
        # is verify_stage, hash-only — no rule re-derivation,
        # no register row. The count property this class guards
        # stays exercised on the open route by the fixture
        # tests above and by E11's real record (previous test).
        self._restore_register_env()
        state = (ROOT / 'docs/ledger/task/e12-jekyll-island'
                 / 'episode-state.json')
        self.assertEqual(E.verify_stage(state, 'voice'), 'voice')


class StillsPackContainment(EpisodeStateFixture):
    """R6-F19 + R4-A: pack-internal hashes re-verified, probe
    cross-checked against the pack's own questions."""

    PACK = {'sheets': [], 'questions_file': 'questions.json',
            'questions': 2}
    QUESTIONS = {'questions': [{'qid': 'Q-A'}, {'qid': 'Q-B'}]}

    def setUp(self):
        super().setUp()
        import hashlib, json
        (self.dir / 'sheet-00.jpg').write_bytes(b'sheet-bytes')
        self.pack = dict(self.PACK)
        self.pack['sheets'] = [{
            'file': 'sheet-00.jpg',
            'sha256': hashlib.sha256(b'sheet-bytes').hexdigest()}]
        qtext = json.dumps(self.QUESTIONS)
        (self.dir / 'questions.json').write_text(qtext,
                                                 encoding='utf-8')
        self.pack['questions_sha256'] = hashlib.sha256(
            qtext.encode()).hexdigest()
        self.pack_text = json.dumps(self.pack)
        (self.dir / 'stills-pack.json').write_text(
            self.pack_text, encoding='utf-8')
        (self.dir / 'stills-triage.md').write_text(
            StillsReviewGate.TRIAGE_TEXT, encoding='utf-8')

    def entry(self, probe_results=None, probe_count=2):
        import hashlib
        if probe_results is None:
            probe_results = [{'qid': 'Q-A', 'verdict': 'match'},
                             {'qid': 'Q-B', 'verdict': 'match'}]
        return {'artifact': 'sample.mp4',
                'sha256': hashlib.sha256(
                    b'sample.mp4-bytes').hexdigest(),
                'date': '2026-11-23', 'recorded_by': 'test',
                'sealed_on': '2026-11-23',
                'attestations': attest('scene_sample'),
                'cold_review': {
                    'file_sha256': hashlib.sha256(
                        b'sample.mp4-bytes').hexdigest(),
                    'routes': ['gemini-web'],
                    'triage_ref': 'stills-triage.md',
                    'triage_sha256': hashlib.sha256(
                        StillsReviewGate.TRIAGE_TEXT
                        .encode()).hexdigest()},
                'stills_review': {
                    'pack_ref': 'stills-pack.json',
                    'pack_sha256': hashlib.sha256(
                        self.pack_text.encode()).hexdigest(),
                    'routes': ['gemini-web'],
                    'triage_ref': 'stills-triage.md',
                    'triage_sha256': hashlib.sha256(
                        StillsReviewGate.TRIAGE_TEXT
                        .encode()).hexdigest(),
                    'muted_probe': {'questions': probe_count,
                                    'results': probe_results}}}

    def errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(record, 'scene_sample', entry,
                                   base=self.dir)

    def test_valid_pack_and_probe_pass(self):
        # Dated 2026-11-23: stills gate applies from its own
        # cutoff only at verify of >= 2026-11-24 entries... the
        # entry carries the review voluntarily; use the full
        # render date path instead: errors must be empty apart
        # from the stills-cutoff exemption — assert containment
        # specifically by checking a tampered variant below and
        # the clean variant here via a 2026-11-24 date-only seal
        # (grandfathered for D6, stills-bound).
        e = self.entry()
        e['date'] = '2026-11-24'
        e['sealed_on'] = '2026-11-24'
        self.assertEqual(self.errors(e), [])

    def test_probe_result_not_in_pack_blocks(self):
        e = self.entry(probe_results=[
            {'qid': 'Q-A', 'verdict': 'match'},
            {'qid': 'Q-FORGED', 'verdict': 'match'}])
        e['date'] = '2026-11-24'
        e['sealed_on'] = '2026-11-24'
        errs = self.errors(e)
        self.assertTrue(any('not a question in the pack' in x
                            for x in errs), errs)

    def test_probe_count_disagreeing_with_pack_blocks(self):
        e = self.entry(probe_count=3, probe_results=[
            {'qid': 'Q-A', 'verdict': 'match'},
            {'qid': 'Q-B', 'verdict': 'match'},
            {'qid': 'Q-B', 'verdict': 'match'}])
        e['date'] = '2026-11-24'
        e['sealed_on'] = '2026-11-24'
        errs = self.errors(e)
        self.assertTrue(any("pack itself holds 2" in x for x in errs),
                        errs)

    def test_tampered_sheet_blocks(self):
        (self.dir / 'sheet-00.jpg').write_bytes(b'other-bytes')
        e = self.entry()
        e['date'] = '2026-11-24'
        e['sealed_on'] = '2026-11-24'
        errs = self.errors(e)
        self.assertTrue(any('sheets[].sha256' in x for x in errs),
                        errs)

    def test_tampered_questions_file_blocks(self):
        (self.dir / 'questions.json').write_text(
            '{"questions": []}', encoding='utf-8')
        e = self.entry()
        e['date'] = '2026-11-24'
        e['sealed_on'] = '2026-11-24'
        errs = self.errors(e)
        self.assertTrue(any('questions_sha256' in x for x in errs),
                        errs)


class EvidenceRoleSchemas(EpisodeStateFixture):
    """R5-#14: a file bound under a schema'd evidence role must
    carry that role's content."""

    def entry(self, files_content):
        import hashlib
        files = {}
        for name, (rel, text) in files_content.items():
            (self.dir / rel).write_text(text, encoding='utf-8')
            files[name] = {'artifact': rel,
                           'sha256': hashlib.sha256(
                               text.encode()).hexdigest()}
        return {'artifact': 'lock.json',
                'sha256': hashlib.sha256(
                    b'lock.json-bytes').hexdigest(),
                'date': '2026-11-23', 'recorded_by': 'test',
                'attestations': attest('text_lock'),
                'evidence': {'files': files,
                             'reviewer': 'Fixture Reviewer'}}

    def test_matching_roles_pass(self):
        e = self.entry({
            'claim_ledger': ('ledger.csv',
                             'claim_id,claim\nC1,text\n'),
            'independent_review': ('review.md',
                                   'Item 1: PASS\n')})
        self.assertEqual(
            E._evidence_errors(self.dir, 'text_lock', e), [])

    def test_mislabelled_role_blocks(self):
        # A review-shaped file bound as the claim ledger.
        e = self.entry({
            'claim_ledger': ('ledger.csv',
                             '# Review\nItem 1: PASS\n')})
        errs = E._evidence_errors(self.dir, 'text_lock', e)
        self.assertTrue(any('bound as a claim ledger' in x
                            for x in errs), errs)

    def test_verdictless_review_blocks(self):
        e = self.entry({
            'independent_review': ('review.md',
                                   'looks fine overall\n')})
        errs = E._evidence_errors(self.dir, 'text_lock', e)
        self.assertTrue(any('no PASS/FAIL verdicts' in x
                            for x in errs), errs)


class RecursiveRehashAndStatus(EpisodeStateFixture):
    """R4-F + R5-#11 + R5-#5: verify re-hashes every stage;
    status reports rule-cleanliness; locally present
    byte_source bytes are hash-checked."""

    def test_verify_stage_rehashes_earlier_stages(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json', 'test',
                       '2026-11-19', attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        (self.dir / 'plan.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, "stage 'topic'"):
            E.verify_stage(self.state, 'text_lock')
        with self.assertRaisesRegex(ValueError, "stage 'topic'"):
            E.verify_previous(self.state, 'voice')

    def test_record_refuses_over_tampered_earlier_artifact(self):
        self.record_all()
        (self.dir / 'plan.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'integrity scan'):
            E.record_stage(self.state, 'text_lock', 'lock.json',
                           'test', '2026-11-19',
                           attestations=attest('text_lock'),
                           evidence=self.evidence_kit(),
                       backfill_register='W-BF')

    def test_status_names_blocked_stage_and_rules(self):
        self.record_all()
        record = E.load(self.state)
        record['stages']['comparison']['attestations'] = []
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))
        st = E.status(self.state)
        self.assertTrue(st['comparison'].startswith('blocked'),
                        st)
        self.assertIn('M1', st['comparison'])
        self.assertEqual(st['topic'], 'recorded')

    def legacy_package_record(self, source_bytes):
        import hashlib
        (self.dir / 'source.bin').write_bytes(source_bytes)
        record = {'schema': E.SCHEMA, 'episode': 'legacy',
                  'stages': {'final_package': {
                      'artifact': 'package.zip',
                      'sha256': hashlib.sha256(
                          b'package.zip-bytes').hexdigest(),
                      'date': '2026-11-19', 'recorded_by': 'test',
                      'byte_source': {
                          'repo': 'fixture/releases', 'tag': 'v1',
                          'asset': 'package.zip',
                          'local_path': 'source.bin'}}}}
        record['state_sha256'] = E._seal(record)
        self.state.write_bytes(E._encode(record))

    def test_byte_source_local_bytes_mismatch_blocks(self):
        self.legacy_package_record(b'not-the-sealed-bytes')
        with self.assertRaisesRegex(ValueError, 'byte_source bytes'):
            E.verify_stage(self.state, 'final_package')

    def test_byte_source_local_bytes_match_passes(self):
        self.legacy_package_record(b'package.zip-bytes')
        self.assertEqual(E.verify_stage(self.state, 'final_package'),
                         'final_package')


class RootFixBindings(unittest.TestCase):
    """2026-12-04 root fix: _d6_rootfix_errors enforces the
    zoom-framing / EndCard bindings present-only (H9
    pattern). Pre-fix records (neither half of a pair) are
    tolerated; a stripped half is BLOCKED; a present pair
    is value-checked (verdict PASS, tool hash current)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tools = Path(self.tmp.name)
        self.hashes = {}
        for _, name in E.ROOTFIX_LAYER_TOOLS:
            data = (name + ' gate bytes').encode()
            (self.tools / name).write_bytes(data)
            self.hashes[name] = hashlib.sha256(data).hexdigest()

    def _preflight(self, layers=None, tools=None):
        return {'layers': layers or {},
                'receipt': {'tools': tools or {}}}

    def _full(self, verdict='PASS'):
        layers = {ln: verdict for ln, _ in E.ROOTFIX_LAYER_TOOLS}
        return self._preflight(layers, dict(self.hashes))

    def test_pre_fix_shape_tolerated(self):
        blocked, fails = E._d6_rootfix_errors(
            self._preflight(), {}, self.tools)
        self.assertEqual((blocked, fails), ([], []))

    def test_full_binding_clean(self):
        pf = self._full()
        blocked, fails = E._d6_rootfix_errors(
            pf, pf['receipt']['tools'], self.tools)
        self.assertEqual((blocked, fails), ([], []))

    def test_layer_fail_is_a_fail(self):
        pf = self._full(verdict='FAIL')
        blocked, fails = E._d6_rootfix_errors(
            pf, pf['receipt']['tools'], self.tools)
        self.assertEqual(blocked, [])
        self.assertEqual(len(fails), 2)

    def test_stale_tool_blocked(self):
        pf = self._full()
        tools = dict(self.hashes)
        tools['zoom_framing_check.py'] = '0' * 64
        blocked, fails = E._d6_rootfix_errors(
            pf, tools, self.tools)
        self.assertEqual(len(blocked), 1)
        # Round 6: the root-fix tools' staleness carries
        # its own non-excusable key.
        self.assertEqual(blocked[0][0], 'rootfix_stale_tool')
        self.assertIn('zoom_framing_check.py', blocked[0][1])

    def test_stripped_tool_key_blocked(self):
        pf = self._full()
        tools = dict(self.hashes)
        del tools['endcard_check.py']
        blocked, _ = E._d6_rootfix_errors(pf, tools, self.tools)
        self.assertEqual(len(blocked), 1)
        self.assertIn('endcard', blocked[0][1])

    def test_stripped_layer_blocked(self):
        pf = self._full()
        layers = dict(pf['layers'])
        del layers['zoom_framing']
        pf = self._preflight(layers, dict(self.hashes))
        blocked, _ = E._d6_rootfix_errors(
            pf, pf['receipt']['tools'], self.tools)
        self.assertEqual(len(blocked), 1)
        self.assertIn('zoom_framing', blocked[0][1])


class RootFixEraBindings(unittest.TestCase):
    """Gate repair E6/E3 + supplement S1 (2026-12-04):
    _d6_rootfix_era_errors makes the root-fix bindings
    MANDATORY for scene_sample entries dated on/after
    ROOTFIX_BINDING_FROM — the present-only check passed
    a record with both halves stripped, so neither gate
    was ever mandatory at seal time. Pre-effective
    entries keep the present-only behaviour."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tools = Path(self.tmp.name)
        self.hashes = {}
        for _, name in E.ROOTFIX_LAYER_TOOLS:
            data = (name + ' gate bytes').encode()
            (self.tools / name).write_bytes(data)
            self.hashes[name] = hashlib.sha256(data).hexdigest()
        cat = b'{"published": [], "queue": []}'
        self.catalogue = Path(self.tmp.name) / 'catalogue.json'
        self.catalogue.write_bytes(cat)
        self.cat_hash = hashlib.sha256(cat).hexdigest()

    def _entry(self, date):
        return {'date': date}

    def _full(self, verdict='PASS', cat_hash=None):
        # Round 8 repair (re-attack 3, NV-8): the fixture
        # once modelled a "full" preflight as layer
        # verdicts + a hash-only endcard section and NO
        # zoom section at all — the exact absence shape
        # NV-8 attacks. A real preflight writer records
        # full sections; the fixture now does too.
        layers = {ln: verdict for ln, _ in E.ROOTFIX_LAYER_TOOLS}
        return {'layers': layers,
                'zoom_framing': {'status': verdict,
                                 'shots': [{'state': verdict}]},
                'endcard': {'catalogue_sha256':
                            self.cat_hash if cat_hash is None
                            else cat_hash,
                            'status': verdict,
                            'cards': [{'state': verdict}]}}

    def _era(self, entry, pf, tools):
        return E._d6_rootfix_era_errors(
            entry, pf, tools, self.tools,
            catalogue_path=self.catalogue)

    def test_post_effective_stripped_record_refused(self):
        # S1's exact attack: both layer verdicts AND both
        # receipt tools absent (and no catalogue binding).
        blocked, fails = self._era(
            self._entry('2026-12-06'),
            {'layers': {}}, {})
        self.assertEqual(fails, [])
        keys = [k for k, _ in blocked]
        self.assertEqual(keys.count('rootfix_binding'), 5)

    def test_pre_effective_stripped_record_untouched(self):
        blocked, fails = self._era(
            self._entry('2026-12-04'),
            {'layers': {}}, {})
        self.assertEqual((blocked, fails), ([], []))

    def test_post_effective_full_binding_clean(self):
        blocked, fails = self._era(
            self._entry('2026-12-06'), self._full(),
            dict(self.hashes))
        self.assertEqual((blocked, fails), ([], []))

    def test_post_effective_recorded_fail_still_fails(self):
        blocked, fails = self._era(
            self._entry('2026-12-06'),
            self._full(verdict='FAIL'), dict(self.hashes))
        self.assertEqual(blocked, [])
        self.assertEqual(len(fails), 2)

    def test_post_effective_stale_tool_blocked(self):
        tools = dict(self.hashes)
        tools['endcard_check.py'] = '0' * 64
        blocked, _ = self._era(
            self._entry('2026-12-06'), self._full(), tools)
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0][0], 'rootfix_stale_tool')

    def test_post_effective_wrong_catalogue_blocked(self):
        # E3 at seal time: the preflight read a catalogue
        # that is not the canonical one.
        blocked, _ = self._era(
            self._entry('2026-12-06'),
            self._full(cat_hash='0' * 64), dict(self.hashes))
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0][0], 'stale_catalogue')

    def test_post_effective_missing_catalogue_hash_blocked(self):
        pf = self._full()
        pf['endcard'] = {}
        blocked, _ = self._era(
            self._entry('2026-12-06'), pf, dict(self.hashes))
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0][0], 'rootfix_binding')

    def test_layer_verdict_contradicting_its_section_fails(self):
        # Round 4, V1: the forged-PASS shape — layers
        # claim PASS while the record's own endcard
        # section reports FAIL (self-hash recomputed;
        # the seal reads the record's content, and the
        # content contradicts itself).
        pf = self._full()
        pf['endcard'] = {'catalogue_sha256': self.cat_hash,
                         'status': 'FAIL',
                         'cards': [{'state': 'FAIL'}]}
        blocked, fails = self._era(
            self._entry('2026-12-06'), pf, dict(self.hashes))
        self.assertEqual(blocked, [])
        self.assertTrue(any('endcard' in f and 'section' in f
                            for f in fails), str(fails))

    def test_section_status_contradicting_its_cards_fails(self):
        # The other direction: the section claims PASS
        # over cards that derive FAIL.
        pf = self._full()
        pf['endcard'] = {'catalogue_sha256': self.cat_hash,
                         'status': 'PASS',
                         'cards': [{'state': 'PASS'},
                                   {'state': 'FAIL'}]}
        _blocked, fails = self._era(
            self._entry('2026-12-06'), pf, dict(self.hashes))
        self.assertTrue(any('derive' in f for f in fails),
                        str(fails))

    def test_consistent_sections_stay_clean(self):
        pf = self._full()
        pf['endcard'] = {'catalogue_sha256': self.cat_hash,
                         'status': 'PASS',
                         'cards': [{'state': 'PASS'}]}
        pf['zoom_framing'] = {'status': 'PASS',
                              'shots': [{'state': 'PASS'},
                                        {'state':
                                         'OUT_OF_SCOPE'}]}
        blocked, fails = self._era(
            self._entry('2026-12-06'), pf, dict(self.hashes))
        self.assertEqual((blocked, fails), ([], []))


class OverrideCannotExcuseRootfixBindings(unittest.TestCase):
    """Round 4, V1 (second half): one unsigned
    overrides.json row naming every excuse key cleared
    all five rootfix_binding refusals of a stripped
    post-cutoff record — the keys were excusable, so the
    mandatory bindings were optional in disguise. The
    keys are now NON-EXCUSABLE (missing substance, like
    inputs/layers): the five refusals stand whatever the
    row names."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)

    def test_stripped_record_refusals_stand_over_override(self):
        import hashlib as _hl
        pre = 'f' * 64
        preflight = {
            'shotlist_sha256': 'a' * 64,
            'manifest_sha256': 'b' * 64,
            'layers': {},
            'receipt': {'exit_status': 'complete',
                        'git': {'dirty': False},
                        'tools': {},
                        'config_sha256': 'c' * 64},
            'endcard': {}}
        body = {k: v for k, v in preflight.items()}
        preflight['record_sha256'] = _hl.sha256(
            (json.dumps(body, sort_keys=True,
                        ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n'
             ).encode()).hexdigest()
        row = {'gate': 'D6', 'preflight_sha256': pre,
               'by': 'red-team', 'date': '2026-12-05',
               # Round 6: the row BINDS (episode named,
               # live expiry) so the refusals below stand
               # on the NON_EXCUSABLE keys themselves,
               # not on the row being inert.
               'episode': 'e15-bank-holiday',
               'expires': '2027-01-01',
               'reason': 'excuse everything',
               'excuses': ['rootfix_binding', 'stale_tool',
                           'rootfix_stale_tool',
                           'stale_catalogue', 'stale_config',
                           'dirty_tree', 'exit_status',
                           'receipt_stripped', 'inputs',
                           'gate_sections', 'layers',
                           'narration_unbound']}
        ov_bytes = (json.dumps({'overrides': [row]},
                               indent=1) + '\n').encode()
        (self.base / 'overrides.json').write_bytes(ov_bytes)
        entry = {'date': '2026-12-06',
                 'preflight': {'artifact': 'preflight.json',
                               'sha256': pre},
                 'overrides_sha256':
                     _hl.sha256(ov_bytes).hexdigest()}
        blocked, _fails, _notes = E._d6_trust_errors(
            entry, self.base, preflight,
            episode='e15-bank-holiday')
        era_blocked = [m for m in blocked
                       if 'dated on/after' in m]
        self.assertEqual(len(era_blocked), 5, str(blocked))


class ProductionCatalogueMarking(unittest.TestCase):
    """Round 4, E-F: recording a topic stage marks the
    episode in production in the series catalogue — the
    writer `in_production` never had. Era-gated to topic
    stages dated on/after PRODUCTION_CATALOGUE_FROM
    (2026-12-06); earlier topic stages record as before."""

    CAT = {"published": [],
           "queue": [{"topic": "The Bank Holiday, 1933",
                      "card_title": "THE BANK HOLIDAY"},
                     {"topic": "Black Friday, 1869",
                      "card_title": "THE BLACK FRIDAY"}],
           "in_production": None}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / 'plan.md').write_text('topic plan')
        self.state = self.dir / 'episode-state.json'
        self.catalogue = self.dir / 'series-catalogue.json'
        self.catalogue.write_text(json.dumps(self.CAT))
        # Round 6: in the marking era record_stage binds
        # the CANONICAL catalogue path. This fixture's
        # catalogue plays the canonical role in its
        # world, so the seam is pointed at it — the
        # non-canonical refusal itself is proven in
        # RecordStageCatalogueBindingRound6 below.
        self._orig_canon = E._canonical_catalogue_path
        E._canonical_catalogue_path = lambda: self.catalogue
        self.addCleanup(self._restore_canon)

    def _restore_canon(self):
        E._canonical_catalogue_path = self._orig_canon

    def _record(self, date, **kw):
        return E.record_stage(
            self.state, 'topic', 'plan.md', 'test', date,
            attestations=attest('topic'), **kw)

    def test_post_cutoff_topic_without_catalogue_refused(self):
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            with self.assertRaises(ValueError) as cm:
                self._record('2026-12-06')
        self.assertIn('in production', str(cm.exception))
        self.assertFalse(self.state.exists())

    def test_post_cutoff_topic_marks_production(self):
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            self._record(
                '2026-12-06',
                catalogue_topic='The Bank Holiday, 1933',
                catalogue_path=str(self.catalogue))
        doc = json.loads(self.catalogue.read_text())
        self.assertEqual(
            doc['in_production'],
            {'topic': 'The Bank Holiday, 1933',
             'card_title': 'THE BANK HOLIDAY',
             'aliases': []})
        self.assertEqual([q['topic'] for q in doc['queue']],
                         ['Black Friday, 1869'])
        record = E.load(self.state)
        self.assertIn('topic', record['stages'])

    def test_pre_cutoff_topic_records_as_before(self):
        with pinned_clock('2026-12-05T10:00:00+00:00'):
            self._record('2026-12-05')
        doc = json.loads(self.catalogue.read_text())
        self.assertIsNone(doc['in_production'])
        self.assertEqual(len(doc['queue']), 2)

    def test_catalogue_args_on_another_stage_refused(self):
        with pinned_clock('2026-12-05T10:00:00+00:00'):
            self._record('2026-12-05')
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            with self.assertRaises(ValueError) as cm:
                E.record_stage(
                    self.state, 'comparison', 'plan.md',
                    'test', '2026-12-06',
                    attestations=attest('comparison'),
                    catalogue_topic='The Bank Holiday, 1933',
                    catalogue_path=str(self.catalogue))
        self.assertIn('topic stage only', str(cm.exception))


class RealRecordFixtures(unittest.TestCase):
    """R5-#13: the E7 and E8 records are test fixtures; under
    the grandfathering rules they verify clean (E8's text_lock
    included, after the X5 repair)."""

    FIXTURES = {'e7-central-america': 'e7-central-america.json',
                'e8-panic-1792': 'e8-panic-1792.json'}

    def test_fixtures_match_the_sealed_records(self):
        import json
        for packet, fixture in self.FIXTURES.items():
            real = (ROOT / 'docs/ledger/task' / packet
                    / 'episode-state.json')
            copy = (ROOT / 'scripts/fixtures/episode-state'
                    / fixture)
            self.assertEqual(json.loads(copy.read_text()),
                             json.loads(real.read_text()), packet)

    def test_fixture_records_verify_clean(self):
        for packet in self.FIXTURES:
            state = (ROOT / 'docs/ledger/task' / packet
                     / 'episode-state.json')
            record = E.load(state)
            with self.subTest(packet=packet):
                for stage in E.STAGES:
                    self.assertEqual(
                        E.stage_rule_errors(
                            record, stage, base=state.parent,
                            record_path=state), [], stage)
                    self.assertEqual(
                        E.verify_stage(state, stage), stage)
                self.assertTrue(all(
                    v == 'recorded'
                    for v in E.status(state).values()),
                    E.status(state))


class EnforcementDrift(unittest.TestCase):
    """R6-F1 (test half): the hand-coded enforcement covers
    EXACTLY the MACHINE_RULES inventory per stage, and the
    attestation / na inventories match STAGE_RULES.md's text."""

    def test_machine_inventory_matches_stage_rules_doc(self):
        import re
        text = (ROOT / 'docs/STAGE_RULES.md').read_text(
            encoding='utf-8')
        doc = {}
        stage = None
        for line in text.splitlines():
            head = re.match(r'^## .*\(state stage: (\w+)\)', line)
            if head:
                stage = head.group(1)
                doc[stage] = {'machine': [], 'attestation': [],
                              'line': [], 'advisory': []}
                continue
            rule = re.match(
                r'^- ([A-Z]\d+) — .*\[(machine|attestation|line|advisory)\]', line)
            if rule and stage:
                doc[stage][rule.group(2)].append(rule.group(1))
        for st in E.STAGES:
            with self.subTest(stage=st):
                converted = set(
                    E.CONVERTED_ATTESTATION_RULES.get(st, ()))
                line_covered = set(
                    E.LINE_COVERED_ATTESTATION_RULES.get(
                        st, ()))
                self.assertEqual(
                    set(doc[st]['machine']),
                    set(E.MACHINE_RULES.get(st, ()))
                    | converted)
                self.assertEqual(set(doc[st]['line']),
                                 line_covered)
                self.assertEqual(
                    set(doc[st]['attestation']), set())
                self.assertEqual(
                    set(doc[st]['advisory']),
                    set(E.ATTESTATION_RULES[st])
                    - converted - line_covered)

    def test_na_inventories_match_stage_rules_text(self):
        import re
        text = re.sub(r'\s+', ' ', (ROOT / 'docs/STAGE_RULES.md')
                      .read_text(encoding='utf-8'))
        never = set()
        for m in re.finditer(
                r'invalid for ([A-Z])(\d+)–([A-Z])(\d+) and '
                r'([A-Z])(\d+)–([A-Z])(\d+)', text):
            for prefix, lo, hi in ((m.group(1), m.group(2),
                                    m.group(4)),
                                   (m.group(5), m.group(6),
                                    m.group(8))):
                never.update(prefix + str(n)
                             for n in range(int(lo), int(hi) + 1))
        self.assertEqual(never, set(E.NA_NEVER_RULES))
        m = re.search(r"An `na` attestation is invalid for "
                      r'([A-Z]\d+) and ([A-Z]\d+)', text)
        self.assertIsNotNone(m)
        self.assertEqual({m.group(1), m.group(2)},
                         set(E.NA_FORBIDDEN_RULES))

    def test_every_machine_rule_actually_fires(self):
        # Behavioural half: for each machine rule, a minimal
        # violating entry produces an error for that rule's
        # check. If a rule is inventoried but not enforced (or
        # enforced but not inventoried), this fails.
        import hashlib
        base = Path(tempfile.mkdtemp())
        (base / 'triage.md').write_text(
            ColdReviewGate.TRIAGE_TEXT, encoding='utf-8')
        triage_sha = hashlib.sha256(
            ColdReviewGate.TRIAGE_TEXT.encode()).hexdigest()

        def entry(stage, name, day, seal, **kw):
            e = {'artifact': name,
                 'sha256': hashlib.sha256(
                     (name + '-bytes').encode()).hexdigest(),
                 'date': day, 'recorded_by': 'test',
                 'sealed_on': seal,
                 'attestations': attest(stage)}
            e.update(kw)
            return e

        def errs(stage, e):
            record = {'schema': E.SCHEMA, 'episode': 'fixture',
                      'stage_rules': E.RULES_MARKER, 'stages': {}}
            return E.stage_rule_errors(record, stage, e, base=base)

        fired = {}
        # T6: topic entry of episode 19 with no demand
        # evidence bound (verifier item 4).
        record19 = {'schema': E.SCHEMA,
                    'episode': 'e19-fixture',
                    'stage_rules': E.RULES_MARKER, 'stages': {}}
        fired[('topic', 'T6')] = any(
            'T6 demand evidence' in x for x in
            E.stage_rule_errors(
                record19, 'topic',
                entry('topic', 'topic.md', '2026-12-10',
                      '2026-12-10T09:00:00+00:00'),
                base=base))
        # X8: text_lock entry of episode 19 with no claim
        # verification bound (E18 B-3).
        fired[('text_lock', 'X8')] = any(
            'X8 claim verification' in x for x in
            E.stage_rule_errors(
                record19, 'text_lock',
                entry('text_lock', 'narration.txt',
                      '2026-12-10',
                      '2026-12-10T09:00:00+00:00'),
                base=base))
        # V1: voice entry with no counts at all.
        fired[('voice', 'V1')] = any(
            'synthesis_requests' in x for x in errs(
                'voice', entry('voice', 'voice.mp3', '2026-11-21',
                               '2026-11-21')))
        # D6: governed scene_sample with no preflight binding.
        fired[('scene_sample', 'D6')] = any(
            'D6 is BLOCKED' in x for x in errs(
                'scene_sample',
                entry('scene_sample', 'sample.mp4', '2026-11-25',
                      '2026-11-25T09:00:00+00:00')))
        # D15: the same governed entry, no preflight binding.
        fired[('scene_sample', 'D15')] = any(
            'D15 is BLOCKED' in x for x in errs(
                'scene_sample',
                entry('scene_sample', 'sample.mp4', '2026-11-25',
                      '2026-11-25T09:00:00+00:00')))
        # D12: a governed entry first sealed in the
        # measurement era (2026-12-04) whose artifact is
        # not a readable scene-sample record.
        fired[('scene_sample', 'D12')] = any(
            'D12 is BLOCKED' in x for x in errs(
                'scene_sample',
                entry('scene_sample', 'sample.mp4', '2026-12-04',
                      '2026-12-04T09:00:00+00:00')))
        # D13: scene_sample after the cold-review cutoff, none.
        e = entry('scene_sample', 'sample.mp4', '2026-11-22',
                  '2026-11-22')
        fired[('scene_sample', 'D13')] = any(
            'cold_review record' in x for x in errs('scene_sample', e))
        # D14: stills-bound entry with a valid cold review, none.
        cold = {'file_sha256': hashlib.sha256(
                    b'sample.mp4-bytes').hexdigest(),
                'routes': ['gemini-web'], 'triage_ref': 'triage.md',
                'triage_sha256': triage_sha}
        e = entry('scene_sample', 'sample.mp4', '2026-11-24',
                  '2026-11-24', cold_review=cold)
        fired[('scene_sample', 'D14')] = any(
            'stills_review record' in x
            for x in errs('scene_sample', e))
        # D16: a scene_sample entry of an episode whose
        # topic is dated in the factual-review era, with no
        # factual_review block.
        record16 = {'schema': E.SCHEMA, 'episode': 'fixture',
                    'stage_rules': E.RULES_MARKER,
                    'stages': {'topic': {
                        'artifact': 'plan.md',
                        'date': '2026-12-05',
                        'recorded_by': 'test'}}}
        e = entry('scene_sample', 'sample.mp4', '2026-12-05',
                  '2026-12-05')
        fired[('scene_sample', 'D16')] = any(
            'factual_review record' in x for x in
            E.stage_rule_errors(record16, 'scene_sample', e,
                                base=base))
        # F7 / F8 on full_render.
        e = entry('full_render', 'full.mp4', '2026-11-22',
                  '2026-11-22')
        fired[('full_render', 'F7')] = any(
            'cold_review record' in x for x in errs('full_render', e))
        cold_full = dict(cold, file_sha256=hashlib.sha256(
            b'full.mp4-bytes').hexdigest())
        e = entry('full_render', 'full.mp4', '2026-11-24',
                  '2026-11-24', cold_review=cold_full)
        fired[('full_render', 'F8')] = any(
            'stills_review record' in x
            for x in errs('full_render', e))
        # F9: a full_render entry of the determinism era
        # whose bound render record carries no spot-check
        # outcome (here the artifact does not even resolve
        # to a readable render record).
        e = entry('full_render', 'full.mp4', '2026-12-07',
                  '2026-12-07')
        fired[('full_render', 'F9')] = any(
            '(F9)' in x for x in errs('full_render', e))
        want = {(stage, rule) for stage, rules
                in E.MACHINE_RULES.items() for rule in rules}
        self.assertEqual(set(fired), want)
        self.assertTrue(all(fired.values()), fired)


class D12Measurement(unittest.TestCase):
    """v2.12 item 6 (remainder): D12 is measured, not
    declared. The gate probes the samples file the
    scene-sample record binds by hash — 960x540, 30 fps,
    three 20-second windows at the beginning, middle and
    end — and fails on any disagreement between the
    record's declaration and the probe (the E12 shape:
    declared 1920x1080, marked done). Entries first
    sealed before 2026-12-04 keep the attestation form."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.samples = self.base / 'samples.mp4'
        self._encode(self.samples, '960x540', 60)
        self.samples_sha = hashlib.sha256(
            self.samples.read_bytes()).hexdigest()
        self.episode_s = 597.62

    @staticmethod
    def _encode(path, size, seconds):
        import subprocess
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
             '-i', f'color=c=black:s={size}:r=30:d={seconds}',
             '-c:v', 'libx264', '-preset', 'ultrafast',
             '-crf', '51', '-pix_fmt', 'yuv420p', str(path)],
            check=True)

    def _deliverable(self, **overrides):
        d = {'file': 'samples.mp4', 'sha256': self.samples_sha,
             'resolution': '960x540', 'fps': 30, 'frames': 1800,
             'duration_s': 60.0,
             'episode_duration_s': self.episode_s,
             'excerpts': [
                 {'start_s': 0.0, 'end_s': 20.0},
                 {'start_s': 288.81, 'end_s': 308.81},
                 {'start_s': 577.62, 'end_s': 597.62}]}
        d.update(overrides)
        return d

    def _entry(self, deliverable=None, sealed='2026-12-04',
               attestations=None):
        doc = {'deliverable': deliverable
               if deliverable is not None
               else self._deliverable()}
        raw = json.dumps(doc).encode()
        (self.base / 'scene-sample-record.json').write_bytes(raw)
        if attestations is None:
            # Measurement-era entries carry no D12
            # attestation (the helper adds the legacy
            # line; strip it, as governed D6 fixtures do).
            attestations = [a for a in attest('scene_sample')
                            if a['rule'] != 'D12']
        return {'artifact': 'scene-sample-record.json',
                'sha256': hashlib.sha256(raw).hexdigest(),
                'date': sealed, 'recorded_by': 'test',
                'sealed_on': sealed + 'T09:00:00+00:00',
                'attestations': attestations}

    def _d12_errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        errors = E.stage_rule_errors(
            record, 'scene_sample', entry, base=self.base)
        return [e for e in errors
                if e.startswith("stage 'scene_sample' D12")]

    def test_compliant_samples_measure_clean(self):
        self.assertEqual(self._d12_errors(self._entry()), [])

    def test_declared_1080p_against_540p_file_fails(self):
        entry = self._entry(self._deliverable(
            resolution='1920x1080'))
        errors = self._d12_errors(entry)
        self.assertTrue(any('declares resolution' in e
                            for e in errors), errors)

    def test_real_1080p_file_fails_the_rule(self):
        big = self.base / 'samples-1080.mp4'
        self._encode(big, '1920x1080', 2)
        sha = hashlib.sha256(big.read_bytes()).hexdigest()
        entry = self._entry(self._deliverable(
            file='samples-1080.mp4', sha256=sha,
            resolution='1920x1080', frames=60, duration_s=2.0))
        errors = self._d12_errors(entry)
        self.assertTrue(any('measure 1920x1080, not the '
                            '960x540' in e for e in errors),
                        errors)

    def test_missing_samples_file_is_blocked(self):
        entry = self._entry(self._deliverable(
            sha256='0' * 64))
        errors = self._d12_errors(entry)
        self.assertTrue(any('D12 is BLOCKED' in e
                            for e in errors), errors)

    def test_two_excerpt_windows_fail(self):
        entry = self._entry(self._deliverable(excerpts=[
            {'start_s': 0.0, 'end_s': 20.0},
            {'start_s': 577.62, 'end_s': 597.62}]))
        errors = self._d12_errors(entry)
        self.assertTrue(any('exactly three' in e
                            for e in errors), errors)

    def test_middle_window_off_centre_fails(self):
        entry = self._entry(self._deliverable(excerpts=[
            {'start_s': 0.0, 'end_s': 20.0},
            {'start_s': 100.0, 'end_s': 120.0},
            {'start_s': 577.62, 'end_s': 597.62}]))
        errors = self._d12_errors(entry)
        self.assertTrue(any('middle' in e for e in errors),
                        errors)

    def test_pre_era_entry_keeps_the_attestation_form(self):
        entry = self._entry(sealed='2026-12-03',
                            attestations=attest('scene_sample'))
        self.assertEqual(E._d12_machine_errors(
            entry, base=self.base), [])
        self.assertEqual(self._d12_errors(entry), [])


class SampleWebReviewRemoval(EpisodeStateFixture):
    """Programme item (m) (2026-12-05): the sample-stage
    web review is REMOVED for scene_sample entries dated
    on or after SAMPLE_WEB_REVIEW_REMOVED_FROM — the
    gates no longer require cold_review / stills_review
    at this stage and the recorder refuses them outright
    (the step is gone, not optional). Entries before the
    era verify exactly as before, and the full_render
    gates (F7/F8) are untouched at every date."""

    TRIAGE_TEXT = ('# Cold-review triage (fixture)\n\n'
                   '- 00:01 caption clipped — ACCEPTED: fixed '
                   'in the template.\n')

    def setUp(self):
        super().setUp()
        self.pin_clock('2026-12-06T12:00:00+00:00')
        (self.dir / 'cold-review-triage.md').write_text(
            self.TRIAGE_TEXT, encoding='utf-8')

    def record_through_voice(self):
        self.record_all()
        E.record_stage(self.state, 'text_lock', 'lock.json',
                       'test', '2026-11-19',
                       attestations=attest('text_lock'),
                       evidence=self.evidence_kit(),
                       backfill_register='W-BF')
        E.record_stage(self.state, 'voice', 'voice.mp3',
                       'test', '2026-11-19',
                       checks=self.voice_checks(),
                       attestations=attest('voice'),
                       backfill_register='W-BF')

    def review(self, name):
        return {'file_sha256': hashlib.sha256(
                    (name + '-bytes').encode()).hexdigest(),
                'routes': ['gemini-web', 'chatgpt-web'],
                'triage_ref': 'cold-review-triage.md',
                'triage_sha256': hashlib.sha256(
                    self.TRIAGE_TEXT.encode()).hexdigest()}

    def record_sample(self, day, **kw):
        kw.setdefault('preflight', 'preflight-record.json')
        atts = [a for a in attest('scene_sample')
                if a['rule'] != 'D6']
        E.record_stage(self.state, 'scene_sample',
                       'sample.mp4', 'test', day,
                       attestations=atts,
                       backfill_register='W-BF', **kw)

    def test_gate_new_era_scene_sample_needs_no_web_review(self):
        entry = {'date': '2026-12-06'}
        self.assertEqual(
            E._cold_review_errors('scene_sample', entry), [])
        self.assertEqual(
            E._stills_review_errors('scene_sample', entry), [])

    def test_gate_pre_era_scene_sample_still_blocks(self):
        entry = {'date': '2026-12-05'}
        cold = E._cold_review_errors('scene_sample', entry)
        stills = E._stills_review_errors('scene_sample', entry)
        self.assertTrue(any('D13' in e for e in cold), cold)
        self.assertTrue(any('D14' in e for e in stills), stills)

    def test_gate_undated_scene_sample_still_blocks(self):
        # Fail closed: an entry that cannot prove it was
        # made under the new path still owes the review.
        self.assertTrue(
            E._cold_review_errors('scene_sample', {}))
        self.assertTrue(
            E._stills_review_errors('scene_sample', {}))

    def test_gate_full_render_untouched_in_the_new_era(self):
        entry = {'date': '2026-12-06'}
        cold = E._cold_review_errors('full_render', entry)
        stills = E._stills_review_errors('full_render', entry)
        self.assertTrue(any('F7' in e for e in cold), cold)
        self.assertTrue(any('F8' in e for e in stills), stills)

    def test_recorder_refuses_cold_review_in_the_new_era(self):
        self.record_through_voice()
        with self.assertRaisesRegex(
                ValueError, 'removed, not made optional'):
            self.record_sample(
                '2026-12-06',
                cold_review=self.review('sample.mp4'),
                stills_review=self.stills_kit())

    def test_recorder_refuses_stills_review_in_the_new_era(self):
        self.record_through_voice()
        with self.assertRaisesRegex(
                ValueError, 'removed, not made optional'):
            self.record_sample(
                '2026-12-06',
                stills_review=self.stills_kit())

    def test_recorder_accepts_reviews_before_the_era(self):
        # The pre-era control runs under the pre-rootfix
        # clock, the ColdReviewGate shape: a chain sealed
        # in the new era would owe the 2026-12-05 root-fix
        # bindings this test is not about.
        self.pin_clock('2026-12-04T23:59:59+00:00')
        self.record_through_voice()
        self.record_sample(
            '2026-11-22',
            cold_review=self.review('sample.mp4'),
            stills_review=self.stills_kit())
        self.assertEqual(
            E.verify_stage(self.state, 'scene_sample'),
            'scene_sample')


class D12CompletionManifest(unittest.TestCase):
    """Programme item (e) (2026-12-05): for scene_sample
    entries dated on or after SAMPLE_MANIFEST_FROM the
    D12 seal consumes the sample build's ONE completion
    manifest — it recomputes the windows from the cue
    spans the manifest records (the shared
    sample_windows implementation), binds the manifest's
    measured output hash to the deliverable block, and
    cross-checks the manifest's cues hash against the
    bound preflight record's. Pre-era entries seal
    exactly as before."""

    SPANS = [{'span_start': 0.0, 'span_end': 100.0},
             {'span_start': 100.0, 'span_end': 288.81},
             {'span_start': 288.81, 'span_end': 308.81},
             {'span_start': 308.81, 'span_end': 597.62}]
    WINDOWS = [{'label': 'beginning', 'start_s': 0.0,
                'end_s': 20.0},
               {'label': 'middle', 'start_s': 288.81,
                'end_s': 308.81},
               {'label': 'end', 'start_s': 577.62,
                'end_s': 597.62}]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.samples = self.base / 'samples.mp4'
        D12Measurement._encode(self.samples, '960x540', 60)
        self.samples_sha = hashlib.sha256(
            self.samples.read_bytes()).hexdigest()
        self.episode_s = 597.62
        self.cues_sha = 'c' * 64

    def _manifest(self, windows=None, out_sha=None,
                  cues_sha=None):
        manifest = {
            'schema': 'timeledger.samples-completion-'
                      'manifest.v1',
            'episode_duration_s': self.episode_s,
            'inputs': {'cues': {
                'sha256': self.cues_sha if cues_sha is None
                else cues_sha,
                'spans': self.SPANS}},
            'windows': self.WINDOWS if windows is None
            else windows,
            'outputs': {'samples': {
                'sha256': self.samples_sha if out_sha is None
                else out_sha}}}
        raw = json.dumps(manifest).encode()
        (self.base / 'samples-manifest.json').write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def _deliverable(self, manifest_sha=None, **overrides):
        d = {'file': 'samples.mp4', 'sha256': self.samples_sha,
             'resolution': '960x540', 'fps': 30, 'frames': 1800,
             'duration_s': 60.0,
             'episode_duration_s': self.episode_s,
             'excerpts': [
                 {'start_s': w['start_s'], 'end_s': w['end_s']}
                 for w in self.WINDOWS]}
        if manifest_sha is not None:
            d['completion_manifest'] = {
                'file': 'samples-manifest.json',
                'sha256': manifest_sha}
        d.update(overrides)
        return d

    def _entry(self, deliverable, sealed='2026-12-06',
               **extra):
        doc = {'deliverable': deliverable}
        raw = json.dumps(doc).encode()
        (self.base / 'scene-sample-record.json').write_bytes(raw)
        attestations = [a for a in attest('scene_sample')
                        if a['rule'] != 'D12']
        entry = {'artifact': 'scene-sample-record.json',
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'date': sealed, 'recorded_by': 'test',
                 'sealed_on': sealed + 'T09:00:00+00:00',
                 'attestations': attestations}
        entry.update(extra)
        return entry

    def _d12_errors(self, entry):
        record = {'schema': E.SCHEMA, 'episode': 'fixture',
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        errors = E.stage_rule_errors(
            record, 'scene_sample', entry, base=self.base)
        return [e for e in errors
                if e.startswith("stage 'scene_sample' D12")]

    def test_valid_manifest_measures_clean(self):
        entry = self._entry(
            self._deliverable(manifest_sha=self._manifest()))
        self.assertEqual(self._d12_errors(entry), [])

    def test_missing_completion_manifest_is_blocked(self):
        entry = self._entry(self._deliverable())
        errors = self._d12_errors(entry)
        self.assertTrue(any('BLOCKED' in e
                            and 'completion manifest' in e
                            for e in errors), errors)

    def test_manifest_absent_from_packet_is_blocked(self):
        entry = self._entry(
            self._deliverable(manifest_sha='0' * 64))
        errors = self._d12_errors(entry)
        self.assertTrue(any('BLOCKED' in e
                            and 'not present in the packet' in e
                            for e in errors), errors)

    def test_tampered_manifest_windows_fail(self):
        windows = [dict(w) for w in self.WINDOWS]
        windows[1] = {'label': 'middle', 'start_s': 200.0,
                      'end_s': 220.0}
        entry = self._entry(self._deliverable(
            manifest_sha=self._manifest(windows=windows)))
        errors = self._d12_errors(entry)
        self.assertTrue(any('completion manifest' in e
                            and 'BLOCKED' not in e
                            for e in errors), errors)

    def test_manifest_output_hash_mismatch_fails(self):
        entry = self._entry(self._deliverable(
            manifest_sha=self._manifest(out_sha='0' * 64)))
        errors = self._d12_errors(entry)
        self.assertTrue(any('measured samples SHA-256' in e
                            for e in errors), errors)

    def test_declared_excerpts_diverging_from_manifest_fail(self):
        excerpts = [{'start_s': 0.0, 'end_s': 20.0},
                    {'start_s': 290.81, 'end_s': 310.81},
                    {'start_s': 577.62, 'end_s': 597.62}]
        entry = self._entry(self._deliverable(
            manifest_sha=self._manifest(), excerpts=excerpts))
        errors = self._d12_errors(entry)
        self.assertTrue(any('does not match the completion '
                            'manifest' in e for e in errors),
                        errors)

    def test_manifest_cues_hash_checked_against_preflight(self):
        pf = {'cues_sha256': 'd' * 64}
        raw = json.dumps(pf).encode()
        (self.base / 'preflight-record.json').write_bytes(raw)
        entry = self._entry(
            self._deliverable(manifest_sha=self._manifest()),
            preflight={'artifact': 'preflight-record.json',
                       'sha256': hashlib.sha256(
                           raw).hexdigest()})
        errors = self._d12_errors(entry)
        self.assertTrue(any('cues SHA-256' in e
                            for e in errors), errors)

    def test_pre_manifest_era_entry_needs_no_manifest(self):
        entry = self._entry(self._deliverable(),
                            sealed='2026-12-05')
        self.assertEqual(self._d12_errors(entry), [])

    def test_e15_long_middle_window_measures_clean(self):
        # The E15 shape (2026-12-06): one unbroken cue of
        # ~9.6 s straddles the middle window's target end,
        # so the builder's cue snap makes the middle window
        # 28.71 s and the samples file 68.71 s. The seal
        # judges the windows against compute_windows over
        # the manifest's cue spans and the total follows
        # from the windows — the set measures clean. Before
        # the fix the seal demanded exactly 20 s per excerpt
        # and 60 s in total and refused the builder's own
        # sanctioned output.
        spans = [{'span_start': a, 'span_end': b}
                 for a, b in [(0.0, 100.0), (100.0, 200.0),
                              (200.0, 285.8869),
                              (285.8869, 296.0),
                              (296.0, 304.9559),
                              (304.9559, 314.5959),
                              (314.5959, 450.0),
                              (450.0, 593.38)]]
        windows = [{'label': 'beginning', 'start_s': 0.0,
                    'end_s': 20.0},
                   {'label': 'middle', 'start_s': 285.8869,
                    'end_s': 314.5959},
                   {'label': 'end', 'start_s': 573.38,
                    'end_s': 593.38}]
        samples = self.base / 'samples-long.mp4'
        D12Measurement._encode(samples, '960x540', 68.71)
        samples_sha = hashlib.sha256(
            samples.read_bytes()).hexdigest()
        manifest = {
            'schema': 'timeledger.samples-completion-'
                      'manifest.v1',
            'episode_duration_s': 593.38,
            'inputs': {'cues': {'sha256': self.cues_sha,
                                'spans': spans}},
            'windows': windows,
            'outputs': {'samples': {'sha256': samples_sha}}}
        raw = json.dumps(manifest).encode()
        (self.base / 'samples-manifest.json').write_bytes(raw)
        manifest_sha = hashlib.sha256(raw).hexdigest()
        d = {'file': 'samples-long.mp4',
             'sha256': samples_sha,
             'resolution': '960x540', 'fps': 30,
             'frames': 2061, 'duration_s': 68.71,
             'episode_duration_s': 593.38,
             'excerpts': [
                 {'start_s': w['start_s'],
                  'end_s': w['end_s']} for w in windows],
             'completion_manifest': {
                 'file': 'samples-manifest.json',
                 'sha256': manifest_sha}}
        entry = self._entry(d)
        self.assertEqual(self._d12_errors(entry), [])


class AdjudicationPath(unittest.TestCase):
    """v2.12 item 6 (remainder): the named-FAIL adjudication
    path at the seal. A run-record entry released by ruling
    seals only when every part of the release verifies —
    the shared module's shape rules, the evidence by hash,
    the standing register row, the ticket binding — and an
    open checker-defect ticket from another episode blocks
    the seal (the fix is owed before the next episode)."""

    EP_RECORD = 'docs/ledger/task/e99-test/episode-state.json'

    def setUp(self):
        self._old_sentinel = os.environ.get(E.TEST_SENTINEL_ENV)
        os.environ[E.TEST_SENTINEL_ENV] = '1'
        self.addCleanup(self._restore_env, E.TEST_SENTINEL_ENV,
                        self._old_sentinel)
        self._old_register = os.environ.get(E.REGISTER_ENV)
        self.addCleanup(self._restore_env, E.REGISTER_ENV,
                        self._old_register)
        self._old_key = os.environ.get('TAL_SEAL_HMAC_KEY_FILE')
        self.addCleanup(self._restore_env,
                        'TAL_SEAL_HMAC_KEY_FILE', self._old_key)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.base = (self.root / 'docs' / 'ledger' / 'task'
                     / 'e99-test')
        self.base.mkdir(parents=True)
        self.record_path = self.root / self.EP_RECORD
        self.record_path.write_text('{}', encoding='utf-8')
        self.register_path = (self.root / 'docs'
                              / 'exceptions-register.json')
        os.environ[E.REGISTER_ENV] = str(self.register_path)
        key = self.root / 'throwaway-seal-key.txt'
        key.write_text('adjudication-fixture-key\n',
                       encoding='utf-8')
        os.environ['TAL_SEAL_HMAC_KEY_FILE'] = str(key)
        self.film_sha = hashlib.sha256(
            b'full.mp4-bytes').hexdigest()
        (self.base / 'full.mp4').write_bytes(b'full.mp4-bytes')
        # Hardened fixture (v2.12 hardening): the evidence
        # is a checker-produced frame capture named for
        # the shot; the regression case is a named test in
        # a repo file (at the fixture repo root, where the
        # seal resolves it); a closed ticket binds its fix
        # by hash to a repo file.
        self.ev_sha = hashlib.sha256(
            b'evidence-frame-bytes').hexdigest()
        (self.base / 'T1_01-frame.png').write_bytes(
            b'evidence-frame-bytes')
        reg_text = ('def test_highlight_oracle_regression():\n'
                    '    pass\n')
        (self.root / 'regression_tests.py').write_text(
            reg_text, encoding='utf-8')
        self.reg_sha = hashlib.sha256(
            reg_text.encode('utf-8')).hexdigest()
        tools = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
        self.checker_sha = hashlib.sha256(
            (tools / 'check_render.py').read_bytes()).hexdigest()
        self.bo_sha = hashlib.sha256(
            b'band-off-map-bytes').hexdigest()
        (self.base / 'band-off-segments.json').write_bytes(
            b'band-off-map-bytes')
        # Fixes 14/15: the seal resolves the checker and
        # the roster from the record's git commit — the
        # fixture root is a git repo whose history carries
        # byte-identical copies at the toolchain paths,
        # plus the episode record itself.
        fixture_tools = (self.root / 'TOOLCHAIN'
                         / 'FROZEN_FORMAT_V1' / 'tools')
        fixture_tools.mkdir(parents=True)
        (fixture_tools / 'check_render.py').write_bytes(
            (tools / 'check_render.py').read_bytes())
        (fixture_tools / 'council_roster.json').write_bytes(
            (tools / 'council_roster.json').read_bytes())
        def _git(*a):
            subprocess.run(['git', '-C', str(self.root), *a],
                           check=True, capture_output=True)
        _git('init', '-q')
        _git('add', '-A')
        _git('-c', 'user.email=fixture@test', '-c',
             'user.name=fixture', 'commit', '-qm', 'fixture')
        self.detail = ('highlight proof T1_01: band '
                       'measurement incomplete')
        self.detail_sha = hashlib.sha256(
            self.detail.encode('utf-8')).hexdigest()
        self.ticket_dir = (self.root / 'docs' / 'ledger'
                           / 'checker-defects')
        self.ticket_dir.mkdir(parents=True)

    @staticmethod
    def _restore_env(name, old):
        if old is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = old

    def _ticket_bytes(self, tid='E99-CD1', episode_record=None,
                      status='open'):
        doc = {'id': tid, 'episode': 'E99',
               'episode_record': episode_record or self.EP_RECORD,
               'check': 'check_render:D:T1_01:highlight',
               'checker': {'tool': 'check_render.py',
                           'sha256': 'a' * 64},
               'root_cause': 'fixture root cause',
               'regression_case': {
                   'artifact': 'regression_tests.py::'
                               'test_highlight_oracle_regression',
                   'sha256': self.reg_sha},
               'register_id': 'E99-ADJ1', 'status': status,
               'opened_on': '2026-12-04'}
        if status != 'open':
            # Fix 16: closure binds a NAMED regression
            # test in the tree, not any file.
            doc['fix'] = {
                'artifact': 'regression_tests.py::'
                            'test_highlight_oracle_regression',
                'sha256': self.reg_sha}
        return (json.dumps(doc, indent=1, sort_keys=True)
                + '\n').encode('utf-8')

    def _release(self, **overrides):
        ticket = self._ticket_bytes()
        (self.ticket_dir / 'E99-CD1.json').write_bytes(ticket)
        seats = E._adjudication().load_roster()['seats']
        release = {
            'gate': 'check_render',
            'check_id': 'D:T1_01:highlight',
            'checker': {'tool': 'check_render.py',
                        'sha256': self.checker_sha},
            'film_sha256': self.film_sha,
            'shot_id': 'T1_01',
            'evidence': [{'artifact': 'T1_01-frame.png',
                          'sha256': self.ev_sha}],
            'root_cause': 'the oracle borrowed the next '
                          "shot's first frame",
            'regression_case': {
                'artifact': 'regression_tests.py::'
                            'test_highlight_oracle_regression',
                'sha256': self.reg_sha},
            'seated_voices': list(seats),
            'sign_off': {'owner': 'ACCEPT',
                         'voices': {s: 'ACCEPT' for s in seats}},
            'recorded_on': '2026-12-04',
            'expires': '2027-03-04',
            'detail_sha256': self.detail_sha,
            'register_id': 'E99-ADJ1',
            'checker_defect_ticket': {
                'id': 'E99-CD1',
                'artifact': 'docs/ledger/checker-defects/'
                            'E99-CD1.json',
                'sha256': hashlib.sha256(ticket).hexdigest()}}
        release.update(overrides)
        return release

    def _build(self, release=None, rows='default',
               entry_extra=None, identity=True,
               with_release=True, band_off='bound',
               record_extra=None):
        if rows == 'default':
            rows = [{'id': 'E99-ADJ1',
                     'rule': 'check_render:D:T1_01:highlight',
                     'path': self.EP_RECORD,
                     'reason': 'fixture release row',
                     'owner': 'Nikita',
                     'expires': '2027-03-04'}]
        self.register_path.write_text(json.dumps(
            {'version': 1, 'exceptions': rows}),
            encoding='utf-8')
        import importlib.util
        tools = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
        spec = importlib.util.spec_from_file_location(
            'render_chunks', tools / 'render_chunks.py')
        rc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rc)
        outcomes = [{
            'gate': 'final_gates',
            'check_id': 'final_gates:final', 'section': '',
            'outcome': 'PASS', 'file_sha256': self.film_sha,
            'spec_sha256': E._in_force_spec_sha256()}]
        if identity:
            if band_off == 'swapped':
                (self.base
                 / 'band-off-segments.json').write_bytes(
                    b'swapped-map-bytes')
            outcomes.append({
                'gate': 'check_render',
                'check_id': 'check_render:checker', 'section': '',
                'outcome': 'PASS',
                'checker_sha256': self.checker_sha,
                'film_sha256': self.film_sha,
                'band_off_sha256': self.bo_sha,
                'detail': 'checker identity bound by the '
                          'driver (fixture, v2.12 hardening '
                          'fixes 9/12)'})
        if release is not None:
            entry = {'gate': 'check_render',
                     'check_id': 'D:T1_01:highlight',
                     'section': 'D',
                     'outcome': 'released_by_ruling',
                     'original_outcome': 'FAIL',
                     'detail': self.detail}
            if with_release:
                entry['release'] = release
            if entry_extra:
                entry.update(entry_extra)
            outcomes.append(entry)
        rr_path = self.base / 'run-record.json'
        if rr_path.exists():
            rr_path.unlink()
        rc.record_gate_outcomes(rr_path, outcomes)
        if record_extra:
            doc = json.loads(rr_path.read_text(
                encoding='utf-8'))
            doc.update(record_extra)
            rc._write_run_record(rr_path, doc)
        run_raw = rr_path.read_bytes()
        (self.base / 'full-render-record.json').write_text(
            json.dumps({'deliverable': {
                            'file': 'full.mp4',
                            'sha256': self.film_sha},
                        'run_record': {
                            'artifact': 'run-record.json',
                            'sha256': hashlib.sha256(
                                run_raw).hexdigest()}}),
            encoding='utf-8')
        return {'artifact': 'full-render-record.json',
                'sha256': hashlib.sha256(
                    (self.base
                     / 'full-render-record.json').read_bytes()
                ).hexdigest(),
                'date': '2026-12-04',
                'sealed_on': '2026-12-04T10:00:00+00:00',
                'recorded_by': 'test'}

    def _errors(self, **kw):
        entry = self._build(**kw)
        return E._final_gates_binding_errors(
            entry, self.base, record_path=self.record_path)

    def test_valid_release_seals_clean(self):
        self.assertEqual(self._errors(release=self._release()),
                         [])

    # Programme item (b) — gate_outcomes classes at the
    # seal: a class-carrying release stands only with the
    # record's own class table entry, hash recomputed.
    def _class_release(self, **overrides):
        adj = E._adjudication()
        release = self._release()
        release['checker_run'] = {
            'shotlist': 'cr-shotlist.json',
            'manifest': 'cr-manifest.json'}
        release['class_key'] = ('check_render:highlight:'
                                'oracle-borrowed-frame')
        release['class_covers'] = ['D:T1_01:highlight']
        release.update(overrides)
        release['class_sha256'] = adj.class_sha256(release)
        return release

    def _class_table(self, release, **row_overrides):
        row = {'class_key': release['class_key'],
               'gate': 'check_render', 'metric': 'highlight',
               'covers': ['D:T1_01:highlight'],
               'root_cause': release['root_cause'],
               'register_ids': ['E99-ADJ1'],
               'class_sha256': release['class_sha256']}
        row.update(row_overrides)
        return {'gate_outcome_classes': [row]}

    def test_class_release_seals_clean(self):
        release = self._class_release()
        errors = self._errors(
            release=release,
            record_extra=self._class_table(release))
        self.assertEqual(errors, [])

    def test_class_release_without_table_blocks(self):
        errors = self._errors(release=self._class_release())
        self.assertTrue(any('gate_outcome_classes' in e
                            for e in errors), errors)

    def test_class_hash_mismatch_blocks(self):
        release = self._class_release()
        errors = self._errors(
            release=release,
            record_extra=self._class_table(
                release, class_sha256='0' * 64))
        self.assertTrue(any('class' in e for e in errors),
                        errors)

    def test_class_cover_omitting_the_check_blocks(self):
        release = self._class_release(
            class_covers=['D:T1_02:highlight'])
        errors = self._errors(
            release=release,
            record_extra=self._class_table(release))
        self.assertTrue(any('class' in e for e in errors),
                        errors)

    def test_tampered_sign_off_blocks(self):
        release = self._release()
        release['sign_off'] = {
            'owner': 'ABSTAIN',
            'voices': {'Xingchi': 'ACCEPT', 'Duck': 'ACCEPT'}}
        errors = self._errors(release=release)
        self.assertTrue(any('sign-off' in e for e in errors),
                        errors)

    def test_removed_register_row_blocks(self):
        errors = self._errors(release=self._release(), rows=[])
        self.assertTrue(any('does not stand' in e
                            for e in errors), errors)

    def test_release_naming_another_check_blocks(self):
        release = self._release(check_id='D:T1_02:highlight')
        errors = self._errors(release=release)
        self.assertTrue(any('different check' in e
                            for e in errors), errors)

    def test_controlled_release_without_ticket_blocks(self):
        release = self._release(checker_defect_ticket=None)
        errors = self._errors(release=release)
        self.assertTrue(any('checker-defect ticket' in e
                            for e in errors), errors)

    def test_missing_evidence_file_blocks(self):
        errors = self._errors(release=self._release())
        self.assertEqual(errors, [])
        (self.base / 'T1_01-frame.png').unlink()
        errors = self._errors(release=self._release())
        self.assertTrue(any('not present in the packet by '
                            'hash' in e for e in errors), errors)

    def test_hidden_original_fail_blocks(self):
        errors = self._errors(
            release=self._release(),
            entry_extra={'original_outcome': 'PASS'})
        self.assertTrue(any('original FAIL' in e
                            for e in errors), errors)

    def test_open_ticket_from_another_episode_blocks(self):
        self.assertEqual(self._errors(release=self._release()),
                         [])
        other = self._ticket_bytes(
            tid='E98-CD1',
            episode_record='docs/ledger/task/e98-other/'
                           'episode-state.json')
        (self.ticket_dir / 'E98-CD1.json').write_bytes(other)
        errors = self._errors(release=self._release())
        self.assertTrue(any('still open' in e for e in errors),
                        errors)

    def test_fixed_ticket_from_another_episode_passes(self):
        fixed = self._ticket_bytes(
            tid='E98-CD1',
            episode_record='docs/ledger/task/e98-other/'
                           'episode-state.json',
            status='fixed')
        (self.ticket_dir / 'E98-CD1.json').write_bytes(fixed)
        self.assertEqual(self._errors(release=self._release()),
                         [])

    def test_hash_gate_is_unreleasable_in_the_module(self):
        adj = E._adjudication()
        release = self._release(gate='final_gates',
                                check_id='final_gates:final')
        problems = adj.validate_release(
            release, film_sha256=self.film_sha,
            require_bindings=True)
        self.assertTrue(any('allowlist' in p
                            for p in problems), problems)

    # ---- hardening (2026-12-03 red-team constructions) ----

    def test_fabricated_release_for_genuine_fail_blocks(self):
        """Construction 1 verbatim in spirit: shot_id of a
        different shot, the film itself as evidence and
        regression, one invented voice, 2099 expiry — every
        lie must refuse (it applied and sealed pre-fix)."""
        release = self._release(
            shot_id='T1_99',
            evidence=[{'artifact': 'full.mp4',
                       'sha256': self.film_sha}],
            regression_case={'artifact': 'full.mp4',
                             'sha256': self.film_sha},
            seated_voices=['A'],
            sign_off={'owner': 'ACCEPT',
                      'voices': {'A': 'ACCEPT'}},
            expires='2099-12-31')
        errors = self._errors(release=release)
        self.assertTrue(errors)
        self.assertTrue(any('shot' in e for e in errors),
                        errors)
        self.assertTrue(any('sign-off' in e or 'roster' in e
                            for e in errors), errors)
        self.assertTrue(any('90 days' in e or 'evidence' in e
                            for e in errors), errors)

    def test_join_proof_packet_identity_is_unreleasable(self):
        """Construction 1b: an integrity FAIL whose id has
        no denylist token was releasable pre-fix."""
        adj = E._adjudication()
        release = self._release(gate='join_proof',
                                check_id='SegA:packet-identity')
        problems = adj.validate_release(
            release, film_sha256=self.film_sha,
            require_bindings=True)
        self.assertTrue(any('allowlist' in p
                            for p in problems), problems)

    def test_wrong_checker_tool_blocks(self):
        """Construction 1c: checker = seal_key.py with its
        real hash passed pre-fix."""
        import hashlib as _h
        tools = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
        seal_sha = _h.sha256(
            (tools / 'seal_key.py').read_bytes()).hexdigest()
        release = self._release(checker={
            'tool': 'seal_key.py', 'sha256': seal_sha})
        errors = self._errors(release=release)
        self.assertTrue(any('check_render.py' in e
                            for e in errors), errors)

    def test_seal_without_check_render_blocks(self):
        """Construction 2a: no check_render entry at all
        sealed clean pre-fix."""
        errors = self._errors(release=None, identity=False)
        self.assertTrue(any('no check_render gate entry' in e
                            for e in errors), errors)

    def test_detail_edited_after_release_blocks(self):
        """Fix 10: the release binds the detail's hash; an
        edited detail (record re-signed over it) breaks."""
        errors = self._errors(
            release=self._release(),
            entry_extra={'detail': 'rewritten detail'})
        self.assertTrue(any('detail_sha256' in e
                            for e in errors), errors)

    def test_ticket_status_flip_without_fix_blocks(self):
        """Construction 4b: a bare status flip closed the
        ticket pre-fix; now a non-open ticket needs a
        hash-linked fix binding."""
        self.assertEqual(self._errors(release=self._release()),
                         [])
        doc = json.loads(self._ticket_bytes(
            tid='E98-CD1',
            episode_record='docs/ledger/task/e98-other/'
                           'episode-state.json',
            status='fixed'))
        del doc['fix']
        raw = (json.dumps(doc, indent=1, sort_keys=True)
               + '\n').encode('utf-8')
        (self.ticket_dir / 'E98-CD1.json').write_bytes(raw)
        errors = self._errors(release=self._release())
        self.assertTrue(any('closure does not stand' in e
                            for e in errors), errors)

    def test_legacy_adjudicated_entry_blocks(self):
        """Construction 5: an ADJUDICATED entry with no
        hardened release sealed clean pre-fix."""
        errors = self._errors(
            release=self._release(), with_release=False,
            entry_extra={'outcome': 'ADJUDICATED'})
        self.assertTrue(any('ADJUDICATED' in e
                            for e in errors), errors)

    def test_swapped_band_off_map_blocks(self):
        """Fix 12: the identity entry binds the band-off
        map's hash; a swapped map in the packet (different
        bytes) fails the seal."""
        self.assertEqual(self._errors(release=self._release()),
                         [])
        errors = self._errors(release=self._release(),
                              band_off='swapped')
        self.assertTrue(any('band-off' in e for e in errors),
                        errors)

    def test_ticket_fix_must_name_a_test(self):
        """Fix 16: a ticket closed by a binding to a plain
        file (no named test) does not stand."""
        doc = json.loads(self._ticket_bytes(
            tid='E98-CD1',
            episode_record='docs/ledger/task/e98-other/'
                           'episode-state.json',
            status='fixed'))
        doc['fix'] = {'artifact': 'regression_tests.py',
                      'sha256': self.reg_sha}
        raw = (json.dumps(doc, indent=1, sort_keys=True)
               + '\n').encode('utf-8')
        (self.ticket_dir / 'E98-CD1.json').write_bytes(raw)
        errors = self._errors(release=self._release())
        self.assertTrue(any('closure does not stand' in e
                            for e in errors), errors)

    def test_deleted_bound_ticket_blocks(self):
        """Fix 7: deleting the ticket a release binds
        fails the seal (the binding no longer resolves)."""
        release = self._release()
        self.assertEqual(self._errors(release=release), [])
        (self.ticket_dir / 'E99-CD1.json').unlink()
        errors = self._errors(release=release)
        self.assertTrue(any('ticket' in e for e in errors),
                        errors)


class VerifyAndSignBridge(unittest.TestCase):
    """Programme item (b) — the verify-and-sign bridge:
    a remote (unsigned) run record is signed locally
    only after the seal's own verification passes
    against the actual film. A tampered film, a
    mismatched preflight binding, or a failing gate
    outcome refuses, with the reason named."""

    def setUp(self):
        self._old_key = os.environ.get('TAL_SEAL_HMAC_KEY_FILE')
        self.addCleanup(self._restore_env,
                        'TAL_SEAL_HMAC_KEY_FILE', self._old_key)
        self._old_register = os.environ.get(E.REGISTER_ENV)
        self.addCleanup(self._restore_env, E.REGISTER_ENV,
                        self._old_register)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.packet = (self.root / 'docs' / 'ledger' / 'task'
                       / 'e99-test')
        self.packet.mkdir(parents=True)
        key = self.root / 'throwaway-seal-key.txt'
        key.write_text('bridge-fixture-key\n', encoding='utf-8')
        os.environ['TAL_SEAL_HMAC_KEY_FILE'] = str(key)
        register = (self.root / 'docs'
                    / 'exceptions-register.json')
        register.write_text(json.dumps(
            {'version': 1, 'exceptions': []}), encoding='utf-8')
        os.environ[E.REGISTER_ENV] = str(register)
        self.film_bytes = b'bridge-film-bytes'
        self.film_sha = hashlib.sha256(
            self.film_bytes).hexdigest()
        self.film_path = self.packet / 'final.mp4'
        self.film_path.write_bytes(self.film_bytes)
        tools = ROOT / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
        self.checker_sha = hashlib.sha256(
            (tools / 'check_render.py').read_bytes()).hexdigest()
        self.bo_sha = hashlib.sha256(
            b'bridge-band-off-map').hexdigest()
        (self.packet / 'band-off-segments.json').write_bytes(
            b'bridge-band-off-map')
        pf = {'layers': {'stills': 'PASS'}}
        canon = (json.dumps(pf, sort_keys=True,
                            ensure_ascii=False, indent=2,
                            allow_nan=False)
                 + '\n').encode('utf-8')
        pf['record_sha256'] = hashlib.sha256(
            canon).hexdigest()
        pf_bytes = (json.dumps(pf, indent=1)
                    + '\n').encode('utf-8')
        (self.packet / 'preflight-record.json').write_bytes(
            pf_bytes)
        self.pf_sha = hashlib.sha256(pf_bytes).hexdigest()

    @staticmethod
    def _restore_env(name, old):
        if old is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = old

    def _record(self, mutate=None):
        record = {'gate_outcomes': [
            {'gate': 'check_render',
             'check_id': 'check_render:checker',
             'outcome': 'PASS',
             'checker_sha256': self.checker_sha,
             'film_sha256': self.film_sha,
             'band_off_sha256': self.bo_sha},
            {'gate': 'check_render',
             'check_id': 'D:T1_01:highlight',
             'outcome': 'PASS'},
            {'gate': 'final_gates',
             'check_id': 'final_gates:final',
             'outcome': 'PASS',
             'file_sha256': self.film_sha,
             'spec_sha256': E._in_force_spec_sha256(),
             'preflight_sha256': self.pf_sha}],
            'phases': []}
        if mutate:
            mutate(record)
        path = self.packet / 'run-record.json'
        path.write_text(json.dumps(record, indent=1) + '\n',
                        encoding='utf-8')
        return path

    def _bridge(self, record_path, film_path=None):
        import verify_and_sign_run_record as B
        return B.verify_and_sign(
            record_path, film_path or self.film_path,
            self.packet)

    def test_verified_record_is_signed_and_seals(self):
        path = self._record()
        ok, lines = self._bridge(path)
        self.assertTrue(ok, lines)
        doc = json.loads(path.read_text(encoding='utf-8'))
        verified, why = E._seal_key().verify_record(doc)
        self.assertTrue(verified, why)
        # Seal consumption: the full_render binding checks
        # accept the bridge-signed record end to end.
        (self.packet / 'full-render-record.json').write_text(
            json.dumps({'deliverable': {
                            'file': 'final.mp4',
                            'sha256': self.film_sha},
                        'run_record': {
                            'artifact': 'run-record.json',
                            'sha256': hashlib.sha256(
                                path.read_bytes()).hexdigest()}}),
            encoding='utf-8')
        entry = {'artifact': 'full-render-record.json',
                 'sha256': hashlib.sha256(
                     (self.packet
                      / 'full-render-record.json').read_bytes()
                 ).hexdigest(),
                 'date': '2026-12-05',
                 'sealed_on': '2026-12-05T10:00:00+00:00',
                 'recorded_by': 'test'}
        record_path = (self.root / 'docs' / 'ledger' / 'task'
                       / 'e99-test' / 'episode-state.json')
        record_path.write_text('{}', encoding='utf-8')
        errors = E._final_gates_binding_errors(
            entry, self.packet, record_path=record_path)
        self.assertEqual(errors, [])

    def test_tampered_film_refuses(self):
        path = self._record()
        self.film_path.write_bytes(b'tampered-film-bytes')
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('film hash mismatch' in line
                            for line in lines), lines)
        doc = json.loads(path.read_text(encoding='utf-8'))
        self.assertNotIn('record_hmac', doc)

    def test_mismatched_preflight_binding_refuses(self):
        def mutate(record):
            for e in record['gate_outcomes']:
                if e['check_id'] == 'final_gates:final':
                    e['preflight_sha256'] = \
                        hashlib.sha256(b'other').hexdigest()
        path = self._record(mutate)
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('preflight' in line
                            for line in lines), lines)

    def test_failing_gate_outcome_refuses(self):
        def mutate(record):
            record['gate_outcomes'].append(
                {'gate': 'check_render',
                 'check_id': 'A:T1_01:doc_zoom_centre',
                 'outcome': 'FAIL',
                 'detail': 'a genuine failure'})
        path = self._record(mutate)
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('blocking state' in line
                            for line in lines), lines)

    def test_failing_final_gates_refuses(self):
        def mutate(record):
            for e in record['gate_outcomes']:
                if e['check_id'] == 'final_gates:final':
                    e['outcome'] = 'FAIL'
        path = self._record(mutate)
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('final_gates outcome' in line
                            for line in lines), lines)

    def test_already_signed_record_refuses(self):
        path = self._record()
        ok, _lines = self._bridge(path)
        self.assertTrue(ok)
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('already signed' in line
                            for line in lines), lines)

    def test_forged_signature_refuses(self):
        def mutate(record):
            record['record_hmac'] = '0' * 64
        path = self._record(mutate)
        ok, lines = self._bridge(path)
        self.assertFalse(ok)
        self.assertTrue(any('does not verify' in line
                            for line in lines), lines)

    def test_film_outside_the_packet_refuses(self):
        path = self._record()
        outside = self.root / 'elsewhere.mp4'
        outside.write_bytes(self.film_bytes)
        (self.packet / 'final.mp4').unlink()
        ok, lines = self._bridge(path, film_path=outside)
        self.assertFalse(ok)
        self.assertTrue(any('no file present in the packet'
                            in line for line in lines), lines)


class AudioSealEraTests(unittest.TestCase):
    """Verification round 2, item 10: from episode 15 the
    full_render seal requires the audio-denylist scan's
    verdict over the packet's audio, read from the bound
    preflight record's layers. Absence (NO_AUDIO or no
    audio layer) is INCOMPLETE, never a silent skip;
    FAIL refuses; E14 is grandfathered by the era key."""

    def _errors(self, episode, audio_state):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pf = {'window_gates': {}, 'layers': {}}
            if audio_state is not None:
                pf['layers']['audio_denylist'] = audio_state
            data = json.dumps(pf).encode()
            (base / 'preflight-record.json').write_bytes(data)
            entry = {'date': '2026-12-10',
                     'preflight': {
                         'artifact': 'preflight-record.json',
                         'sha256': hashlib.sha256(
                             data).hexdigest()}}
            record = {'episode': episode, 'stages': {}}
            return E._full_render_preflight_errors(
                record, entry, base)

    def test_e15_audio_pass_seals(self):
        self.assertEqual(
            self._errors('e15-bank-holiday', 'PASS'), [])

    def test_e15_audio_no_audio_is_incomplete(self):
        errs = self._errors('e15-bank-holiday', 'NO_AUDIO')
        self.assertEqual(len(errs), 1)
        self.assertTrue(
            E._check_runner().is_incomplete_marker(errs[0]),
            errs)

    def test_e15_audio_layer_missing_is_incomplete(self):
        errs = self._errors('e15-bank-holiday', None)
        self.assertEqual(len(errs), 1)
        self.assertTrue(
            E._check_runner().is_incomplete_marker(errs[0]),
            errs)

    def test_e15_audio_fail_refuses(self):
        errs = self._errors('e15-bank-holiday', 'FAIL')
        self.assertEqual(len(errs), 1)
        self.assertIn('audio-denylist', errs[0])
        self.assertFalse(
            E._check_runner().is_incomplete_marker(errs[0]),
            errs)

    def test_e14_no_audio_is_grandfathered(self):
        self.assertEqual(
            self._errors('e14-panic-1893', 'NO_AUDIO'), [])


class DeterminismGateF9(unittest.TestCase):
    """Programme item (g), lib-2.17: the full_render F9
    machine rule — the render record bound as the stage
    artifact must carry a determinism_check / spot-check
    PASS with at least one probe compared, for entries
    dated on/after E.DETERMINISM_GATE_FROM."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.base = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def _entry(self, outcomes, date='2026-12-07'):
        record = {'gate_outcomes': outcomes}
        (self.base / 'render-record.json').write_text(
            json.dumps(record))
        return {'artifact': 'render-record.json', 'date': date}

    @staticmethod
    def _det(outcome, compared=None):
        e = {'gate': 'determinism_check',
             'check_id': 'spot-check', 'section': '',
             'outcome': outcome, 'detail': ''}
        if compared is not None:
            e['probes_compared'] = compared
        return e

    def test_pass_with_probes_compared_stands(self):
        entry = self._entry([self._det('PASS', 76)])
        self.assertEqual(
            E._f9_determinism_errors(entry, self.base), [])

    def test_fail_outcome_blocks(self):
        entry = self._entry([self._det('FAIL', 76)])
        errors = E._f9_determinism_errors(entry, self.base)
        self.assertEqual(len(errors), 1)
        self.assertIn('F9', errors[0])

    def test_missing_outcome_blocks(self):
        entry = self._entry([])
        errors = E._f9_determinism_errors(entry, self.base)
        self.assertEqual(len(errors), 1)
        self.assertIn('BLOCKED', errors[0])

    def test_pass_without_probes_compared_blocks(self):
        entry = self._entry([self._det('PASS', 0)])
        errors = E._f9_determinism_errors(entry, self.base)
        self.assertEqual(len(errors), 1)
        self.assertIn('F9', errors[0])

    def test_pre_era_entry_is_not_judged(self):
        entry = self._entry([self._det('FAIL', 76)],
                            date='2026-12-05')
        self.assertEqual(
            E._f9_determinism_errors(entry, self.base), [])

    def test_unreadable_artifact_blocks(self):
        entry = {'artifact': 'no-such-record.json',
                 'date': '2026-12-07'}
        errors = E._f9_determinism_errors(entry, self.base)
        self.assertEqual(len(errors), 1)
        self.assertIn('BLOCKED', errors[0])


class EraRekeyDualKey(unittest.TestCase):
    """Programme item (k): era activations are keyed on the
    EPISODE NUMBER wherever the record carries an episode
    identity; the calendar date survives only as the
    fallback for identity-less records, with each
    mechanism's existing fail-closed polarity. These tests
    hold the dates BEFORE every threshold, so only the
    episode key can fire — a rule activated by episode
    number fires at its episode and not before, and an
    episode key also overrides a post-threshold date in
    the other direction (the episode decides, both ways).
    """

    PRE_ERA = '2026-11-20'  # before every converted date

    def _entry(self, **overrides):
        entry = {'date': self.PRE_ERA,
                 'sealed_on': self.PRE_ERA + 'T09:00:00+00:00'}
        entry.update(overrides)
        return entry

    def test_helper_episode_key_decides_both_ways(self):
        from datetime import date
        pre = date(2026, 11, 20)
        # Episode at/after the threshold fires on a
        # pre-threshold date; before it does not.
        self.assertTrue(E._era_reached(
            pre, '2026-12-04', 15, 14, False))
        self.assertFalse(E._era_reached(
            pre, '2026-12-04', 13, 14, False))
        # The episode key also overrides a post-threshold
        # date: episode 13 stays out of a from-14 rule even
        # when the record's date is past the old date key.
        self.assertFalse(E._era_reached(
            date(2026, 12, 5), '2026-12-04', 13, 14, False))
        # Identity-less records keep the date verdict, with
        # the caller's fail-closed polarity on a missing
        # date.
        self.assertFalse(E._era_reached(
            pre, '2026-12-04', None, 14, False))
        self.assertTrue(E._era_reached(
            date(2026, 12, 5), '2026-12-04', None, 14, False))
        self.assertTrue(E._era_reached(
            None, '2026-12-04', None, 14, True))
        self.assertFalse(E._era_reached(
            None, '2026-12-04', None, 14, False))

    def test_d12_machine_fires_by_episode_not_date(self):
        entry = self._entry()
        self.assertTrue(E._d12_is_machine(
            entry, ep_num=15))
        self.assertTrue(E._d12_is_machine(
            entry, ep_num=14))
        self.assertFalse(E._d12_is_machine(
            entry, ep_num=13))
        # No episode identity: the date decides, as before.
        self.assertFalse(E._d12_is_machine(entry))
        self.assertTrue(E._d12_is_machine(
            self._entry(date='2026-12-05',
                        sealed_on='2026-12-05T09:00:00+00:00')))

    def test_sample_manifest_binds_by_episode_not_date(self):
        entry = self._entry()
        self.assertTrue(E._sample_manifest_binds(
            entry, ep_num=15))
        self.assertFalse(E._sample_manifest_binds(
            entry, ep_num=14))
        self.assertFalse(E._sample_manifest_binds(entry))

    def test_f9_fires_by_episode_not_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / 'render-record.json').write_text(
                json.dumps({'gate_outcomes': [
                    {'gate': 'determinism_check',
                     'check_id': 'spot-check', 'section': '',
                     'outcome': 'FAIL', 'detail': '',
                     'probes_compared': 76}]}))
            # Dated 2026-12-05: before the date key
            # (2026-12-06), inside the episode key (15).
            entry = {'artifact': 'render-record.json',
                     'date': '2026-12-05'}
            errors = E._f9_determinism_errors(
                entry, base, ep_num=15)
            self.assertEqual(len(errors), 1)
            self.assertIn('F9', errors[0])
            self.assertEqual(E._f9_determinism_errors(
                entry, base, ep_num=14), [])
            self.assertEqual(E._f9_determinism_errors(
                entry, base), [])

    def test_stage_level_d12_kept_out_of_e15_attestation(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            raw = json.dumps({'deliverable': {}}).encode()
            (base / 'scene-sample-record.json').write_bytes(raw)
            entry = self._entry(
                artifact='scene-sample-record.json',
                sha256=hashlib.sha256(raw).hexdigest(),
                recorded_by='test',
                attestations=attest('scene_sample'))

            def d12_lines(episode):
                record = {'schema': E.SCHEMA,
                          'episode': episode,
                          'stage_rules': E.RULES_MARKER,
                          'stages': {}}
                errors = E.stage_rule_errors(
                    record, 'scene_sample', entry, base=base)
                return [e for e in errors if e.startswith(
                    "stage 'scene_sample' D12")]

            # E15 on a pre-era date: D12 is a machine rule
            # by the episode key, so the entry is judged
            # (and BLOCKED here — no measurable samples).
            self.assertTrue(d12_lines('e15-bank-holiday'))
            # E13 on the same date: D12 stays an
            # attestation, exactly as its sealed records
            # were judged.
            self.assertEqual(d12_lines('e13-eo-6102'), [])

    def test_render_chunks_determinism_governed_by_episode(self):
        tools = ROOT / 'TOOLCHAIN/FROZEN_FORMAT_V1/tools'
        sys.path.insert(0, str(tools))
        try:
            import render_chunks
        finally:
            sys.path.remove(str(tools))
        governed = render_chunks._determinism_governed
        # The episode key decides when the record carries
        # one — in both directions against the date.
        self.assertTrue(governed(
            {'episode': 15,
             'created': '2026-12-01T00:00:00+00:00'}))
        self.assertFalse(governed(
            {'episode': 14,
             'created': '2026-12-07T00:00:00+00:00'}))
        # Pre-existing records carry no episode field: the
        # created date decides, and an undated record
        # fails closed (governed).
        self.assertTrue(governed(
            {'created': '2026-12-07T00:00:00+00:00'}))
        self.assertFalse(governed(
            {'created': '2026-12-01T00:00:00+00:00'}))
        self.assertTrue(governed({}))


class AudioSealAbsentIdentityRound6(unittest.TestCase):
    """Round 6 (re-attack A classes 3+4): the audio
    seal keys on the era helper. Before this round the
    requirement read `ep_num is not None and
    ep_num >= 15`, so a record named 'ep15-bank-holiday'
    or 'e15_bank_holiday' (no e(\\d+) match) skipped it
    entirely. Now the episode number decides when the
    record carries one; an identity-less record falls
    back to its entry date — a current-era production
    is dated in the era whatever its directory is
    named — and a pre-era identity-less record keeps
    its grandfathering."""

    def _errors(self, episode, audio_state,
                date='2026-12-10'):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pf = {'window_gates': {}, 'layers': {}}
            if audio_state is not None:
                pf['layers']['audio_denylist'] = audio_state
            data = json.dumps(pf).encode()
            (base / 'preflight-record.json').write_bytes(data)
            entry = {'date': date,
                     'preflight': {
                         'artifact': 'preflight-record.json',
                         'sha256': hashlib.sha256(
                             data).hexdigest()}}
            record = {'episode': episode, 'stages': {}}
            return E._full_render_preflight_errors(
                record, entry, base)

    def test_unparseable_slugs_take_the_strict_rule(self):
        for slug in ('ep15-bank-holiday', 'e15_bank_holiday',
                     'e15bank', '', None):
            errs = self._errors(slug, None)
            self.assertEqual(len(errs), 1, slug)
            self.assertTrue(
                E._check_runner().is_incomplete_marker(
                    errs[0]),
                (slug, errs))

    def test_unparseable_slug_with_audio_pass_seals(self):
        self.assertEqual(
            self._errors('ep15-bank-holiday', 'PASS'), [])

    def test_e14_slug_stays_grandfathered(self):
        self.assertEqual(
            self._errors('e14-panic-1893', None), [])

    def test_pre_era_identity_less_record_untouched(self):
        # The date fallback's other side: an identity-
        # less record dated before the era (the legacy
        # fixture shape) is judged exactly as before.
        self.assertEqual(
            self._errors(None, None, date='2026-11-22'),
            [])


class D6OverrideBindingRound6(unittest.TestCase):
    """Round 6 (re-attack A classes 6+7): D6 override
    rows bind to episode + expiry, and the root-fix
    tools' staleness is not excusable. Before this
    round one unsigned row excusing 'stale_tool'
    removed the root-fix gates' staleness refusals
    (silently un-applying later gate fixes), and rows
    excused regardless of expiry, episode or date.
    """

    EP = 'e15-bank-holiday'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        tools_dir, src_dir = (E._frozen_tools_dir(),
                              E._frozen_src_dir())
        self.real_tools = {}
        names = list(E.D6_GATE_MANIFEST['receipt_tools']) \
            + [n for _, n in E.ROOTFIX_LAYER_TOOLS] \
            + ['face_overlap.py']
        for name in names:
            p = E._resolve_receipt_tool(tools_dir, src_dir,
                                        name)
            if p is not None:
                self.real_tools[name] = hashlib.sha256(
                    p.read_bytes()).hexdigest()
        self.real_config = hashlib.sha256(
            (src_dir / 'limits.json').read_bytes()
        ).hexdigest()
        canon = (Path(E.__file__).resolve().parents[4]
                 / 'docs' / 'series-catalogue.json')
        self.canon_hash = hashlib.sha256(
            canon.read_bytes()).hexdigest()

    def _run(self, rows, stale=(), config='ok',
             already_sealed=False):
        tools = dict(self.real_tools)
        for name in stale:
            tools[name] = '0' * 64
        pf = {'shotlist_sha256': 'a' * 64,
              'manifest_sha256': 'b' * 64,
              'layers': {'zoom_framing': 'PASS',
                         'endcard': 'PASS',
                         'validator': 'PASS'},
              'receipt': {'exit_status': 'complete',
                          'git': {'dirty': False},
                          'tools': tools,
                          'config_sha256':
                              self.real_config
                              if config == 'ok' else '0' * 64},
              'zoom_framing': {'status': 'PASS',
                               'shots': [{'state': 'PASS'}]},
              'endcard': {'status': 'PASS',
                          'cards': [{'state': 'PASS',
                                     'violations': []}],
                          'catalogue_sha256': self.canon_hash}}
        body = dict(pf)
        pf['record_sha256'] = hashlib.sha256(
            (json.dumps(body, sort_keys=True,
                        ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n'
             ).encode()).hexdigest()
        pre = 'f' * 64
        entry = {'date': '2026-12-06',
                 'preflight': {'artifact': 'preflight.json',
                               'sha256': pre}}
        if rows is not None:
            ov = (json.dumps({'overrides': rows}, indent=1)
                  + '\n').encode()
            (self.base / 'overrides.json').write_bytes(ov)
            entry['overrides_sha256'] = hashlib.sha256(
                ov).hexdigest()
        blocked, _fails, notes = E._d6_trust_errors(
            entry, self.base, pf, episode=self.EP,
            already_sealed=already_sealed)
        return blocked, notes

    def _row(self, excuses, **kw):
        row = {'gate': 'D6', 'preflight_sha256': 'f' * 64,
               'by': 'round-6-test', 'date': '2026-12-05',
               'episode': self.EP, 'expires': '2027-01-01',
               'reason': 'round 6 fixture',
               'excuses': excuses}
        row.update(kw)
        return row

    STALE3 = ('zoom_framing_check.py', 'endcard_check.py',
              'still_preflight.py')

    def test_no_row_all_staleness_stands(self):
        blocked, _ = self._run(None, stale=self.STALE3)
        self.assertTrue(any('zoom_framing_check.py' in m
                            for m in blocked), blocked)
        self.assertTrue(any('still_preflight.py' in m
                            for m in blocked), blocked)

    def test_sealed_entry_staleness_does_not_invalidate(self):
        # Verification round-2 Batch 1: receipt
        # staleness (gate code edited after the seal)
        # does not invalidate an already-sealed
        # scene_sample; root-fix staleness still stands,
        # and an unsealed entry still blocks.
        blocked, notes = self._run(
            None, stale=('still_preflight.py',),
            config='bad', already_sealed=True)
        self.assertFalse(
            any('receipt is stale' in m
                or 'gate config' in m for m in blocked),
            blocked)
        self.assertTrue(
            any('already-sealed' in n for n in notes),
            notes)
        blocked, _ = self._run(
            None, stale=self.STALE3, already_sealed=True)
        self.assertTrue(
            any('zoom_framing_check.py' in m
                for m in blocked), blocked)
        blocked, _ = self._run(
            None, stale=('still_preflight.py',))
        self.assertTrue(
            any('still_preflight.py' in m
                for m in blocked), blocked)

    def test_entry_already_sealed_boundary(self):
        entry = {'artifact': 'a.md', 'sha256': '0' * 64}
        record = {'schema': E.SCHEMA, 'episode': 'e18-x',
                  'stages': {'scene_sample': entry}}
        record['state_sha256'] = E._seal(record)
        self.assertTrue(E._entry_already_sealed(
            record, 'scene_sample', entry))
        # A changed entry (re-record) is not sealed.
        self.assertFalse(E._entry_already_sealed(
            record, 'scene_sample',
            dict(entry, sha256='1' * 64)))
        # A tampered record seal is not sealed.
        record['episode'] = 'e19-x'
        self.assertFalse(E._entry_already_sealed(
            record, 'scene_sample', entry))

    def test_binding_row_cannot_excuse_rootfix_stale(self):
        row = self._row(['stale_tool', 'rootfix_stale_tool'])
        blocked, _ = self._run([row], stale=self.STALE3)
        self.assertTrue(
            any('zoom_framing_check.py' in m
                for m in blocked),
            'root-fix staleness excused: ' + str(blocked))
        self.assertTrue(
            any('endcard_check.py' in m for m in blocked),
            blocked)
        # The receipt tools' staleness IS the override's
        # legitimate domain: a binding row still excuses
        # it.
        self.assertFalse(
            any('still_preflight.py' in m
                and 'receipt is stale' in m
                for m in blocked),
            'receipt staleness no longer excusable: '
            + str(blocked))

    def test_expired_row_is_inert(self):
        row = self._row(['stale_config'],
                        expires='2026-11-01')
        blocked, notes = self._run([row], config='bad')
        self.assertTrue(any('gate config' in m
                            for m in blocked), blocked)
        self.assertTrue(any('inert' in n for n in notes),
                        notes)

    def test_wrong_episode_row_is_inert(self):
        row = self._row(['stale_config'],
                        episode='e09-other')
        blocked, notes = self._run([row], config='bad')
        self.assertTrue(any('gate config' in m
                            for m in blocked), blocked)
        self.assertTrue(any('inert' in n for n in notes),
                        notes)

    def test_no_expiry_row_is_inert(self):
        row = self._row(['stale_config'])
        del row['expires']
        blocked, notes = self._run([row], config='bad')
        self.assertTrue(any('gate config' in m
                            for m in blocked), blocked)
        self.assertTrue(any('inert' in n for n in notes),
                        notes)

    def test_binding_row_excuses_stale_config(self):
        row = self._row(['stale_config'])
        blocked, _ = self._run([row], config='bad')
        self.assertFalse(any('gate config' in m
                             for m in blocked), blocked)


class RootfixSectionAgreementRound6(unittest.TestCase):
    """Round 6 (re-attack A class 5): the round-4 V1
    layer/section agreement engaged only on the
    writer's exact shapes. Six executed variants of a
    layer PASS stamped over a failing endcard section
    passed the seal; all six now FAIL, and the
    consistent record stays clean."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tools = Path(self.tmp.name)
        self.hashes = {}
        for _, name in E.ROOTFIX_LAYER_TOOLS:
            data = (name + ' gate bytes').encode()
            (self.tools / name).write_bytes(data)
            self.hashes[name] = hashlib.sha256(
                data).hexdigest()
        cat = b'{"published": [], "queue": []}'
        self.catalogue = Path(self.tmp.name) / 'catalogue.json'
        self.catalogue.write_bytes(cat)
        self.cat_hash = hashlib.sha256(cat).hexdigest()

    def _era(self, endcard_section):
        pf = {'layers': {'zoom_framing': 'PASS',
                         'endcard': 'PASS'},
              'zoom_framing': {'status': 'PASS',
                               'shots': [{'state': 'PASS'}]},
              'endcard': endcard_section}
        return E._d6_rootfix_era_errors(
            {'date': '2026-12-06'}, pf, dict(self.hashes),
            self.tools, catalogue_path=self.catalogue)

    def _section(self, **kw):
        sec = {'catalogue_sha256': self.cat_hash,
               'status': 'PASS',
               'cards': [{'state': 'PASS',
                          'violations': []}]}
        sec.update(kw)
        return sec

    def test_status_deleted(self):
        sec = self._section(
            cards=[{'state': 'FAIL', 'violations': []}])
        del sec['status']
        _b, fails = self._era(sec)
        self.assertTrue(fails)

    def test_status_not_a_string(self):
        _b, fails = self._era(self._section(status=['FAIL']))
        self.assertTrue(fails)

    def test_card_state_pass_violations_kept(self):
        sec = self._section(cards=[{
            'state': 'PASS',
            'violations': ['ALREADY_PUBLISHED']}])
        _b, fails = self._era(sec)
        self.assertTrue(fails)

    def test_cards_key_renamed(self):
        sec = self._section()
        sec['cardz'] = sec.pop('cards')
        _b, fails = self._era(sec)
        self.assertTrue(fails)

    def test_empty_cards_with_untitled(self):
        sec = self._section(cards=[], untitled_endcards=1)
        _b, fails = self._era(sec)
        self.assertTrue(fails)

    def test_card_state_failed_word(self):
        sec = self._section(
            cards=[{'state': 'FAILED', 'violations': []}])
        _b, fails = self._era(sec)
        self.assertTrue(fails)

    def test_consistent_record_stays_clean(self):
        blocked, fails = self._era(self._section())
        self.assertEqual((blocked, fails), ([], []))

    def test_hash_only_section_stays_clean(self):
        # Round 8 SUPERSESSION (re-attack 3, NV-8): this
        # test asserted the attack shape as legitimate —
        # a stamped layer PASS over an endcard section
        # reduced to its catalogue hash sealed clean.
        # Absence is never a pass: the shape now FAILs.
        _b, fails = self._era(
            {'catalogue_sha256': self.cat_hash})
        self.assertTrue(fails)

    def test_section_deleted_entirely_fails(self):
        # Round 8 (NV-8, second shape): no endcard
        # section at all under a stamped layer verdict.
        pf = {'layers': {'zoom_framing': 'PASS',
                         'endcard': 'PASS'},
              'zoom_framing': {'status': 'PASS',
                               'shots': [{'state': 'PASS'}]}}
        _b, fails = E._d6_rootfix_era_errors(
            {'date': '2026-12-06'}, pf, dict(self.hashes),
            self.tools, catalogue_path=self.catalogue)
        self.assertTrue(fails)


class RecordStageCatalogueBindingRound6(unittest.TestCase):
    """Round 6 (re-attack A item 5 remainders): in the
    marking era a topic stage binds the CANONICAL
    catalogue and a topic belonging to this record —
    a scratch catalogue file and a wrong queued topic
    both recorded cleanly before this round."""

    CAT = {"published": [],
           "queue": [{"topic": "The Bank Holiday, 1933",
                      "card_title": "THE BANK HOLIDAY"},
                     {"topic": "Black Friday, 1869",
                      "card_title": "THE BLACK FRIDAY"}],
           "in_production": None}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / 'e15-bank-holiday'
        self.dir.mkdir()
        (self.dir / 'plan.md').write_text('topic plan')
        self.state = self.dir / 'episode-state.json'
        self.catalogue = (Path(self.tmp.name)
                          / 'series-catalogue.json')
        self.catalogue.write_text(json.dumps(self.CAT))
        self._orig_canon = E._canonical_catalogue_path
        E._canonical_catalogue_path = lambda: self.catalogue
        self.addCleanup(self._restore_canon)

    def _restore_canon(self):
        E._canonical_catalogue_path = self._orig_canon

    def _record(self, topic, path=None):
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            return E.record_stage(
                self.state, 'topic', 'plan.md', 'test',
                '2026-12-06', attestations=attest('topic'),
                catalogue_topic=topic,
                catalogue_path=str(path or self.catalogue))

    def test_canonical_marking_records(self):
        self._record('The Bank Holiday, 1933')
        doc = json.loads(self.catalogue.read_text())
        self.assertEqual(doc['in_production']['topic'],
                         'The Bank Holiday, 1933')

    def test_scratch_catalogue_refused(self):
        scratch = Path(self.tmp.name) / 'scratch.json'
        scratch.write_text(json.dumps(self.CAT))
        with self.assertRaises(ValueError) as cm:
            self._record('The Bank Holiday, 1933',
                         path=scratch)
        self.assertIn('canonical', str(cm.exception))
        doc = json.loads(scratch.read_text())
        self.assertIsNone(doc['in_production'])

    def test_wrong_topic_for_the_record_refused(self):
        with self.assertRaises(ValueError) as cm:
            self._record('Black Friday, 1869')
        self.assertIn('distinguishing',
                      str(cm.exception))
        doc = json.loads(self.catalogue.read_text())
        self.assertIsNone(doc['in_production'])


class RecordStageMarkingEraRound7(unittest.TestCase):
    """Round 7 (re-attack NV-1/NV-2): the round-6
    marking checks keyed their era on
    `_parse_date(date)` — the bare name `date`, the
    module's imported datetime.date CLASS — so the
    era was detected only when the record's slug
    yielded an episode number. A record whose slug
    is mangled (e15_bank_holiday, ep15-bank-holiday)
    or absent ('') marked `in_production` into a
    SCRATCH catalogue and sealed, the canonical-path
    and slug/topic checks skipped. The era now
    judges the entry's own declared date (a date /
    datetime instance handed by the caller is that
    day, normalised to its ISO string), and an era
    that cannot be determined at all takes the
    strictest treatment — the round-6 publication /
    seal polarity."""

    CAT = RecordStageCatalogueBindingRound6.CAT

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.canon = self.base / 'series-catalogue.json'
        self.canon.write_text(json.dumps(self.CAT))
        self.scratch = self.base / 'scratch.json'
        self.scratch.write_text(json.dumps(self.CAT))
        self._orig_canon = E._canonical_catalogue_path
        E._canonical_catalogue_path = lambda: self.canon
        self.addCleanup(self._restore_canon)

    def _restore_canon(self):
        E._canonical_catalogue_path = self._orig_canon

    def _packet(self, slug):
        pdir = self.base / slug
        pdir.mkdir()
        (pdir / 'plan.md').write_text('topic plan')
        return pdir / 'episode-state.json'

    def _crafted_empty_slug_state(self):
        pdir = self.base / 'pkt'
        pdir.mkdir()
        (pdir / 'plan.md').write_text('topic plan')
        rec = {'schema': E.SCHEMA, 'episode': '',
               'stages': {}, 'stage_rules': E.RULES_MARKER}
        rec['state_sha256'] = E._seal(rec)
        state = pdir / 'episode-state.json'
        state.write_bytes(E._encode(rec))
        return state

    def _record(self, state, on, topic='The Bank Holiday, 1933',
                path=None, clock='2026-12-06T10:00:00+00:00'):
        kw = {}
        if topic is not None:
            kw = {'catalogue_topic': topic,
                  'catalogue_path': str(path or self.scratch)}
        with pinned_clock(clock):
            return E.record_stage(
                state, 'topic', 'plan.md', 'test', on,
                attestations=attest('topic'), **kw)

    def _scratch_marked(self):
        return json.loads(
            self.scratch.read_text())['in_production']

    def test_mangled_slug_string_date_scratch_refused(self):
        state = self._packet('e15_bank_holiday')
        with self.assertRaises(ValueError) as cm:
            self._record(state, '2026-12-06')
        self.assertIn('canonical', str(cm.exception))
        self.assertIsNone(self._scratch_marked())

    def test_mangled_slug_date_object_scratch_refused(self):
        from datetime import date as _date
        state = self._packet('e15_bank_holiday')
        with self.assertRaises(ValueError) as cm:
            self._record(state, _date(2026, 12, 6))
        self.assertIn('canonical', str(cm.exception))
        self.assertIsNone(self._scratch_marked())

    def test_ep_prefixed_slug_scratch_refused(self):
        from datetime import date as _date
        state = self._packet('ep15-bank-holiday')
        with self.assertRaises(ValueError) as cm:
            self._record(state, _date(2026, 12, 6))
        self.assertIn('canonical', str(cm.exception))
        self.assertIsNone(self._scratch_marked())

    def test_empty_slug_scratch_refused(self):
        from datetime import date as _date
        state = self._crafted_empty_slug_state()
        with self.assertRaises(ValueError) as cm:
            self._record(state, _date(2026, 12, 6))
        self.assertIn('canonical', str(cm.exception))
        self.assertIsNone(self._scratch_marked())

    def test_mangled_slug_without_pair_demands_pair(self):
        from datetime import date as _date
        state = self._packet('e15_bank_holiday')
        with self.assertRaises(ValueError) as cm:
            self._record(state, _date(2026, 12, 6),
                         topic=None)
        self.assertIn('must mark the episode in '
                      'production', str(cm.exception))

    def test_date_object_records_against_canonical(self):
        # The date-object caller is judged on the day
        # it handed over, not refused for its shape:
        # the marking lands in the canonical catalogue
        # and the stored entry date is the ISO string.
        from datetime import date as _date
        state = self._packet('e15_bank_holiday')
        rec = self._record(state, _date(2026, 12, 6),
                           path=self.canon)
        doc = json.loads(self.canon.read_text())
        self.assertEqual(doc['in_production']['topic'],
                         'The Bank Holiday, 1933')
        self.assertEqual(rec['stages']['topic']['date'],
                         '2026-12-06')

    def test_parseable_slug_date_object_scratch_refused(self):
        from datetime import date as _date
        state = self._packet('e15-bank-holiday')
        with self.assertRaises(ValueError) as cm:
            self._record(state, _date(2026, 12, 6))
        self.assertIn('canonical', str(cm.exception))
        self.assertIsNone(self._scratch_marked())

    def test_identity_less_pre_era_date_keeps_fallback(self):
        # The (k) fallback judges an identity-less
        # record by its date: a pre-mandate date keeps
        # the old behaviour exactly.
        state = self._packet('bank-holiday')
        self._record(state, '2026-12-05',
                     clock='2026-12-05T10:00:00+00:00')
        self.assertEqual(self._scratch_marked()['topic'],
                         'The Bank Holiday, 1933')

    def test_episode_key_governs_over_post_era_date(self):
        # An e14 record declared on a post-mandate
        # date is still judged by its episode number:
        # not the marking era, old behaviour kept.
        state = self._packet('e14-panic-1893')
        self._record(state, '2026-12-06')
        self.assertEqual(self._scratch_marked()['topic'],
                         'The Bank Holiday, 1933')


class RecordStageBindingRound8(unittest.TestCase):
    """Round 8 (re-attack 3, H3/H5/H6/H7): the marking
    binding's strength and reach. H3: a wrong topic was
    accepted on ONE shared generic word ('bank'). H7:
    an eNN-less slug skipped the tripwire entirely.
    H5/H6: an underscore slug yielded no episode number
    (the old pattern needed a word boundary after the
    digits; '_' is a word character), so the episode
    key never engaged and a pre-era declared date
    switched the mandates off inside the backfill
    window."""

    CAT = {"published": [
               {"topic": "The Panic of 1907"},
               {"topic": "Jackson's Bank War"},
               {"topic": "The Panic of 1893"},
               {"topic": "The Crime of 1873"}],
           "queue": [
               {"topic": "The Bank Holiday, 1933",
                "card_title": "THE BANK HOLIDAY"},
               {"topic": "Black Friday, 1869",
                "card_title": "THE BLACK FRIDAY"},
               {"topic": "First Bank of the United "
                         "States, 1791",
                "card_title": "THE FIRST BANK"}],
           "in_production": None}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.canon = self.base / 'series-catalogue.json'
        self.canon.write_text(json.dumps(self.CAT))
        self._orig_canon = E._canonical_catalogue_path
        E._canonical_catalogue_path = lambda: self.canon
        self.addCleanup(self._restore_canon)

    def _restore_canon(self):
        E._canonical_catalogue_path = self._orig_canon

    def _record(self, slug, topic, on='2026-12-06',
                path=None, pair=True):
        pdir = self.base / slug
        pdir.mkdir(exist_ok=True)
        (pdir / 'plan.md').write_text('topic plan')
        kw = {}
        if pair:
            kw = {'catalogue_topic': topic,
                  'catalogue_path': str(path or self.canon)}
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            return E.record_stage(
                pdir / 'episode-state.json', 'topic',
                'plan.md', 'test', on,
                attestations=attest('topic'), **kw)

    def test_slug_parser_accepts_underscore_separator(self):
        self.assertEqual(
            E._episode_number_of_slug('e15_bank_holiday'),
            15)
        self.assertEqual(
            E._episode_number_of_slug('e15-bank-holiday'),
            15)
        self.assertIsNone(
            E._episode_number_of_slug('e15bank-holiday'))
        self.assertIsNone(
            E._episode_number_of_slug('bank-holiday-1933'))

    def test_own_topic_records(self):
        self._record('e15-bank-holiday',
                     'The Bank Holiday, 1933')
        doc = json.loads(self.canon.read_text())
        self.assertEqual(doc['in_production']['topic'],
                         'The Bank Holiday, 1933')

    def test_h3_generic_shared_word_refused(self):
        with self.assertRaises(ValueError) as cm:
            self._record(
                'e15-bank-holiday',
                'First Bank of the United States, 1791')
        self.assertIn('distinguishing', str(cm.exception))
        doc = json.loads(self.canon.read_text())
        self.assertIsNone(doc['in_production'])

    def test_year_mismatch_refused(self):
        with self.assertRaises(ValueError) as cm:
            self._record('bank-holiday-1933',
                         'Black Friday, 1869')
        self.assertIn('year', str(cm.exception))

    def test_h7_ennless_slug_wrong_topic_refused(self):
        with self.assertRaises(ValueError):
            self._record('bank-holiday-1933',
                         'Black Friday, 1869')
        doc = json.loads(self.canon.read_text())
        self.assertIsNone(doc['in_production'])

    def test_h7_ennless_slug_own_topic_records(self):
        self._record('bank-holiday-1933',
                     'The Bank Holiday, 1933')
        doc = json.loads(self.canon.read_text())
        self.assertEqual(doc['in_production']['topic'],
                         'The Bank Holiday, 1933')

    def test_h5_underscore_slug_demands_pair(self):
        with self.assertRaises(ValueError) as cm:
            self._record('e15_bank_holiday', None,
                         on='2026-12-05', pair=False)
        self.assertIn('must mark the episode in '
                      'production', str(cm.exception))

    def test_h6_underscore_slug_scratch_refused(self):
        scratch = self.base / 'scratch.json'
        scratch.write_text(json.dumps(self.CAT))
        with self.assertRaises(ValueError) as cm:
            self._record('e15_bank_holiday',
                         'The Bank Holiday, 1933',
                         on='2026-12-05', path=scratch)
        self.assertIn('canonical', str(cm.exception))
        doc = json.loads(scratch.read_text())
        self.assertIsNone(doc['in_production'])


class EraIdentityRound8(unittest.TestCase):
    """Round 8 (re-attack 4, D-NEW1/D-NEW2): era
    switch-off by lying identity. D-NEW1: a packet slug
    claiming an already-published episode number keyed
    every episode mandate to that episode's era. The
    claim is now refused where identity is established
    (a fresh record, or its topic stage) when the
    canonical catalogue already lists that number as
    published. D-NEW2: a declared date backdated one
    day inside BACKFILL_TOLERANCE switched off the
    mandates that keyed on it — the audio seal now
    keys on the entry's applicability date (its first
    seal for governed entries), and an identity-less
    topic record made while the catalogue marks a
    production underway must mark too, whatever its
    declared date says."""

    CAT = {"published": [
               {"n": 13, "topic": "Executive Order 6102, "
                                  "1933"}],
           "queue": [
               {"topic": "The Bank Holiday, 1933",
                "card_title": "THE BANK HOLIDAY"}],
           "in_production": None}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.canon = self.base / 'series-catalogue.json'
        self.canon.write_text(json.dumps(self.CAT))
        self._orig_canon = E._canonical_catalogue_path
        E._canonical_catalogue_path = lambda: self.canon
        self.addCleanup(self._restore_canon)

    def _restore_canon(self):
        E._canonical_catalogue_path = self._orig_canon

    def _packet(self, slug):
        pdir = self.base / slug
        pdir.mkdir(exist_ok=True)
        (pdir / 'plan.md').write_text('topic plan')
        return pdir / 'episode-state.json'

    def test_slug_claiming_published_number_refused(self):
        state = self._packet('e13-crime-1873')
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            with self.assertRaises(ValueError) as cm:
                E.record_stage(
                    state, 'topic', 'plan.md', 'test',
                    '2026-12-06',
                    attestations=attest('topic'),
                    catalogue_topic='The Bank Holiday, '
                                    '1933',
                    catalogue_path=str(self.canon))
        self.assertIn('already lists as published',
                      str(cm.exception))

    def test_current_episode_number_records(self):
        state = self._packet('e15-bank-holiday')
        with pinned_clock('2026-12-06T10:00:00+00:00'):
            E.record_stage(
                state, 'topic', 'plan.md', 'test',
                '2026-12-06', attestations=attest('topic'),
                catalogue_topic='The Bank Holiday, 1933',
                catalogue_path=str(self.canon))
        doc = json.loads(self.canon.read_text())
        self.assertEqual(doc['in_production']['topic'],
                         'The Bank Holiday, 1933')

    def test_identity_less_record_during_marked_production(
            self):
        cat = dict(self.CAT)
        cat['in_production'] = {
            'topic': 'The Bank Holiday, 1933',
            'card_title': 'THE BANK HOLIDAY'}
        self.canon.write_text(json.dumps(cat))
        state = self._packet('bank-holiday')
        with pinned_clock('2026-12-05T10:00:00+00:00'):
            with self.assertRaises(ValueError) as cm:
                E.record_stage(
                    state, 'topic', 'plan.md', 'test',
                    '2026-12-05',
                    attestations=attest('topic'))
        self.assertIn('already marks an episode in '
                      'production', str(cm.exception))

    def test_identity_less_pre_era_no_production_marked(
            self):
        # Control: no production marked and a pre-era
        # declared date — the old fallback stands.
        state = self._packet('bank-holiday')
        with pinned_clock('2026-12-05T10:00:00+00:00'):
            E.record_stage(
                state, 'topic', 'plan.md', 'test',
                '2026-12-05', attestations=attest('topic'))

    def test_audio_era_keys_on_first_seal_not_declared(
            self):
        # D-NEW2: a governed full_render entry (first
        # seal 2026-12-06) whose declared date is
        # backdated to 2026-12-04 — inside
        # BACKFILL_TOLERANCE, before AUDIO_SEAL_FROM.
        # The mandate keys on the applicability date
        # (the first seal), so the missing audio layer
        # is INCOMPLETE, not grandfathered.
        base = self.base / 'pkt'
        base.mkdir()
        pf = {'window_gates': {}, 'layers': {}}
        data = json.dumps(pf).encode()
        (base / 'preflight-record.json').write_bytes(data)
        entry = {'date': '2026-12-04',
                 'sealed_on': '2026-12-06T10:00:00+00:00',
                 'preflight': {
                     'artifact': 'preflight-record.json',
                     'sha256': hashlib.sha256(
                         data).hexdigest()}}
        record = {'episode': 'bank-holiday', 'stages': {}}
        errs = E._full_render_preflight_errors(
            record, entry, base)
        self.assertEqual(len(errs), 1, errs)
        self.assertTrue(
            E._check_runner().is_incomplete_marker(
                errs[0]), errs)


class LeanReleaseContract(unittest.TestCase):
    """Lean release contract (شورا decision, 2026-12-06):
    the face/framing layers are advisory — executed and
    reported, never blocking. The preflight writer records
    their REAL verdicts plus an `advisory` section naming
    the contract; the seal reads a non-PASS verdict on
    such a layer as an advisory finding ONLY when the
    marking validates (contract id, non-empty findings,
    the focal/face audit's stamp on every validator
    finding, findings covering the record's own sections).
    Blocking layers keep their full force: a failed or
    missing blocking verdict still refuses the record,
    and an advisory verdict WITHOUT a valid marking
    refuses exactly as before the contract."""

    FOCAL_1 = ('E99_02: props.focal (0.86, 0.85) lies '
               'outside the recorded face box expanded by '
               '0.25 of its size (focal-face audit, '
               'post-E8 fix build; the E8_11 class)')
    FOCAL_2 = ('E99_50: the audited face leaves the frame '
               'under the cover crop + camera (focal/face '
               'audit, root-fix build; the E1 Fisher class)')
    FACE_FINDING = ('E99_01: rule text_over_face at frame '
                    '10 — plate covers the recorded face')
    ZOOM_FINDING = ('E99_01: rule eye_target (dy=0.3, '
                    'end_h_frac=0.4, asset_share=0.5)')
    NARR = 'e' * 64

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        # Fixture inputs the window gates re-derive from:
        # one shot, one credit element held 3.0 s for a
        # two-word text (need 1.2 s) — text_hold PASS with
        # checked=1; every other gate's subject absent.
        shotlist = {'shots': [{'shot_id': 'E99_01',
                               'template': 'QuoteCard',
                               'props': {}}]}
        manifest = {'env': {'fps': 30},
                    'shots': [{'shot_id': 'E99_01',
                               'elements': [
                                   {'kind': 'credit',
                                    'id': 'c1',
                                    'text': 'One two',
                                    'frames': {'from': 0,
                                               'to': 90}}]}]}
        self.sl_bytes = (json.dumps(shotlist, indent=1)
                         + '\n').encode()
        self.mf_bytes = (json.dumps(manifest, indent=1)
                         + '\n').encode()
        (self.base / 'shotlist.json').write_bytes(
            self.sl_bytes)
        (self.base / 'manifest.json').write_bytes(
            self.mf_bytes)
        tools_dir, src_dir = E._frozen_tools_dir(), \
            E._frozen_src_dir()
        sys.path.insert(0, str(tools_dir))
        import window_gates as wg
        limits = json.loads(
            (src_dir / 'limits.json').read_text())
        self.wg = wg.compute(shotlist, manifest,
                             limits)['window_gates']
        for gate in self.wg.values():
            self.assertIn(gate['status'],
                          ('pass', 'not_applicable'),
                          str(self.wg))
        # The receipt binds the CURRENT tree's hashes —
        # computed at run time, exactly as the seal reads
        # them, so the fixture cannot go stale silently.
        self.tools = {}
        names = list(E.D6_GATE_MANIFEST['receipt_tools']) \
            + ['face_overlap.py', 'deliverable_spec.py'] \
            + [name for _, name in E.ROOTFIX_LAYER_TOOLS]
        for name in dict.fromkeys(names):
            p = E._resolve_receipt_tool(tools_dir, src_dir,
                                        name)
            self.assertIsNotNone(p, name)
            self.tools[name] = hashlib.sha256(
                p.read_bytes()).hexdigest()
        self.config_sha = hashlib.sha256(
            (src_dir / 'limits.json').read_bytes()).hexdigest()
        self.spec_sha = hashlib.sha256(
            (src_dir / 'deliverable-spec.json')
            .read_bytes()).hexdigest()
        self.cat_sha = hashlib.sha256(
            E._canonical_catalogue_path()
            .read_bytes()).hexdigest()

    # -- fixture builders ---------------------------------

    def _record(self, layers=None, advisory=None,
                face_check=None, zoom=None):
        lay = {'validator': 'PASS', 'layout': 'PASS',
               'geometry': 'PASS', 'word_sync': 'PASS',
               'assembly': 'PASS', 'stills_pack': 'PASS',
               'band_fit': 'PASS', 'face_overlap': 'PASS',
               'zoom_framing': 'PASS', 'endcard': 'PASS'}
        if layers:
            lay.update(layers)
        rec = {
            'shotlist_sha256': hashlib.sha256(
                self.sl_bytes).hexdigest(),
            'manifest_sha256': hashlib.sha256(
                self.mf_bytes).hexdigest(),
            'manifest_540p_sha256': 'f' * 64,
            'window_gates': self.wg,
            'layers': lay,
            'face_check': face_check or {
                'tool': 'face_overlap/2.11',
                'violations': [], 'shots': [],
                'adjudicated': []},
            'zoom_framing': zoom or {
                'status': 'PASS',
                'shots': [{'state': 'PASS'}]},
            'endcard': {'status': 'PASS',
                        'cards': [{'state': 'PASS'}],
                        'catalogue_sha256': self.cat_sha},
            'narration_sha256': self.NARR,
            'receipt': {'exit_status': 'complete',
                        'git': {'commit': 'fixture',
                                'dirty': False},
                        'tools': dict(self.tools),
                        'config_sha256': self.config_sha,
                        'spec_sha256': self.spec_sha},
        }
        if advisory is not None:
            rec['advisory'] = advisory
        body = {k: v for k, v in rec.items()}
        rec['record_sha256'] = hashlib.sha256(
            (json.dumps(body, sort_keys=True,
                        ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n'
             ).encode()).hexdigest()
        raw = (json.dumps(rec, indent=1) + '\n').encode()
        (self.base / 'preflight-record.json').write_bytes(raw)
        entry = {'date': '2026-12-06',
                 'preflight': {
                     'artifact': 'preflight-record.json',
                     'sha256': hashlib.sha256(
                         raw).hexdigest()}}
        return entry, rec

    def _marking(self, **layers):
        return {'contract': E.LEAN_RELEASE_CONTRACT,
                'layers': layers}

    def _advisory_record(self):
        face_check = {
            'tool': 'face_overlap/2.11',
            'violations': [{'shot_id': 'E99_01',
                            'rule': 'text_over_face',
                            'frame': 10,
                            'detail': 'plate covers the '
                                      'recorded face'}],
            'shots': [{'shot_id': 'E99_01',
                       'state': 'FAIL',
                       'incomplete_reasons': []}],
            'adjudicated': []}
        zoom = {'status': 'FAIL',
                'violations': [{'shot_id': 'E99_01',
                                'rule': 'eye_target',
                                'dy': 0.3,
                                'end_h_frac': 0.4,
                                'asset_share': 0.5}],
                'shots': [{'state': 'FAIL'}]}
        advisory = self._marking(
            validator={'findings': [self.FOCAL_1,
                                    self.FOCAL_2]},
            face_overlap={'findings': [self.FACE_FINDING]},
            zoom_framing={'findings': [self.ZOOM_FINDING]})
        return self._record(
            layers={'validator': 'FAIL',
                    'face_overlap': 'FAIL',
                    'zoom_framing': 'FAIL'},
            advisory=advisory, face_check=face_check,
            zoom=zoom)

    def _d6(self, entry):
        return E._d6_machine_errors(
            entry, base=self.base,
            narration_sha256=self.NARR, episode=15)

    # -- the predicate ------------------------------------

    def test_marking_validates(self):
        _entry, rec = self._advisory_record()
        for layer in ('validator', 'face_overlap',
                      'zoom_framing'):
            self.assertIsNotNone(
                E._advisory_marking(rec, layer), layer)

    def test_marking_rejects_wrong_contract(self):
        rec = {'advisory': {'contract': 'other/contract',
                            'layers': {'face_overlap':
                                       {'findings': ['x']}}}}
        self.assertIsNone(
            E._advisory_marking(rec, 'face_overlap'))

    def test_marking_rejects_empty_findings(self):
        rec = {'advisory': {
            'contract': E.LEAN_RELEASE_CONTRACT,
            'layers': {'face_overlap': {'findings': []}}}}
        self.assertIsNone(
            E._advisory_marking(rec, 'face_overlap'))

    def test_marking_rejects_non_advisory_layer(self):
        rec = {'advisory': {
            'contract': E.LEAN_RELEASE_CONTRACT,
            'layers': {'endcard': {'findings': ['x']},
                       'word_sync': {'findings': ['x']}}}}
        self.assertIsNone(E._advisory_marking(rec, 'endcard'))
        self.assertIsNone(
            E._advisory_marking(rec, 'word_sync'))

    def test_validator_marking_needs_the_focal_stamp(self):
        rec = {'advisory': {
            'contract': E.LEAN_RELEASE_CONTRACT,
            'layers': {'validator': {'findings': [
                self.FOCAL_1,
                'E99_03: claim C99 is not in the ledger']}}}}
        self.assertIsNone(E._advisory_marking(rec, 'validator'))
        rec['advisory']['layers']['validator'] = {
            'findings': [self.FOCAL_1, self.FOCAL_2]}
        self.assertIsNotNone(
            E._advisory_marking(rec, 'validator'))

    def test_findings_must_cover_the_records_own_content(self):
        _entry, rec = self._advisory_record()
        face = E._advisory_marking(rec, 'face_overlap')
        zoom = E._advisory_marking(rec, 'zoom_framing')
        self.assertTrue(E._face_advisory_covers(rec, face))
        self.assertTrue(E._zoom_advisory_covers(rec, zoom))
        short = {'findings': []}
        self.assertFalse(E._face_advisory_covers(rec, short))
        rec2 = json.loads(json.dumps(rec))
        rec2['face_check']['violations'].append(
            {'shot_id': 'E99_02', 'rule': 'text_over_face',
             'frame': 3, 'detail': 'a second violation the '
                                   'marking does not list'})
        self.assertFalse(
            E._face_advisory_covers(rec2, face))

    # -- root-fix bindings --------------------------------

    def _rootfix_fixture(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tools = Path(tmp.name)
        hashes = {}
        for _, name in E.ROOTFIX_LAYER_TOOLS:
            data = (name + ' gate bytes').encode()
            (tools / name).write_bytes(data)
            hashes[name] = hashlib.sha256(data).hexdigest()
        return tools, hashes

    def test_rootfix_zoom_advisory_excused_endcard_never(self):
        tools, hashes = self._rootfix_fixture()
        pf = {'layers': {'zoom_framing': 'FAIL',
                         'endcard': 'FAIL'},
              'zoom_framing': {
                  'status': 'FAIL',
                  'violations': [{'shot_id': 'E99_01',
                                  'rule': 'eye_target'}],
                  'shots': [{'state': 'FAIL'}]},
              'endcard': {'status': 'FAIL',
                          'cards': [{'state': 'FAIL'}]},
              'advisory': self._marking(
                  zoom_framing={'findings': [self.ZOOM_FINDING]},
                  endcard={'findings': ['anything']}),
              'receipt': {'tools': dict(hashes)}}
        blocked, fails = E._d6_rootfix_errors(
            pf, dict(hashes), tools)
        self.assertEqual(blocked, [])
        self.assertEqual(len(fails), 1, str(fails))
        self.assertIn('endcard', fails[0])

    def test_rootfix_zoom_fail_without_marking_still_fails(self):
        tools, hashes = self._rootfix_fixture()
        pf = {'layers': {'zoom_framing': 'FAIL'},
              'zoom_framing': {
                  'status': 'FAIL',
                  'violations': [{'shot_id': 'E99_01',
                                  'rule': 'eye_target'}],
                  'shots': [{'state': 'FAIL'}]},
              'receipt': {'tools': dict(hashes)}}
        _blocked, fails = E._d6_rootfix_errors(
            pf, dict(hashes), tools)
        self.assertTrue(
            any('zoom_framing' in f for f in fails),
            str(fails))

    # -- the record path (the brief's two cases) ----------

    def test_record_succeeds_with_advisory_findings(self):
        entry, _rec = self._advisory_record()
        self.assertEqual(self._d6(entry), [])

    def test_record_succeeds_clean(self):
        entry, _rec = self._record()
        self.assertEqual(self._d6(entry), [])

    def test_record_refuses_blocking_layer_failed(self):
        entry, _rec = self._record(
            layers={'word_sync': 'FAIL'})
        errs = self._d6(entry)
        self.assertTrue(
            any('word_sync' in e for e in errs), str(errs))

    def test_record_refuses_blocking_layer_missing(self):
        entry, rec = self._record()
        del rec['layers']['word_sync']
        raw_path = self.base / 'preflight-record.json'
        body = {k: v for k, v in rec.items()
                if k != 'record_sha256'}
        rec['record_sha256'] = hashlib.sha256(
            (json.dumps(body, sort_keys=True,
                        ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n'
             ).encode()).hexdigest()
        raw = (json.dumps(rec, indent=1) + '\n').encode()
        raw_path.write_bytes(raw)
        entry['preflight']['sha256'] = hashlib.sha256(
            raw).hexdigest()
        errs = self._d6(entry)
        self.assertTrue(
            any('word_sync' in e for e in errs), str(errs))

    def test_record_refuses_unmarked_advisory_verdict(self):
        # The pre-contract behaviour, preserved: a face
        # FAIL with NO advisory marking refuses.
        face_check = {
            'tool': 'face_overlap/2.11',
            'violations': [{'shot_id': 'E99_01',
                            'rule': 'text_over_face',
                            'frame': 10,
                            'detail': 'plate covers the '
                                      'recorded face'}],
            'shots': [{'shot_id': 'E99_01',
                       'state': 'FAIL',
                       'incomplete_reasons': []}],
            'adjudicated': []}
        entry, _rec = self._record(
            layers={'face_overlap': 'FAIL'},
            face_check=face_check)
        errs = self._d6(entry)
        self.assertTrue(
            any('face' in e for e in errs), str(errs))

    def test_advisory_verdicts_are_loud_at_read_time(self):
        # public_override_notes prints the ADVISORY lines
        # for a bound advisory record (and must not crash
        # on any record shape — the ledger self-check runs
        # it over every sealed record in the repo).
        entry, _rec = self._advisory_record()
        record = {'stages': {'scene_sample': entry}}
        lines = E.public_override_notes(record, self.base)
        self.assertTrue(
            any(l.startswith('ADVISORY') for l in lines),
            str(lines))
        self.assertEqual(
            len([l for l in lines
                 if l.startswith('ADVISORY')]), 3,
            str(lines))
        self.assertEqual(
            E.public_override_notes({'stages': {}},
                                     self.base), [])
        clean_entry, _r = self._record()
        clean = {'stages': {'scene_sample': clean_entry}}
        self.assertEqual(
            [l for l in E.public_override_notes(
                clean, self.base)
             if l.startswith('ADVISORY')], [])

    def test_record_refuses_validator_marking_with_nonfocal(self):
        advisory = self._marking(validator={'findings': [
            self.FOCAL_1,
            'E99_03: claim C99 is not in the ledger']})
        entry, _rec = self._record(
            layers={'validator': 'FAIL'}, advisory=advisory)
        errs = self._d6(entry)
        self.assertTrue(
            any('validator' in e for e in errs), str(errs))

    # -- the run-record consumer (B17-1, second consumer) --
    # _bound_preflight_verdict_errors is the seal-side
    # mirror of render_chunks' preflight_verdict_problems:
    # it refuses the seal when the run record's final_gates
    # entry binds a preflight record carrying FAIL
    # verdicts. It must excuse exactly the advisory FAILs
    # the D6 path excuses — otherwise the seal accepts the
    # preflight for scene_sample but refuses the render
    # that consumed the same record (the E15 Gate 5 gap:
    # the render was blocked AND the full_render record
    # would have been refused next).

    def test_bound_verdict_errors_excuse_marked_advisory(self):
        _entry, rec = self._advisory_record()
        self.assertEqual(
            E._bound_preflight_verdict_errors(rec), [])

    def test_bound_verdict_errors_refuse_unmarked_advisory(self):
        _entry, rec = self._record(
            layers={'face_overlap': 'FAIL'})
        errs = E._bound_preflight_verdict_errors(rec)
        self.assertEqual(
            errs, ['layer face_overlap reports FAIL'])

    def test_bound_verdict_errors_refuse_blocking_fail(self):
        # A blocking FAIL refuses even beside excused
        # advisory FAILs: only the blocking layer is
        # listed.
        _entry, rec = self._advisory_record()
        rec['layers']['geometry'] = 'FAIL'
        self.assertEqual(
            E._bound_preflight_verdict_errors(rec),
            ['layer geometry reports FAIL'])

    def test_bound_verdict_errors_short_face_marking_refuses(self):
        # The marking validates but its findings no longer
        # cover the record's face content (a second
        # violation the marking does not list): only the
        # face layer is listed; validator and zoom stay
        # excused.
        _entry, rec = self._advisory_record()
        rec['face_check']['violations'].append(
            {'shot_id': 'E99_02', 'rule': 'text_over_face',
             'frame': 3, 'detail': 'a second violation the '
                                   'marking does not list'})
        self.assertEqual(
            E._bound_preflight_verdict_errors(rec),
            ['layer face_overlap reports FAIL'])

    def test_bound_verdict_errors_window_gate_and_receipt(self):
        # Window gates and the receipt are not
        # advisory-capable: they refuse beside excused
        # advisory FAILs.
        _entry, rec = self._advisory_record()
        rec['window_gates'] = {'text_hold': {'pass': False}}
        self.assertEqual(
            E._bound_preflight_verdict_errors(rec),
            ['window gate text_hold reports pass=false'])
        _entry, rec = self._advisory_record()
        rec['receipt'] = {'exit_status': 'failed'}
        self.assertEqual(
            E._bound_preflight_verdict_errors(rec),
            ["receipt exit_status is 'failed', "
             "not 'complete'"])


class AuditSeals(EpisodeStateFixture):
    """Audit findings 1 + 5a + 8b (owner order,
    2026-12-10): from episode 18 the comparison seal
    refuses without a typed transcript artifact
    (origin/method/date/SHA-256) and a comments
    artifact, or an M1 register waiver; the
    full_render/final_package seals refuse without the
    typed F7 cold-review evidence; closed packets
    E11-E17 are never re-judged; the series catalogue
    is internally consistent."""

    def setUp(self):
        super().setUp()
        self.packet = self.dir / 'e18-fixture'
        self.packet.mkdir()
        self.state = self.packet / 'episode-state.json'
        (self.packet / 'comparison.md').write_text(
            'comparison\n', encoding='utf-8')
        (self.packet / 'full.mp4').write_bytes(b'full-film')
        (self.packet / 'package.zip').write_bytes(b'package')
        self.film_sha = hashlib.sha256(b'full-film').hexdigest()

    def _record(self, episode='e18-fixture', stages=None):
        return {'schema': E.SCHEMA, 'episode': episode,
                'stage_rules': E.RULES_MARKER,
                'stages': stages or {}}

    def _entry(self, stage, artifact, **kw):
        raw = (self.packet / artifact).read_bytes()
        converted = tuple(
            rule for rule in
            E.CONVERTED_ATTESTATION_RULES.get(stage, ())
            if 18 >= E.converted_attestation_from_episode(
                stage, rule))
        entry = {'artifact': artifact,
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'date': '2026-12-10', 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'attestations': [
                     a for a in attest(stage)
                     if a['rule'] not in converted]}
        entry.update(kw)
        return entry

    def _errors(self, stage, entry, episode='e18-fixture',
                stages=None):
        return E.stage_rule_errors(
            self._record(episode, stages), stage, entry,
            base=self.packet, record_path=self.state)

    def _typed_artifacts(self):
        tdir = self.packet / 'transcripts'
        tdir.mkdir()
        raw = b'1\n00:00:00,000 --> 00:00:01,000\nhello\n'
        (tdir / 'c1.en.srt').write_bytes(raw)
        (tdir / 'manifest.json').write_text(json.dumps({
            'schema': 'timeledger.preserved-material.v1',
            'items': [{'file': 'c1.en.srt', 'type': 'transcript',
                       'origin': 'agent_fetched',
                       'method': 'yt-dlp subtitle download',
                       'date': '2026-12-10',
                       'sha256': hashlib.sha256(
                           raw).hexdigest()}]}),
            encoding='utf-8')
        (self.packet / 'comments.json').write_text(json.dumps(
            {'comments': [{'text': 'why did nobody vote?'}]}),
            encoding='utf-8')

    def test_comparison_without_typed_artifacts_refuses(self):
        errs = self._errors(
            'comparison', self._entry('comparison',
                                      'comparison.md'))
        self.assertTrue(any('M1 evidence' in e
                            and 'typed transcript' in e
                            for e in errs), errs)
        self.assertTrue(any('comments artifact' in e
                            for e in errs), errs)

    def test_comparison_description_is_not_a_transcript(self):
        self._typed_artifacts()
        manifest = self.packet / 'transcripts' / 'manifest.json'
        doc = json.loads(manifest.read_text(encoding='utf-8'))
        doc['items'][0]['type'] = 'description'
        manifest.write_text(json.dumps(doc), encoding='utf-8')
        errs = self._errors(
            'comparison', self._entry('comparison',
                                      'comparison.md'))
        self.assertTrue(any('types no item transcript' in e
                            for e in errs), errs)

    def test_comparison_with_typed_artifacts_passes(self):
        self._typed_artifacts()
        self.assertEqual(
            self._errors('comparison',
                         self._entry('comparison',
                                     'comparison.md')), [])

    def test_comparison_register_waiver_passes(self):
        doc = json.loads(
            self.register_path.read_text(encoding='utf-8'))
        rel = self.state.resolve().relative_to(
            self.register_path.resolve().parents[1]).as_posix()
        doc['exceptions'].append(register_row(
            'W-M1', rule='M1',
            path=rel + ' (comparison stage only)'))
        self.register_path.write_text(json.dumps(doc),
                                      encoding='utf-8')
        self.assertEqual(
            self._errors('comparison',
                         self._entry('comparison',
                                     'comparison.md')), [])

    def test_comparison_era_exempts_e17_and_identityless(self):
        entry = self._entry('comparison', 'comparison.md')
        entry['attestations'] = attest('comparison')
        for episode in ('e17-fixture', 'fixture'):
            errs = self._errors('comparison', entry,
                                episode=episode)
            self.assertFalse(any('M1 evidence' in e
                                 for e in errs),
                             (episode, errs))

    def _cold_review(self):
        triage = {'schema': 1, 'film_sha256': self.film_sha,
                  'findings': []}
        raw = (json.dumps(triage) + '\n').encode()
        (self.packet / 'triage.json').write_bytes(raw)
        return {'file_sha256': self.film_sha,
                'routes': ['gemini-web'],
                'triage_ref': 'triage.json',
                'triage_sha256': hashlib.sha256(
                    raw).hexdigest()}

    def test_full_render_without_f7_evidence_refuses(self):
        errs = self._errors(
            'full_render', self._entry('full_render', 'full.mp4'))
        self.assertTrue(any('cold_review record' in e
                            and 'F7' in e for e in errs), errs)

    def test_full_render_with_f7_evidence_has_no_f7_error(self):
        errs = self._errors(
            'full_render',
            self._entry('full_render', 'full.mp4',
                        cold_review=self._cold_review()))
        self.assertFalse(any('cold_review' in e for e in errs),
                         errs)

    def test_final_package_without_f7_evidence_refuses(self):
        stages = {'full_render': self._entry(
            'full_render', 'full.mp4',
            cold_review=self._cold_review())}
        errs = self._errors(
            'final_package',
            self._entry('final_package', 'package.zip'),
            stages=stages)
        self.assertTrue(any('cold_review record' in e
                            and 'F7' in e for e in errs), errs)

    def test_final_package_with_f7_evidence_passes(self):
        stages = {'full_render': self._entry(
            'full_render', 'full.mp4',
            cold_review=self._cold_review())}
        errs = self._errors(
            'final_package',
            self._entry('final_package', 'package.zip',
                        cold_review=self._cold_review()),
            stages=stages)
        self.assertEqual(errs, [])

    def test_final_package_era_exempts_e17(self):
        entry = self._entry('final_package', 'package.zip')
        entry['attestations'] = attest('final_package')
        errs = self._errors('final_package', entry,
                            episode='e17-fixture')
        self.assertFalse(any('cold_review' in e for e in errs),
                         errs)

    def test_catalogue_internal_consistency(self):
        real = json.loads(
            (ROOT / 'docs/series-catalogue.json').read_text(
                encoding='utf-8'))
        # Pin today (verifier item 5): scheduled
        # publish_dates are judged against the day this
        # fixture describes, not the wall clock — the
        # past-dated check has its own test below.
        def errors(cat, **kw):
            return E.catalogue_consistency_errors(
                cat, today='2026-12-10', **kw)
        self.assertEqual(errors(real),
                         [])
        stale = json.loads(json.dumps(real))
        stale['queue'].insert(0, {
            'topic': real['published'][-1]['topic'],
            'card_title': 'STALE'})
        self.assertTrue(any('already published' in e for e in
                            errors(
                                stale)))
        gap = json.loads(json.dumps(real))
        gap['published'][-1]['n'] += 1
        self.assertTrue(any('numbered 1..N' in e for e in
                            errors(gap)))
        both = json.loads(json.dumps(real))
        both['in_production'] = dict(real['queue'][0])
        self.assertTrue(any('still stands in the queue' in e
                            for e in
                            errors(both)))
        # Freshness (verifier verdict 2026-12-10): the
        # internal check alone passed E15 standing as
        # scheduled after it published. With a channel
        # read-back mapping supplied, that shape flags.
        read_back = {e['video_id']: 'published'
                     for e in real['published']}
        self.assertEqual(
            errors(
                real, channel_read_back=read_back), [])
        stale = json.loads(json.dumps(real))
        last = stale['published'].pop()
        stale['scheduled'].insert(0, {
            'n': last['n'], 'topic': last['topic'],
            'publish_date': '2026-12-10'})
        # Internal consistency alone cannot see it...
        self.assertEqual(
            errors(stale), [])
        # ...the read-back can: the channel shows the
        # video published, no published entry claims it.
        errs = errors(
            stale, channel_read_back=read_back)
        self.assertTrue(any(last['video_id'] in e
                            and 'stale catalogue' in e
                            for e in errs), errs)
        # A published entry the channel does not show as
        # published flags; an empty read-back is not a
        # pass; a non-mapping read-back fails closed.
        missing = dict(read_back)
        missing[last['video_id']] = 'private'
        errs = errors(
            real, channel_read_back=missing)
        self.assertTrue(any('not shown as published' in e
                            for e in errs), errs)
        self.assertTrue(errors(
            real, channel_read_back={}))
        self.assertTrue(any('not a mapping' in e for e in
                            errors(
                                real,
                                channel_read_back=['x'])))
        # A scheduled entry carrying a video_id the
        # channel already shows published flags by name.
        sched_live = json.loads(json.dumps(real))
        sched_live['scheduled'][0]['video_id'] = 'VIDX'
        errs = errors(
            sched_live,
            channel_read_back=dict(read_back, VIDX={
                'status': 'public'}))
        self.assertTrue(any('already published on the '
                            'channel read-back' in e
                            for e in errs), errs)
        # Scheduled numbering / duplication is internal.
        bad_sched = json.loads(json.dumps(real))
        bad_sched['scheduled'][0]['n'] += 5
        self.assertTrue(any('scheduled entries must be '
                            'numbered' in e for e in
                            errors(
                                bad_sched)))

    def test_catalogue_past_dated_scheduled_flags(self):
        # Verifier item 5 (2026-12-10): a scheduled entry
        # whose publish_date has passed is stale by the
        # calendar alone — no channel read-back needed.
        # `today` is injectable; default is the real today.
        real = json.loads(
            (ROOT / 'docs/series-catalogue.json').read_text(
                encoding='utf-8'))
        first = real['scheduled'][0]
        # The day before its publish date: clean. On the
        # publish date itself: not past-dated. The day
        # after: flagged, naming the entry and both dates.
        self.assertEqual(
            E.catalogue_consistency_errors(
                real, today='2026-12-11'), [])
        self.assertFalse(any(
            'past' in e or 'before today' in e for e in
            E.catalogue_consistency_errors(
                real, today=first['publish_date'])))
        errs = E.catalogue_consistency_errors(
            real, today='2026-12-13')
        self.assertTrue(any(
            first['topic'] in e
            and first['publish_date'] in e
            and 'before today 2026-12-13' in e
            for e in errs), errs)
        # A date object works as today too.
        from datetime import date as _date
        self.assertTrue(any(
            'before today' in e for e in
            E.catalogue_consistency_errors(
                real, today=_date(2026, 12, 13))))
        # No parseable publish_date cannot prove it is
        # not past-dated; an unparseable today fails
        # closed instead of silently judging nothing.
        undated = json.loads(json.dumps(real))
        del undated['scheduled'][0]['publish_date']
        self.assertTrue(any(
            'no parseable publish_date' in e for e in
            E.catalogue_consistency_errors(
                undated, today='2026-12-10')))
        self.assertTrue(any(
            'today parameter' in e for e in
            E.catalogue_consistency_errors(
                real, today='not-a-date')))


class ComparisonFloorGate(EpisodeStateFixture):
    """Verifier item 2 (2026-12-10): from episode 19 the
    comparison seal refuses unless every selected
    competitor carries a typed hash-bound transcript or
    a recorded no-captions record AND a commentThreads
    comments artifact with its recorded count (zero
    honest). E18 — sealed at 1/5 transcripts + 6
    comments under the thinner audit-seal check — is
    exempt from the floor and never re-judged."""

    VIDS = ('competitor1', 'competitor2', 'competitor3')

    def setUp(self):
        super().setUp()
        self.packet = self.dir / 'e19-fixture'
        self.packet.mkdir()
        self.state = self.packet / 'episode-state.json'
        (self.packet / 'comparison.md').write_text(
            'comparison\n', encoding='utf-8')

    def _entry(self, evidence=None):
        raw = (self.packet / 'comparison.md').read_bytes()
        entry = {'artifact': 'comparison.md',
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'date': '2026-12-10', 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'attestations': attest('comparison',
                                        episode=19)}
        if evidence is not None:
            entry['comparison_evidence'] = evidence
        entry['line_checklist'] = typed_line_checklist(
            self.packet, 'comparison', entry,
            create_derived=False)
        return entry

    def _errors(self, entry, episode='e19-fixture'):
        record = {'schema': E.SCHEMA, 'episode': episode,
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(
            record, 'comparison', entry,
            base=self.packet, record_path=self.state)

    def _transcript(self, vid):
        rel = 'transcripts/' + vid + '.txt'
        path = self.packet / rel
        path.parent.mkdir(exist_ok=True)
        raw = ('transcript of ' + vid + '\n').encode()
        path.write_bytes(raw)
        return {'artifact': rel,
                'sha256': hashlib.sha256(raw).hexdigest(),
                'origin': 'agent_fetched',
                'method': 'yt-dlp captions',
                'date': '2026-12-10'}

    def _comments(self, vid, texts, **over):
        rel = 'comments/' + vid + '/comments.json'
        path = self.packet / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        doc = {'schema': 'timeledger.comments.v1',
               'date': '2026-12-10', 'video_id': vid,
               'source': 'YouTube Data API v3 '
                         'commentThreads.list '
                         'order=relevance',
               'comments': [{'text': t} for t in texts]}
        doc.update(over.pop('doc', {}))
        raw = (json.dumps(doc) + '\n').encode()
        path.write_bytes(raw)
        binding = {'artifact': rel,
                   'sha256': hashlib.sha256(raw).hexdigest(),
                   'count': len(texts),
                   'route': 'commentThreads.list '
                            '(scripts/comment_mining.py)'}
        binding.update(over)
        return binding

    def _evidence(self, rows=None):
        if rows is None:
            rows = [{'video_id': vid,
                     'transcript': self._transcript(vid),
                     'comments': self._comments(
                         vid, ['why?', 'source?'])}
                    for vid in self.VIDS]
        return {'competitors': rows}

    def test_floor_complete_evidence_passes(self):
        self.assertEqual(
            self._errors(self._entry(self._evidence())), [])

    def test_floor_missing_one_transcript_refuses(self):
        # The E18 shape at E19: 2 of 3 transcripts bound,
        # the third competitor named with comments only.
        rows = self._evidence()['competitors']
        del rows[2]['transcript']
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any(
            self.VIDS[2] in e and 'no-captions' in e
            for e in errs), errs)
        # No comparison_evidence at all refuses too.
        errs = self._errors(self._entry())
        self.assertTrue(any('comparison_evidence' in e
                            for e in errs), errs)

    def test_floor_no_captions_record_passes(self):
        rows = self._evidence()['competitors']
        rows[1] = {
            'video_id': self.VIDS[1],
            'no_captions': {
                'method': 'yt-dlp captions + Innertube '
                          'timedtext',
                'date': '2026-12-10',
                'detail': 'no caption tracks exist for '
                          'this video'},
            'comments': self._comments(self.VIDS[1], [])}
        # Zero comments, recorded honestly as count 0
        # over an empty list, passes beside it.
        self.assertEqual(
            self._errors(self._entry(
                {'competitors': rows})), [])

    def test_floor_comments_below_floor_refuses(self):
        # Recorded count the artifact does not carry.
        rows = self._evidence()['competitors']
        rows[0]['comments']['count'] = 50
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any(
            self.VIDS[0] in e and 'count is recorded as 50'
            in e for e in errs), errs)
        # No comments binding for one competitor.
        rows = self._evidence()['competitors']
        del rows[1]['comments']
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any(
            self.VIDS[1] in e and 'comments artifact' in e
            for e in errs), errs)
        # Empty-text rows do not inflate the count.
        rows = self._evidence()['competitors']
        rows[2]['comments'] = self._comments(
            self.VIDS[2], ['real', ''])
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any('no text' in e for e in errs),
                        errs)

    def test_floor_comments_wrong_route_refuses(self):
        rows = self._evidence()['competitors']
        rows[0]['comments']['route'] = 'innertube collector'
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any(
            'does not name the standing commentThreads '
            'route' in e for e in errs), errs)
        # The artifact's own source must name it too, and
        # the artifact must be this competitor's.
        rows = self._evidence()['competitors']
        rows[1]['comments'] = self._comments(
            self.VIDS[1], ['x'],
            doc={'source': 'scraped page',
                 'video_id': self.VIDS[0]})
        errs = self._errors(self._entry(
            {'competitors': rows}))
        self.assertTrue(any(
            'comments artifact source' in e
            for e in errs), errs)
        self.assertTrue(any(
            'not this competitor' in e for e in errs),
            errs)

    def test_floor_e18_exempt(self):
        # E18's sealed shape (1 typed transcript + a
        # comments artifact, no comparison_evidence)
        # still passes at E18 — pre-floor era, never
        # re-judged — and the same packet refuses at E19.
        tdir = self.packet / 'transcripts'
        tdir.mkdir(exist_ok=True)
        raw = b'only one transcript\n'
        (tdir / 'c1.txt').write_bytes(raw)
        (tdir / 'manifest.json').write_text(json.dumps({
            'items': [{'file': 'c1.txt',
                       'type': 'transcript',
                       'origin': 'agent_fetched',
                       'method': 'yt-dlp captions',
                       'date': '2026-12-10',
                       'sha256': hashlib.sha256(
                           raw).hexdigest()}]}),
            encoding='utf-8')
        (self.packet / 'comments.json').write_text(
            json.dumps({'comments': [
                {'text': 'c' + str(i)} for i in range(6)]}),
            encoding='utf-8')
        e18 = self._entry()
        e18['attestations'] = attest('comparison',
                                     episode=18)
        self.assertEqual(
            self._errors(e18, episode='e18-fixture'), [])
        errs = self._errors(self._entry(),
                            episode='e19-fixture')
        self.assertTrue(any('M1 evidence' in e
                            for e in errs), errs)


class DemandEvidenceGate(EpisodeStateFixture):
    """Verifier item 4 (2026-12-10): from episode 19 the
    topic seal refuses without dated, typed, hash-bound
    autocomplete + Trends + outlier artifacts for the
    exact target query (rule T6), or a T6 register waiver.
    E18 (in production) and earlier are exempt."""

    QUERY = 'what were greenbacks'

    def setUp(self):
        super().setUp()
        self.packet = self.dir / 'e19-fixture'
        self.packet.mkdir()
        self.state = self.packet / 'episode-state.json'
        (self.packet / 'topic.md').write_text(
            'topic brief\n', encoding='utf-8')

    def _artifact(self, name, doc):
        raw = (json.dumps(doc) + '\n').encode()
        (self.packet / name).write_bytes(raw)
        return {'artifact': name,
                'sha256': hashlib.sha256(raw).hexdigest()}

    def _evidence(self, **over):
        docs = {
            'autocomplete': {
                'schema': 'timeledger.gate1-autocomplete.v1',
                'date': '2026-12-10', 'query': 'what were',
                'source': 'suggestqueries.google.com',
                'suggestions': [self.QUERY]},
            'trends': {
                'schema': 'timeledger.gate1-trends.v1',
                'date': '2026-12-10', 'query': self.QUERY,
                'direction': 'flat', 'values': [10, 12]},
            'outlier': {
                'schema': 'timeledger.gate1-outlier.v1',
                'date': '2026-12-10', 'query': self.QUERY,
                'videos': [{'video_id': 'x'}],
                'small_channel_outliers': []},
        }
        docs.update(over)
        evidence = {'query': self.QUERY}
        for kind, doc in docs.items():
            if doc is not None:
                evidence[kind] = self._artifact(
                    kind + '-2026-12-10.json', doc)
        return evidence

    def _errors(self, entry, episode='e19-fixture'):
        record = {'schema': E.SCHEMA, 'episode': episode,
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return E.stage_rule_errors(
            record, 'topic', entry, base=self.packet,
            record_path=self.state)

    def _entry(self, evidence=None):
        raw = (self.packet / 'topic.md').read_bytes()
        entry = {'artifact': 'topic.md',
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'date': '2026-12-10', 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'attestations': attest('topic', episode=19)}
        if evidence is not None:
            entry['demand_evidence'] = evidence
        entry['line_checklist'] = typed_line_checklist(
            self.packet, 'topic', entry,
            create_derived=False)
        return entry

    def test_no_demand_evidence_refuses(self):
        errs = self._errors(self._entry())
        self.assertTrue(any('T6 demand evidence' in e
                            and 'no demand_evidence' in e
                            for e in errs), errs)

    def test_missing_each_artifact_refuses(self):
        for kind in ('autocomplete', 'trends', 'outlier'):
            with self.subTest(kind=kind):
                errs = self._errors(self._entry(
                    self._evidence(**{kind: None})))
                self.assertTrue(any(
                    'no ' + kind + ' artifact' in e
                    for e in errs), errs)

    def test_complete_demand_evidence_passes(self):
        self.assertEqual(
            self._errors(self._entry(self._evidence())), [])

    def test_register_waiver_passes(self):
        doc = json.loads(
            self.register_path.read_text(encoding='utf-8'))
        rel = self.state.resolve().relative_to(
            self.register_path.resolve().parents[1]).as_posix()
        doc['exceptions'].append(register_row(
            'W-T6', rule='T6',
            path=rel + ' (topic stage only)'))
        self.register_path.write_text(json.dumps(doc),
                                      encoding='utf-8')
        self.assertEqual(self._errors(self._entry()), [])

    def test_pre_e19_exempt_identityless_fails_closed(
            self):
        for episode in ('e18-fixture', 'e17-fixture'):
            errs = self._errors(self._entry(),
                                episode=episode)
            self.assertFalse(any('T6' in e for e in errs),
                             (episode, errs))
        # Identity-less, line-era date: T6 fails closed
        # like the production line (Batch 2 item 6).
        errs = self._errors(self._entry(),
                            episode='fixture')
        self.assertTrue(any('T6' in e for e in errs),
                        errs)
        entry = self._entry()
        entry['date'] = '2026-11-01'
        errs = self._errors(entry, episode='fixture')
        self.assertFalse(any('T6' in e for e in errs),
                         errs)

    def test_attack_shapes_refuse(self):
        # Hash drift after binding.
        evidence = self._evidence()
        (self.packet / 'trends-2026-12-10.json').write_text(
            '{}', encoding='utf-8')
        errs = self._errors(self._entry(evidence))
        self.assertTrue(any('trends artifact SHA-256' in e
                            for e in errs), errs)
        # Untyped artifact (right hash, wrong schema).
        evidence = self._evidence(trends={
            'schema': 'notes', 'date': '2026-12-10',
            'query': self.QUERY, 'direction': 'flat',
            'values': [1]})
        errs = self._errors(self._entry(evidence))
        self.assertTrue(any('not typed' in e for e in errs),
                        errs)
        # Evidence for a different query.
        evidence = self._evidence(outlier={
            'schema': 'timeledger.gate1-outlier.v1',
            'date': '2026-12-10', 'query': 'panic of 1873',
            'videos': [], 'small_channel_outliers': []})
        errs = self._errors(self._entry(evidence))
        self.assertTrue(any('not the exact target query'
                            in e for e in errs), errs)
        # Undated / postdated evidence.
        for day in ('not-a-date', '2026-12-11'):
            evidence = self._evidence(autocomplete={
                'schema':
                    'timeledger.gate1-autocomplete.v1',
                'date': day, 'query': 'what were',
                'suggestions': []})
            errs = self._errors(self._entry(evidence))
            self.assertTrue(any('autocomplete artifact' in e
                                and 'date' in e
                                for e in errs), (day, errs))



class ClaimVerificationGate(EpisodeStateFixture):
    """E18 B-3 (2026-12-10): from episode 19 the
    text_lock seal refuses without a completed
    claim-verification artifact bound to the locked
    narration bytes (rule X8), or an X8 register
    waiver. E18 and earlier are exempt."""

    def setUp(self):
        super().setUp()
        self.packet = self.dir / 'e19-fixture'
        self.packet.mkdir()
        self.state = self.packet / 'episode-state.json'
        (self.packet / 'narration.txt').write_text(
            'Sixty-three million in 1778.\n',
            encoding='utf-8')
        ledger = (
            'claim_id,claim,source,status\n'
            'C01,"63 million in 1778",'
            '"https://www.loc.gov/item/123/",verified\n'
            'C02,"the corrected figure",'
            '"Annual Report 1778, p. 12",corrected\n')
        (self.packet / 'claim-ledger.csv').write_text(
            ledger, encoding='utf-8')
        self.ledger_binding = {
            'artifact': 'claim-ledger.csv',
            'sha256': hashlib.sha256(
                ledger.encode()).hexdigest()}
        # Batch 2 item 5: one preserved snapshot per
        # source, pinpoint quoted from its text.
        self.sources = []
        for sid, locator, name, text, pinpoint in (
                ('S1', 'https://www.loc.gov/item/123/',
                 'source-loc.txt',
                 'The emissions reached sixty-three '
                 'million dollars in the year 1778, and '
                 'ninety-nine million in 1779.\n',
                 'emissions reached sixty-three million '
                 'dollars in the year 1778'),
                ('S2', 'Annual Report 1778, p. 12',
                 'source-annual.txt',
                 'The corrected figure stands in the '
                 'annual report table of emissions.\n',
                 'corrected figure stands in the annual '
                 'report table')):
            raw = text.encode()
            (self.packet / name).write_bytes(raw)
            self.sources.append({
                'id': sid, 'locator': locator,
                'snapshot': {
                    'artifact': name,
                    'sha256': hashlib.sha256(
                        raw).hexdigest()},
                'pinpoint': pinpoint})

    def _doc(self, **over):
        raw = (self.packet / 'narration.txt').read_bytes()
        doc = {
            'schema': 'timeledger.claim-verification.v1',
            'date': '2026-12-10',
            'narration_sha256':
                hashlib.sha256(raw).hexdigest(),
            'claim_ledger': self.ledger_binding,
            'sources': self.sources,
            'claims': [
                {'id': 'C01', 'verdict': 'supported',
                 'source': 'https://www.loc.gov/item/123/',
                 'source_evidence': 'S1'},
                {'id': 'C02', 'verdict': 'corrected',
                 'source': 'Annual Report 1778, p. 12',
                 'source_evidence': 'S2'}],
            'unresolved': []}
        doc.update(over)
        return doc

    def _binding(self, doc):
        raw = (json.dumps(doc) + '\n').encode()
        (self.packet / 'claim-verification.json') \
            .write_bytes(raw)
        return {'artifact': 'claim-verification.json',
                'sha256': hashlib.sha256(raw).hexdigest()}

    def _errors(self, entry, episode='e19-fixture'):
        record = {'schema': E.SCHEMA, 'episode': episode,
                  'stage_rules': E.RULES_MARKER, 'stages': {}}
        return [e for e in E.stage_rule_errors(
            record, 'text_lock', entry, base=self.packet,
            record_path=self.state) if 'X8' in e]

    def _entry(self, binding=None):
        raw = (self.packet / 'narration.txt').read_bytes()
        entry = {'artifact': 'narration.txt',
                 'sha256': hashlib.sha256(raw).hexdigest(),
                 'date': '2026-12-10', 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'attestations': attest('text_lock')}
        if binding is not None:
            entry['claim_verification'] = binding
        return entry

    def test_no_claim_verification_refuses(self):
        errs = self._errors(self._entry())
        self.assertTrue(any(
            'no claim_verification' in e for e in errs),
            errs)

    def test_complete_verification_passes(self):
        self.assertEqual(self._errors(self._entry(
            self._binding(self._doc()))), [])

    def test_unsupported_claim_refuses(self):
        doc = self._doc(claims=[
            {'id': 'C01', 'verdict': 'unsupported',
             'source': 'ledger C01'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('blocks the text lock' in e
                            for e in errs), errs)

    def test_wrong_narration_hash_refuses(self):
        doc = self._doc(narration_sha256='0' * 64)
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('different text' in e
                            for e in errs), errs)

    def test_postdated_and_unresolved_refuse(self):
        for over in ({'date': '2026-12-11'},
                     {'unresolved': ['C09']},
                     {'claims': []}):
            errs = self._errors(self._entry(
                self._binding(self._doc(**over))))
            self.assertTrue(errs, over)

    def test_placeholder_source_refuses(self):
        # Batch C item 10: one hand-written row with
        # source "not a source" used to pass X8. Batch 2
        # item 5: no source-evidence reference at all
        # refuses, whatever the source string says.
        doc = self._doc(claims=[
            {'id': 'C01', 'verdict': 'supported',
             'source': 'not a source'},
            {'id': 'C02', 'verdict': 'corrected',
             'source': 'Annual Report 1778, p. 12',
             'source_evidence': 'S2'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('source-evidence' in e
                            for e in errs), errs)

    def test_wrong_1779_figure_refuses(self):
        # The E18 shape: narration figure with no ledger
        # backing (177.9M claimed, ~99M sourced) must
        # fail before the lock, and a ledger claim left
        # unverified/unexempted fails too.
        (self.packet / 'narration.txt').write_text(
            'Emissions reached $177.9 million in 1779, '
            'nearly as much again.\n', encoding='utf-8')
        ledger = (
            'claim_id,claim,source,status\n'
            'C01,"99 million in 1779",'
            '"https://www.loc.gov/item/123/",verified\n'
            'C02,"the corrected figure",'
            '"Annual Report 1778, p. 12",corrected\n')
        (self.packet / 'claim-ledger.csv').write_text(
            ledger, encoding='utf-8')
        self.ledger_binding = {
            'artifact': 'claim-ledger.csv',
            'sha256': hashlib.sha256(
                ledger.encode()).hexdigest()}
        doc = self._doc(claims=[
            {'id': 'C01', 'verdict': 'supported',
             'source': 'https://www.loc.gov/item/123/',
             'source_evidence': 'S1'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('unaccounted' in e
                            for e in errs), errs)
        self.assertTrue(any('C02' in e
                            and 'not verified' in e
                            for e in errs), errs)

    def _waiver_row(self, **over):
        doc = json.loads(
            self.register_path.read_text(encoding='utf-8'))
        rel = self.state.resolve().relative_to(
            self.register_path.resolve().parents[1]) \
            .as_posix()
        row = register_row(
            'W-X8', rule='X8',
            path=rel + ' (text_lock stage only)')
        row.update(over)
        doc['exceptions'].append(row)
        self.register_path.write_text(json.dumps(doc),
                                      encoding='utf-8')

    def test_register_waiver_passes_when_named_and_dated(
            self):
        # Batch 2 item 6: the whole-check waiver stands
        # only stage-scoped + approved-dated + named in
        # DECISIONS.md (beside the register).
        self._waiver_row(approved='2026-12-10')
        (self.register_path.parent / 'DECISIONS.md') \
            .write_text('X8 waiver W-X8 approved for the '
                        'fixture record.\n',
                        encoding='utf-8')
        self.assertEqual(self._errors(self._entry()), [])

    def test_silent_register_waiver_refuses(self):
        # No approved date, no DECISIONS naming: the row
        # alone no longer waives the whole check.
        self._waiver_row()
        errs = self._errors(self._entry())
        self.assertTrue(any(
            'no claim_verification' in e for e in errs),
            errs)

    def test_pre_e19_exempt_identityless_fails_closed(
            self):
        for episode in ('e18-fixture', 'e17-fixture'):
            self.assertEqual(
                self._errors(self._entry(),
                             episode=episode), [], episode)
        # Identity-less, line-era date: fails closed
        # like the production line (Batch 2 item 6).
        errs = self._errors(self._entry(),
                            episode='fixture')
        self.assertTrue(any('X8' in e for e in errs),
                        errs)
        # Identity-less but provably pre-adoption (the
        # closed legacy shape): exempt.
        entry = self._entry()
        entry['date'] = '2026-11-01'
        self.assertEqual(
            self._errors(entry, episode='fixture'), [])

    def _e18_packet(self, narration):
        (self.packet / 'narration.txt').write_text(
            narration, encoding='utf-8')
        ledger = (
            'claim_id,claim,source,status\n'
            'C01,"63 million in 1778",'
            '"https://www.loc.gov/item/123/",verified\n'
            'C02,"99 million in 1779",'
            '"Annual Report 1778, p. 12",verified\n')
        (self.packet / 'claim-ledger.csv').write_text(
            ledger, encoding='utf-8')
        self.ledger_binding = {
            'artifact': 'claim-ledger.csv',
            'sha256': hashlib.sha256(
                ledger.encode()).hexdigest()}

    def test_e18_wrong_line_fails_corrected_passes(self):
        # Batch 2 item 4, the exact defect class:
        # spelled-out figures + "nearly as much again"
        # used to yield zero figures and PASS.
        self._e18_packet(
            'Sixty-three million in 1778, and nearly as '
            'much again in 1779.\n')
        errs = self._errors(self._entry(
            self._binding(self._doc())))
        self.assertTrue(any('comparison' in e
                            for e in errs), errs)
        self._e18_packet(
            'Sixty-three million in 1778, and '
            'ninety-nine million in 1779.\n')
        self.assertEqual(self._errors(self._entry(
            self._binding(self._doc()))), [])
        self._e18_packet(
            'Seventy million in 1778.\n')
        errs = self._errors(self._entry(
            self._binding(self._doc())))
        self.assertTrue(any('Seventy million' in e
                            for e in errs), errs)

    def test_fabricated_source_and_pinpoint_refuse(self):
        # Batch 2 item 5: example.invalid and an invented
        # pinpoint with no matching snapshot fail.
        sources = [dict(s) for s in self.sources]
        sources[0] = dict(
            sources[0],
            locator='https://example.invalid/report')
        doc = self._doc(sources=sources, claims=[
            {'id': 'C01', 'verdict': 'supported',
             'source': 'https://example.invalid/report',
             'source_evidence': 'S1'},
            {'id': 'C02', 'verdict': 'corrected',
             'source': 'Annual Report 1778, p. 12',
             'source_evidence': 'S2'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('fabricated' in e
                            for e in errs), errs)
        sources = [dict(s) for s in self.sources]
        sources[1] = dict(
            sources[1],
            locator='Annual Report 1895 p. 3',
            pinpoint='the emissions table shows the '
                     'corrected total for the year')
        doc = self._doc(sources=sources, claims=[
            {'id': 'C01', 'verdict': 'supported',
             'source': 'https://www.loc.gov/item/123/',
             'source_evidence': 'S1'},
            {'id': 'C02', 'verdict': 'corrected',
             'source': 'Annual Report 1895 p. 3',
             'source_evidence': 'S2'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('pinpoint does not appear'
                            in e for e in errs), errs)
        sources = [dict(s) for s in self.sources]
        del sources[0]['snapshot']
        doc = self._doc(sources=sources)
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('binds no snapshot' in e
                            for e in errs), errs)

    def test_free_text_exemptions_refuse(self):
        # Batch 2 item 6: "ok" exempts nothing, for
        # claims or figures; a reason code that fits
        # stands.
        doc = self._doc(
            claims=[{'id': 'C01', 'verdict': 'supported',
                     'source':
                         'https://www.loc.gov/item/123/',
                     'source_evidence': 'S1'}],
            exempted=[{'id': 'C02', 'reason': 'ok'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('free-text exemption' in e
                            for e in errs), errs)
        (self.packet / 'narration.txt').write_text(
            'Sixty-three million in 1778 and in 1801.\n',
            encoding='utf-8')
        doc = self._doc(figure_exemptions=[
            {'figure': '1801', 'reason': 'ok'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('1801' in e for e in errs),
                        errs)
        doc = self._doc(figure_exemptions=[
            {'figure': '1801', 'reason_code': 'date'}])
        self.assertEqual(self._errors(self._entry(
            self._binding(doc))), [])
        # A date code cannot exempt a money figure.
        (self.packet / 'narration.txt').write_text(
            'Seventy million in 1778.\n', encoding='utf-8')
        doc = self._doc(figure_exemptions=[
            {'figure': 'Seventy million',
             'reason_code': 'date'}])
        errs = self._errors(self._entry(
            self._binding(doc)))
        self.assertTrue(any('does not fit' in e
                            for e in errs), errs)

    def test_missing_narration_fails_closed(self):
        entry = self._entry(self._binding(self._doc()))
        entry['artifact'] = 'narration-gone.txt'
        errs = self._errors(entry)
        self.assertTrue(any('missing narration' in e
                            for e in errs), errs)


class ProductionLineChecklist(EpisodeStateFixture):
    """Production line (owner order, 2026-12-10): from
    episode 19 every stage seal refuses until its
    line_checklist items are ticked done with hash-bound
    evidence or waived on an applicable register row;
    E18 and earlier exempt. One refusal test per stage,
    plus the tick shapes."""

    def setUp(self):
        super().setUp()
        self.packet = self.dir / 'e19-fixture'
        self.packet.mkdir()
        self.state = self.packet / 'episode-state.json'
        (self.packet / 'evidence.md').write_text(
            'evidence\n', encoding='utf-8')
        self.ev_sha = hashlib.sha256(
            b'evidence\n').hexdigest()

    def _tick(self):
        return {'status': 'done',
                'evidence': {'artifact': 'evidence.md',
                             'sha256': self.ev_sha}}

    def _full(self, stage):
        entry = {'artifact': 'evidence.md',
                 'sha256': self.ev_sha,
                 'date': '2026-12-10',
                 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00'}
        checklist = typed_line_checklist(
            self.packet, stage, entry)
        self._derived_entry = entry
        return checklist

    def _errors(self, stage, checklist_marker,
                episode='e19-fixture'):
        entry = {'artifact': 'evidence.md',
                 'sha256': self.ev_sha,
                 'date': '2026-12-10',
                 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00'}
        derived = getattr(self, '_derived_entry', {})
        for key in ('demand_evidence',
                    'comparison_evidence',
                    'claim_verification', 'deliverable',
                    'factual_review', 'cold_review',
                    'checks', 'preflight', 'evidence',
                    'artifact', 'sha256'):
            if key in derived:
                entry[key] = derived[key]
        if checklist_marker is not None:
            entry['line_checklist'] = checklist_marker
        record = {'schema': E.SCHEMA, 'episode': episode,
                  'stage_rules': E.RULES_MARKER,
                  'stages': {}}
        return [e for e in E.stage_rule_errors(
            record, stage, entry, base=self.packet,
            record_path=self.state)
            if 'production line' in e]

    def test_production_line_doc_matches_code(self):
        # Batch 3: docs/PRODUCTION-LINE.md enforced
        # items are exactly the code table (19); the
        # judgement items are advisory notes named
        # there, and no line receipt schema remains.
        import re
        text = (ROOT / 'docs/PRODUCTION-LINE.md') \
            .read_text(encoding='utf-8')
        doc_items = re.findall(
            r'^- \[ \] `(\w+)`', text, re.M)
        code_items = [item for stage in E.STAGES
                      for item in
                      E.LINE_CHECKLIST_ITEMS[stage]]
        self.assertEqual(doc_items, code_items)
        self.assertEqual(len(code_items), 19)
        self.assertEqual(
            set(E.LINE_EVIDENCE_SCHEMAS), set(code_items))
        for schema in ('timeledger.gate1-autocomplete',
                       'timeledger.claim-verification.v1',
                       'timeledger.samples-completion-'
                       'manifest.v1',
                       'timeledger.owner-approval.v1',
                       'youtube_upload_record',
                       'youtube_studio_readback',
                       'LINE_SHARED_EVIDENCE'):
            self.assertIn(schema, text)
        for item in ('content_gap', 'angle_hook',
                     'story_review', 'listening_check',
                     'seeding_shorts_plan'):
            self.assertIn(item, text)
            self.assertNotIn(item, code_items)
        # The deleted receipt pattern is named only as
        # deleted history, never as evidence.
        self.assertIn('former `timeledger.line-'
                      '<item>.v1` schemas are\ndeleted',
                      text)

    def test_every_stage_refuses_without_checklist(self):
        for stage in E.STAGES:
            errs = self._errors(stage, None)
            self.assertTrue(
                any('no line_checklist' in e for e in errs),
                (stage, errs))

    def test_every_stage_passes_fully_ticked(self):
        for stage in E.STAGES:
            self.assertEqual(
                self._errors(stage, self._full(stage)), [],
                stage)

    def test_generic_evidence_for_all_items_refuses(self):
        # Batch C item 9: the old fixture shape — one
        # generic evidence.md ticking every item — now
        # refuses on typed schema AND same-file sharing.
        for stage in E.STAGES:
            checklist = {item: self._tick()
                         for item in
                         E.LINE_CHECKLIST_ITEMS[stage]}
            errs = self._errors(stage, checklist)
            self.assertTrue(
                any('not typed' in e
                    or 'derives from' in e
                    or 'same evidence' in e
                    for e in errs), (stage, errs))

    def test_same_file_two_items_refuses(self):
        checklist = self._full('comparison')
        checklist['titles_3'] = dict(
            checklist['competitor_transcripts_comments'])
        errs = self._errors('comparison', checklist)
        self.assertTrue(any('same evidence' in e
                            for e in errs), errs)

    def test_same_triage_cross_stage_refuses(self):
        # Verification round-2 Batch 1: duplicate
        # evidence is packet-wide across stages — the
        # same triage file cannot tick both
        # scene_sample:factual_pass and
        # full_render:cold_review.
        scene_checklist = self._full('scene_sample')
        triage_tick = scene_checklist['factual_pass']
        full_checklist = self._full('full_render')
        full_checklist['cold_review'] = triage_tick
        entry = {'artifact': 'evidence.md',
                 'sha256': self.ev_sha,
                 'date': '2026-12-10',
                 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'line_checklist': full_checklist}
        derived = getattr(self, '_derived_entry', {})
        for key in ('cold_review',):
            if key in derived:
                entry[key] = derived[key]
        # The cold_review binding must name the same
        # triage hash, so only the duplicate-evidence
        # rule can refuse.
        if isinstance(entry.get('cold_review'), dict):
            entry['cold_review'] = dict(
                entry['cold_review'],
                triage_sha256=triage_tick['evidence']
                ['sha256'])
        record = {'schema': E.SCHEMA,
                  'episode': 'e19-fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {'scene_sample': {
                      'line_checklist': scene_checklist}}}
        errs = [e for e in E.stage_rule_errors(
            record, 'full_render', entry,
            base=self.packet, record_path=self.state)
            if 'production line' in e]
        self.assertTrue(
            any('scene_sample:factual_pass' in e
                and 'full_render:cold_review' in e
                and 'same evidence' in e for e in errs),
            errs)
        self.assertEqual(E.LINE_SHARED_EVIDENCE, {})

    def test_wrong_schema_and_wrong_binding_refuse(self):
        # Batch 3: an agent-authored line receipt ticks
        # nothing — the deleted schema refuses.
        checklist = self._full('comparison')
        raw = (json.dumps({
            'schema': 'timeledger.line-titles_3.v1',
            'episode': 19, 'date': '2026-12-10',
            'recorded_by': 'test',
            'titles': ['a', 'b', 'c']}) + '\n').encode()
        (self.packet / 'wrong-schema.json').write_bytes(raw)
        checklist['titles_3'] = {
            'status': 'done',
            'evidence': {
                'artifact': 'wrong-schema.json',
                'sha256': hashlib.sha256(
                    raw).hexdigest()}}
        errs = self._errors('comparison', checklist)
        self.assertTrue(any('titles_3' in e
                            for e in errs), errs)
        # Advisory judgement item as a tick refuses
        # (unknown checklist item).
        checklist = self._full('comparison')
        checklist['content_gap'] = self._tick()
        errs = self._errors('comparison', checklist)
        self.assertTrue(any(
            'unknown checklist item content_gap' in e
            for e in errs), errs)
        # Owner approval without the verbatim owner
        # message refuses; wrong film hash refuses.
        checklist = self._full('final_package')
        doc = json.loads((self.packet
                          / 'line-owner-approval.json')
                         .read_text(encoding='utf-8'))
        doc['owner_message'] = ''
        raw = (json.dumps(doc) + '\n').encode()
        (self.packet / 'line-owner-approval.json') \
            .write_bytes(raw)
        checklist['owner_viewing_approval']['evidence'][
            'sha256'] = hashlib.sha256(raw).hexdigest()
        errs = self._errors('final_package', checklist)
        self.assertTrue(any('verbatim owner' in e
                            for e in errs), errs)
        checklist = self._full('final_package')
        doc = json.loads((self.packet
                          / 'line-owner-approval.json')
                         .read_text(encoding='utf-8'))
        doc['film_sha256'] = '0' * 64
        raw = (json.dumps(doc) + '\n').encode()
        (self.packet / 'line-owner-approval.json') \
            .write_bytes(raw)
        checklist['owner_viewing_approval']['evidence'][
            'sha256'] = hashlib.sha256(raw).hexdigest()
        errs = self._errors('final_package', checklist)
        self.assertTrue(any('exact film' in e
                            for e in errs), errs)

    def test_unticked_and_unknown_items_refuse(self):
        checklist = self._full('text_lock')
        del checklist['claims_verified']
        checklist['bogus'] = self._tick()
        errs = self._errors('text_lock', checklist)
        self.assertTrue(any('claims_verified is unticked'
                            in e for e in errs), errs)
        self.assertTrue(any('unknown checklist item bogus'
                            in e for e in errs), errs)

    def test_done_without_true_evidence_refuses(self):
        for evidence in (None,
                         {'artifact': 'missing.md',
                          'sha256': self.ev_sha},
                         {'artifact': 'evidence.md',
                          'sha256': '0' * 64}):
            checklist = self._full('voice')
            checklist['single_take'] = {
                'status': 'done', 'evidence': evidence}
            errs = self._errors('voice', checklist)
            self.assertTrue(
                any('single_take' in e for e in errs),
                (evidence, errs))

    def test_waiver_needs_applicable_register_row(self):
        checklist = self._full('topic')
        checklist['catalogue_updated'] = {
            'status': 'waived', 'register': 'W-NOPE'}
        errs = self._errors('topic', checklist)
        self.assertTrue(any('catalogue_updated' in e
                            and 'waiver' in e for e in errs),
                        errs)
        doc = json.loads(
            self.register_path.read_text(encoding='utf-8'))
        rel = self.state.resolve().relative_to(
            self.register_path.resolve().parents[1]
        ).as_posix()
        doc['exceptions'].append(register_row(
            'W-LINE', rule='LINE:topic:catalogue_updated',
            path=rel + ' (topic stage only)'))
        self.register_path.write_text(json.dumps(doc),
                                      encoding='utf-8')
        checklist['catalogue_updated'] = {
            'status': 'waived', 'register': 'W-LINE'}
        self.assertEqual(self._errors('topic', checklist),
                         [])

    def test_line_covered_attestation_deleted_e19(self):
        # Batch 3: at E19 zero attestation rules block —
        # line-covered and advisory attestations are
        # refused if present, absence passes; at E18
        # the attestation form stands.
        entry = {'artifact': 'evidence.md',
                 'sha256': self.ev_sha,
                 'date': '2026-12-10',
                 'recorded_by': 'test',
                 'sealed_on': '2026-12-10T09:00:00+00:00',
                 'attestations': attest('topic', episode=19)}
        record = {'schema': E.SCHEMA,
                  'episode': 'e19-fixture',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {}}
        errs = E._attestation_coverage_errors(
            record, 'topic', entry, ep_num=19)
        self.assertEqual(errs, [])
        entry['attestations'] = attest('topic')
        errs = E._attestation_coverage_errors(
            record, 'topic', entry, ep_num=19)
        self.assertTrue(any('T2 is not accepted' in e
                            for e in errs), errs)
        self.assertTrue(any('T5 is not accepted' in e
                            for e in errs), errs)
        self.assertTrue(any('T1' in e
                            and 'advisory' in e
                            for e in errs), errs)
        # Absent attestations pass at E19 (want empty).
        entry.pop('attestations')
        errs = E._attestation_coverage_errors(
            record, 'topic', entry, ep_num=19)
        self.assertEqual(errs, [])
        # E18: full attestation form (minus converted)
        # stands, line-covered rules included.
        entry['attestations'] = attest('topic', episode=18)
        errs = E._attestation_coverage_errors(
            record, 'topic', entry, ep_num=18)
        self.assertEqual(errs, [])

    def test_era_exempts_e18_numbered(self):
        self.assertEqual(
            self._errors('text_lock', None,
                         episode='e18-fixture'), [])

    def test_identityless_line_era_record_fails_closed(self):
        # Scatter-audit Batch B: no parseable episode
        # identity + a line-era entry date (the fixture
        # entry is dated 2026-12-10) cannot prove the
        # pre-line exemption, so the line check refuses.
        errs = self._errors('text_lock', None,
                            episode='fixture')
        self.assertTrue(
            any('no parseable episode identity' in e
                for e in errs), errs)
        # A fully ticked checklist still passes: identity
        # absence is not itself the refusal, unticked is.
        self.assertEqual(
            self._errors('text_lock',
                         self._full('text_lock'),
                         episode='fixture'), [])

    def test_identityless_pre_line_record_stays_exempt(self):
        # The closed E1/E3 ledger shape: identity-less but
        # dated before the line existed — never re-judged.
        entry = {'artifact': 'evidence.md',
                 'sha256': self.ev_sha,
                 'date': '2026-11-20',
                 'recorded_by': 'test'}
        record = {'schema': E.SCHEMA, 'episode': '',
                  'stage_rules': E.RULES_MARKER,
                  'stages': {}}
        errs = [e for e in E.stage_rule_errors(
            record, 'text_lock', entry, base=self.packet,
            record_path=self.state)
            if 'production line' in e]
        self.assertEqual(errs, [])



if __name__ == '__main__':
    unittest.main()
