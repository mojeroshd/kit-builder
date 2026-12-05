"""Take dispositions: single capture in the journal,
generated repair log (programme item (d); whole-system
synthesis §2d / §4, A7/A8/A9).

The disposition of a take — accepted, or defective and
discarded, with the proven defects — is decided once, at
audit time. Before this tool it was captured twice more
by hand: E14's voice seal blocked until 12 disposition
rows and 12 'Repair N' prose sections were re-entered
into voice.md although the proof already existed in the
per-take audits (and E14's journal adjudication rows
were themselves written in one batch at seal time, all
carrying one timestamp). The journal is the source; the
seal document renders it:

    voice_dispositions.py adjudicate --work DIR
        --take r3 --verdict defective
        --defect 'silver total|168,674,682.53|168,674,482.53|Groq full pass + clip'
        [--basis TEXT]
    voice_dispositions.py adjudicate --work DIR
        --take r12 --verdict accepted --basis TEXT
    voice_dispositions.py render --work DIR [--out FILE]

`adjudicate` appends the ONE adjudication row for the
take to tts-journal.jsonl, in the gate's own vocabulary
(status ACCEPTED / DEFECTIVE-DISCARDED — the rows
episode_state's V1 journal check and Decision-3 repair
verification already read). It refuses: a take with no
completed (OK) synthesis row; a take already adjudicated
(a disposition is recorded once, when decided — a second
row would make the journal ambiguous); a defective
verdict without at least one proven defect (each defect
names locus, expected, heard and the proof that heard
it); an accepted verdict carrying defects, or without
the audit basis.

`render` generates the repair log from the journal: the
disposition table (every adjudicated take, its verdict,
its basis) and exactly one '## Repair N' section per
repair take, each with the '**Defect proof.**' block
(the replaced take's adjudicated defects) and the
'**Post-repair verification.**' block (the replacement
take's own adjudication) — the structure the voice gate
verifies (v2.12 item 6, Decision 3), produced from the
journal instead of re-typed. The generator renders only
what the journal records: a repair whose replaced take
carries no adjudication row is a recording gap and the
render refuses, naming it, rather than fabricating a
defect proof.
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voice_dispatch import JOURNAL_NAME, journal_rows  # noqa: E402

VERDICTS = {'accepted': 'ACCEPTED',
            'defective': 'DEFECTIVE-DISCARDED'}
ADJUDICATION_STATUSES = tuple(VERDICTS.values())
TAKE_RE = re.compile(r'(r|repair)\d+')
DEFECT_FIELDS = ('locus', 'expected', 'heard', 'proof')


class DispositionRefused(ValueError):
    """The journal state forbids this disposition."""


def _log(work, event):
    full = {'ts': time.strftime('%Y-%m-%dT%H:%M:%SZ',
                                time.gmtime()), **event}
    with (Path(work) / JOURNAL_NAME).open(
            'a', encoding='utf-8') as f:
        f.write(json.dumps(full, ensure_ascii=False) + '\n')
    return full


def adjudications(rows):
    """{take: row} for the journal's adjudication rows."""
    out = {}
    for row in rows:
        if row.get('status') in ADJUDICATION_STATUSES:
            out[row.get('take')] = row
    return out


def repair_takes(rows):
    """The completed repair takes, in journal order
    (the gate's own derivation: OK rows whose take is
    r<n> / repair<n>, sorted by number)."""
    takes = []
    for row in rows:
        take = row.get('take')
        if row.get('status') == 'OK' \
                and isinstance(take, str) \
                and TAKE_RE.fullmatch(take) \
                and take not in takes:
            takes.append(take)
    takes.sort(key=lambda t: int(re.search(r'\d+', t).group()))
    return takes


def adjudicate(work, take, verdict, defects=None,
               basis=None, part=1):
    """Record the disposition of one synthesized take,
    once. Returns the row written; raises
    DispositionRefused before any write when the journal
    state forbids it."""
    if verdict not in VERDICTS:
        raise DispositionRefused(
            'verdict must be one of ' +
            ', '.join(sorted(VERDICTS)) + '; got ' +
            repr(verdict))
    defects = list(defects or [])
    rows = journal_rows(work)
    done = [r for r in rows if r.get('take') == take
            and r.get('part') == part
            and r.get('status') == 'OK']
    if not done:
        raise DispositionRefused(
            'take ' + repr(take) + ' has no completed (OK) '
            'synthesis row in the journal — a disposition '
            'judges a take that was actually synthesized')
    if take in adjudications(rows):
        raise DispositionRefused(
            'take ' + repr(take) + ' already carries an '
            'adjudication row — a disposition is recorded '
            'once, when decided (programme item (d))')
    if verdict == 'defective':
        if not defects:
            raise DispositionRefused(
                'a defective verdict requires at least one '
                'proven defect (locus, expected, heard, '
                'proof) — an unproven defect authorizes '
                'nothing (V6)')
        for d in defects:
            if not isinstance(d, dict) or any(
                    not isinstance(d.get(f), str)
                    or not d.get(f).strip()
                    for f in DEFECT_FIELDS):
                raise DispositionRefused(
                    'each defect must name locus, expected, '
                    'heard and proof, all non-empty; got ' +
                    repr(d))
        if basis is None:
            basis = '; '.join(
                d['locus'] + ': ' + d['expected'] +
                ' heard as ' + d['heard'] + ' — ' + d['proof']
                for d in defects)
    else:
        if defects:
            raise DispositionRefused(
                'an accepted verdict carries no defects — '
                'a take with a proven defect is defective, '
                'not accepted')
        if basis is None or not str(basis).strip():
            raise DispositionRefused(
                'an accepted verdict requires the audit '
                'basis (what was checked, and its result)')
    row = {'part': part, 'take': take,
           'status': VERDICTS[verdict], 'basis': basis}
    if defects:
        row['defects'] = defects
    return _log(work, row)


def _defect_proof(row):
    """The defect-proof text for one DEFECTIVE-DISCARDED
    row: its structured defects when recorded, else its
    basis (the E14-era form)."""
    defects = row.get('defects')
    if isinstance(defects, list) and defects:
        parts = []
        for d in defects:
            parts.append(
                str(d.get('locus')) + ' — ' +
                str(d.get('expected')) + ' heard as ' +
                str(d.get('heard')) + ' (' +
                str(d.get('proof')) + ')')
        return ('The ' + str(row.get('take')) +
                ' take was adjudicated defective on ' +
                str(len(parts)) + ' proven locus' +
                ('i' if len(parts) != 1 else '') + ': ' +
                '; '.join(parts) + '.')
    return ('The ' + str(row.get('take')) +
            ' take was adjudicated defective: ' +
            str(row.get('basis')) + '.')


def _verification(take, row):
    """The post-repair verification text for the repair
    take itself, from its own adjudication row."""
    if row is None:
        return ('Post-repair verification is not yet '
                'recorded: take ' + take + ' carries no '
                'adjudication row in the journal yet.')
    if row.get('status') == 'ACCEPTED':
        return ('Take ' + take + ' passed the complete '
                'audit and stands as the ACCEPTED take: ' +
                str(row.get('basis')) + '.')
    return ('Take ' + take + ' was audited by the same '
            'route and adjudicated defective — ' +
            str(row.get('basis')) + ' — see the next '
            'repair.')


def render_repair_sections(rows):
    """The '## Repair N' sections, generated from the
    journal. Raises DispositionRefused when a repair's
    replaced take carries no adjudication row (a
    recording gap the render will not paper over)."""
    adj = adjudications(rows)
    sections = []
    for i, take in enumerate(repair_takes(rows)):
        replaced = 'main' if i == 0 else \
            repair_takes(rows)[i - 1]
        row = adj.get(replaced)
        if row is None or row.get('status') != \
                'DEFECTIVE-DISCARDED':
            raise DispositionRefused(
                'repair take ' + take + ' replaces ' +
                replaced + ', which carries no '
                'DEFECTIVE-DISCARDED adjudication row in '
                'the journal — record the disposition '
                'first; the render generates from the '
                'journal, never invents a defect proof')
        sections.append(
            '## Repair ' + str(i + 1) + '\n\n'
            '**Defect proof.** ' + _defect_proof(row) +
            '\n\n**Post-repair verification.** ' +
            _verification(take, adj.get(take)))
    return '\n\n'.join(sections)


def render_disposition_table(rows):
    adj = adjudications(rows)
    lines = ['| Take | Verdict | Basis |',
             '| --- | --- | --- |']
    order = ['main'] + repair_takes(rows)
    for take in order:
        row = adj.get(take)
        if row is None:
            continue
        verdict = ('ACCEPTED' if row.get('status') ==
                   'ACCEPTED' else 'DEFECTIVE-DISCARDED')
        lines.append('| ' + take + ' | ' + verdict +
                     ' | ' + str(row.get('basis')) + ' |')
    return '\n'.join(lines)


def render_repair_log(rows):
    """The generated repair log: disposition table +
    Repair sections. This is a rendering of the journal
    (tts-journal.jsonl), never its source."""
    parts = ['## Take dispositions (generated from '
             'tts-journal.jsonl)',
             render_disposition_table(rows),
             render_repair_sections(rows)]
    return '\n\n'.join(p for p in parts if p) + '\n'


def _parse_defect(text):
    parts = [p.strip() for p in text.split('|')]
    if len(parts) != 4:
        raise DispositionRefused(
            '--defect takes locus|expected|heard|proof; '
            'got ' + repr(text))
    return dict(zip(DEFECT_FIELDS, parts))


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='voice_dispositions',
        description='Record take dispositions once in '
                    'the TTS journal and render the '
                    'repair log from it (programme '
                    'item (d)).')
    sub = ap.add_subparsers(dest='cmd', required=True)
    pa = sub.add_parser(
        'adjudicate', help='record one take\'s '
                           'disposition in the journal')
    pa.add_argument('--work', required=True,
                    help='project voice work directory '
                         '(holds the tts journal)')
    pa.add_argument('--take', required=True)
    pa.add_argument('--part', type=int, default=1)
    pa.add_argument('--verdict', required=True,
                    choices=sorted(VERDICTS))
    pa.add_argument('--defect', action='append',
                    default=[],
                    help='locus|expected|heard|proof '
                         '(repeatable; required for a '
                         'defective verdict)')
    pa.add_argument('--basis',
                    help='the audit basis (required for '
                         'an accepted verdict; composed '
                         'from the defects when omitted '
                         'for a defective one)')
    pr = sub.add_parser(
        'render', help='render the repair log from the '
                       'journal')
    pr.add_argument('--work', required=True)
    pr.add_argument('--out', help='write the rendering '
                                  'here instead of '
                                  'stdout')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'adjudicate':
            defects = [_parse_defect(t) for t in a.defect]
            row = adjudicate(a.work, a.take, a.verdict,
                             defects=defects, basis=a.basis,
                             part=a.part)
            print(json.dumps(row, sort_keys=True,
                             ensure_ascii=False))
            return 0
        text = render_repair_log(journal_rows(a.work))
    except DispositionRefused as exc:
        print('REFUSED: ' + str(exc))
        return 2
    if a.out:
        Path(a.out).write_text(text, encoding='utf-8')
        print('wrote ' + a.out)
    else:
        print(text, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
