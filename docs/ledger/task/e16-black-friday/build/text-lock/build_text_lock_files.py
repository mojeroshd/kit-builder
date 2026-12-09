"""Build the text lock's derived packet files for E16 from the
Gate 1/Gate 2 records (the E15 packet's pattern):

- claim-ledger.csv      parsed from claims.md's claim table
                        (E15 ledger shape: claim_id,claim,source,
                        status; corrected rows carry the
                        correction in the claim text, as E15's do)
- spoken-figures.json   from narration-claims.md's spoken-figures
                        plan (spoken rounded, exact for screen;
                        the key figure read in full once)
- quotes-plan.json      the planned QuoteCards (X7): the two
                        verbatim documentary quotations the
                        narration speaks — Julia's letter (C17)
                        and Gould's words (C18) — each bound to
                        its preserved source file under sources/
- proof-allowlist.txt   the A4 proof's episode allowlist: the
                        proper nouns and possessives
                        proof_narration flags in the locked text
- banned-claims.json    the B1-B12 assertion patterns from
                        claims.md section 3 (E15 file shape)
- claim-designations.json  exact screen values per claim, from
                        narration-claims.md's usage map
"""
import csv, io, json, re
from pathlib import Path

PACKET = Path(__file__).resolve().parents[2]

# --- claim-ledger.csv from claims.md -------------------------------
claims_md = (PACKET / 'claims.md').read_text(encoding='utf-8')
rows = []
for line in claims_md.splitlines():
    m = re.match(r'\| (C\d+) \| (.*) \| (.*) \| (.*) \|$', line)
    if not m:
        continue
    cid, claim, verdict, source = (g.strip() for g in m.groups())
    if verdict.startswith('CORRECTED'):
        status = 'corrected'
        claim = claim + ' — ' + verdict
    else:
        status = 'confirmed'
    rows.append({'claim_id': cid, 'claim': claim,
                 'source': source, 'status': status})
assert [r['claim_id'] for r in rows] == [f'C{i:02d}' for i in range(1, 35)], \
    [r['claim_id'] for r in rows]
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=['claim_id', 'claim', 'source', 'status'], lineterminator='\n')
w.writeheader()
w.writerows(rows)
(PACKET / 'claim-ledger.csv').write_text(buf.getvalue(), encoding='utf-8')
print('claim-ledger.csv:', len(rows), 'claims')

# --- spoken-figures.json -------------------------------------------
FIG = [
    # claim, exact, key, spoken — narration-claims.md's plan
    ('C21', '4,000,000', True, 'four million dollars'),
    ('C01', '450,000,000', False, 'four hundred and fifty million dollars'),
    ('C02', '130', False, 'one thirty'),
    ('C02', '145', False, 'one forty-five'),
    ('C02', '20.67', False, 'twenty dollars and sixty-seven cents'),
    ('C04', '100,000,000', False, 'about one hundred million dollars'),
    ('C05', '7,000,000', False, 'seven million dollars'),
    ('C05', '132', False, 'one thirty-two'),
    ('C06', '145', False, 'one forty-five'),
    ('C09', '1,500,000', False, 'one and a half million dollars'),
    ('C09', '15,000', False, 'fifteen thousand dollars'),
    ('C10', '10,000', False, 'ten thousand dollars'),
    ('C10', '8,000', False, "spoken only as 'more than his salary'"),
    ('C11', '500,000', False, 'a half-million-dollar account'),
    ('C11', '250,000', False, 'two hundred and fifty thousand dollars'),
    ('C13', '10,000,000', False, 'ten million dollars'),
    ('C13', '18,000,000', False, 'eighteen million'),
    ('C14', '6,000,000', False, 'six million'),
    ('C14', '137', False, 'one thirty-seven'),
    ('C14', '134', False, 'one thirty-four'),
    ('C14', '100,000', False, 'over a hundred thousand dollars'),
    ('C18', '100,000', False, 'a hundred thousand dollars'),
    ('C19', '325,000,000', False, 'over three hundred million'),
    ('C19', '239,000,000', False, 'nearly two hundred and forty million'),
    ('C19', '70,000,000', False, 'a usual seventy'),
    ('C20', '144.5', False, 'one forty-four and a half'),
    ('C21', '3,000,000', False, 'three million'),
    ('C21', '5,000,000', False, 'five'),
    ('C22', '15,000,000', False, 'about fifteen million dollars'),
    ('C22', '50,000,000-60,000,000', False, 'fifty to sixty million dollars'),
    ('C22', '100,000,000', False, 'past one hundred million'),
    ('C24', '143', False, 'one forty-three'),
    ('C24', '162.5', False, 'one sixty-two and a half'),
    ('C25', '133', False, 'one thirty-three'),
    ('C26', '1,000,000 at 162', False, 'a million at one sixty-two'),
    ('C26', '5,000,000 at 160', False, 'five million at one sixty'),
    ('C27', '20%', False, 'twenty percent'),
    ('C30', '11,000,000-12,000,000 (estimate)', False,
     'eleven to twelve million dollars'),
    ('C33', '1.40', False, 'a dollar forty'),
    ('C33', '0.77', False, 'seventy-seven cents'),
]
spoken = {'figures': [{'claim': c, 'exact': e, 'key': k, 'spoken': s}
                      for c, e, k, s in FIG]}
(PACKET / 'spoken-figures.json').write_text(
    json.dumps(spoken, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('spoken-figures.json:', len(FIG), 'figures')

# --- quotes-plan.json ----------------------------------------------
plan = [
    {'claim_id': 'C17', 'section': 'Break',
     'source': 'sources/julia-grant-letter.md',
     'text': 'very much annoyed by your speculations. You must '
             'close them as quick as you can.'},
    {'claim_id': 'C18', 'section': 'Break',
     'source': 'sources/gould-corbin-letter-reading.md',
     'text': 'I am undone if that letter gets out'},
]
(PACKET / 'quotes-plan.json').write_text(
    json.dumps(plan, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('quotes-plan.json:', len(plan), 'planned quotes')

# --- proof-allowlist.txt -------------------------------------------
allow = ["Gould's", 'Butterfield', "Butterfield's", "letter's", "Grant's", 'Speyers',
         "Fisk's", "York's", "government's", 'buyable', "market's",
         'Boutwell', "Treasury's", "country's", 'Corbin', "President's",
         "Corbin's", "secretary's", "lobbyist's", 'Corbins', "Room's",
         "ring's", "Adams's"]
(PACKET / 'proof-allowlist.txt').write_text(
    json.dumps(allow, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('proof-allowlist.txt:', len(allow), 'words')

# --- banned-claims.json --------------------------------------------
NEG = ['you will hear it said', 'you will sometimes read',
       'will tell you', 'it is said', 'you may read']
PATTERNS = [
    ('B1', 'gold hit 200', ['offering to bet', 'bet fifty thousand']),
    ('B1', 'gold reached 200', ['offering to bet', 'bet fifty thousand']),
    ('B2', 'grant was in on the scheme', []),
    ('B2', 'grant profited from the gold ring', []),
    ('B3', 'grant promised gould', []),
    ('B4', 'julia grant received $25,000', []),
    ('B4', 'julia grant received 25,000', []),
    ('B5', 'an ounce of gold rose to', []),
    ('B6', 'grant ordered the sale on friday morning', []),
    ('B7', 'made exactly $12 million', []),
    ('B7', 'made exactly 12 million', []),
    ('B8', 'gould and fisk were ruined', []),
    ('B11', 'the panic caused a national depression', []),
    ('B12', 'boutwell sold $4 million of gold on his own authority', []),
    ('B12', 'boutwell sold four million of gold on his own authority', []),
]
banned = {'episode': 'e16-black-friday',
          'source': 'Gate 1 banned list B1-B12 (claims.md section 3); '
                    'handling per narration-claims.md banned-claim log '
                    '(B1, B3, B6, B7 met head-on in the text in '
                    'non-assertion form)',
          'patterns': [{'id': i, 'match': m, 'negated_by': n}
                       for i, m, n in PATTERNS]}
(PACKET / 'banned-claims.json').write_text(
    json.dumps(banned, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('banned-claims.json:', len(PATTERNS), 'patterns')

# --- claim-designations.json ---------------------------------------
designations = {
    'C01': ['450,000,000'],
    'C02': ['130', '145', '20.67'],
    'C04': ['100,000,000'],
    'C05': ['7,000,000', '132'],
    'C09': ['1,500,000', '15,000', '25,000'],
    'C10': ['10,000', '8,000'],
    'C11': ['500,000', '250,000'],
    'C13': ['10,000,000', '18,000,000'],
    'C14': ['6,000,000', '137', '134', '100,000'],
    'C18': ['100,000'],
    'C19': ['325,000,000', '239,000,000', '70,000,000'],
    'C20': ['144.5'],
    'C21': ['3,000,000', '5,000,000', '4,000,000'],
    'C22': ['15,000,000', '50,000,000', '60,000,000', '100,000,000'],
    'C24': ['143', '162.5'],
    'C25': ['133', '130', '135'],
    'C26': ['1,000,000', '162', '5,000,000', '160', '7,000,000'],
    'C27': ['20'],
    'C30': ['11,000,000', '12,000,000'],
    'C31': ['250'],
    'C33': ['1.40', '0.77', '0.95', '0.68'],
}
(PACKET / 'claim-designations.json').write_text(
    json.dumps(designations, indent=1, ensure_ascii=False) + '\n',
    encoding='utf-8')
print('claim-designations.json:', len(designations), 'claims')
