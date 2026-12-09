"""Build the text lock's derived packet files for E17 from the
Gate 1/Gate 2 records (the E16 packet's pattern):

- claim-ledger.csv      parsed from claims.md's claim table
                        (claim_id,claim,source,status; corrected
                        rows carry the correction in the claim
                        text, as E16's do)
- spoken-figures.json   from narration-claims.md's spoken-figures
                        plan (spoken rounded, exact for screen;
                        the key figure read in full once)
- quotes-plan.json      the planned verbatim quotations (X7):
                        the five sanctioned fragments — the Specie
                        Circular's stated object (C13), the banks'
                        suspension resolution (C24), and three
                        unelided fragments of Van Buren's September
                        4, 1837 message (C27) — each bound to its
                        preserved source file under sources/
- proof-allowlist.txt   the A4 proof's episode allowlist: the
                        proper nouns, possessives and period terms
                        proof_narration flags in the locked text
- banned-claims.json    the B1-B12 assertion patterns from
                        claims.md section 3 (E16 file shape)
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
assert [r['claim_id'] for r in rows] == [f'C{i:02d}' for i in range(1, 37)], \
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
    ('C09', '37,468,859.97', True,
     'thirty-seven million, four hundred sixty-eight thousand, eight hundred fifty-nine dollars and ninety-seven cents'),
    ('C09', '5,352,694.28', False, 'more than five million dollars'),
    ('C10', '9,367,214.98', False, 'more than nine million dollars'),
    ('C04', '95,000,000', False, 'about ninety-five million dollars'),
    ('C04', '140,000,000', False, 'more than a hundred and forty million'),
    ('C04', '324,000,000', False, 'three hundred and twenty-four million'),
    ('C04', '457,000,000', False, 'more than four hundred and fifty-seven million'),
    ('C05', '23', False, 'twenty-three'),
    ('C05', '90', False, 'about ninety'),
    ('C08', '5,000,000', False, 'a reserve of five million dollars'),
    ('C06', '38,000,000', False, 'about thirty-eight million dollars'),
    ('C06', '26,000,000', False, 'some twenty-six million'),
    ('C15', '7,200,000', False, 'seven point two million dollars'),
    ('C15', '2,800,000', False, 'two point eight million'),
    ('C15', '1,500,000', False, 'one point five million'),
    ('C14', '3,480,000', False, "nearly three and a half million dollars' worth"),
    ('C16', '7,800,000 GBP', False, 'about eight million pounds'),
    ('C16', '4,000,000 GBP', False, 'toward four million'),
    ('C16', '4.5%', False, 'four and a half percent'),
    ('C16', '5%', False, 'five percent'),
    ('C19', '300,000,000 pounds', False, 'three hundred million pounds'),
    ('C19', '600,000,000 pounds', False, 'over six hundred million'),
    ('C19', '18 cents', False, 'about eighteen cents a pound'),
    ('C19', '10 cents', False, 'below ten'),
    ('C20', '30%-40%', False, 'thirty to forty percent'),
    ('C22', '600,000', False, 'six hundred thousand dollars'),
    ('C22', '700,000', False, 'seven hundred thousand'),
    ('C10', '27,063,430.80', False, 'twenty-seven million dollars'),
    ('C10', '1,165,575.18', False, 'another million and more'),
    ('C11', '28,100,000', False, 'about twenty-eight point one million dollars'),
    ('C28', '10,000,000', False, 'ten million dollars'),
    ('C31', '1,000,000 GBP', False, 'nearly a million pounds in gold'),
    ('C31', '4%', False, 'four percent'),
    ('C32', '4.2%', False, 'barely four percent of its assets'),
    ('C35', '240,000,000', False, 'two hundred and forty million dollars'),
    ('C35', '158,000,000', False, 'a hundred and fifty-eight million'),
    ('C35', '194', False, 'a hundred and ninety-four'),
    ('C35', '729', False, 'seven hundred and twenty-nine'),
]
spoken = {'figures': [{'claim': c, 'exact': e, 'key': k, 'spoken': s}
                      for c, e, k, s in FIG]}
(PACKET / 'spoken-figures.json').write_text(
    json.dumps(spoken, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('spoken-figures.json:', len(FIG), 'figures')

# --- quotes-plan.json ----------------------------------------------
plan = [
    {'claim_id': 'C13', 'section': 'Warning',
     'source': 'sources/specie-circular.md',
     'text': 'to discourage the ruinous extension of bank issues and bank credits'},
    {'claim_id': 'C24', 'section': 'Break',
     'source': 'sources/niles-suspension-resolution.md',
     'text': 'as usual, in payment of debts, and in deposite'},
    {'claim_id': 'C27', 'section': 'Ledger',
     'source': 'sources/van-buren-message.md',
     'text': 'overaction in all the departments of business'},
    {'claim_id': 'C27', 'section': 'Ledger',
     'source': 'sources/van-buren-message.md',
     'text': 'excessive issues of bank paper'},
    {'claim_id': 'C27', 'section': 'Ledger',
     'source': 'sources/van-buren-message.md',
     'text': 'officers of the Government'},
]
(PACKET / 'quotes-plan.json').write_text(
    json.dumps(plan, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('quotes-plan.json:', len(plan), 'planned quotes')

# --- proof-allowlist.txt -------------------------------------------
allow = ['Woodbury', 'Buren', "Buren's", 'Biddle', "Biddle's",
         "York's", "England's", "country's", "government's",
         "state's", "city's", "distribution's", "boom's",
         "other's", "republic's", "cotton's", "Philadelphia's",
         "region's", "bank's", "number's", "narration's",
         'noteholders', 'deposite', 'overaction', 'uncollectable',
         'unranked', 'EndCard', 'Ws', 'itemised', 'authorised']
(PACKET / 'proof-allowlist.txt').write_text(
    json.dumps(allow, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('proof-allowlist.txt:', len(allow), 'words')

# --- banned-claims.json --------------------------------------------
PATTERNS = [
    ('B1', 'jackson caused the panic of 1837', []),
    ('B1', 'specie circular caused the panic', []),
    ('B1', 'bank of england caused the panic', []),
    ('B2', 'the government gave the states $37 million', []),
    ('B2', 'the government gave the states 37 million', []),
    ('B3', 'van buren did nothing', []),
    ('B4', 'the banks closed in may 1837', []),
    ('B5', 'unemployment hit 10 percent', []),
    ('B6', 'cotton fell to five cents', []),
    ('B7', 'the panic began on may 10, 1837', []),
    ('B8', 'i killed the bank', []),
    ('B9', 'bank of england raised rates to punish america', []),
    ('B10', 'wildcat banks caused the panic', []),
    ('B11', 'nine states repudiated', []),
    ('B12', 'depression ran six unbroken years', []),
]
banned = {'episode': 'e17-panic-1837',
          'source': 'Gate 1 banned list B1-B12 (claims.md section 3); '
                    'handling per narration-claims.md banned-claim log '
                    '(B1, B2, B3, B4, B7, B11 and B12 met head-on in '
                    'the text in non-assertion form)',
          'patterns': [{'id': i, 'match': m, 'negated_by': n}
                       for i, m, n in PATTERNS]}
(PACKET / 'banned-claims.json').write_text(
    json.dumps(banned, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('banned-claims.json:', len(PATTERNS), 'patterns')

# --- claim-designations.json ---------------------------------------
designations = {
    'C01': ['49,000,000'],
    'C02': ['6,063,575', '16,165,420', '24,933,766', '21,196,957', '6,940,918'],
    'C03': ['329', '713'],
    'C04': ['95,000,000', '140,000,000', '324,000,000', '457,000,000'],
    'C05': ['23'],
    'C06': ['38,000,000', '26,000,000'],
    'C07': ['81', '36', '45'],
    'C08': ['5,000,000'],
    'C09': ['37,468,859.97', '42,468,859.97', '9,367,214.98', '5,352,694.28', '127,445.10'],
    'C10': ['27,063,430.80', '1,165,575.18', '9,367,214.98'],
    'C11': ['28,101,044.91', '28,229,005.98'],
    'C14': ['3,480,000'],
    'C15': ['7,200,000', '2,800,000', '1,500,000'],
    'C16': ['7,800,000', '4,000,000', '4.5', '5'],
    'C19': ['300,000,000', '600,000,000', '18', '10'],
    'C20': ['30', '40'],
    'C22': ['600,000', '700,000'],
    'C28': ['10,000,000'],
    'C31': ['1,000,000', '4'],
    'C32': ['4.2'],
    'C35': ['240,000,000', '158,000,000', '194', '729', '45'],
    'C36': ['5'],
}
(PACKET / 'claim-designations.json').write_text(
    json.dumps(designations, indent=1, ensure_ascii=False) + '\n',
    encoding='utf-8')
print('claim-designations.json:', len(designations), 'claims')
