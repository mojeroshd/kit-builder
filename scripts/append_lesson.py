#!/usr/bin/env python3
"""Append lessons, regenerate derived files and prove the Git transaction."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = 'docs/experience-journal.jsonl'
OLD_JOURNAL = 'TOOLCHAIN/RULES/experience-journal.jsonl'  # pre-2026-12-11 archive move
INDEX = 'docs/LESSONS.md'
LEGACY_INDEX = 'LESSONS.md'
PINS = 'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json'
MODULES = 'TOOLCHAIN/SYSTEM/modules.json'
LOCKS = 'TOOLCHAIN/tests/role-byte-locks.json'
OUTPUTS = (JOURNAL, INDEX)
# Historical append commits (before simplify round 3,
# 2026-12-12) also carried the three pin/manifest
# outputs; verify_commit still proves those commits
# in their own form. New appends stage journal+index.
LEGACY_OUTPUTS = (JOURNAL, INDEX, PINS, MODULES, LOCKS)
FIELDS = {'stage', 'symptom', 'root_cause', 'tested_remedy', 'evidence',
          'applicability_conditions', 'resolution_status', 'evidence_availability', 'record_kind'}
RECORD_KIND = 'REUSABLE_LESSON_NOT_OPERATIONAL_AUTHORITY'


def fail(message):
    raise ValueError(message)


def require(condition, message):
    if not condition:
        fail(message)


def git(*args, ok=(0,)):
    result = subprocess.run(['git', *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode not in ok:
        fail('Git command failed: ' + result.stderr.decode('utf-8', 'replace').strip())
    return result.stdout


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'Duplicate JSON key: ' + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda x: fail('Non-finite JSON value: ' + x))


def encode_json(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def journal_rows(raw):
    require(raw.endswith(b'\n'), 'Journal must end at a line boundary')
    result = [load_json(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
    ids = [entry.get('id') for entry in result]
    require(all(isinstance(x, str) and re.fullmatch(r'L\d+', x) for x in ids), 'Invalid lesson ID')
    require(len(ids) == len(set(ids)), 'Duplicate lesson ID')
    return result


def index_bytes(raw, journal_path=JOURNAL):
    rows = journal_rows(raw)
    head = ('# Lessons index\n\nGenerated, not a source. Rules: `docs/RULES.md`; lessons: '
            '`' + journal_path + '`.\n\n'
            'Regenerate: `python3 -B TOOLCHAIN/tests/test_rules_docs.py --write-index`\n\n')
    return (head + ''.join(f"- {r['id']} ({r['stage']}): {' '.join(r['symptom'].split())}\n" for r in rows)).encode()


def next_id(rows):
    return max((int(row['id'][1:]) for row in rows), default=0) + 1


def validate_new(entry):
    require(isinstance(entry, dict) and set(entry) == FIELDS, 'New entry must have exactly the existing fields, without id')
    for key in FIELDS - {'evidence'}:
        require(isinstance(entry[key], str) and bool(entry[key].strip()), 'Missing or invalid field: ' + key)
    require(entry['record_kind'] == RECORD_KIND, 'Invalid record kind')
    require(isinstance(entry['evidence'], list) and bool(entry['evidence']) and
            all(isinstance(x, str) and x.strip() for x in entry['evidence']), 'Evidence must be a nonempty list')


def new_metadata(old, new_journal, outputs=OUTPUTS):
    previous = old[JOURNAL]; old_hash = digest(previous); new_hash = digest(new_journal)
    # Historical append commits carry the pre-archive journal path in the
    # index head; preserve whichever form the existing index uses.
    journal_path = JOURNAL if old[INDEX] == index_bytes(previous) else OLD_JOURNAL
    require(old[INDEX] == index_bytes(previous, journal_path), 'Existing generated index is out of sync')
    derived = {JOURNAL: new_journal,
               INDEX: index_bytes(new_journal, journal_path)}
    if outputs == OUTPUTS:
        return derived
    pins = load_json(old[PINS]); matches = [group[k] for group in pins['domains'].values() for k in (JOURNAL, OLD_JOURNAL) if k in group]
    require(len(matches) == 1 and matches[0] == {'sha256': old_hash, 'bytes': len(previous)}, 'Existing runtime journal pin is stale')
    matches[0].update(sha256=new_hash, bytes=len(new_journal))
    modules = load_json(old[MODULES]); matches = [r for r in modules['files'] if r['source'] in ('../docs/experience-journal.jsonl', 'RULES/experience-journal.jsonl')]
    require(len(matches) == 1 and matches[0]['release_sha256'] == old_hash, 'Existing module journal hash is stale')
    matches[0]['release_sha256'] = new_hash
    locks = load_json(old[LOCKS]); mapping = locks['files_excluding_this_manifest']
    for role in ('AI1_Research_Agent', 'AI2_Pipeline_Agent'):
        key = role + '/EXPERIENCE_JOURNAL.jsonl'
        require(mapping[key] == old_hash, 'Existing role journal hash is stale: ' + role)
        mapping[key] = new_hash
    derived.update({PINS: encode_json(pins),
                    MODULES: encode_json(modules),
                    LOCKS: encode_json(locks)})
    return derived


def proof(old, new, outputs=OUTPUTS):
    previous, current = old[JOURNAL], new[JOURNAL]
    require(current.startswith(previous) and len(current) > len(previous), 'Prior journal bytes changed or nothing was appended')
    old_rows = journal_rows(previous); new_rows = journal_rows(current)
    require(len(new_rows) > len(old_rows), 'No new lesson entries')
    expected = next_id(old_rows)
    for row in new_rows[len(old_rows):]:
        require(row.get('id') == 'L%02d' % expected, 'New lesson IDs are not next-free sequential IDs')
        validate_new({k: v for k, v in row.items() if k != 'id'})
        expected += 1
    derived = new_metadata(old, current, outputs)
    require(all(new[name] == derived[name] for name in outputs), 'Index or journal metadata differs from the intended derived outputs')
    return len(old_rows), len(new_rows) - len(old_rows)


def object_bytes(ref, path):
    return git('show', ref + ':' + path)


def check_staged():
    changed = set(git('diff', '--cached', '--name-only', '-z').decode().split('\0')) - {''}
    require(changed == set(OUTPUTS), 'All and only the derived outputs must be staged together')
    old = {n: object_bytes('HEAD', n) for n in OUTPUTS}
    new = {n: git('show', ':' + n) for n in OUTPUTS}
    return proof(old, new)


def verify_commit(commit):
    identity = git('rev-parse', '--verify', commit + '^{commit}').decode().strip()
    parents = git('rev-list', '--parents', '-n', '1', identity).decode().split()
    require(len(parents) == 2, 'Proof requires a single-parent append commit')
    parent = parents[1]
    changed = set(git('diff', '--name-only', '-z', parent, identity).decode().split('\0')) - {''}
    outputs = None
    for candidate in (OUTPUTS, LEGACY_OUTPUTS):
        legacy = (set(candidate) - {INDEX}) | {LEGACY_INDEX}
        old_journal = (set(candidate) - {JOURNAL}) | {OLD_JOURNAL}
        old_journal_legacy = (legacy - {JOURNAL}) | {OLD_JOURNAL}
        if changed in (set(candidate), legacy, old_journal,
                       old_journal_legacy):
            outputs = candidate
            break
    require(outputs is not None, 'Append commit must contain all and only the derived outputs')
    legacy = (set(outputs) - {INDEX}) | {LEGACY_INDEX}
    old_journal = (set(outputs) - {JOURNAL}) | {OLD_JOURNAL}
    old_journal_legacy = (legacy - {JOURNAL}) | {OLD_JOURNAL}
    source_index = LEGACY_INDEX if changed in (legacy, old_journal_legacy) else INDEX
    source_journal = OLD_JOURNAL if changed in (old_journal, old_journal_legacy) else JOURNAL
    def canonical_bytes(ref):
        return {n: object_bytes(ref, source_index if n == INDEX else source_journal if n == JOURNAL else n) for n in outputs}
    return identity, proof(canonical_bytes(parent), canonical_bytes(identity), outputs)



# Grandfathered append commits (audit 2026-11-22): commits whose
# lesson append was bundled with other work before verify_history
# was enforced against the full history. Each entry is named, not
# patterned — a new bundled append still fails. 2502dae (L374,
# the grade test) carried its FROZEN_FORMAT_V1.md method-doc
# section (+68 lines) in the same commit as the five derived
# outputs; every append after it is a clean five-output commit
# (L375-L378 verified). Recorded in docs/DECISIONS.md, 2026-11-22.
GRANDFATHERED_APPEND_COMMITS = frozenset({
    '2502dae639ec69d168baac2ce17ce9d47a626d16',
    # Privacy scrub (owner order 2026-12-10): personal emails
    # removed from HEAD, including journal rows; not a lesson
    # append, bundled by necessity with the other scrubbed files.
    'a58c00e442447e0e4301a9c493ed9c12eed82dde',
})


def verify_history():
    script = 'scripts/append_lesson.py'
    introduced = git('log', '--reverse', '--diff-filter=A', '--format=%H', '--', script).decode().splitlines()
    if not introduced:
        require(not git('ls-files', '--', script).strip(), 'Cannot identify the script introduction commit')
        return 0
    start = introduced[0]
    commits = git('rev-list', '--reverse', '--full-history', '--parents', start + '..HEAD').decode().splitlines()
    checked = 0
    for line in commits:
        parts = line.split(); commit, parents = parts[0], parts[1:]
        if not parents:
            continue
        def journal_at(ref):
            try:
                return object_bytes(ref, JOURNAL)
            except ValueError:
                return object_bytes(ref, OLD_JOURNAL)
        current = journal_at(commit)
        parent_contents = [journal_at(parent) for parent in parents]
        if all(current != previous for previous in parent_contents):
            require(len(parents) == 1, 'Journal changes made directly in a merge commit are not allowed')
            if commit in GRANDFATHERED_APPEND_COMMITS:
                continue
            verify_commit(commit); checked += 1
    return checked


def check_unknown_hash_references(old):
    known = set()
    for name in (JOURNAL, INDEX):
        output = git('grep', '-I', '-l', '-F', digest(old[name]), '--', ok=(0, 1)).decode().splitlines()
        unknown = set(output) - (known if name == JOURNAL else set())
        require(not unknown, 'Unrecognized hash references require review: ' + ', '.join(sorted(unknown)))


def atomic_write(path, raw):
    mode = path.stat().st_mode & 0o777
    fd, tmp = tempfile.mkstemp(prefix='.lesson-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as file:
            file.write(raw); file.flush(); os.fsync(file.fileno())
        os.chmod(tmp, mode); os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def read_input(input_path):
    source = Path(input_path).resolve(strict=True)
    require(not source.is_relative_to(ROOT), 'Input JSON must be outside the repository')
    incoming = load_json(source.read_bytes())
    require(isinstance(incoming, list) and bool(incoming), 'Input must be a nonempty JSON array')
    return incoming


def rebind_entries(specs):
    entries = []
    cache = {}
    for spec in specs:
        require(isinstance(spec, dict) and set(spec) <= {'source_commit', 'id', 'applicability_append'} and {'source_commit', 'id'} <= set(spec), 'Invalid rebind spec')
        commit, lesson_id = spec['source_commit'], spec['id']
        require(isinstance(commit, str) and re.fullmatch(r'[0-9a-f]{40}', commit), 'Rebind requires a full source commit SHA')
        require(isinstance(lesson_id, str) and re.fullmatch(r'L\d+', lesson_id), 'Invalid source lesson ID')
        if commit not in cache:
            _, (prior, _) = verify_commit(commit)
            cache[commit] = journal_rows(object_bytes(commit, JOURNAL))[prior:]
        found = [x for x in cache[commit] if x['id'] == lesson_id]
        require(len(found) == 1, 'Lesson was not appended in source commit: ' + lesson_id)
        entry = {k: v for k, v in found[0].items() if k != 'id'}
        if 'applicability_append' in spec:
            extra = spec['applicability_append']
            require(isinstance(extra, str) and extra.strip(), 'Invalid applicability addition')
            entry['applicability_conditions'] += ' ' + extra.strip()
        validate_new(entry)
        entries.append(entry)
    return entries


def append_entries(incoming):
    require(not git('status', '--porcelain', '--untracked-files=all').strip(), 'Refusing unrelated tracked, staged or untracked changes')
    old = {n: (ROOT / n).read_bytes() for n in OUTPUTS}
    check_unknown_hash_references(old)
    existing = journal_rows(old[JOURNAL]); sequence = next_id(existing)
    seen = {' '.join(row['symptom'].casefold().split()) for row in existing}
    additions = []
    for entry in incoming:
        validate_new(entry)
        normalized = ' '.join(entry['symptom'].casefold().split())
        require(normalized not in seen, 'Duplicate lesson symptom: ' + entry['symptom'])
        seen.add(normalized)
        additions.append({'id': 'L%02d' % sequence, **entry}); sequence += 1
    encoded = b''.join((json.dumps(x, ensure_ascii=False) + '\n').encode() for x in additions)
    updates = new_metadata(old, old[JOURNAL] + encoded)
    prior, added = proof(old, updates)
    try:
        for name in OUTPUTS:
            atomic_write(ROOT / name, updates[name])
        git('add', '--', *OUTPUTS)
        require(check_staged() == (prior, added), 'Staged proof mismatch')
    except Exception:
        for name in OUTPUTS:
            atomic_write(ROOT / name, old[name])
        git('reset', '-q', '--', *OUTPUTS)
        raise
    print('append-only proof: PASS; previous_entries=%d added=%d; all derived outputs staged together' % (prior, added))
    print('New lesson IDs: ' + ','.join(x['id'] for x in additions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    a = commands.add_parser('append'); a.add_argument('--input', required=True)
    r = commands.add_parser('rebind'); r.add_argument('--input', required=True)
    v = commands.add_parser('verify'); v.add_argument('--commit', required=True)
    commands.add_parser('verify-history')
    args = parser.parse_args()
    if args.command == 'append':
        append_entries(read_input(args.input))
    elif args.command == 'rebind':
        append_entries(rebind_entries(read_input(args.input)))
    elif args.command == 'verify':
        identity, (prior, added) = verify_commit(args.commit)
        print('append-only proof: PASS; commit=%s previous_entries=%d added=%d' % (identity, prior, added))
    else:
        print('append-only history: PASS; append_commits=%d' % verify_history())


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, UnicodeError, json.JSONDecodeError) as error:
        print('append-only proof: FAIL; ' + str(error), file=sys.stderr)
        sys.exit(1)
