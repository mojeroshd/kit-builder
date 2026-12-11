"""Documentation invariants and the generated journal index."""
from pathlib import Path
import ast
import hashlib
import json
import contextlib
import io
import shlex
import os
import re
import subprocess
import sys
import tempfile
import shutil
import unittest

ROOT = Path(__file__).resolve().parents[2]
JOURNAL = ROOT / 'docs/experience-journal.jsonl'
INDEX = ROOT / 'docs/LESSONS.md'

# Exact paths are deliberate: every newly introduced guidance file requires review.
CLASSIFICATION = {
    'AGENTS.md': ('entry', 'agent entry'),
    'HANDOFF_SPEC.md': ('active', 'contract'),
    'PROJECT.md': ('active', 'roadmap'),
    'docs/LESSONS.md': ('generated', 'generated journal index'),
    'README.md': ('active', 'setup and commands'),
    'TOOLCHAIN/SYSTEM/contracts/VERSIONS.md': ('active', 'contract version status'),
    'docs/experience-journal.jsonl': ('journal', 'active lesson journal'),
    'docs/archive/TOOLCHAIN-RULES/agent-practice-license.txt': ('data', 'license text'),
    'TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/requirements.txt': ('data', 'dependency list'),
    'TOOLCHAIN/SYSTEM/assets/shared/skills/explanatory-motion-examples/filetype-sort/LICENSE-LUCIDE.txt': ('data', 'license text'),
    'TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/manrope-OFL.txt': ('data', 'license text'),
    'TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/spacegrotesk-OFL.txt': ('data', 'license text'),
    'TOOLCHAIN/requirements-publication.txt': ('data', 'dependency list'),
    'docs/audit/cleanup-regressions.txt': ('data', 'historical test output'),
    'docs/audit/migration-redteam-pack-2026-12-10/answer-6-migration-design.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/placement-audit-synthesis-2026-12-09.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/decision-2026-12-08.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/inventory.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/yield-ledger-baseline.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/closed-packets-status.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/follow-up-audit-2026-12-09-synthesis.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-redteam-pack-2026-12-10/mechanical-fact-boundary-design-synthesis.md': ('history', 'historical audit evidence'),
    'docs/audit/migration-ws5-dispositions-2026-12-10.md': ('history', 'historical audit evidence'),
    'docs/audit/mlai-fixprogram-verification-2026-12-10/PROMPT.md': ('history', 'historical audit evidence'),
    'docs/audit/mlai-fixprogram-verification-2026-12-10/MANIFEST.md': ('history', 'historical audit evidence'),
    'docs/audit/mlai-fixprogram-verification-2026-12-10/calibration-facezoom.md': ('history', 'historical audit evidence'),
    'docs/evidence/handoff-v3-consent-red/output.txt': ('data', 'historical test output'),
    'docs/evidence/handoff-v3-consent-scope-red/output.txt': ('data', 'historical test output'),
    'docs/evidence/handoff-v3-coverage-red/output.txt': ('data', 'historical test output'),
    'docs/evidence/handoff-v3-minimal-red/output.txt': ('data', 'historical test output'),
    'docs/evidence/handoff-v3-red/output.txt': ('data', 'historical test output'),
    'docs/TOOLCHAIN_HISTORY.md': ('history', 'Toolchain historical-location notice'),
    'docs/ADVISOR_HANDOFF.md': ('active', 'status'),
    'docs/DECISIONS.md': ('active', 'owner decisions'),
    'docs/growth-30day-plan-2026-12-10.md': ('history', 'historical growth-plan execution record'),
    'docs/CAPABILITIES.md': ('rules', 'capability registry'),
    'docs/PRODUCTION-LINE.md': ('rules', 'production line checklist'),
    'docs/CONTROL-PLAN.md': ('contract', 'failure-mode control plan'),
    'docs/DELIVERABLE-SPEC.md': ('contract', 'deliverable specification'),
    'docs/STYLE-AND-NICHE-CHANGE.md': ('rules', 'style and niche change playbook'),
    'docs/ADVISOR_QUEUE.md': ('history', 'historical prompt queue'),
    'docs/ADVISOR_START.md': ('entry', 'advisor entry'),
    'docs/AGENT-DOCTRINE.md': ('rules', 'standing operating doctrines'),
    'docs/BASELINES.md': ('active', 'pins'),
    'docs/CHANNEL.md': ('active', 'creative direction'),
    'docs/CLEANUP.md': ('history', 'historical cleanup evidence'),
    'docs/FRICTION_LOG.md': ('history', 'historical friction log'),
    'docs/GROQ_WHISPER_LIVE_CHECK.md': ('history', 'historical live-check evidence'),
    'docs/LEGACY_STUDIO_TESTS.md': ('history', 'historical legacy inventory'),
    'docs/PHASE1_ISOLATION_REPORT.md': ('history', 'historical investigation'),
    'docs/RULES.md': ('rules', 'canonical active rules'),
    'docs/STAGE_RULES.md': ('rules', 'stage hard-rules checklists'),
    'docs/FROZEN_FORMAT_V1.md': ('rules', 'frozen format method'),
    'docs/STORY_FORMAT.md': ('rules', 'locked story format'),
    'docs/story_craft.md': ('rules', 'story craft reference'),
    'docs/thumbnail-policy.md': ('rules', 'thumbnail contract'),
    'docs/RUNBOOK.md': ('active', 'episode operations'),
    'docs/STUDIO_TEST_DEPENDENCIES.md': ('history', 'historical investigation'),
    'docs/agent-skills/kit-builder-agent-SKILL.md': ('pointer', 'Kit Builder skill'),
    'docs/agent-skills/studio-agent-SKILL.md': ('pointer', 'Studio skill'),
    'docs/ledger/handoff-v3-contract.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/rehearsal-01-handoff-v3.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/rehearsal-teapot-dome-resume.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/advisor-lessons-1.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/agent-lesson-capture.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/docs-entry-path.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/docs-single-source.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-doc-legibility.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-doc-shot-bounds.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-studio-doc.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/single-rule-source.md': ('history', 'task ledger, historical evidence'),
}


ENTRY_PATHS = {'AGENTS.md', 'docs/ADVISOR_START.md'}
SOURCES = ('docs/RULES.md', 'docs/experience-journal.jsonl', 'docs/ADVISOR_HANDOFF.md')
ACTIVE_ROLE_PATHS = {'setup and commands': 'README.md', 'creative direction': 'docs/CHANNEL.md',
                     'contract': 'HANDOFF_SPEC.md', 'status': 'docs/ADVISOR_HANDOFF.md',
                     'pins': 'docs/BASELINES.md', 'roadmap': 'PROJECT.md',
                     'owner decisions': 'docs/DECISIONS.md',
                     'contract version status': 'TOOLCHAIN/SYSTEM/contracts/VERSIONS.md',
                     'episode operations': 'docs/RUNBOOK.md'}
ACTIVE_ROLES = set(ACTIVE_ROLE_PATHS)
CATEGORIES = {'entry', 'active', 'pointer', 'history', 'generated', 'rules', 'fixture', 'contract', 'data', 'journal'}

# Location-wide policies apply to all descendants. The notice is outside the
# packaged Toolchain tree so it cannot become a package member or alter it.
LOCATION_RULES = (
    ('.front-tool-cache/', 'generated', 'local tool cache'),
    ('TOOLCHAIN/.front-work/', 'generated', 'local generated worktree'),
    ('TOOLCHAIN/SYSTEM/contracts/', 'contract', 'versioned contract material'),
    ('TOOLCHAIN/', 'history', 'historical implementation material'),
    ('docs/ledger/', 'history', 'historical task ledger'),
    ('docs/archive/', 'history', 'archived root material'),
    ('skills/', 'data', 'archived agent skill playbooks'),
)
HISTORY_NOTICES = {'TOOLCHAIN/': 'docs/TOOLCHAIN_HISTORY.md',
                   'CHANNEL_CONCEPT_EN.txt': 'docs/TOOLCHAIN_HISTORY.md',
                   'docs/archive/': 'docs/archive/README.md'}


def location_covers(name, location):
    return name.startswith(location) if location.endswith('/') else name == location


def classify(name, classification):
    # Fixtures are data, not instructions, wherever their test tree is located.
    if re.search(r'(?:^|/)tests/fixtures/', name):
        return ('fixture', 'test fixture data')
    if name in classification:
        return classification[name]
    return next(((category, role) for prefix, category, role in LOCATION_RULES
                 if name.startswith(prefix)), None)


def inspect_markdown(root):
    # Walk the entire checkout, including ignored/generated material. Git's own
    # metadata, symlinked external directories and the front tooling's
    # regenerated third-party payload cache (test-deps/, the pip --target
    # directory named in .gitignore and provisioned by front_research) are
    # not repository contents.
    found = []
    for directory, subdirs, files in os.walk(root, followlinks=False):
        subdirs[:] = [d for d in subdirs if d != '.git' and d != 'test-deps'
                      and not (Path(directory) / d).is_symlink()]
        for name in files:
            if name.lower().endswith(('.md', '.markdown', '.txt', '.text', '.rst', '.adoc', '.asciidoc', '.org', '.jsonl')):
                found.append((Path(directory) / name).relative_to(root).as_posix())
    return sorted(found)



def document_errors(name, category, role, text):
    """Apply the same structural rules to every document in a category."""
    errors = []
    if not text.strip():
        return ['Empty Markdown: ' + name]
    if name.startswith('docs/ledger/') and category != 'history':
        errors.append('Ledger files must be history: ' + name)
    if category == 'entry':
        positions = [text.find(source) for source in SOURCES]
        if any(pos < 0 for pos in positions) or positions != sorted(positions):
            errors.append('Entry must list all sources in order: ' + name)
        if not re.search(r'search[^\n]*docs/experience-journal\.jsonl', text, re.I) or not re.search(r'never read[^\n]*(?:in full|entire)', text, re.I):
            errors.append('Entry must search, never read the journal in full: ' + name)
        if 'LESSONS.md' not in text or not re.search(r'\bindex\b', text, re.I):
            errors.append('Entry must identify the journal index: ' + name)
    elif category == 'pointer':
        if len(text) > 1000 or not any(target in text for target in (*ENTRY_PATHS, SOURCES[0])):
            errors.append('Pointer must be short and target an entry or rules: ' + name)
    elif category == 'history':
        if not any(location_covers(name, prefix) for prefix in HISTORY_NOTICES) and not name.startswith('docs/ledger/') and not re.match(r'^(?:>\s*)?(?:historical\b|superseded\b)', text, re.I):
            errors.append('History requires an opening notice: ' + name)
    elif category == 'active':
        if role not in ACTIVE_ROLES or not text.startswith(f'> Scope: {role}. Active rules: docs/RULES.md.\n'):
            errors.append('Active document requires a scope line: ' + name)
        opening = text.splitlines()[1:]
        opening = next((line for line in opening if line.strip()), '')
        if re.match(r'^(?:>\s*)?(?:Superseded\b|Scope:)', opening, re.I):
            errors.append('Active document has an extra opening notice: ' + name)
    return errors


def obsolete_guidance_regressions(name, category, role, text):
    """Regression checks for previously observed conflicts, not a semantic proof."""
    if category in {'history', 'rules', 'generated', 'fixture', 'contract'}:
        return []
    if category == 'active' and role == 'contract':
        # The protected Consumer verification section is preserved as-is; its
        # token-storage instruction is superseded by C13 in a preceding notice.
        before, found, rest = text.partition('## Consumer verification')
        _, found_end, after = rest.partition('## Core interchange and evidence')
        if not found or not found_end:
            return ['Protected contract sections missing: ' + name]
        text = before + after
    patterns = [r'never write it to a file', r'do not put the token in a file',
                r'short-lived[^\n]*token', r'/vercel/sandbox/data',
                r'^#{1,6}\s+(?:Working rules|C\. Rules)\s*$']
    return ['Obsolete active guidance: ' + name] if any(
        re.search(pattern, text, re.I | re.M) for pattern in patterns) else []


def review_markdown(root, classification):
    files = inspect_markdown(root)
    if not files:
        return ['No Markdown files inspected']
    errors = ['Unclassified: ' + name for name in files if classify(name, classification) is None]
    errors += ['Missing classified file: ' + name for name in sorted(set(classification) - set(files))]
    entries = {name for name, (category, _) in classification.items() if category == 'entry'}
    if entries != ENTRY_PATHS:
        errors.append('Exactly the two designated entry files are required')
    roles = [(role, name) for name, (category, role) in classification.items() if category == 'active']
    if set(roles) != set(ACTIVE_ROLE_PATHS.items()) or len(roles) != len(ACTIVE_ROLE_PATHS):
        errors.append('Exactly one designated active document per named role is required')
    for prefix, notice in HISTORY_NOTICES.items():
        if any(location_covers(name, prefix) and classify(name, classification) is not None
               and classify(name, classification)[0] == 'history' for name in files):
            source = root / notice
            if not source.is_file() or not all(word in source.read_text(encoding='utf-8')
                                               for word in ('Historical', prefix, 'docs/RULES.md', 'AGENTS.md',
                                                            'not the active rules')):
                errors.append('Missing location history notice: ' + prefix)
    for name in files:
        item = classify(name, classification)
        if item is None:
            continue
        category, role = item
        if not role.strip() or category not in CATEGORIES:
            errors.append('Invalid classification: ' + name)
            continue
        if category in {'fixture', 'data', 'journal'}:
            continue  # Data and the independently checked journal are not rule documents.
        text = (root / name).read_text(encoding='utf-8')
        errors.extend(document_errors(name, category, role, text))
        errors.extend(obsolete_guidance_regressions(name, category, role, text))
    return errors


HANDOFF_MAX_LINES = 30
RULE_DEFINITION = re.compile(r'^\s*[-*]\s+\[([CAKS]\d{2})\]\s+', re.M)


def single_source_structure_errors(roadmap, handoff, rule_documents):
    errors = []
    match = re.search(r'(?ms)^## Stages\n(.*?)^## Current step\s*$', roadmap)
    if not match:
        errors.append('Roadmap stages or current-step section missing')
    else:
        lines = [line for line in match.group(1).splitlines() if line.strip()]
        ids = []
        for line in lines:
            item = re.fullmatch(r'(\d+)\. \*\*(?:DONE|IN PROGRESS|NEXT|LATER)\b.*?\*\*.*Done criterion:.*Evidence.*', line)
            if item:
                ids.append(int(item.group(1)))
            else:
                errors.append('Every stage must be exactly one status line: ' + line)
        if ids != [1, 2, 3, 4, 5, 6]:
            errors.append('Expected six distinct ordered stage lines')
    if len(handoff.splitlines()) > HANDOFF_MAX_LINES:
        errors.append('Advisor handoff exceeds fixed line limit')
    locations = {}
    for name, text in rule_documents.items():
        for rule in RULE_DEFINITION.findall(text):
            locations.setdefault(rule, []).append(name)
    for rule, names in locations.items():
        if len(names) > 1:
            errors.append('Duplicate rule ID ' + rule + ': ' + ', '.join(names))
    return errors


# The scope is the owner's active operational documents, not code or records.
CAP_DOCS = ('docs/RULES.md', 'docs/RUNBOOK.md', 'PROJECT.md',
            'docs/ADVISOR_HANDOFF.md', 'AGENTS.md', 'docs/ADVISOR_START.md')
CAP_NUMBER = r'(?:[0-9۰-۹]+|one|two|three|four|five|six|seven|eight|nine|ten|fifty)'
CAP_CONTEXT = r'(?:requests?|calls?|chunks?|synthesis|tts|asr|groq|درخواست)'
CAP_PATTERNS = [
    re.compile(r'--(?:asr-max-requests|max-requests)(?:\s+|=)[0-9۰-۹]+', re.I),
    re.compile(r'(?:at most|no more than|maximum(?: of)?|ceiling(?: of)?|limit(?: of)?|cap(?: of)?|up to|حداکثر|سقف)\s*[:=]?\s*' + CAP_NUMBER + r'\s*(?:[- ]\s*)?(?:\w+\s+){0,2}' + CAP_CONTEXT, re.I),
    re.compile(CAP_NUMBER + r'(?:[- ]\s*)(?:requests?|calls?|chunks?)\s+(?:per[- ]video\s+)?(?:cap|ceiling|limit)', re.I),
    re.compile(r'(?:groq|asr|tts|synthesis|comment.{0,15}request).{0,30}(?:cap|ceiling|maximum|limit|max).{0,12}' + CAP_NUMBER + r'\b', re.I),
    re.compile(CAP_NUMBER + r'\s+per[- ]video\s+slots', re.I),
]


def active_cap_literal_errors(documents):
    errors = []
    for name, text in documents.items():
        for number, line in enumerate(text.splitlines(), 1):
            # The active synthesis rule owns its number; parity is checked separately.
            if name == 'docs/RULES.md' and line.startswith('- [K06] '):
                line = re.sub(r'at most (?:one|two|three|four|five|six|seven|eight|nine|ten|[0-9]+) synthesis requests', '', line, flags=re.I)
            if any(pattern.search(line) for pattern in CAP_PATTERNS):
                errors.append(f'Provider/route cap literal in {name}:{number}')
    return errors


def function_node(source, name):
    matches = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == name]
    if len(matches) != 1:
        raise ValueError('Expected exactly one function: ' + name)
    return matches[0]


def argument_default(function, name):
    names = [arg.arg for arg in function.args.args]
    offset = len(names) - len(function.args.defaults)
    index = names.index(name) - offset
    if index < 0:
        raise ValueError('Missing argument default: ' + name)
    value = ast.literal_eval(function.args.defaults[index])
    if type(value) is not int:
        raise ValueError('Expected integer default: ' + name)
    return value


def guarded_upper_bound(function, expression):
    bounds = []
    for node in ast.walk(function):
        if not isinstance(node, ast.Compare):
            continue
        operands = [node.left, *node.comparators]
        for i, operand in enumerate(operands[:-1]):
            if (ast.unparse(operand) == expression and isinstance(node.ops[i], ast.LtE)
                    and isinstance(operands[i + 1], ast.Constant)
                    and type(operands[i + 1].value) is int):
                bounds.append(operands[i + 1].value)
    if len(bounds) != 1:
        raise ValueError('Expected exactly one upper guard for ' + expression)
    return bounds[0]


def cli_default(source, option):
    values = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call) or not any(isinstance(arg, ast.Constant) and arg.value == option for arg in node.args):
            continue
        values.extend(ast.literal_eval(kw.value) for kw in node.keywords if kw.arg == 'default')
    if len(values) != 1 or type(values[0]) is not int:
        raise ValueError('Expected one integer CLI default: ' + option)
    return values[0]


def cap_parity_errors(readme, rules, audio_source, comments_source, cli_source):
    patterns = (r'(\d+)\s+Groq ASR requests', r'(\d+)\s+requests per video')
    matches = [re.findall(pattern, readme, re.I) for pattern in patterns]
    rule_lines = re.findall(r'(?m)^- \[K06\] .*$', rules)
    # The one voice cap is whole-take attempts (K06, audit sweep 2026-12-10);
    # a synthesis-parts number in prose is the superseded second cap.
    attempts = re.findall(r'up to ([0-9]+) whole-take attempts', rule_lines[0], re.I) if len(rule_lines) == 1 else []
    if any(len(values) != 1 for values in matches) or attempts != ['10'] or re.search(
            r'at most (?:one|two|three|four|five|six|seven|eight|nine|ten|[0-9]+) synthesis requests',
            rule_lines[0] if rule_lines else '', re.I) or re.search(
            r'(?:[0-9]+|one|two|three)\s+TTS\s+chunks', readme, re.I):
        return ['Caps must have one canonical documented value']
    documented = (int(matches[0][0]), int(matches[1][0]))
    audio_plan = function_node(audio_source, 'auto_plan')
    audio_run = function_node(audio_source, 'auto_run')
    comments_plan = function_node(comments_source, 'plan')
    code = (argument_default(audio_plan, 'max_asr_requests'),
            guarded_upper_bound(comments_plan, 'max_requests'))
    errors = []
    if documented != code:
        errors.append(f'README caps {documented} do not match code {code}')
    if argument_default(audio_run, 'max_asr_requests') != code[0] or cli_default(cli_source, '--asr-max-requests') != code[0]:
        errors.append('ASR defaults disagree between plan, run and CLI')
    return errors


# Superseded active wording (audit prose sweep, 2026-12-10). Every DECISIONS
# reversal adds its removed phrases here (the register's mandatory
# 'active wording replaced:' line); DECISIONS.md itself is excluded because
# the register quotes the replaced wording as history.
ACTIVE_PROSE_DOCS = ('docs/RULES.md', 'docs/STAGE_RULES.md', 'docs/RUNBOOK.md',
                     'docs/CHANNEL.md', 'docs/AGENT-DOCTRINE.md', 'PROJECT.md',
                     'README.md', 'docs/ADVISOR_HANDOFF.md', 'AGENTS.md',
                     'docs/CAPABILITIES.md', 'docs/PRODUCTION-LINE.md',
                     'HANDOFF_SPEC.md')
SUPERSEDED_PHRASES = (
    'one video per day', 'within the daily cap', 'next free daily slot',
    'repository must be private', 'Both repos stay private',
    'versioned private GitHub releases', 'the Gemini web route is mandatory',
    'the ChatGPT web route is required', 'up to two synthesis requests',
    'at most five synthesis requests', 'Bodoni Moda',
    'tie sparse varied sound effects', 'SFX varied, sparse',
    'do not render or publish video', 'Do not deliver an image or asset list',
    'DONE_WITH_CONCERNS', 'The owner approves the locked script',
    # Verifier verdict 2026-12-10: the RUNBOOK's legacy
    # three-competitor cap, and the seeding stop-list item
    # the owner reversed the same day (DECISIONS entry
    # carries the 'active wording replaced:' line).
    'Select at most three competitor videos',
    'at most three competitor videos',
    'No routine Reddit/Quora link posting',
    # Analytics unblocked 2026-12-10 (owner re-consented with
    # yt-analytics.readonly, YouTube Analytics API enabled, live
    # pull verified): the CAPABILITIES blocker wording is history,
    # never present tense again.
    'Analytics API BLOCKED on scope',
    'today every Analytics row is 403-blocked',
    '403-blocked and Studio-filled',
    # Batch A scatter-audit (2026-12-10): one home per rule.
    'never run one flat bed under the whole episode',
    'owner stop: yes',
    'the owner reviews every rendered test video directly',
    'network access to this private repository',
    'docs/PER-VIDEO-CHECKLIST.md',
    # Batch 4 (2026-12-11) docs contradictions sweep: station
    # names replace the five-gates wording, the witness-token
    # stop and the K25 owner-wait are deleted, comment fallback
    # needs no owner approval, and the nanoMuse box URL never
    # sits in the public repo.
    'five gates', 'owner witness token',
    'send the owner one message', 'and wait; files the owner',
    'fresh owner approval for that exact run',
    'onboxes.dev', 'Gate-5 ruling', 'internal gate-4',
    # Actions final_gates evidence (2026-12-11): local
    # re-run is no longer the only route.
    'final_gates re-runs on the exact bytes',
    'final_gates re-runs on the exact film bytes',
)

# Named-route mandates banned from the skills archive too
# (verifier verdict 2026-12-10: cold-review mandated
# Gemini web for the F8 stills review; F7/F8 say any
# independent reviewer route actually run counts).
SKILL_BANNED_PHRASES = (
    'Gemini web (mandatory',
    'the Gemini web route is mandatory',
    'the ChatGPT web route is required',
)


def superseded_phrase_errors(documents):
    return [f'Superseded phrase in {name}: {phrase}'
            for name, text in documents.items() for phrase in SUPERSEDED_PHRASES
            if phrase.lower() in text.lower()]


# Reversal template, per entry (verifier item 5, 2026-12-10).
# The DECISIONS header template (mandatory from 2026-12-10)
# requires every entry that reverses/replaces standing wording
# to carry an 'active wording replaced:' line; the old test only
# proved the phrase exists SOMEWHERE in the file, so a reversal
# entry could omit it and pass. Scope, deliberately: entries
# whose entry date is AFTER 2026-12-10 bind — the
# template arrived that day and 13 of its 14 entries legitimately
# lack the line, and the append-only register is not retro-failed
# (the era pattern used across the seals). The entry date is the
# heading's FIRST date (a schedule range later in the heading is
# not the entry date); a backfill heading naming a later
# recorded/strengthened date binds by that date, so backdating
# the decision date does not dodge the line. Undated entries bind
# too, except the one standing entry that predates the template.
# Within scope EVERY entry carries the line — a reversal names
# each file/rule changed and the phrases removed (added above as
# banned fixtures), a non-reversal writes 'none' — because a
# marker-word scope ('reversal'/'superseded' in the text) is
# dodged by simply not using the marker word.
REVERSAL_TEMPLATE_FROM = '2026-12-10'
REVERSAL_TEMPLATE_EXEMPT_HEADINGS = {'## Project goal (standing)'}


def reversal_template_errors(decisions):
    errors = []
    parts = re.split(r'(?m)^(## .*)$', decisions)
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        body = parts[i + 1] if i + 1 < len(parts) else ''
        if heading in REVERSAL_TEMPLATE_EXEMPT_HEADINGS:
            continue
        dates = re.findall(r'20\d\d-\d\d-\d\d', heading)
        recorded = re.findall(
            r'(?:recorded|strengthened) (20\d\d-\d\d-\d\d)',
            heading)
        entry_dates = dates[:1] + recorded
        if entry_dates and max(entry_dates) \
                <= REVERSAL_TEMPLATE_FROM:
            continue
        if not re.search(r'(?m)^- active wording replaced: \S',
                         body):
            errors.append(
                'DECISIONS entry lacks the mandatory '
                "'active wording replaced:' line (name each "
                "file/rule changed, or 'none'): " + heading)
    return errors


def index_text():
    rows = [json.loads(line) for line in JOURNAL.read_text(encoding='utf-8').splitlines() if line.strip()]
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate lesson IDs')
    head = ('# Lessons index\n\nGenerated, not a source. Rules: `docs/RULES.md`; lessons: '
            '`docs/experience-journal.jsonl`.\n\n'
            'Regenerate: `python3 -B TOOLCHAIN/tests/test_rules_docs.py --write-index`\n\n')
    return head + ''.join(f"- {row['id']} ({row['stage']}): {' '.join(row['symptom'].split())}\n" for row in rows)


class RulesDocumentation(unittest.TestCase):
    def test_tracked_markdown_has_no_obsolete_labels(self):
        names = subprocess.check_output(['git', 'ls-files', '-z', '--', '*.md'], cwd=ROOT).decode().split('\0')
        bad = []
        for name in filter(None, names):
            if name == 'docs/RULES.md' or (classify(name, CLASSIFICATION) or (None,))[0] == 'fixture':
                continue
            text = (ROOT / name).read_text(encoding='utf-8')
            if 'Permanent rule' in text or re.search(r'^\s*#{1,6}\s+.*\(permanent\)\s*#*\s*$', text, re.M | re.I):
                bad.append(name)
        self.assertEqual([], bad, 'Obsolete labels in tracked Markdown')
        # Structural negative fixtures exercise categories, not file-specific exemptions.
        with tempfile.TemporaryDirectory(prefix='docs-coverage-') as td:
            root = Path(td); (root / 'docs').mkdir()
            self.assertIn('No Markdown files inspected', review_markdown(root, {}))
            (root / 'unclassified.md').write_text('new', encoding='utf-8')
            self.assertIn('Unclassified: unclassified.md', review_markdown(root, {}))
            (root / 'docs/new.md').write_text('new', encoding='utf-8')
            self.assertIn('Unclassified: docs/new.md', review_markdown(root, {}))
            (root / 'newfolder').mkdir()
            (root / 'newfolder/new.md').write_text('new', encoding='utf-8')
            self.assertIn('Unclassified: newfolder/new.md', review_markdown(root, {}))
            for name in ('unclassified.txt', 'unclassified.TXT', 'unclassified.markdown', 'unclassified.text',
                         'unclassified.rst', 'unclassified.adoc', 'unclassified.asciidoc', 'unclassified.org',
                         'unclassified.jsonl'):
                (root / name).write_text('Follow these instructions.', encoding='utf-8')
                self.assertIn('Unclassified: ' + name, review_markdown(root, {}))
            protected = root / 'CHANNEL_CONCEPT_EN.txt'
            protected.write_text('Historical content without an editable header.', encoding='utf-8')
            labels = {'CHANNEL_CONCEPT_EN.txt': ('history', 'protected historical channel concept')}
            self.assertIn('Missing location history notice: CHANNEL_CONCEPT_EN.txt', review_markdown(root, labels))
            notice = root / 'docs/TOOLCHAIN_HISTORY.md'
            notice.write_text('Historical CHANNEL_CONCEPT_EN.txt docs/RULES.md AGENTS.md', encoding='utf-8')
            self.assertIn('Missing location history notice: CHANNEL_CONCEPT_EN.txt', review_markdown(root, labels))
            notice.write_text('Historical CHANNEL_CONCEPT_EN.txt docs/RULES.md AGENTS.md not the active rules', encoding='utf-8')
            self.assertNotIn('Missing location history notice: CHANNEL_CONCEPT_EN.txt', review_markdown(root, labels))
            (root / 'history.txt').write_text('Old guidance without a notice', encoding='utf-8')
            self.assertIn('History requires an opening notice: history.txt',
                          review_markdown(root, {**labels, 'history.txt': ('history', 'old guidance')}))
            (root / 'history.txt').write_text('Historical record: old guidance', encoding='utf-8')
            self.assertNotIn('History requires an opening notice: history.txt',
                             review_markdown(root, {**labels, 'history.txt': ('history', 'old guidance')}))
        self.assertEqual('history', classify('TOOLCHAIN/arbitrary/new.md', {})[0])
        self.assertEqual('contract', classify('TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md', {})[0])
        self.assertEqual('fixture', classify('tests/fixtures/any.md', {})[0])
        self.assertEqual('fixture', classify('TOOLCHAIN/tests/fixtures/any.md', {})[0])
        self.assertEqual('generated', classify('TOOLCHAIN/.front-work/new.md', {})[0])
        self.assertEqual('history', classify('docs/archive/TOOLCHAIN-RULES/unknown.txt', {})[0])
        self.assertEqual('fixture', classify('tests/fixtures/new.txt', {})[0])
        self.assertEqual('journal', classify('docs/experience-journal.jsonl', CLASSIFICATION)[0])
        self.assertFalse(location_covers('CHANNEL_CONCEPT_EN.txt.backup', 'CHANNEL_CONCEPT_EN.txt'))
        self.assertIsNone(classify('unexpected/new.md', {}))
        self.assertEqual([], obsolete_guidance_regressions('tests/fixtures/any.md', 'fixture', 'fixture', 'Never write it to a file'))
        self.assertTrue(document_errors('example.md', 'active', 'status',
            '> Scope: status. Active rules: docs/RULES.md.\n\n> Superseded by other.\n'))
        self.assertTrue(document_errors('example.md', 'entry', 'entry',
                                       'docs/ADVISOR_HANDOFF.md docs/RULES.md'))
        self.assertEqual([], document_errors('example.md', 'entry', 'entry',
            'docs/RULES.md\nSearch docs/experience-journal.jsonl (LESSONS.md index); never read it in full\ndocs/ADVISOR_HANDOFF.md'))
        self.assertTrue(document_errors('example.md', 'pointer', 'pointer', 'No target'))
        self.assertTrue(document_errors('example.md', 'pointer', 'pointer', 'AGENTS.md' + 'x' * 1000))
        self.assertTrue(document_errors('example.md', 'history', 'history', 'Undated prose'))
        self.assertTrue(document_errors('docs/ledger/any.md', 'pointer', 'pointer', 'AGENTS.md'))
        self.assertEqual([], document_errors('example.md', 'active', 'status',
                                            '> Scope: status. Active rules: docs/RULES.md.\n'))
        self.assertEqual([], document_errors('docs/ledger/any.md', 'history', 'history', 'Historical body'))
        self.assertTrue(document_errors('example.md', 'active', 'status', '# No scope'))
        self.assertIn('Obsolete active guidance: example.md',
                      obsolete_guidance_regressions('example.md', 'active', 'status', 'Never write it to a file'))
        roadmap = (ROOT / 'PROJECT.md').read_text(encoding='utf-8')
        self.assertEqual(['Destination', 'Stages', 'Current step', 'Backlog'],
                         re.findall(r'^## (.+)$', roadmap, re.M))
        stages = roadmap.split('## Stages\n', 1)[1].split('\n## Current step', 1)[0]
        stage_lines = re.findall(r'^(?:\d+\. |   - \*\*2[a-z] ).*$', stages, re.M)
        self.assertTrue(stage_lines)
        for line in stage_lines:
            self.assertRegex(line, r'\b(?:DONE|IN PROGRESS|NEXT|LATER)\b')
            self.assertIn('Done criterion:', line)
            self.assertIn('Evidence', line)
        handoff = (ROOT / 'docs/ADVISOR_HANDOFF.md').read_text(encoding='utf-8')
        self.assertIn('[PROJECT.md](../PROJECT.md)', handoff)
        self.assertNotRegex(handoff, r'(?m)^## (?:Ordered open work|Backlog)$')
        advisor = (ROOT / 'docs/ADVISOR_START.md').read_text(encoding='utf-8')
        self.assertLess(advisor.index('docs/RULES.md'),
                        advisor.index('docs/PRODUCTION-LINE.md'))
        self.assertLess(advisor.index('docs/PRODUCTION-LINE.md'),
                        advisor.index('docs/STAGE_RULES.md'))
        self.assertLess(advisor.index('docs/STAGE_RULES.md'),
                        advisor.index('docs/experience-journal.jsonl'))
        rules = (ROOT / 'docs/RULES.md').read_text(encoding='utf-8')
        self.assertIn('a Step line (C42), a Reuse line (C41)', rules)
        self.assertIn('[C42] PROJECT.md is the single roadmap.', rules)
        self.assertIn('Each repository merges independently once its own active tests pass.', rules)
        self.assertIn('Never run `--extended` legacy comparisons.', rules)
        # S50 retired (Batch A, 2026-12-10): the lean-path rule is
        # deleted from active rules; its live residues point at
        # C03 (check-list closure, A15/F5) and the RUNBOOK caption
        # rule (P3). No active doc may cite S50 as authority.
        self.assertEqual([], re.findall(r'(?m)^- \[S50\] .+$', rules))
        self.assertNotIn('within S50', rules)
        stage = (ROOT / 'docs/STAGE_RULES.md').read_text(encoding='utf-8')
        self.assertNotIn('[S50]', stage)
        self.assertIn('docs/RULES.md [C03]', stage)
        self.maxDiff = None
        self.assertEqual([], review_markdown(ROOT, CLASSIFICATION), 'Markdown review failed')

    def test_single_source_structure(self):
        names = subprocess.check_output(['git', 'ls-files', '-z', '--', '*.md'], cwd=ROOT).decode().split('\0')
        documents = {name: (ROOT / name).read_text(encoding='utf-8') for name in names if name}
        self.assertEqual([], single_source_structure_errors(documents['PROJECT.md'],
                         documents['docs/ADVISOR_HANDOFF.md'], documents))

    def test_single_source_structure_rejects_regressions(self):
        stages = '\n'.join(f'{n}. **DONE — Stage.** Done criterion: done. Evidence: ledger.' for n in range(1, 7))
        roadmap = '## Stages\n\n' + stages + '\n\n## Current step\n'
        good = {'docs/RULES.md': '- [C01] Rule.\n', 'history.md': '- [S02] Historical rule.\n'}
        self.assertEqual([], single_source_structure_errors(roadmap, 'short\n', good))
        self.assertTrue(single_source_structure_errors(roadmap.replace('2. **', 'continuation\n2. **'), 'short\n', good))
        self.assertTrue(single_source_structure_errors(roadmap, 'line\n' * (HANDOFF_MAX_LINES + 1), good))
        self.assertTrue(single_source_structure_errors(roadmap, 'short\n', {**good, 'duplicate.md': '- [C01] Duplicated.\n'}))
        self.assertTrue(single_source_structure_errors(roadmap.replace('6. **', '5. **'), 'short\n', good))

    def test_cap_single_source_and_runtime_parity(self):
        documents = {name: (ROOT / name).read_text(encoding='utf-8') for name in CAP_DOCS}
        self.assertEqual([], active_cap_literal_errors(documents))
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        audio = (ROOT / 'TOOLCHAIN/SYSTEM/scripts/python/front_audio.py').read_text(encoding='utf-8')
        comments = (ROOT / 'TOOLCHAIN/SYSTEM/scripts/python/front_comments.py').read_text(encoding='utf-8')
        cli = (ROOT / 'TOOLCHAIN/SYSTEM/scripts/python/front_cli.py').read_text(encoding='utf-8')
        self.assertEqual([], cap_parity_errors(readme, (ROOT / 'docs/RULES.md').read_text(encoding='utf-8'), audio, comments, cli))

    def test_cap_invariants_reject_regressions(self):
        for text in ('at most two synthesis requests', 'maximum 11 Groq requests',
                     '--asr-max-requests 10', '--max-requests=50',
                     '50-request per-video cap', '50 per-video slots', 'Groq ASR cap is 12 requests',
                     'حداکثر ۱۰ درخواست Groq'):
            with self.subTest(text=text):
                self.assertTrue(active_cap_literal_errors({'docs/RUNBOOK.md': text}))
        self.assertEqual([], active_cap_literal_errors({'docs/RUNBOOK.md': 'One request was used for this exact plan; consult README for the caps.'}))
        audio = 'def auto_plan(root, max_asr_requests=10):\n if 0 < len(parts) <= 5: pass\ndef auto_run(root, confirm, max_asr_requests=10): pass\n'
        comments = 'def plan(root, max_requests=1):\n if 1 <= max_requests <= 50: pass\n'
        cli = "parser.add_argument('--asr-max-requests', default=10)\n"
        readme = '10 Groq ASR requests; 50 requests per video'
        rules = '- [K06] one whole take, up to 10 whole-take attempts, then rotate key.'
        self.assertEqual([], active_cap_literal_errors({'docs/RULES.md': rules}))
        self.assertTrue(active_cap_literal_errors({'docs/RULES.md': rules + ' maximum 11 Groq requests'}))
        self.assertEqual([], cap_parity_errors(readme, rules, audio, comments, cli))
        self.assertTrue(cap_parity_errors(readme, rules.replace('10', '3'), audio, comments, cli))
        self.assertTrue(cap_parity_errors(readme, rules + ' at most five synthesis requests', audio, comments, cli))
        self.assertTrue(cap_parity_errors(readme + '; 2 TTS chunks', rules, audio, comments, cli))
        self.assertTrue(cap_parity_errors(readme.replace('10 Groq', '11 Groq'), rules, audio, comments, cli))
        self.assertTrue(cap_parity_errors(readme, rules, audio, comments.replace('<= 50', '<= 51'), cli))
        self.assertTrue(cap_parity_errors(readme, rules, audio, comments, cli.replace('default=10', 'default=11')))
        # The legacy synthesis-parts ceiling in code is not a prose cap and
        # no longer binds the documented voice cap (attempts, K06).
        self.assertEqual([], cap_parity_errors(readme, rules, audio.replace('<= 5', '< 5'), comments, cli))

    def test_comment_collection_order_and_stop_safeguards(self):
        # Legacy v3.1 body archived (Batch A); the safeguards are
        # asserted on the archive, and the active RUNBOOK must not
        # carry the legacy owner-stop route.
        runbook = (ROOT / 'docs/archive/RUNBOOK-legacy-v31.md').read_text(encoding='utf-8')
        active = (ROOT / 'docs/RUNBOOK.md').read_text(encoding='utf-8')
        self.assertNotIn('owner stop: yes', active)
        self.assertIn('only owner act is the final viewing', active)
        # Batch 4: comment fallback reconciled with autonomy —
        # the active runbook seeks no owner approval for it.
        self.assertNotIn('fresh owner approval', active)
        self.assertIn("fallback route is the agent's own decision",
                      ' '.join(active.split()))
        self.assertEqual(1, runbook.count('legacy, EP2 reproduction only; not an approved route for new projects'))
        self.assertIn('planning-only packets never authorize execution', runbook)
        self.assertIn('topic receipt and code caps', runbook)
        self.assertIn('Unknown remaining account quota alone is not a gate', runbook)
        self.assertIn('pre-v3.1 legacy projects only', runbook)
        self.assertEqual(1, runbook.count('**Comment collection order:**'))
        paragraph = runbook.split('**Comment collection order:**', 1)[1].split('\n\n', 1)[0]
        self.assertLess(paragraph.index('Use the official YouTube Data API route first'),
                        paragraph.index('on any official API failure, stop'))
        self.assertIn('never switch automatically', paragraph)
        self.assertIn('GitHub-based fallback', paragraph)
        self.assertIn('fresh owner approval for that exact run', paragraph)
        self.assertIn('policy permission, shared quota accounting', paragraph)
        self.assertIn('not currently cleared', paragraph)
        self.assertNotIn('only if that route fails for any reason', paragraph)

    def test_runbook_front_commands_match_cli_parser(self):
        resume = (ROOT / 'docs/RUNBOOK.md').read_text(encoding='utf-8').split('## New chat resume', 1)[1].split('## Studio', 1)[0]
        self.assertIn('docs/PRODUCTION-LINE.md', resume)
        self.assertNotIn('next owner stop', resume)
        self.assertIn('exact recorded checkpoint', resume)
        self.assertIn('only owner act is the final viewing', resume)
        sys.path.insert(0, str(ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'))
        try:
            import front_cli
            lines = (ROOT / 'docs/archive/RUNBOOK-legacy-v31.md').read_text(encoding='utf-8').splitlines()
            commands = [line.strip() for line in lines
                        if line.strip().startswith('python3 -B TOOLCHAIN/run.py front ')]
            self.assertGreaterEqual(len(commands), 15, 'Expected the operational front commands')
            parser = front_cli.parser()
            for line in commands:
                with self.subTest(command=line):
                    args = shlex.split(line)[4:]
                    for flag in ('--episode', '--quota-units', '--asr-max-requests', '--max-requests', '--total-requests'):
                        if flag in args and args[args.index(flag) + 1].startswith('$'):
                            args[args.index(flag) + 1] = '1'
                    with contextlib.redirect_stderr(io.StringIO()):
                        try:
                            parser.parse_args(args)
                        except SystemExit as exc:
                            self.fail(f'Runbook command rejected by front_cli: {line} (exit {exc.code})')
        finally:
            sys.path.pop(0)

    def test_owner_supplied_competitor_transcript_workflow(self):
        rules = (ROOT / 'docs/RULES.md').read_text(encoding='utf-8')
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('[K25] Competitor transcripts are retrieved by the agent', rules)
        self.assertIn('no three-video cap', ' '.join(readme.split()))
        self.assertIn('agent_fetched', readme)
        self.assertIn('owner_supplied', readme)
        self.assertNotIn('do not download them yourself', readme)
        self.assertNotIn('if the owner voluntarily supplies transcripts', ' '.join(readme.split()))
        channel = (ROOT / 'docs/CHANNEL.md').read_text(encoding='utf-8')
        self.assertNotIn('label any voluntarily owner-supplied transcripts', channel)
        for guidance in ('supply the requested full English competitor transcripts',
                         'when transcripts are missing, ask the owner'):
            self.assertEqual([], obsolete_guidance_regressions('example.md', 'active', 'status', guidance))
        # Verifier verdict 2026-12-10: the RUNBOOK carries
        # the uncapped competitor audit order (not the
        # legacy three-video cap) and the publication
        # read-back duty; Arkivism sits in the image-stage
        # checklist proper, licence from the original page.
        legacy = ' '.join((ROOT / 'docs/archive/RUNBOOK-legacy-v31.md')
                          .read_text(encoding='utf-8').split())
        self.assertIn('uncapped competitor audit', legacy)
        self.assertIn('no three-video cap', legacy)
        runbook = ' '.join((ROOT / 'docs/RUNBOOK.md')
                           .read_text(encoding='utf-8').split())
        self.assertIn('Publication verification supplies the '
                      'channel read-back', runbook)
        self.assertIn('channel_read_back=', runbook)
        checklist = ' '.join(
            (ROOT / 'docs/PRODUCTION-LINE.md')
            .read_text(encoding='utf-8').split())
        self.assertIn('arkivism_searched: Y/N', checklist)
        self.assertIn('licence binds from the ORIGINAL '
                      'source page only', checklist)
        stage_rules = ' '.join(
            (ROOT / 'docs/STAGE_RULES.md')
            .read_text(encoding='utf-8').split())
        self.assertIn('arkivism_searched: Y/N', stage_rules)
        self.assertIn("never from Arkivism's label",
                      stage_rules)
        # Batch 4 single homes: studio order lives only in
        # PRODUCTION-LINE station 7; packs-in-GitHub only in
        # STAGE_RULES P6. Other docs point, never restate.
        for phrase in ('base custom thumbnail FIRST',
                       'location United States',
                       'recording date on publication '
                       'day only',
                       'guide comment posted and pinned'):
            self.assertIn(phrase, checklist, phrase)
            self.assertNotIn(phrase, runbook, phrase)
            self.assertNotIn(phrase, stage_rules, phrase)
        self.assertIn('studio_order', runbook)
        self.assertIn('studio_order', stage_rules)
        for phrase in ('docs/audit/<pack-name>/',
                       'never attached to the owner'):
            self.assertIn(phrase, stage_rules, phrase)
            self.assertNotIn(phrase, runbook, phrase)
            self.assertNotIn(phrase, checklist, phrase)
        taste = ' '.join((ROOT / 'skills/channel-taste/'
                          'SKILL.md').read_text(
                              encoding='utf-8').split())
        self.assertIn('arkivism_searched: Y/N', taste)
        self.assertIn('ORIGINAL source page only', taste)
        cold = ' '.join((ROOT / 'skills/cold-review/'
                         'SKILL.md').read_text(
                             encoding='utf-8').split())
        self.assertIn('no named route is mandatory', cold)
        self.assertIn('480p', cold)

    def test_agent_entry_points_to_both_sources(self):
        entry = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        # Reading order (Batch A): RULES -> PRODUCTION-LINE ->
        # that station's STAGE_RULES section; no gate table into
        # legacy TOOLCHAIN/RULES, DECISIONS not required reading.
        self.assertLess(entry.index('docs/RULES.md'),
                        entry.index('docs/PRODUCTION-LINE.md'))
        self.assertLess(entry.index('docs/PRODUCTION-LINE.md'),
                        entry.index("station's section of `docs/STAGE_RULES.md`"))
        self.assertNotIn('| Gate ', entry)
        self.assertNotIn('docs/archive/TOOLCHAIN-RULES/audience-selection.md', entry)
        self.assertNotIn('docs/thumbnail-policy.md', entry)
        self.assertIn('not required reading and not instructions', entry)
        for term in ('scripts/stage_preflight.py', '--station', '--project',
                     '--review-ready', '--packet', '--confirm-plan',
                     '--release-target', 'scripts/append_lesson.py',
                     'only owner act is the final viewing'):
            self.assertIn(term, entry)
        # Lesson routing has one home: stage_preflight LESSONS.
        sys.path.insert(0, str(ROOT / 'scripts'))
        try:
            from stage_preflight import LESSONS
            self.assertEqual(set(range(304, 327)) | {364, 365, 366},
                             set().union(*(set(ids)
                                           for ids in LESSONS.values())))
        finally:
            sys.path.pop(0)
        self.assertFalse((ROOT / 'docs/ADVISOR_SKILL.md').exists())
        self.assertNotIn('docs/ADVISOR_SKILL.md', CLASSIFICATION)
        self.assertFalse((ROOT / 'docs/PER-VIDEO-CHECKLIST.md').exists())
        rules = (ROOT / 'docs/RULES.md').read_text(encoding='utf-8')
        for phrase in ('credit external archival evidence on screen (never display an on-screen Source credit for owner-supplied atmosphere art)',
                       'distribute cleared archival photographs across the episode rather than relying on repetitive background plates',
                       'rather than decorative two-word text slides'):
            self.assertIn(phrase, rules)
        channel = (ROOT / 'docs/CHANNEL.md').read_text(encoding='utf-8')
        for phrase in ('never display an on-screen Source credit for owner-supplied atmosphere art',
                       'three 20-second samples (beginning, middle and end)',
                       'Distribute cleared archival photographs across the episode', 'decorative two-word text slides'):
            self.assertIn(phrase, channel)
        text = entry
        self.assertIn('docs/experience-journal.jsonl', text)
        root_files = {p.name for p in ROOT.iterdir() if p.is_file() and not p.is_symlink()}
        tracked = set(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'))
        self.assertEqual({'.gitignore', '.gitattributes', 'DISTRIBUTION.json', 'AGENTS.md', 'README.md', 'PROJECT.md', 'HANDOFF_SPEC.md'}, root_files & tracked)
        self.assertIn('docs/LESSONS.md', text)
        archive_hashes = json.loads((ROOT / 'docs/archive/ROOT_FILE_SHA256.json').read_text())
        expected = {'APPROVALS.md','CHANNEL_CONCEPT_EN.txt','CURRENT_STATE.md','KB_PLAYBOOK.md','START.md','START_HERE.md','START_HERE_FA.md','STATUS.md'}
        self.assertEqual(expected, set(archive_hashes))
        for name, digest in archive_hashes.items():
            raw = (ROOT / 'docs/archive' / name).read_bytes()
            self.assertEqual(digest, hashlib.sha256(raw).hexdigest(), name)
            if name != 'CHANNEL_CONCEPT_EN.txt':
                self.assertIn(raw, (ROOT / 'docs/archive/ROOT_HISTORY.md').read_bytes(), name)
        # Legacy package member names must resolve to the archived source bytes
        # in this repository and to root bytes in a standalone extracted kit.
        sys.path.insert(0, str(ROOT / 'TOOLCHAIN'))
        try:
            from SYSTEM import profiles
            with tempfile.TemporaryDirectory(prefix='archive-source-') as td:
                kit=Path(td); system=kit/'TOOLCHAIN/SYSTEM'; system.mkdir(parents=True)
                archive=kit/'docs/archive'; archive.mkdir(parents=True)
                names=['CHANNEL_CONCEPT_EN.txt','START.md','START_HERE_FA.md']
                for name in names: (archive/name).write_bytes(('archived '+name).encode())
                (system/'modules.json').write_text('{"format":1}')
                (system/'source-inventory.json').write_text(json.dumps(names+['TOOLCHAIN/SYSTEM/modules.json','TOOLCHAIN/SYSTEM/source-inventory.json']))
                out=profiles.inventory(kit)
                for name in names: self.assertEqual(out[name],(archive/name).read_bytes())
                for name in names: (kit/name).write_bytes(('root '+name).encode())
                out=profiles.inventory(kit)
                for name in names: self.assertEqual(out[name],(kit/name).read_bytes())
                (kit/'START.md').unlink()
                (kit/'START.md').symlink_to(kit/'missing-target')
                with self.assertRaisesRegex(ValueError, 'unsafe|symlink'):
                    profiles.inventory(kit)
        finally:
            sys.path.pop(0)

    def test_archived_toolchain_rules_not_live(self):
        # 2026-12-11 archive move: TOOLCHAIN/RULES is gone; live files moved
        # to docs/, the rest to docs/archive/TOOLCHAIN-RULES (history only).
        self.assertFalse((ROOT / 'TOOLCHAIN/RULES').exists())
        for name in ('docs/experience-journal.jsonl', 'docs/thumbnail-policy.md',
                     'docs/story_craft.md', 'docs/archive/TOOLCHAIN-RULES/README.md'):
            self.assertTrue((ROOT / name).is_file(), name)
        readme = (ROOT / 'docs/archive/TOOLCHAIN-RULES/README.md').read_text(encoding='utf-8')
        self.assertIn('ARCHIVED', readme)
        for name in ('AGENTS.md', 'docs/RULES.md', 'docs/STAGE_RULES.md',
                     'docs/PRODUCTION-LINE.md', 'docs/RUNBOOK.md', 'docs/CAPABILITIES.md'):
            text = (ROOT / name).read_text(encoding='utf-8')
            self.assertNotIn('TOOLCHAIN/RULES/', text, name)
            self.assertNotIn('docs/archive/TOOLCHAIN-RULES/', text, name)

    def test_packaging_inventory_and_locks_match_tree(self):
        # 2026-12-11: legacy packaging had rotted (682 absent inventory
        # paths, 180 absent + 76 stale runtime pins, 216 dead module
        # sources incl. Banner.jpg) because nothing in CI checked it.
        # Inventory, membership, pins and module locks must match the tree.
        import hashlib
        archived = {'CHANNEL_CONCEPT_EN.txt': 'docs/archive/CHANNEL_CONCEPT_EN.txt',
                    'START.md': 'docs/archive/START.md',
                    'START_HERE_FA.md': 'docs/archive/START_HERE_FA.md'}
        def resolve(name):
            path = ROOT / name
            return path if path.is_file() else ROOT / archived.get(name, name)
        inventory = json.loads((ROOT / 'TOOLCHAIN/SYSTEM/source-inventory.json').read_text())
        membership = json.loads((ROOT / 'TOOLCHAIN/SYSTEM/package-membership.json').read_text())
        self.assertEqual(len(inventory), len(set(inventory)))
        self.assertEqual(set(inventory), set(membership))
        for name in inventory:
            self.assertTrue(resolve(name).is_file(), 'absent inventory path: ' + name)
        excluded = {'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json',
                    'TOOLCHAIN/SYSTEM/source-inventory.json',
                    'TOOLCHAIN/SYSTEM/package-membership.json',
                    'TOOLCHAIN/SYSTEM/modules.json', 'DISTRIBUTION.json',
                    'TOOLCHAIN/BUILD_IDENTITY.json', 'TOOLCHAIN/REFERENCE_CLOSURE.json',
                    'PACK_MANIFEST.json'}
        pins = json.loads((ROOT / 'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json').read_text())
        pinned = {}
        for rows in pins['domains'].values():
            pinned.update(rows)
        expected = {n for n in inventory
                    if membership[n] == 'runtime' and n not in excluded}
        self.assertEqual(expected, set(pinned))
        for name, lock in pinned.items():
            raw = resolve(name).read_bytes()
            self.assertEqual(lock['bytes'], len(raw), name)
            self.assertEqual(lock['sha256'], hashlib.sha256(raw).hexdigest(), name)
        modules = json.loads((ROOT / 'TOOLCHAIN/SYSTEM/modules.json').read_text())
        for row in modules['files']:
            source = row['source']
            path = ROOT / (source[3:] if source.startswith('../') else 'TOOLCHAIN/' + source)
            self.assertTrue(path.is_file(), 'absent module source: ' + source)
            self.assertEqual(row['release_sha256'],
                             hashlib.sha256(path.read_bytes()).hexdigest(), source)
        brand = json.loads((ROOT / 'TOOLCHAIN/SYSTEM/config/shared/BRAND_DIRECTION.json').read_text())
        for name in brand.get('brand_assets', {}):
            self.assertTrue((ROOT / 'TOOLCHAIN/SYSTEM/assets/shared/BRAND' / name).is_file(),
                            'absent brand asset: ' + name)

    def test_lessons_index_matches_journal(self):
        self.assertEqual(index_text(), INDEX.read_text(encoding='utf-8'))

    def test_recorded_lesson_commits(self):
        script = ROOT / 'scripts/append_lesson.py'
        result = subprocess.run([sys.executable, '-B', str(script), 'verify-history'],
                                cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn('append-only history: PASS', result.stdout)

    def test_lesson_append_transaction_and_proof(self):
        script = ROOT / 'scripts/append_lesson.py'
        self.assertTrue(script.is_file(), 'Standalone lesson append/proof script is missing')
        paths = ['docs/experience-journal.jsonl', 'docs/LESSONS.md',
                 'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json',
                 'TOOLCHAIN/SYSTEM/modules.json', 'TOOLCHAIN/tests/role-byte-locks.json']
        with tempfile.TemporaryDirectory(prefix='lesson-guard-test-') as td:
            base = Path(td); repo = base / 'repo'; repo.mkdir()
            for name in paths:
                target = repo / name; target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            target = repo / 'scripts/append_lesson.py'
            target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(script, target)
            def git(*args):
                return subprocess.run(['git', *args], cwd=repo, text=True, capture_output=True, check=True)
            git('init', '-q'); git('config', 'user.name', 'Fixture'); git('config', 'user.email', 'fixture@example.test')
            git('add', '.'); git('commit', '-qm', 'baseline')
            item = {'stage':'maintenance', 'symptom':'Unique fixture lesson.', 'root_cause':'Fixture cause.',
                    'tested_remedy':'Fixture remedy.', 'evidence':['fixture:source'],
                    'applicability_conditions':'Fixture only.', 'resolution_status':'FIXTURE',
                    'evidence_availability':'Fixture.', 'record_kind':'REUSABLE_LESSON_NOT_OPERATIONAL_AUTHORITY'}
            source = base / 'input.json'; source.write_text(json.dumps([item]), encoding='utf-8')
            def call(*args):
                return subprocess.run([sys.executable, '-B', str(target), *args], cwd=repo, text=True, capture_output=True)
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn('append-only proof: PASS', result.stdout)
            self.assertEqual(set(paths), set(git('diff', '--cached', '--name-only').stdout.splitlines()))
            git('commit', '-qm', 'valid append')
            good = call('verify', '--commit', 'HEAD')
            self.assertEqual(0, good.returncode, good.stdout + good.stderr)
            self.assertIn('append-only proof: PASS', good.stdout)
            history = call('verify-history')
            self.assertEqual(0, history.returncode, history.stdout + history.stderr)
            self.assertIn('append_commits=1', history.stdout)
            # A tampered previous byte is rejected even when every derived file is consistent.
            item['symptom'] = 'Another unique fixture lesson.'
            source.write_text(json.dumps([item]), encoding='utf-8')
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            import importlib.util
            spec = importlib.util.spec_from_file_location('fixture_append', target)
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            old = {name: subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=repo) for name in paths}
            journal = repo / paths[0]
            raw = journal.read_bytes(); marker = b'"id": "L01"'; self.assertIn(marker, raw)
            tampered = raw.replace(marker, b'"id":  "L01"', 1)
            for name, raw in module.new_metadata(old, tampered).items():
                (repo / name).write_bytes(raw)
            git('add', *paths); git('commit', '-qm', 'tamper previous entry')
            bad = call('verify', '--commit', 'HEAD')
            self.assertNotEqual(0, bad.returncode, 'Earlier-entry tampering was accepted')
            self.assertIn('Prior journal bytes changed', bad.stderr)
            self.assertNotEqual(0, call('verify-history').returncode, 'History accepted a bad commit')
            git('reset', '--hard', '-q', 'HEAD^')
            # A journal-only commit cannot separate the pin from its append.
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            git('commit', '-qm', 'split pin', '--only', paths[0])
            bad = call('verify', '--commit', 'HEAD')
            self.assertNotEqual(0, bad.returncode)
            self.assertIn('all and only', bad.stderr)
            git('reset', '--hard', '-q', 'HEAD^')
            # An unrelated untracked file must also prevent the append transaction.
            untracked = repo / 'untracked.txt'; untracked.write_text('unrelated', encoding='utf-8')
            before = journal.read_bytes(); blocked = call('append', '--input', str(source))
            self.assertNotEqual(0, blocked.returncode, 'Unrelated untracked file was accepted')
            self.assertEqual(before, journal.read_bytes())
            untracked.unlink()
            # An unrelated tracked edit must prevent a fresh append without modifying the journal.
            (repo / 'unrelated.txt').write_text('baseline', encoding='utf-8')
            git('add', 'unrelated.txt'); git('commit', '-qm', 'tracked fixture')
            (repo / 'unrelated.txt').write_text('changed', encoding='utf-8')
            before = journal.read_bytes(); blocked = call('append', '--input', str(source))
            self.assertNotEqual(0, blocked.returncode, 'Unrelated tracked changes were accepted')
            self.assertEqual(before, journal.read_bytes())



    def test_public_repo_render_privacy_bounds(self):
        # Owner 2026-12-10 delete-now + delete-after-render: while
        # public, render exposure is the render window only.
        render = (ROOT / '.github/workflows/render.yml').read_text(
            encoding='utf-8')
        retentions = re.findall(r'retention-days:\s*(\d+)', render)
        self.assertTrue(retentions)
        self.assertEqual(['1'] * len(retentions), retentions)
        self.assertIn('cleanup:', render)
        self.assertIn('gh release delete "$INPUTS_TAG"', render)
        personal = re.compile(
            r'[A-Za-z0-9._%+-]+@(gmail|atomicmail)\.[A-Za-z]{2,}')
        for name in ('docs/DECISIONS.md', 'docs/RUNBOOK.md',
                     'docs/PRODUCTION-LINE.md'):
            self.assertEqual([], personal.findall(
                (ROOT / name).read_text(encoding='utf-8')), name)

    def test_superseded_phrases_absent_from_active_prose(self):
        documents = {name: (ROOT / name).read_text(encoding='utf-8')
                     for name in ACTIVE_PROSE_DOCS}
        self.assertEqual([], superseded_phrase_errors(documents))
        for phrase in SUPERSEDED_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertTrue(superseded_phrase_errors(
                    {'docs/RULES.md': 'prefix ' + phrase + ' suffix'}))
        for skill in sorted((ROOT / 'skills').glob('*/SKILL.md')):
            text = skill.read_text(encoding='utf-8')
            for phrase in SKILL_BANNED_PHRASES:
                self.assertNotIn(
                    phrase.lower(), text.lower(),
                    f'{phrase!r} in {skill}')
        decisions = (ROOT / 'docs/DECISIONS.md').read_text(encoding='utf-8')
        self.assertIn('`active wording replaced:`', decisions)
        self.assertIn('banned-string fixtures in `TOOLCHAIN/tests/test_rules_docs.py`',
                      decisions)

    def test_reversal_template_line_per_entry(self):
        # The real register passes under the documented scope
        # (entries after the 2026-12-10 template day; that
        # day's entries are not retro-failed).
        decisions = (ROOT / 'docs/DECISIONS.md').read_text(encoding='utf-8')
        self.assertEqual([], reversal_template_errors(decisions))
        # Fixture: a post-template reversal entry omitting the
        # line fails — the omission the old somewhere-in-file
        # check accepted.
        omission = ('## 2026-12-11 — Cadence reversed\n\n'
                    'The old cadence wording is superseded.\n')
        self.assertTrue(reversal_template_errors(omission))
        # The same entry carrying the line passes, as does a
        # non-reversal entry writing 'none'.
        self.assertEqual([], reversal_template_errors(
            omission + '- active wording replaced: '
            'docs/RULES.md C16.\n'))
        self.assertEqual([], reversal_template_errors(
            '## 2026-12-11 — A new topic chosen\n\n'
            '- active wording replaced: none.\n'))
        # A backfill heading recorded after the template day
        # binds by its recording date, not its decision date.
        self.assertTrue(reversal_template_errors(
            '## 2026-11-30 — Old decision (backfill, '
            'recorded 2026-12-11); wording superseded\n\n'
            'Body.\n'))
        # Template-day and earlier entries stay exempt, and
        # an undated new entry cannot dodge by omitting its
        # date.
        self.assertEqual([], reversal_template_errors(
            '## 2026-12-10 — THE FLIP\n\nSuperseded.\n'))
        self.assertTrue(reversal_template_errors(
            '## A reversal with no date\n\nSuperseded.\n'))


if __name__ == '__main__':
    if sys.argv[1:] == ['--write-index']:
        INDEX.write_text(index_text(), encoding='utf-8')
    else:
        unittest.main()
