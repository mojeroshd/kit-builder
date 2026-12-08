#!/usr/bin/env python3
"""FROZEN FORMAT — standing tests for the lean-contract
check registry (Stage 1 of the lean-contract migration,
2026-12-08).

What is proven MECHANICALLY here (derived from the code,
not from the registry's own say-so):
  * final_gates.CHECK_IDS is imported from the real module:
    every default gate has a registry entry that records
    blocks_today=True — and final_gates exits 1 when any
    check fails, so those entries' behaviour is the code's.
  * episode_state.py's MACHINE_RULES literal is read as
    TEXT (the frozen tools never import the SYSTEM tree)
    and the counted stage rules (D12, D15, D16, F7, F8, V1,
    F9) are all in it, each with a blocking registry entry.
    D6/D13/D14 also appear in the literal and are
    intentionally NOT stage entries: D6 is counted inside
    preflight.window_gates, D13/D14 are era-window-only
    (the inventory's 93 convention).
  * still_preflight.py is parsed with ast and the record's
    own "layers" dict keys are extracted: every recorded
    layer has a registry entry; the two layers this module
    itself names advisory (ADVISORY_LAYERS) record
    blocks_today=False and every other recorded layer True.
  * youtube_upload.py is read as TEXT: _catalogue_step
    composes its ok from compare_catalogue's verdict, and
    cmd_set_visibility raises on a not-ok catalogue verdict
    BEFORE the update_video_status call — the mechanical
    derivation of tool.catalogue_check's blocks_today=True
    (audit fix round, 2026-12-08: the Stage 1 note had
    recorded that no verdict is consumed; the code consumes
    it and blocks publication on it).
  * every registry entry's home file exists in the tree.

What is ASSERTED (the settled inventory's accounting,
recorded in the Step 0 inventory + docs/DECISIONS.md):
  * the 93-id list below is the inventory's enumeration,
    written out explicitly in this test's id scheme.
  * the blocking count 75: entries with blocks_today=True
    OUTSIDE the focal_face family number exactly 75. Six
    focal_face entries also carry blocks_today=True at
    finding level (unstamped/split sites), but their force
    is exercised through preflight.validator, which the
    inventory counts once — so the family adds no second
    count. Total blocks_today=True entries: 81. (The
    Stage 1 landing recorded 74/80: it carried the Step 0
    inventory's misreading of catalogue_check as
    verdict-consumer-less. The audit fix round corrected
    the entry and both counts; the correction is recorded
    in docs/DECISIONS.md.)

Usage: python3 tools/lean_contract_registry_tests.py
Exit 0 when every expectation holds.
"""
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import lean_contract  # noqa: E402
import final_gates  # noqa: E402

REG = lean_contract.CHECK_REGISTRY

EXPECTED_IDS = [
    # still_preflight layers (inventory 1-15)
    'preflight.input_type', 'preflight.asr_binding',
    'preflight.face_stage', 'preflight.validator',
    'preflight.layout', 'preflight.geometry',
    'preflight.word_sync', 'preflight.assembly',
    'preflight.window_gates', 'preflight.chart_plate_margin',
    'preflight.spec_parity', 'preflight.stills_pack',
    'preflight.band_fit', 'preflight.endcard',
    'preflight.audio_denylist',
    # validator internal checks (inventory 16-48)
    'validator.input_load', 'validator.episode_identity',
    'validator.licence_allowlist',
    'validator.claim_value_binding', 'validator.claim_coverage',
    'validator.banned_claims_scan',
    'validator.duplicate_claim_ids',
    'validator.narration_binding', 'validator.text_fidelity',
    'validator.narration_coverage_tiling',
    'validator.duplicate_unknown_references',
    'validator.template_contracts',
    'validator.contract_aspect_envelope',
    'validator.barchart_ban_superseded',
    'validator.mechanism_bindings',
    'validator.value_valuetext_binding',
    'validator.display_precision',
    'validator.mandatory_by_condition',
    'validator.s6_plate_over_numeric',
    'validator.dual_resolution',
    'validator.rendered_string_audit',
    'validator.asset_existence',
    'validator.asset_binding_audit',
    'validator.real_backing_rule', 'validator.credit_checks',
    'validator.document_content_policy',
    'validator.docpage_band_derivation',
    'validator.mapshot_path_points', 'validator.camera_limits',
    'validator.template_caps_totals',
    'validator.endcard_position',
    'validator.first_reveal_offset',
    'validator.complexity_budgets',
    # check_render sections (inventory 49-59)
    'check_render.a_manifest', 'check_render.b_pixel_probe',
    'check_render.c_black_screen',
    'check_render.d_highlight_proof',
    'check_render.e_photo_motion_floor',
    'check_render.f_credit_legibility',
    'check_render.g_docpage_content_floor',
    'check_render.h_centre_content_backstop',
    'check_render.i_mapshot_route_registration',
    'check_render.j_single_line_text',
    'check_render.k_mech_proofs',
    # final_gates gates (inventory 60-67)
    'final_gates.frame_count', 'final_gates.av_parity',
    'final_gates.silence', 'final_gates.black',
    'final_gates.loudness', 'final_gates.media',
    'final_gates.flash', 'final_gates.sync_offset',
    # stage machine rules (inventory 68-74)
    'stage.d12_samples_measurement', 'stage.d15_asset_mix_cap',
    'stage.d16_fresh_eyes_factual',
    'stage.f7_final_film_cold_review',
    'stage.f8_stills_pack_review',
    'stage.v1_voice_synthesis_take_count',
    'stage.f9_join_determinism',
    # advisory layers (inventory 75-76)
    'layer.face_overlap', 'layer.zoom_framing',
    # focal/face family (inventory 77-83)
    'focal_face.focal_range_shape',
    'focal_face.mapshot_dead_focal',
    'focal_face.face_box_shape', 'focal_face.face_in_frame',
    'focal_face.focal_face_proximity',
    'focal_face.scoped_face_box_mandate',
    'focal_face.contract_focal_required',
    # shadow + measurement (inventory 84-85)
    'parity.film_parity_check', 'tool.asset_mix',
    # standalone tools (inventory 86-93)
    'tool.design_precheck', 'tool.catalogue_check',
    'tool.docpage_readability', 'tool.small_speaker_check',
    'tool.unexpected_text_scan', 'tool.golden_diff',
    'tool.music_bed', 'tool.quota_guard',
]

fails = []


def expect(label, ok, detail=''):
    if ok:
        print('ok  -', label)
    else:
        print('FAIL-', label, detail[:400])
        fails.append(label)


def test_coverage():
    expect('(a) the expected id list itself names 93 ids',
           len(EXPECTED_IDS) == 93
           and len(set(EXPECTED_IDS)) == 93)
    expect('(a) the registry has exactly 93 entries',
           len(REG) == 93, f'got {len(REG)}')
    expect('(a) every inventory id resolves in the registry',
           set(REG) == set(EXPECTED_IDS),
           'missing: %s extra: %s' % (
               sorted(set(EXPECTED_IDS) - set(REG)),
               sorted(set(REG) - set(EXPECTED_IDS))))
    fields = {'home', 'category', 'role', 'blocks_today',
              'note'}
    roles = {'core', 'subordinate', 'advisory', 'shadow',
             'precondition', 'operational'}
    bad = [rid for rid, e in REG.items()
           if set(e) != fields
           or e['role'] not in roles
           or e['category'] not in
           set(lean_contract.CATEGORIES) | {None}
           or not isinstance(e['blocks_today'], bool)
           or not (ROOT / e['home']).is_file()]
    expect('(a) every entry is well-formed and its home '
           'file exists', not bad, str(bad[:5]))
    nocat = [rid for rid, e in REG.items()
             if e['role'] in ('core', 'subordinate')
             and e['category'] is None]
    expect('(a) every deciding (core/subordinate) entry '
           'belongs to a category', not nocat, str(nocat))
    for cat in lean_contract.CATEGORIES:
        core = [rid for rid, e in REG.items()
                if e['category'] == cat
                and e['role'] == 'core']
        expect(f'(a) category {cat} has a core member',
               len(core) >= 1)
        deciding = [rid for rid, e in REG.items()
                    if e['category'] == cat
                    and e['role'] in ('core', 'subordinate')]
        expect(f'(a) category {cat} has at least one '
               f'deciding (core/subordinate) member — a '
               f'category outcome can never be a vacuous '
               f'PASS', len(deciding) >= 1)


def test_blocking_set():
    blocking = {rid for rid, e in REG.items()
                if e['blocks_today']}
    counted = {rid for rid in blocking
               if not rid.startswith('focal_face.')}
    expect('(b) blocks_today=True outside the focal/face '
           'family is exactly 75 (the corrected inventory '
           'total)',
           len(counted) == 75, f'got {len(counted)}')
    expect('(b) total blocks_today=True is 81 (75 counted + '
           '6 focal/face finding-level, exercised through '
           'preflight.validator)',
           len(blocking) == 81, f'got {len(blocking)}')
    expect('(b) catalogue_check is in the blocking set '
           '(its comparison verdict gates publication — '
           'see the [mech] probe below)',
           'tool.catalogue_check' in blocking)
    expect('(b) V1 and F9 are in the blocking set',
           'stage.v1_voice_synthesis_take_count' in blocking
           and 'stage.f9_join_determinism' in blocking)
    expect('(b) face_overlap / zoom_framing / film parity '
           'do not block',
           not ({'layer.face_overlap', 'layer.zoom_framing',
                 'parity.film_parity_check'} & blocking))
    focal_true = {rid for rid in blocking
                  if rid.startswith('focal_face.')}
    expect('(b) the focal/face split: 6 of 7 entries carry '
           'finding-level blocks_today=True; only '
           'focal_face_proximity is False throughout',
           focal_true == {
               'focal_face.focal_range_shape',
               'focal_face.mapshot_dead_focal',
               'focal_face.face_box_shape',
               'focal_face.face_in_frame',
               'focal_face.scoped_face_box_mandate',
               'focal_face.contract_focal_required'},
           str(sorted(focal_true)))
    # --- mechanical derivations ---
    expect('(b) [mech] final_gates.CHECK_IDS names the 7 '
           'default gates',
           set(final_gates.CHECK_IDS) == {
               'frame_count', 'av_parity', 'silence', 'black',
               'loudness', 'media', 'flash'})
    fg = all(REG[f'final_gates.{cid}']['blocks_today']
             and REG[f'final_gates.{cid}']['role'] == 'core'
             for cid in final_gates.CHECK_IDS)
    expect('(b) [mech] every default final gate has a '
           'blocking core registry entry', fg)
    es_text = (ROOT / 'TOOLCHAIN/SYSTEM/scripts/python/'
               'episode_state.py').read_text()
    # Bounded between the two table markers: the
    # MACHINE_RULES literal closes on its last entry's
    # line (no standalone closing brace), so a brace-
    # bounded regex over-matches into ATTESTATION_RULES
    # (audit fix round, 2026-12-08).
    mr_lo = es_text.index('MACHINE_RULES = {')
    mr_hi = es_text.index('ATTESTATION_RULES', mr_lo)
    rule_ids = set(re.findall(r"'([A-Z]\d+)'",
                              es_text[mr_lo:mr_hi]))
    expect('(b) [mech] MACHINE_RULES literal read from '
           'episode_state.py text names D12/D15/D16/F7/F8/'
           'V1/F9 (and D6/D13/D14)',
           {'D12', 'D15', 'D16', 'F7', 'F8', 'V1', 'F9',
            'D6', 'D13', 'D14'} <= rule_ids, str(rule_ids))
    yu_text = (ROOT / 'TOOLCHAIN/SYSTEM/scripts/python/'
               'youtube_upload.py').read_text()
    cs_lo = yu_text.index('def _catalogue_step')
    cs_hi = yu_text.index('\ndef ', cs_lo + 1)
    cs_seg = yu_text[cs_lo:cs_hi]
    expect('(b) [mech] _catalogue_step composes its ok '
           'from the append AND compare_catalogue\'s '
           'verdict (the comparison verdict is consumed)',
           'verdict["comparison"] = cc.compare_catalogue('
           in cs_seg
           and 'verdict["ok"] = bool(verdict.get('
           '"appended"))' in cs_seg
           and 'verdict["comparison"]["ok"]' in cs_seg)
    sv_lo = yu_text.index('def cmd_set_visibility')
    sv_hi = yu_text.index('\ndef ', sv_lo + 1)
    sv_seg = yu_text[sv_lo:sv_hi]
    gate = re.search(
        r'if not catalogue_verdict\.get\("ok"\):\s*\n'
        r'\s*raise UploadError', sv_seg)
    expect('(b) [mech] cmd_set_visibility raises on a '
           'not-ok catalogue verdict BEFORE the '
           'update_video_status visibility change',
           'catalogue_verdict = _catalogue_step(args, '
           'token)' in sv_seg
           and gate is not None
           and sv_seg.index('update_video_status(')
           > gate.start())
    stage_ok = all(
        REG[f'stage.{slug}']['blocks_today']
        for slug in ('d12_samples_measurement',
                     'd15_asset_mix_cap',
                     'd16_fresh_eyes_factual',
                     'f7_final_film_cold_review',
                     'f8_stills_pack_review',
                     'v1_voice_synthesis_take_count',
                     'f9_join_determinism'))
    expect('(b) [mech] every counted stage rule has a '
           'blocking registry entry', stage_ok)
    tree = ast.parse((HERE / 'still_preflight.py').read_text())
    layer_keys = None
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        for key, val in zip(node.keys, node.values):
            if (isinstance(key, ast.Constant)
                    and key.value == 'layers'
                    and isinstance(val, ast.Dict)
                    and all(isinstance(k, ast.Constant)
                            for k in val.keys)):
                layer_keys = {k.value for k in val.keys}
    expect('(b) [mech] the preflight record layers dict '
           'was found in still_preflight.py',
           layer_keys is not None)
    if layer_keys:
        mapped = {}
        for name in layer_keys:
            for prefix in ('preflight.', 'layer.'):
                if prefix + name in REG:
                    mapped[name] = prefix + name
        expect('(b) [mech] every recorded preflight layer '
               'has a registry entry',
               set(mapped) == layer_keys,
               str(layer_keys - set(mapped)))
        adv = set(lean_contract.ADVISORY_LAYERS)
        expect('(b) [mech] the layers this module names '
               'advisory record blocks_today=False; every '
               'other recorded layer True',
               all(REG[mapped[n]]['blocks_today']
                   == (n not in adv) for n in layer_keys))


def _all(verdict):
    return {rid: verdict for rid in REG}


def test_category_report():
    rep = lean_contract.category_report(_all('PASS'))
    expect('(c) all PASS -> every category PASS, '
           'preconditions PASS, no findings',
           rep['categories'] == {
               c: 'PASS' for c in lean_contract.CATEGORIES}
           and rep['preconditions'] == 'PASS'
           and rep['advisory_findings'] == [])
    v = _all('PASS')
    v['validator.claim_value_binding'] = 'FAIL'
    rep = lean_contract.category_report(v)
    expect('(c) a core FAIL fails its category only',
           rep['categories']['claim_binding'] == 'FAIL'
           and rep['categories']['licence_record'] == 'PASS')
    v = _all('PASS')
    v['validator.claim_coverage'] = 'FAIL'
    expect('(c) a subordinate FAIL fails its category',
           lean_contract.category_report(v)['categories']
           ['claim_binding'] == 'FAIL')
    v = _all('PASS')
    del v['preflight.word_sync']
    expect('(c) a missing core member makes its category '
           'INCOMPLETE (absence is never a pass)',
           lean_contract.category_report(v)['categories']
           ['word_sync'] == 'INCOMPLETE')
    v = _all('PASS')
    v['final_gates.media'] = 'INCOMPLETE'
    v['final_gates.black'] = 'FAIL'
    expect('(c) FAIL beats INCOMPLETE inside a category',
           lean_contract.category_report(v)['categories']
           ['render_integrity'] == 'FAIL')
    v = _all('PASS')
    v['stage.f7_final_film_cold_review'] = 'INCOMPLETE'
    expect('(c) an INCOMPLETE member makes its category '
           'INCOMPLETE',
           lean_contract.category_report(v)['categories']
           ['final_viewing'] == 'INCOMPLETE')
    v = _all('NOT_APPLICABLE')
    expect('(c) NOT_APPLICABLE on deciding members makes '
           'every category INCOMPLETE (a deciding fact '
           'cannot be "not applicable")',
           all(s == 'INCOMPLETE' for s in
               lean_contract.category_report(v)
               ['categories'].values()))
    v = _all('PASS')
    v['stage.f7_final_film_cold_review'] = 'NOT_APPLICABLE'
    expect('(c) F7 NOT_APPLICABLE with all else PASS '
           'makes final_viewing INCOMPLETE, not PASS',
           lean_contract.category_report(v)['categories']
           ['final_viewing'] == 'INCOMPLETE')
    v = _all('PASS')
    v['layer.face_overlap'] = 'FAIL'
    v['focal_face.face_box_shape'] = 'FAIL'
    v['parity.film_parity_check'] = 'FAIL'
    v['stage.d15_asset_mix_cap'] = 'FAIL'
    rep = lean_contract.category_report(v)
    expect('(c) advisory/shadow FAILs land in '
           'advisory_findings and never flip a category',
           set(rep['advisory_findings']) == {
               'layer.face_overlap',
               'focal_face.face_box_shape',
               'parity.film_parity_check',
               'stage.d15_asset_mix_cap'}
           and rep['categories']['design_framing'] == 'PASS'
           and rep['categories']['render_integrity']
           == 'PASS', str(rep))
    v = _all('PASS')
    del v['validator.input_load']
    rep = lean_contract.category_report(v)
    expect('(c) a missing precondition makes '
           'preconditions INCOMPLETE and decides no '
           'category',
           rep['preconditions'] == 'INCOMPLETE'
           and all(s == 'PASS'
                   for s in rep['categories'].values()))
    for bad in ({'nope.nope': 'PASS'},
                {'preflight.geometry': 'MEH'}):
        try:
            lean_contract.category_report(bad)
            raised = False
        except ValueError:
            raised = True
        expect(f'(c) an unknown id / invalid verdict '
               f'fails closed: {list(bad)[0]}', raised)
    try:
        lean_contract.category_report(
            {'preflight.geometry': ['PASS']})
        raised, wrong_type = False, False
    except ValueError:
        raised, wrong_type = True, False
    except TypeError:
        raised, wrong_type = False, True
    expect('(c) an unhashable verdict raises ValueError '
           '(the documented failure), never a bare '
           'TypeError from the membership test',
           raised and not wrong_type)
    with tempfile.TemporaryDirectory() as td:
        rec = Path(td) / 'record.json'
        rec.write_text(json.dumps(
            {'validator.licence_allowlist': 'FAIL'}))
        r = subprocess.run(
            [sys.executable, '-B', str(HERE / 'lean_contract.py'),
             'report', str(rec)],
            capture_output=True, text=True)
        out = json.loads(r.stdout) if r.returncode == 0 else {}
        expect('(c) the CLI prints the report JSON',
               r.returncode == 0
               and out.get('categories', {}).get(
                   'licence_record') == 'FAIL'
               and out.get('preconditions') == 'INCOMPLETE',
               r.stdout + r.stderr)
        r = subprocess.run(
            [sys.executable, '-B', str(HERE / 'lean_contract.py')],
            capture_output=True, text=True)
        expect('(c) the CLI refuses bad usage with exit 2',
               r.returncode == 2)


def test_existing_behaviour():
    stamped = {'findings': [
        'face leaves frame (focal/face audit, root-fix '
        'build)']}
    record = {
        'advisory': {
            'contract': lean_contract.LEAN_RELEASE_CONTRACT,
            'layers': {
                'validator': stamped,
                'face_overlap': {'findings': ['one finding']},
                'zoom_framing': {'findings': ['one finding']}}},
        'face_check': {'violations': ['v1'], 'shots': []},
        'zoom_framing': {'status': 'FAIL',
                         'violations': ['zv']}}
    expect('(d) excused_layers excuses the validator, '
           'face_overlap and zoom_framing under validated '
           'markings that cover the record',
           lean_contract.excused_layers(record) == [
               'validator', 'face_overlap', 'zoom_framing'],
           str(lean_contract.excused_layers(record)))
    unstamped = json.loads(json.dumps(record))
    unstamped['advisory']['layers']['validator'] = {
        'findings': ['a malformed focal, no stamp here']}
    expect('(d) an unstamped validator finding is never '
           'excused',
           'validator' not in
           lean_contract.excused_layers(unstamped))
    expect('(d) an empty record excuses nothing',
           lean_contract.excused_layers({}) == [])


def main():
    test_coverage()
    test_blocking_set()
    test_category_report()
    test_existing_behaviour()
    print()
    if fails:
        print(f'LEAN-CONTRACT REGISTRY TESTS: FAIL '
              f'({len(fails)})')
        for f in fails:
            print(' -', f)
        return 1
    print('LEAN-CONTRACT REGISTRY TESTS: PASS')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
