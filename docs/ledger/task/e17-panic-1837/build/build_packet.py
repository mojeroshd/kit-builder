import csv, hashlib, io, json, re, shutil
from pathlib import Path

ROOT = Path('/home/hatch/workspace/studio-work')
RUNTIME = ROOT / 'runtime/e17'
PACKET = ROOT / 'kit-wt-e17/docs/ledger/task/e17-panic-1837'
RESEARCH = RUNTIME / 'research'
TEXT = RUNTIME / 'text'

PACKET.mkdir(parents=True, exist_ok=True)
for d in ('build/research', 'build/text-lock', 'transcripts', 'sources', 'competitors/raw'):
    (PACKET / d).mkdir(parents=True, exist_ok=True)

def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    a = hashlib.sha256(src.read_bytes()).hexdigest()
    b = hashlib.sha256(dst.read_bytes()).hexdigest()
    assert a == b, (src, dst)
    return a

# Packet working documents, byte-identical to the runtime layer.
copy(RESEARCH / 'research-brief.md', PACKET / 'research-brief.md')
copy(RESEARCH / 'claims.md', PACKET / 'claims.md')
copy(RESEARCH / 'competitors.md', PACKET / 'competitors.md')
copy(RESEARCH / 'sources.md', PACKET / 'sources.md')
copy(TEXT / 'narration.md', PACKET / 'narration.md')
copy(TEXT / 'narration-claims.md', PACKET / 'narration-claims.md')
copy(TEXT / 'titles.md', PACKET / 'titles.md')
copy(TEXT / 'lock-checklist.md', PACKET / 'lock-checklist.md')

# Byte-identical build archive of the research + angle + text layers.
archive_map = [
    (RESEARCH / 'research-brief.md', 'build/research/research-brief.md'),
    (RESEARCH / 'claims.md', 'build/research/claims.md'),
    (RESEARCH / 'competitors.md', 'build/research/competitors.md'),
    (RESEARCH / 'sources.md', 'build/research/sources.md'),
    (RUNTIME / 'shora/decision-angle.md', 'build/research/shora/decision-angle.md'),
    (RUNTIME / 'shora/packet-angle.md', 'build/research/shora/packet-angle.md'),
    (RUNTIME / 'shora/reply-duck-angle.txt', 'build/research/shora/reply-duck-angle.txt'),
    (RUNTIME / 'shora/reply-fable-angle.txt', 'build/research/shora/reply-fable-angle.txt'),
    (RUNTIME / 'shora/reply-xingchi-angle.txt', 'build/research/shora/reply-xingchi-angle.txt'),
    (TEXT / 'narration.md', 'build/text-lock/narration.md'),
    (TEXT / 'narration-claims.md', 'build/text-lock/narration-claims.md'),
    (TEXT / 'titles.md', 'build/text-lock/titles.md'),
    (TEXT / 'lock-checklist.md', 'build/text-lock/lock-checklist.md'),
]
for src, rel in archive_map:
    copy(src, PACKET / rel)

# Preserved competitor descriptions bound under transcripts/ (byte-identical).
competitor_files = [
    ('competitor_c1', 'tales-of-american-history-the-only-president-who-erased-americas-debt.md'),
    ('competitor_c2', 'america-paid-off-its-entire-national-debt-1835.md'),
    ('competitor_c3', 'mr-headmaster-andrew-jacksons-brutal-war.md'),
    ('competitor_c4', 'druid-deep-dive-panic-of-1837.md'),
    ('competitor_c5', 'the-shocking-truth-behind-the-panic-of-1837.md'),
]
for _key, name in competitor_files:
    copy(RESEARCH / 'competitors' / name, PACKET / 'transcripts' / name)
    copy(RESEARCH / 'competitors' / name, PACKET / 'build/research/competitors' / name)
copy(RESEARCH / 'competitors/own-channel-e4-bank-war-not-a-competitor.md',
     PACKET / 'build/research/competitors/own-channel-e4-bank-war-not-a-competitor.md')

# Source-side corpus for the five declared verbatim fragments.
(PACKET / 'sources/specie-circular.md').write_text(
    '# Specie Circular — declared quotation source (C13)\n\n'
    'Circular from the Secretary of the Treasury to Receivers of Public Money '
    'and to the Deposit Banks, Treasury Department, July 11, 1836. Full text '
    'read at Gate 1 (American Presidency Project; Messages and Papers of the '
    'Presidents, vol. X, p. 104; Senate Doc. No. 15, 24th Cong., 2nd sess.).\n\n'
    'Declared quotation (C13), from the Circular\'s closing paragraph:\n\n'
    '"to discourage the ruinous extension of bank issues and bank credits"\n',
    encoding='utf-8')
(PACKET / 'sources/niles-suspension-resolution.md').write_text(
    '# New York banks\' suspension resolution — declared quotation source (C24)\n\n'
    'Niles\' Register, vol. 52, May 13, 1837, p. 162, as quoted in Rolnick, '
    'Smith & Weber and bound at Gate 1 in claims.md C24.\n\n'
    'Declared quotation (C24):\n\n'
    '"as usual, in payment of debts, and in deposite"\n',
    encoding='utf-8')
(PACKET / 'sources/van-buren-message.md').write_text(
    '# Martin Van Buren, Special Session Message — declared quotation source (C27)\n\n'
    'Special Session Message, September 4, 1837 (National Park Service, full '
    'transcript read at Gate 1).\n\n'
    'Declared quotations (C27), unelided fragments only:\n\n'
    '"overaction in all the departments of business"\n\n'
    '"excessive issues of bank paper"\n\n'
    '"officers of the Government"\n',
    encoding='utf-8')

print('packet skeleton built:', PACKET)
