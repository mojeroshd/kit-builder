#!/usr/bin/env python3
"""E12 pool-src builder — assembles scenes/pool-src.json from the two
sourcing manifests (manifest-docs.md / manifest-photos.md, every entry
written from viewing the page/image) plus the coordinator's crops and
three extra plan pages rendered from the staging PDFs and viewed
before description (pool-description rule).

narration_line for each asset = the locked cue text of the shot the
asset serves, pulled mechanically from cues.json (never retyped).
Face boxes come from scenes/face-measurements.json (the frozen gate's
own enumerator); for multi-face photos the SUBJECT's box is chosen by
the manifest's identity note.
"""
import json
from pathlib import Path

SCENES = Path(__file__).resolve().parent.parent
ASSETS = SCENES / "assets"
cues = {s["id"]: s["text"] for s in
        json.loads((SCENES / "cues.json").read_text())["spans"]}
faces = json.loads((SCENES / "face-measurements.json").read_text())


def line(*cue_ids):
    return " ".join(cues[c] for c in cue_ids)


def face_box(fname, idx=0):
    f = faces[fname]["faces"][idx]["box_rel"]
    return {"x0": f[0], "y0": f[1], "x1": f[2], "y1": f[3]}


GOV = "Public domain"
# asset_id, src, content_class, credit, license, identity, cues, face
ROWS = [
    # ---- documents: the Aldrich Plan (Senate Doc. 784) ----
    ("doc-plan-title", "doc-plan-title.png", "document",
     "Senate Document 784 · January 1911", GOV,
     "Title page of the January 1911 edition: 'Suggested Plan for "
     "Monetary Legislation — Submitted to the National Monetary "
     "Commission by Hon. Nelson W. Aldrich', GPO, Washington, 1911.",
     ("E12_003",), None),
    ("doc-plan-jan", "doc-plan-jan.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "First page of Aldrich's transmittal letter, datelined "
     "Washington, January 16, 1911: he has 'prepared an outline for "
     "a tentative plan for the revision of our national-banking "
     "legislation' at the Commission's suggestion.",
     ("E12_019",), None),
    ("doc-plan-outline2", "doc-plan-outline2.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Aldrich's letter presenting the October 1911 revision: he "
     "recalls the January outline and lists the three questions it "
     "left open — State banks, the 2 per cent bonds, reserves and "
     "note issues. Signed October 14, 1911.",
     ("E12_019",), None),
    ("doc-plan-outline", "doc-plan-outline.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "First text page of the January 1911 outline, headed 'RESERVE "
     "ASSOCIATION OF AMERICA — CHARTER AND LOCATION': authorized "
     "capital approximately $300,000,000, charter 50 years, 15 "
     "districts, only national banks may subscribe 20 per cent, "
     "fifty per cent called in cash, shares not transferable.",
     ("E12_020",), None),
    ("doc-plan-capital", "doc-plan-capital.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "First article page of the revised plan (printed p. 5): §1 "
     "charters the National Reserve Association as the Government's "
     "principal fiscal agent, capital '20 per cent of the capital "
     "of the banks eligible for membership (approximately 300 "
     "millions)'; §2 membership and the 20 per cent subscription, "
     "fifty per cent called in cash.",
     ("E12_022",), None),
    ("doc-plan-membership", "doc-plan-membership.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 20 of the revised plan: under 'STATE BANKS AND "
     "TRUST COMPANIES', §60 admits a State bank or trust company to "
     "subscribe 'in the same manner and under the same conditions "
     "as prescribed for national banks'; §61 begins the conditions.",
     ("E12_022",), None),
    ("doc-plan-shares", "doc-plan-shares.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 6 of the revised plan: the shares may 'under no "
     "circumstances be owned by any corporation other than the "
     "subscribing bank nor by any individual'; §4 below gives "
     "stockholders 4 per cent, dividends capped at 5 per cent.",
     ("E12_023",), None),
    ("doc-plan-deposits", "doc-plan-deposits.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 14 of the revised plan: §35 — 'The Government of "
     "the United States and those banks owning stock in the "
     "National Reserve Association shall be the sole depositors'; "
     "§36 makes the Association the Government's cash depository "
     "for all receipts and disbursements.",
     ("E12_021",), None),
    ("doc-plan-rediscount", "doc-plan-rediscount.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 15 of the revised plan: §37 (no interest on "
     "deposits) and §38 — rediscount only of 'notes and bills of "
     "exchange arising out of commercial transactions', never for "
     "carrying stocks or bonds; maturity not more than 28 days on "
     "a bank's own endorsement.",
     ("E12_025",), None),
    ("doc-plan-rate", "doc-plan-rate.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 16 of the revised plan: §41 — 'The rates of "
     "discount which the National Reserve Association shall have "
     "authority to fix from time to time shall be published when "
     "fixed, and shall be uniform throughout the United States.'",
     ("E12_026",), None),
    ("doc-plan-notes", "doc-plan-notes.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 21 of the revised plan: 'NOTE ISSUES' opens at the "
     "foot — §66: the Association 'must, for a period of one year, "
     "offer to purchase at a price not less than par and accrued "
     "interest the 2 per cent bonds held by subscribing national "
     "banks'.",
     ("E12_027",), None),
    ("doc-plan-cover", "doc-plan-cover.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 22 of the revised plan: §68 — 'All note issues of "
     "the National Reserve Association must be covered to the "
     "extent of at least one-third by gold or other lawful money, "
     "and the remaining portion by bankable commercial paper … or "
     "obligations of the United States'; §69's note tax below.",
     ("E12_028", "E12_029"), None),
    ("doc-plan-cover-tax", "doc-plan-cover-tax.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Lower region of printed p. 22 of the revised plan: §69 taxes "
     "uncovered notes above $900,000,000 at 1½ per cent per annum "
     "and above $1,200,000,000 at 5 per cent; §70 makes the notes "
     "a first lien on the Association's assets.",
     ("E12_032",), None),
    ("doc-plan-reserve", "doc-plan-reserve.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 19 of the revised plan: §55 — 'All demand "
     "liabilities, including deposits and circulating notes … "
     "shall be covered to the extent of 50 per cent by a reserve "
     "of gold … or of other money of the United States', with the "
     "graduated tax on any deficiency.",
     ("E12_030",), None),
    ("doc-plan-reserve-tax", "doc-plan-reserve-tax.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Lower region of printed p. 19 of the revised plan: §55's "
     "graduated deficiency tax — whenever the reserve 'shall fall "
     "and remain below 50 per cent' the Association pays a special "
     "tax rising at 1½ per cent per annum for each 2½ per cent of "
     "shortfall.",
     ("E12_031",), None),
    ("doc-plan-reserve-crop", "doc-plan-reserve-crop.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Upper region of printed p. 19 of the revised plan: §§53–54, "
     "the member-bank reserve articles (time deposits; savings "
     "deposits at 40 per cent of the demand-deposit reserve), "
     "above the '(B) RESERVES OF NATIONAL RESERVE ASSOCIATION' "
     "heading.",
     ("E12_077",), None),
    ("doc-plan-board", "doc-plan-board.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 7 of the revised plan: 'ORGANIZATION' — §5 local "
     "associations, §6 'The country shall be divided at first into "
     "15 districts', and the head 'OFFICERS AND DIRECTORS' with §8 "
     "on local boards. (Rendered from the FRASER scan and viewed "
     "by the coordinator at pool build.)",
     ("E12_035",), None),
    ("doc-plan-governor", "doc-plan-governor.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 11 of the revised plan: §§20–24 — §20 bars "
     "legislators from the board, §21 the executive committee, §23 "
     "the board of supervision chaired by the Secretary of the "
     "Treasury, §24 the executive officers and the governor's "
     "selection and removal.",
     ("E12_036",), None),
    ("doc-plan-governor-exec", "doc-plan-governor-exec.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Region of printed p. 11 of the revised plan carrying '(E) "
     "EXECUTIVE OFFICERS OF THE NATIONAL RESERVE ASSOCIATION' and "
     "§24 in full: 'The governor shall be selected by the President "
     "of the United States from a list submitted by the board of "
     "directors, and shall be subject to removal by a two-thirds "
     "vote of the board of directors for cause.'",
     ("E12_040",), None),
    ("doc-plan-archive", "doc-plan-archive.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 8 of the revised plan: the local-association "
     "election rules (each member bank one representative and one "
     "vote regardless of size for three-fifths of the directors; "
     "votes weighted by shares held for the remaining two-fifths), "
     "then §§9–10 on branch boards.",
     ("E12_039",), None),
    ("doc-plan-archive-vote", "doc-plan-archive-vote.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Upper region of printed p. 8 of the revised plan: the "
     "local-association voting rules — one vote per bank regardless "
     "of size for three-fifths of the directors, the remaining "
     "two-fifths by votes weighted to shareholdings.",
     ("E12_038",), None),
    ("doc-plan-archive-branch", "doc-plan-archive-branch.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Lower region of printed p. 8 of the revised plan: '(B) "
     "DIRECTORS OF BRANCHES' — §9, each branch's board elected one "
     "director per local association; §10, added directors chosen "
     "through voting representatives.",
     ("E12_037",), None),
    ("doc-plan-capital-head", "doc-plan-capital-head.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Head region of printed p. 5 of the revised plan: the running "
     "title 'THE NATIONAL RESERVE ASSOCIATION OF THE UNITED "
     "STATES — CHARTER CAPITAL AND LOCATION' and the opening of §1.",
     ("E12_050",), None),
    ("doc-plan-final", "doc-plan-final.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "The plan's last page (printed p. 24 of the revised edition): "
     "only the tail of §75 and the bracketed closing note — '[The "
     "effect of this exchange and agreement will be to enable the "
     "United States to provide permanently for a large part of the "
     "public debt at a net interest charge of 1½ per cent.]' — "
     "then the printer's end mark. Cropped 2026-12-01 to the "
     "closing region (rows 81–837 of the full page; full page "
     "kept in assets-original/doc-plan-final-full.png): the page "
     "is blank below the note, and the frozen visible-zoom rule "
     "requires a band-less push-in target at the view centre, so "
     "the excerpt centres the note instead of zooming off-centre.",
     ("E12_053", "E12_054"), None),
    ("doc-plan-jan2", "doc-plan-jan2.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 4 of the January 1911 edition — the second page of "
     "Aldrich's transmittal letter: the present system is 'a great "
     "number of isolated units', and the remedy is 'the formation "
     "of an association of all the banks of the country'. "
     "(Rendered from the Internet Archive scan and viewed by the "
     "coordinator at pool build.)",
     ("E12_046",), None),
    ("doc-plan-functions", "doc-plan-functions.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 12 of the revised plan: '(F) EXECUTIVE OFFICERS OF "
     "BRANCHES' and '(G) EXECUTIVE OFFICERS OF THE LOCAL "
     "ASSOCIATIONS' — §§25–28, the machine's by-laws and officers "
     "all the way down. (Rendered from the FRASER scan and viewed "
     "by the coordinator at pool build.)",
     ("E12_081",), None),
    # Credit length is a D6 constraint, not a style choice
    # (preflight window-gates, 2026-12-01): a credit must read
    # inside its shot — words/2.5 seconds. The ledger family's
    # full 12-word credit failed on the 4.4–4.6 s Ledger-opening
    # shots, and the title page's 6-word credit failed on its
    # 2.54 s shot; both are shortened here (the full attribution
    # stays in identity_as_read). Rule for future pools: keep
    # credits ≤ ~5 words when any using shot is under ~5 s.
    ("doc-plan-ledger", "doc-plan-ledger.png", "document",
     "The New Aldrich Currency System (1911)", GOV,
     "A dense two-column comparison page from the Fourth National "
     "Bank's 1911 reprint in the Aldrich Papers: the plan set as "
     "'NEW TEXT' (October revision) against 'ORIGINAL TEXT' "
     "(January outline) under 'The National Reserve Association — "
     "Capital and Location', with the commentary's computation — "
     "national banks alone 'a capital of $200,000,000 to start "
     "with. The other $100,000,000 … by trust companies and State "
     "banks'.",
     ("E12_058", "E12_059"), None),
    ("doc-plan-ledger-crop", "doc-plan-ledger-crop.png", "document",
     "The New Aldrich Currency System (1911)", GOV,
     "Lower region of the Fourth National Bank comparison page: "
     "'Membership—How Secured' in parallel NEW TEXT / ORIGINAL "
     "TEXT columns — the 20 per cent subscription and its "
     "conditions.",
     ("E12_060",), None),
    ("doc-plan-ledger-crop2", "doc-plan-ledger-crop2.png", "document",
     "The New Aldrich Currency System (1911)", GOV,
     "Upper region of the Fourth National Bank comparison page: "
     "the head 'The National Reserve Association — Capital and "
     "Location' and the tops of the NEW TEXT / ORIGINAL TEXT "
     "columns.",
     ("E12_064", "E12_065"), None),
    ("doc-plan-ledger-crop3", "doc-plan-ledger-crop3.png", "document",
     "The New Aldrich Currency System (1911)", GOV,
     "Middle band of the Fourth National Bank comparison page: the "
     "commentary paragraph between the capital sections, computing "
     "what the Association would have — '$200,000,000 to start "
     "with' from the national banks alone.",
     ("E12_067", "E12_068", "E12_069", "E12_070"), None),
    ("doc-plan-dividend", "doc-plan-dividend.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Lower region of printed p. 6 of the revised plan: §4 "
     "'EARNINGS AND DIVIDENDS' — stockholders receive 4 per cent "
     "after expenses and taxes; further earnings divide between "
     "surplus, the Government and stockholders, with dividends "
     "capped at 5 per cent.",
     ("E12_061", "E12_062"), None),
    ("doc-plan-notes2", "doc-plan-notes2.png", "document",
     "Senate Document 784 · National Monetary Commission", GOV,
     "Printed p. 23 of the revised plan: §70 (notes 'redeemable in "
     "lawful money on presentation'), §71 (notes 'received at par "
     "in payment of all taxes, excises, and other dues to the "
     "United States'), §§73–75 on the bond exchange and the 1½ per "
     "cent franchise tax.",
     ("E12_066",), None),
    # ---- Aldrich-Vreeland Act ----
    ("doc-av-act", "doc-av-act.jpg", "document",
     "United States Statutes at Large · 35 Stat. 546", GOV,
     "Printed page 546 of the Statutes at Large: the lower half "
     "opens 'CHAP. 229.—An Act To amend the national banking laws' "
     "— the Aldrich-Vreeland Act, 'May 30, 1908. [H. R. 21871.] "
     "[Public, No. 169.]', national currency associations formed "
     "by not less than ten national banks.",
     ("E12_014",), None),
    ("doc-av-sum", "doc-av-sum.jpg", "document",
     "United States Statutes at Large · 35 Stat. 552", GOV,
     "Printed page 552 of the Statutes at Large: §16 (margin head "
     "'Appropriation') — 'That a sum sufficient to carry out the "
     "purposes of the preceding sections of this Act is hereby "
     "appropriated'; §17 immediately below creates the National "
     "Monetary Commission, nine senators and nine House members.",
     ("E12_016",), None),
    # ---- Federal Reserve Act ----
    ("doc-fedact-dividend", "doc-fedact-dividend.jpg", "document",
     "United States Statutes at Large · 38 Stat. 258", GOV,
     "Printed page 258 of the Statutes at Large: under 'DIVISION "
     "OF EARNINGS', §7 — 'the stockholders shall be entitled to "
     "receive an annual dividend of six per centum on the paid-in "
     "capital stock, which dividend shall be cumulative'; after "
     "it, net earnings to the United States as a franchise tax.",
     ("E12_075",), None),
    ("doc-fedact-shares", "doc-fedact-shares.jpg", "document",
     "United States Statutes at Large · 38 Stat. 258", GOV,
     "Upper region of printed page 258 of the Statutes at Large: "
     "the close of §5/§6 — cancellation of surrendered shares and "
     "the treatment of insolvent member banks' stock, above the "
     "'DIVISION OF EARNINGS' heading.",
     ("E12_074",), None),
    ("doc-fedact-board", "doc-fedact-board.jpg", "document",
     "United States Statutes at Large · 38 Stat. 260", GOV,
     "Printed page 260 of the Statutes at Large: under 'FEDERAL "
     "RESERVE BOARD', §10 — the Board 'shall consist of seven "
     "members, including the Secretary of the Treasury and the "
     "Comptroller of the Currency, who shall be members ex "
     "officio, and five members appointed by the President'.",
     ("E12_076",), None),
    ("doc-fedact-notes", "doc-fedact-notes.jpg", "document",
     "United States Statutes at Large · 38 Stat. 265", GOV,
     "Printed page 265 of the Statutes at Large: under 'NOTE "
     "ISSUES', §16 — 'The said notes shall be obligations of the "
     "United States and shall be receivable by all national and "
     "member banks and Federal reserve banks and for all taxes, "
     "customs, and other public dues.'",
     ("E12_078",), None),
    # ---- platform / Forbes / Stephenson ----
    ("doc-platform-1912", "doc-platform-1912.jpg", "document",
     "Official Proceedings · Democratic National Convention, 1912",
     GOV,
     "Printed page 370 of the 1912 Democratic convention's "
     "official proceedings: the 'BANKING LEGISLATION' plank in "
     "full — 'We oppose the so-called Aldrich bill or the "
     "establishment of a central bank…' and 'Banks exist for the "
     "accommodation of the public, and not for the control of "
     "business.'",
     ("E12_051",), None),
    ("doc-forbes-1916", "doc-forbes-1916.png", "document",
     "Leslie's Weekly · October 19, 1916", GOV,
     "First page of B. C. Forbes's 'Men Who Are Making America' "
     "(Leslie's Weekly, Oct 19, 1916, p. 423): the headline 'WHO "
     "WROTE THE ALDRICH CURRENCY REPORT … HERE TOLD FOR THE FIRST "
     "TIME', an oval portrait of Paul Warburg at center, and the "
     "left column's revelation — 'Picture a party of the nation's "
     "greatest bankers stealing out of New York in a private "
     "railroad car under cover of darkness…'",
     ("E12_082",), None),
    ("doc-forbes-head", "doc-forbes-head.png", "document",
     "Leslie's Weekly · October 19, 1916", GOV,
     "Banner region of the Forbes page (Leslie's Weekly, Oct 19, "
     "1916, p. 423): the series head 'MEN WHO ARE MAKING AMERICA' "
     "and the headline 'WHO WROTE THE ALDRICH CURRENCY REPORT, "
     "THE BASIS OF OUR NEW BANKING SYSTEM, HERE TOLD FOR THE "
     "FIRST TIME — BY B. C. FORBES'.",
     ("E12_085",), None),
    ("doc-stephenson", "doc-stephenson.jpg", "document",
     "Nathaniel Wright Stephenson · Nelson W. Aldrich (1930)",
     "Public domain",
     "Opening page of Chapter XXIV, 'JEKYL ISLAND', of "
     "Stephenson's authorized biography (1930), printed p. 373: "
     "'In the autumn of 1910, six men went out to shoot ducks… "
     "The duck-shoot was a blind.'",
     ("E12_083",), None),
    # ---- photographs ----
    ("photo-railcar", "photo-railcar.jpg", "photograph",
     "Library of Congress · No known restrictions", GOV,
     "Full side view of the dark wooden Pullman private car "
     "CRAIG-Y-NOS (photographed 1904), arched windows and rear "
     "observation platform, uniformed staff and passengers along "
     "the platform edge.",
     ("E12_001",), None),
    ("photo-jekyll-club", "photo-jekyll-club.jpg", "photograph",
     "Jekyl Island Club booklet (1916) · Public domain", GOV,
     "Plate 'CLUB HOUSE AND APARTMENT HOUSE' from the club's own "
     "1916 booklet: wide view across the lawn — the turreted "
     "clubhouse at left, the long apartment-house annex with a "
     "windmill on its roof at right, palms and live oaks between.",
     ("E12_002",), None),
    ("photo-ledger-page", "photo-ledger-page.jpg", "photograph",
     "Ohio History Connection via DPLA · Public domain", GOV,
     "An open bank passbook of The Market Exchange Bank Co., "
     "Columbus, Ohio: printed columns DATE / WITHDRAWN / DEPOSITED "
     "/ BALANCE filled in ink and date stamps, entries running "
     "1917–1922 — an authentic period handwritten bank ledger page.",
     ("E12_004",), None),
    ("photo-ny-1907", "photo-ny-1907.jpg", "photograph",
     "Library of Congress · No known restrictions", GOV,
     "A queue of depositors in 1907 dress crowds the sidewalk "
     "outside the Nineteenth Ward Bank during the Panic of 1907; "
     "the bank's name is lettered on the windows and the print's "
     "own caption reads 'RUN ON 19TH WARD BANK'. The LOC master "
     "scan is 1536×1088 — the best that exists for this image.",
     ("E12_005",), None),
    ("photo-first-bank-portico", "photo-first-bank-portico.jpg",
     "photograph",
     "Historic American Buildings Survey · Library of Congress",
     GOV,
     "Portico-weighted crop of the HABS survey photograph of the "
     "First Bank of the United States, Philadelphia (1797): the "
     "marble Corinthian portico and pediment with the carved "
     "eagle fill the frame; the brick side wing with its window "
     "air-conditioners and the modern street furniture are "
     "cropped out. No period photograph of the building exists.",
     ("E12_006",), "face_none"),
    ("photo-subtreasury", "photo-subtreasury.jpg", "photograph",
     "Detroit Publishing Co. · Library of Congress", GOV,
     "The New York Sub-Treasury (Federal Hall) on Wall Street, "
     "c. 1905: Greek Revival portico and broad steps with the "
     "Washington statue, pushcarts and a newsboy in the street, "
     "early skyscrapers behind.",
     ("E12_007",), None),
    ("photo-treasury-bldg", "photo-treasury-bldg.jpg", "photograph",
     "Library of Congress · No known restrictions", GOV,
     "The US Treasury Building from across 15th Street, c. 1912 "
     "(photomechanical postcard print): the long colonnaded east "
     "front with its two pediments, awnings at the windows, empty "
     "dirt street in front.",
     ("E12_089",), None),
    ("photo-jekyll-night", "photo-jekyll-night.jpg", "photograph",
     "Jekyl Island Club booklet (1916) · Public domain", GOV,
     "Plate 'FROM CLUB HOUSE LOOKING SOUTH' from the club's 1916 "
     "booklet: an elevated daylight panorama over the cottage "
     "rooftops, lawns and shell roads of the club grounds. "
     "(Asset id retained from the design; the plate is a day "
     "view and is never captioned as night.)",
     ("E12_009",), None),
    ("photo-bank-bldg", "photo-bank-bldg.jpg", "photograph",
     "Detroit Publishing Co. · Library of Congress", GOV,
     "The First National Bank of Kansas City, Mo.: a grand "
     "white-marble bank temple on a city corner — six Ionic "
     "columns, 'FIRST NATIONAL BANK' carved on the frieze, "
     "horse-drawn carriage and pedestrians in 1900s dress.",
     ("E12_010",), None),
    ("photo-natbank-note", "photo-natbank-note.jpg", "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "A $10 Series of 1902 Red Seal national bank note (First "
     "National Bank of Williamson, West Virginia): obverse above "
     "— McKinley portrait, red seal, 'WILL PAY TO THE BEARER ON "
     "DEMAND — TEN DOLLARS'; reverse below, the allegorical "
     "figure with a battleship.",
     ("E12_011",), ("photo-natbank-note.jpg", 0)),
    ("photo-gold-vault", "photo-gold-vault.jpg", "photograph",
     "National Archives · Public domain", GOV,
     "Inside a government bullion vault (NARA photograph 296609): "
     "walls of stacked gold ingots floor to ceiling on three "
     "sides of a concrete room, a workbench on trestles, a single "
     "bare bulb overhead.",
     ("E12_013",), "face_none"),
    ("photo-aldrich", "photo-aldrich.jpg", "photograph",
     "Harris & Ewing · Library of Congress", GOV,
     "Studio portrait of Nelson W. Aldrich in strict right "
     "profile (LOC Harris & Ewing, 1905; the record's own title "
     "is 'ALDRICH, NELSON W. SENATOR'): white-haired, "
     "white-mustached, dark suit and wing collar against a black "
     "backdrop.",
     ("E12_015",), ("photo-aldrich.jpg", 0)),
    ("photo-newspapers", "photo-newspapers.jpg", "photograph",
     "Library of Congress · No known restrictions", GOV,
     "A three-gallery library hall (c. 1900s) overflowing with "
     "stacked books and bound newspaper volumes — piles on "
     "tables, shelves and the floor, a clerk's desk with a bowler "
     "hat in the foreground. Modest resolution (1148×1536); a "
     "background/atmosphere use.",
     ("E12_017", "E12_018"), None),
    ("photo-jekyll-day", "photo-jekyll-day.jpg", "photograph",
     "Jekyl Island Club booklet (1916) · Public domain", GOV,
     "Plate 'CLUB HOUSE LAWN' from the club's 1916 booklet: the "
     "club lawn in bright sun — a curving shell drive lined with "
     "palmettos and a globe lamp, dense oak shade at left.",
     ("E12_033",), None),
    ("photo-capitol-night", "photo-capitol-night.jpg", "photograph",
     "Detroit Publishing Co. · Library of Congress", GOV,
     "The Capitol's west front across the winter grounds, "
     "c. 1910: dome and both wings above bare trees and curving "
     "paths under a dramatic clouded sky — the moodiest of the "
     "three Capitol views. (A daylight photograph; the asset id "
     "is retained from the design.)",
     ("E12_034",), "face_none"),
    ("photo-jekyll-ferry", "photo-jekyll-ferry.jpg", "photograph",
     "Jekyl Island Club booklet (1916) · Public domain", GOV,
     "Plate 'WHARF' from the club's 1916 booklet: the club wharf "
     "— a long wooden pier with railings and a narrow track "
     "running out over the river to the covered landing pavilion; "
     "a small boat moored at the left.",
     ("E12_043", "E12_044"), None),
    ("photo-capitol-band", "photo-capitol-band.jpg", "photograph",
     "Detroit Publishing Co. · Library of Congress", GOV,
     "The photograph band of the Detroit Publishing glass plate "
     "(c. 1910), cropped from the plate's white margins at pool "
     "build: a panoramic east-front view of the Capitol under a "
     "cloudy sky — dome centred, both wings, bare trees.",
     ("E12_045",), None),
    ("photo-senate", "photo-senate.jpg", "photograph",
     "National Photo Company · Library of Congress", GOV,
     "The empty US Senate chamber (1918): rows of senators' desks "
     "facing the rostrum and clock, the public gallery and "
     "vice-presidential busts in their niches above.",
     ("E12_047", "E12_048", "E12_049"), "face_none"),
    ("photo-wilson", "photo-wilson.jpg", "photograph",
     "Pach Brothers (1912) · Public domain", GOV,
     "The classic December 1912 Pach Bros. studio portrait of "
     "Woodrow Wilson: three-quarter view, pince-nez, dark suit "
     "and tie against a dark studio backdrop.",
     ("E12_052",), ("photo-wilson.jpg", 0)),
    ("photo-jekyll-porch", "photo-jekyll-porch.jpg", "photograph",
     "Jekyl Island Club booklet (1916) · Public domain", GOV,
     "Plate ''LAWN PARTY' MISTLETOE COTTAGE' from the club's 1916 "
     "booklet: club members and guests in period dress gathered "
     "on the lawn before the cottage — wicker chairs, garden "
     "umbrellas, women in white dresses and hats, men in suits.",
     ("E12_055",), None),
    ("photo-owen", "photo-owen.jpg", "photograph",
     "Harris & Ewing · Library of Congress", GOV,
     "Studio bust portrait of Robert L. Owen (LOC Harris & Ewing; "
     "the negative's own label strip reads 'Owen, Hon. Robert "
     "L.'): three-quarter view, slight smile, pinstripe suit, "
     "patterned tie, white pocket square.",
     ("E12_056",), ("photo-owen.jpg", 0)),
    ("photo-warburg", "photo-warburg.jpg", "photograph",
     "National Photo Company · Library of Congress", GOV,
     "Studio bust portrait of Paul M. Warburg (LOC National Photo "
     "Company, 1909): facing the camera — balding, large dark "
     "handlebar mustache, double-breasted suit, striped tie with "
     "pearl pin.",
     ("E12_056",), ("photo-warburg.jpg", 0)),
    ("photo-glass-trim", "photo-glass-trim.jpg", "photograph",
     "National Photo Company · Library of Congress", GOV,
     "Carter Glass outdoors in 1918 (LOC National Photo Company; "
     "identity from the record's own title), plate borders "
     "trimmed at pool build: Glass smiles at the centre in a "
     "heavy overcoat, officials in top hats around him, a "
     "columned building behind.",
     ("E12_057",), ("photo-glass-trim.jpg", 1)),
    ("photo-capitol-1913", "photo-capitol-1913.jpg", "photograph",
     "George Grantham Bain Collection · Library of Congress", GOV,
     "Wilson's inauguration, March 1913 (Bain News Service): the "
     "Capitol east front draped with huge flags, the inaugural "
     "stand, massed crowds on every roof and step, uniformed "
     "troops formed up in the plaza foreground.",
     ("E12_086", "E12_087"), None),
    ("photo-capitol-1913-crop", "photo-capitol-1913-crop.jpg",
     "photograph",
     "George Grantham Bain Collection · Library of Congress", GOV,
     "Centre region of the 1913 inauguration photograph: the "
     "flag-draped inaugural stand against the Capitol's east "
     "front, crowds massed on the steps and plaza.",
     ("E12_063",), None),
    ("photo-eccles", "photo-eccles.jpg", "photograph",
     "US Government photograph (1937) · Public domain", GOV,
     "The Federal Reserve (Eccles) Building in 1937: white marble "
     "facade with the eagle over the portico and 'FEDERAL "
     "RESERVE' inscribed, seen across the lawn through oak "
     "leaves.",
     ("E12_071",), "face_none"),
    ("photo-fed-signing", "photo-fed-signing.jpg", "photograph",
     "Harris & Ewing · Library of Congress", GOV,
     "President Wilson seated at his White House desk, pen in "
     "hand, signing a document while four officials stand behind "
     "him (LOC Harris & Ewing; the record identifies the bill as "
     "the San Diego Exposition bill). No photograph of Wilson "
     "signing the Federal Reserve Act itself exists — he signed "
     "it at night on 23 Dec 1913 — so this period signing-era "
     "photograph stands in WITHOUT any on-screen caption claiming "
     "it is the Act signing.",
     ("E12_072",), ("photo-fed-signing.jpg", 4)),
    ("photo-vanderlip", "photo-vanderlip.jpg", "photograph",
     "Harris & Ewing · Library of Congress", GOV,
     "Head-and-shoulders portrait of Frank A. Vanderlip facing "
     "slightly right (LOC Harris & Ewing, negative dated 1917): "
     "white hair, light mustache, round pince-nez spectacles, "
     "pinstripe suit.",
     ("E12_041",), ("photo-vanderlip.jpg", 0)),
    # photo-vanderlip-crop (a second, distinct Bain portrait of
    # Vanderlip, 1915) was sourced for S42's QuoteCard and left
    # the pool on 2026-12-01: the frozen QuoteCard plate is
    # centred and cannot clear a full-frame portrait's face
    # (face gate, no adjudication path for photographs), so the
    # QuoteCard rides the banked backdrop and S41's PhotoCard
    # carries the portrait beat. The file stays in assets/ with
    # the other deliberately unused originals.
    ("photo-puck-cartoon", "photo-puck-cartoon.jpg", "photograph",
     "Udo Keppler · Puck magazine (1904) · Library of Congress",
     GOV,
     "Udo Keppler's 'Next!' (Puck, 7 September 1904): the "
     "Standard Oil trust as an octopus — a storage tank with "
     "tentacles seizing the US Capitol, the steel and copper "
     "industries and a ship, crushing small businessmen below, "
     "one tentacle reaching toward the White House.",
     ("E12_084",), None),
    ("photo-subtreasury-crop", "photo-subtreasury-crop.jpg",
     "photograph",
     "Detroit Publishing Co. · Library of Congress", GOV,
     "Tighter crop of the same Detroit Publishing photograph of "
     "the New York Sub-Treasury (c. 1905), made at pool build: "
     "the Greek Revival portico, the broad steps and the "
     "Washington statue fill the frame; the street, pushcarts and "
     "skyscrapers of the full view are cropped out.",
     ("E12_008",), None),
    ("photo-books", "photo-books.jpg", "photograph",
     "Stewart Butterfield · Wikimedia Commons", "CC BY 2.0",
     "Modern colour photograph: wooden bookshelves filled with "
     "books, warm light, the nearest shelf in sharp focus "
     "(Stewart Butterfield's library photograph, Flickr via "
     "Wikimedia Commons). Not a period image; used only under "
     "the kinetic statement for the modern legend claim, where "
     "the narration itself is about a popular book of the "
     "1990s. REPLACED 2026-12-01 (face gate): the original "
     "pick, a soft-focus bookshop photo with a blurred figure "
     "in the background, drew four detector 'faces' on its "
     "blurred shelves that the frozen gate protects as faces "
     "with no adjudication path; this photograph's enumeration "
     "reads clean (no faces, one review-band artefact). The "
     "original file is kept at assets-original/photo-books-"
     "orig.jpg.",
     ("E12_079", "E12_080"), "face_none"),
    ("photo-double-eagle", "photo-double-eagle.jpg", "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Both faces of a 1907 Saint-Gaudens double eagle ($20 gold) "
     "on black: obverse — Liberty striding forward with torch "
     "and olive branch over sun rays, 'LIBERTY', date 1907; "
     "reverse — a flying eagle over the rising sun, 'UNITED "
     "STATES OF AMERICA / TWENTY DOLLARS'.",
     ("E12_088",), None),
    # ---- maps ----
    ("map-reserve-pyramid", "map-reserve-pyramid.jpg", "map",
     "US War Department (1910) · Public domain", GOV,
     "'Map Showing Stations Occupied by the United States Army' "
     "(October 1910): a full period wall map of the United "
     "States — state boundaries, cities and railroads, the "
     "Army's military departments outlined in red.",
     ("E12_012",), None),
    ("map-districts", "map-districts.jpg", "map",
     "Rand McNally (1920) · Library of Congress", GOV,
     "Rand McNally's 'new official railroad map of the United "
     "States and southern Canada' (1920): every state outlined in "
     "gold with its railroad net in red — the standard commercial "
     "US wall map of the era, for the fifteen-district machine.",
     ("E12_024",), None),
    ("map-fed-districts", "map-fed-districts.jpg", "map",
     "Reserve Bank Organization Committee (1914)", GOV,
     "The official 1914 map, captioned in the image itself: 'Map "
     "showing the Location of the Twelve Federal Reserve Banks "
     "and the Boundaries of the Twelve Federal Reserve Districts "
     "as determined by the Reserve Bank Organization Committee' — "
     "districts numbered 1–12, bank cities underlined. 1483×960; "
     "full-frame use only.",
     ("E12_073",), None),
]

assets = []
for aid, src, cls, credit, lic, ident, cue_ids, face in ROWS:
    e = {"asset_id": aid, "audit_verdict": "PASS",
         "content_class": cls, "credit": credit,
         "identity_as_read": ident, "license": lic,
         "narration_line": line(*cue_ids),
         "src": f"assets/{src}", "verdict": "PASS"}
    if isinstance(face, tuple):
        e["face"] = face_box(*face)
    elif face == "face_none":
        e["face_none"] = {
            "checked_by": ("coordinator pool audit — the image "
                           "was viewed and its YuNet enumeration "
                           "in face-measurements.json reviewed; "
                           "no face requiring a box stands "
                           "(detections, if any, are background "
                           "figures or review-band artefacts, "
                           "adjudicated at pool build; "
                           "photo-books was replaced 2026-12-01 "
                           "with a bookshelf photograph whose "
                           "enumeration reads clean, after the "
                           "original's blurred-shelf detections "
                           "proved unadjudicable at the face "
                           "gate)"),
            "checked_on": "2026-12-01",
            "identity_audit_ref": aid}
    assets.append(e)

# Highlight bands (2026-12-01, owner's E11 catch): the assets
# whose DocPage shots carry a derived band (spec.py PASSAGES)
# must carry the measurer's whole-page text_block in the pool —
# the validator grounds props.passage in its line inventory and
# re-derives the band from it (v2.11, Class I). The measurements
# live in scenes/textblocks/<asset_id>.json (frozen
# measure_text_block.py, whole page, region [0,0,1,1]).
import hashlib as _hl
BANDED_ASSETS = (
    "doc-plan-outline", "doc-plan-deposits", "doc-plan-capital",
    "doc-plan-membership", "doc-plan-shares", "doc-plan-rediscount",
    "doc-plan-rate", "doc-plan-notes", "doc-plan-cover",
    "doc-plan-reserve", "doc-plan-reserve-tax",
    "doc-plan-archive-vote", "doc-plan-governor-exec",
    "doc-plan-notes2",
)
_by_id = {e["asset_id"]: e for e in assets}
for _aid in BANDED_ASSETS:
    _tb_path = SCENES / "textblocks" / f"{_aid}.json"
    if not _tb_path.exists():
        raise SystemExit(f"banded asset {_aid}: missing {_tb_path}")
    _tb = json.loads(_tb_path.read_text())
    if _tb.get("region") != [0.0, 0.0, 1.0, 1.0] or not _tb.get("line_boxes"):
        raise SystemExit(f"banded asset {_aid}: text_block is not a "
                         "whole-page measurement with a line inventory")
    _sha = _hl.sha256((SCENES / _by_id[_aid]["src"]).read_bytes()).hexdigest()
    if _tb.get("source_sha256") not in (None, _sha):
        raise SystemExit(f"banded asset {_aid}: text_block source hash "
                         "does not match the asset file — re-measure")
    _by_id[_aid]["text_block"] = _tb
print("text_block attached for", len(BANDED_ASSETS), "banded assets")

(SCENES / "pool-src.json").write_text(
    json.dumps({"assets": assets}, indent=1))
print("pool-src.json:", len(assets), "assets")
