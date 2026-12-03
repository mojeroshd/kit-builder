#!/usr/bin/env python3
"""E13 pool-src builder — assembles scenes/pool-src.json from the two
sourcing manifests (manifest-docs.md / manifest-photos.md, every entry
written from viewing the page/image).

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
    # ---- the order itself ----
    ("doc-eo6102-p1", "doc-eo6102-p1.jpg", "document",
     "Executive Order 6102 · GPO", GOV,
     "First page of the GPO pamphlet of Executive Order No. 6102, "
     "'Forbidding the Hoarding of Gold Coin, Gold Bullion and Gold "
     "Certificates': §1 defines hoarding as the withdrawal and "
     "withholding of gold from the recognized and customary "
     "channels of trade; §2 orders every person to deliver all gold "
     "coin, bullion and certificates on or before May 1, 1933, "
     "excepting (a) gold for legitimate industrial, professional or "
     "art use, (b) $100 in gold coin or certificates and coins of "
     "recognized special value to collectors, (c)/(d) earmarked and "
     "licensed gold.",
     ("E13_001",), None),
    ("doc-eo6102-p2", "doc-eo6102-p2.jpg", "document",
     "Executive Order 6102 · GPO", GOV,
     "Second page of the pamphlet: §3 requires gold acquired after "
     "April 28, 1933 to be delivered within three days; §4 promises "
     "payment — the Federal reserve bank or member bank 'will pay "
     "therefor an equivalent amount of any other form of coin or "
     "currency coined or issued under the laws of the United "
     "States'; §§5–8 cover member-bank delivery, transport costs, "
     "hardship extensions and further regulations.",
     ("E13_024",), None),
    ("doc-eo6102-p3", "doc-eo6102-p3.jpg", "document",
     "Executive Order 6102 · GPO", GOV,
     "Last page of the pamphlet: §9 — 'Whoever willfully violates "
     "any provision of this Executive Order… may be fined not more "
     "than $10,000, or, if a natural person, may be imprisoned for "
     "not more than ten years, or both'; signed Franklin D. "
     "Roosevelt, The White House, April 5, 1933, '[No. 6102]'.",
     ("E13_004",), None),
    ("doc-postdispatch-19330405", "doc-postdispatch-19330405.jpg",
     "document",
     "St. Louis Post-Dispatch · April 5, 1933",
     "1933 US newspaper via Internet Archive microfilm "
     "collection; renewal-era copyright not documented — owner "
     "decision 2026-12-02: evidence use inside the video only, "
     "never thumbnail/promotion",
     "Front page of the St. Louis Post-Dispatch, FINAL edition, "
     "Wednesday, April 5, 1933 (Vol. 85, No. 212) — the day "
     "Executive Order 6102 was signed. Masthead 'ST. LOUIS "
     "POST-DISPATCH'; the lead headline at top-left reads "
     "'PRESIDENT FORBIDS HOLDING GOLD OR CERTIFICATES OF GOLD IN "
     "EXCESS OF $100' with the sub-headline 'DECREES FINE UP TO "
     "$10,000, OR TEN YEARS IN PRISON, OR BOTH', and the column "
     "beside it prints the full 'Text of President's Order "
     "Calling For Return of Gold to Treasury'. The rest of the "
     "page is the day's other news (the St. Louis mayoral "
     "election, the Akron airship search). Cropped from the "
     "Internet Archive microfilm scan to the printed page (the "
     "facing comic page and scanner borders excluded); the bound "
     "volume's gutter shadow touches the first letters of the "
     "leftmost lines, as in the source.",
     ("E13_005",), None),
    # ---- the statutes ----
    ("doc-eba-p1", "doc-eba-p1.jpg", "document",
     "Emergency Banking Act · 48 Stat. 1", GOV,
     "Printed page 1 of the Emergency Banking Act (48 Stat. 1): "
     "Title I §1 — Congress approves and confirms the President's "
     "actions, proclamations and orders since March 4, 1933; §2 "
     "amends §5(b) of the Trading with the Enemy Act so the "
     "President may investigate, regulate or prohibit 'the export, "
     "hoarding, melting, or earmarking of gold or silver coin or "
     "bullion or currency'. The frozen measurer merges this page's "
     "Title I block into one inventory box; the page ships "
     "unbanded (bands-plan.md).",
     ("E13_015",), None),
    ("doc-eba-p2", "doc-eba-p2.jpg", "document",
     "Emergency Banking Act · 48 Stat. 1", GOV,
     "Printed page 2 of the Emergency Banking Act: §3 amends §11(n) "
     "of the Federal Reserve Act — the Secretary of the Treasury "
     "may require delivery of gold coin, bullion or certificates to "
     "the Treasurer of the United States, paying the equivalent in "
     "other coin or currency plus transport costs; the margin "
     "heads the provision 'Hoarding, etc., deemed an offense. "
     "Penalty.'",
     ("E13_013", "E13_014"), None),
        ("doc-res-clause", "doc-res-clause.jpg", "document",
     "Joint Resolution · 48 Stat. 113", GOV,
     "Operative page of the June 5, 1933 resolution (48 Stat. 113): "
     "gold-payment provisions 'are declared to be against public "
     "policy', and every obligation 'shall be discharged upon "
     "payment, dollar for dollar, in any coin or currency which at "
     "the time of payment is legal tender for public and private "
     "debts'; foot of the page: 'Approved, June 5, 1933. 4.40 p.m.'",
     ("E13_050",), None),
    ("doc-gra-vesting", "doc-gra-vesting.jpg", "document",
     "Gold Reserve Act · 48 Stat. 337", GOV,
     "Opening page of the Gold Reserve Act (48 Stat. 337): §2(a) — "
     "on the Act's approval, title to all gold coin and gold "
     "bullion then held by the Federal Reserve Banks 'shall be "
     "vested in the United States', the Banks to deliver it to the "
     "Treasurer and receive credit in gold certificates.",
     ("E13_031",), None),
    ("doc-gra-fund", "doc-gra-fund.jpg", "document",
     "Gold Reserve Act · 48 Stat. 341", GOV,
     "Printed page 341 of the Gold Reserve Act: §7 — an increase "
     "in the value of the gold held by the United States from a "
     "reduction in the gold dollar's weight 'shall be covered into "
     "the Treasury as a miscellaneous receipt'; §10(a) establishes "
     "the stabilization fund; §10(b) — 'there is hereby "
     "appropriated, out of the receipts which are directed to be "
     "covered into the Treasury under section 7 hereof, the sum of "
     "$2,000,000,000'.",
     ("E13_058",), None),
    ("doc-thomas", "doc-thomas.jpg", "document",
     "Agricultural Adjustment Act · 48 Stat. 51", GOV,
     "Printed page 51 of the Statutes at Large: 'TITLE III — "
     "FINANCING — AND EXERCISING POWER CONFERRED BY SECTION 8 OF "
     "ARTICLE I OF THE CONSTITUTION: TO COIN MONEY AND TO REGULATE "
     "THE VALUE THEREOF'; §43 — whenever the President finds "
     "foreign commerce adversely affected by currency depreciation "
     "or that an economic emergency requires an expansion of "
     "credit, 'the President is authorized, in his discretion—' "
     "to act, including fixing the gold content of the dollar "
     "within the section's limits.",
     ("E13_032",), None),
    # ---- Campbell ----
    ("doc-campbell-caption", "doc-campbell-caption.jpg", "document",
     "Campbell v. Chase National Bank · 5 F. Supp. 156", GOV,
     "Caption block of Campbell v. Chase Nat. Bank of City of New "
     "York, United States v. Campbell, and Campbell v. Medalie, "
     "U.S. Atty. (5 F. Supp. 156): 'District Court, S. D. New "
     "York. Nov. 16, 1933.' Cropped to the caption block at pool "
     "build; the case.law scan's redaction boxes begin below it.",
     ("E13_033",), None),
    ("doc-campbell-facts", "doc-campbell-facts.jpg", "document",
     "Campbell v. Chase National Bank · 5 F. Supp. 156", GOV,
     "The opinion's own statement of facts (right column of "
     "printed p. 158): 'WOOLSEY, District Judge… On or about "
     "October 11, 1932, the complainant, Frederick Barber "
     "Campbell… having purchased thirteen bars of gold bullion… "
     "deposited them for safe-keeping with the Chase National "
     "Bank… On or about January 25, 1933, having purchased "
     "fourteen more bars…' Region crop; the column is fully "
     "legible.",
     ("E13_034",), None),
    ("doc-campbell-letter", "doc-campbell-letter.jpg", "document",
     "Campbell v. Chase National Bank · 5 F. Supp. 156", GOV,
     "Printed page 164 of the Campbell opinion, quoted in full: "
     "Campbell's September 16, 1933 letter to the Chase National "
     "Bank demanding return of his thirteen and fourteen gold "
     "bars held under safe-keeping receipts, and the bank's "
     "refusal, citing 'the Executive Orders… of April 5, 1933, "
     "April 20, 1933 and August 28, 1933'; below, the indictment "
     "narrative — the return required by the regulations under "
     "the Executive Order of August 28, 1933, on forms prescribed "
     "September 12, 1933.",
     ("E13_035",), None),
    ("doc-campbell-summary", "doc-campbell-summary.jpg", "document",
     "Campbell v. Chase National Bank · 5 F. Supp. 156", GOV,
     "Printed page 174 of the Campbell opinion: 'In section 2, "
     "the President is given the authority to require returns from "
     "hoarders… In section 3, the Secretary of the Treasury has "
     "authority to requisition gold bullion…'; and 'section 3 of "
     "the Executive Order of August 28, 1933, is the basis of the "
     "first count of the superseding indictment against the "
     "defendant Campbell'.",
     ("E13_036", "E13_037", "E13_038", "E13_039"), None),
    ("doc-campbell-holding", "doc-campbell-holding.jpg", "document",
     "Campbell v. Chase National Bank · 5 F. Supp. 156", GOV,
     "Printed page 175 of the Campbell opinion — the holding: "
     "'the power to requisition gold bullion delegated by Congress "
     "was lodged only in the Secretary of the Treasury under "
     "section 3 of title 1 of the Act of March 9, 1933, and not in "
     "the President under section 2 thereof'. The two-column "
     "reporter's page cannot ground a derived band (inventory "
     "partial; bands-plan.md); the page is presented framed with "
     "its focus on this passage.",
     ("E13_040", "E13_041"), None),
    # ---- the successor-order prosecutions ----
    ("doc-farber", "doc-farber.jpg", "document",
     "United States v. Farber · 114 F.2d 5", GOV,
     "Indictment paragraph of United States v. Farber (114 F.2d "
     "5, printed p. 6), region crop: 'An indictment against Gus "
     "Farber, a diamond and jewelry merchant of San Francisco, "
     "Cal., charged in count one thereof that on or about "
     "February 21, 1939, he willfully, unlawfully, and knowingly "
     "acquired thirteen genuine $20 gold coins of…'; the facing "
     "column completes it — 'without a license in accordance with "
     "the President's Order No. 6260'. The footnote begins "
     "'Executive Order No. 6260 was promul[gated]…'.",
     ("E13_060",), None),
    ("doc-farber-opinion", "doc-farber-opinion.jpg", "document",
     "United States v. Farber · 114 F.2d 5", GOV,
     "Printed page 7 of the Farber opinion — the legal machinery "
     "in one page: §5(b) of the Trading with the Enemy Act and "
     "its $10,000 / ten-year penalty; Executive Order 2039 (the "
     "Bank Holiday order, March 6, 1933); the March 9, 1933 "
     "amendment; 'It was under the latter that the President "
     "issued his Executive Order 6260'; the order's ban on "
     "acquiring gold coin without a license, with the collector "
     "exception for 'rare or unusual coin… recognized special "
     "value to collectors'; and §4 of the Gold Reserve Act — 'Any "
     "gold withheld, acquired, transported, melted or treated… "
     "shall be forfeited to the United States'. One small "
     "redaction bar touches only the running head.",
     ("E13_042",), None),
        ("doc-baraban", "doc-baraban.jpg", "document",
     "United States v. Baraban · 94 F.2d 17", GOV,
     "Printed page 18 of the Baraban opinion: the Baraban "
     "Refining Company's Treasury license, issued June 1, 1934, "
     "was revoked September 24, 1934; the company worked on under "
     "Minnie Sarch's borrowed license; Secret Service operatives "
     "found 'a pasteboard box containing United States and "
     "foreign gold coins. The gold was seized'; the forfeiture "
     "libel rests on §§3–4 of the Gold Reserve Act.",
     ("E13_060",), None),
    ("doc-ruffino", "doc-ruffino.jpg", "document",
     "Ruffino · Ninth Circuit, 1940", GOV,
     "Ruffino v. United States, No. 9391 (9th Cir. 1940), printed "
     "p. 697: the indictment under §5(b) as amended and the Gold "
     "Reserve Act of 1934, for acquiring and holding "
     "'approximately 78.50 troy ounces of gold bullion, estimated "
     ".840 fine'; 'sentenced to serve six months in jail and to "
     "pay a fine of $500'.",
     ("E13_060",), None),
    # ---- the Swiss firm ----
    ("doc-uebersee", "doc-uebersee.jpg", "document",
     "Uebersee v. Rosenblatt · 83 F.2d 225", GOV,
     "Uebersee Finanz-Korporation v. Rosenblatt (83 F.2d 225), "
     "right column of printed p. 226, region crop: 'The "
     "complainant is a Swiss corporation… On February 27, 1933, "
     "it acquired… gold coins of the United States of the face "
     "value of $1,250,000, and known as double eagles… delivered "
     "to the defendant Ladenburg, Thalmann & Co. for storage…'",
     ("E13_056", "E13_057"), None),
    # ---- the gold clause cases ----
    ("doc-nortz", "doc-nortz.jpg", "document",
     "Nortz v. United States · 294 U.S. 317", GOV,
     "Syllabus page of Nortz v. United States (294 U.S. 317, "
     "decided February 18, 1935): point 2 — a gold certificate "
     "'is not a warehouse receipt or a contract for a certain "
     "amount of gold as a commodity, but is currency'; point 5 — "
     "'Congress has complete authority over the currency system, "
     "including authority to provide that all gold bullion, gold "
     "coin, and gold certificates outstanding shall be taken over "
     "by the Government'; point 6 — the holder who surrendered "
     "his certificate dollar for dollar suffered no actual loss.",
     ("E13_072",), None),
    ("doc-norman-p241", "doc-norman-p241.jpg", "document",
     "Norman v. Baltimore & Ohio · 294 U.S. 240", GOV,
     "Syllabus page 241 of Norman v. Baltimore & Ohio Railroad "
     "(294 U.S. 240): point (e) — 'The ownership of gold and "
     "silver coin is subject to those limitations which public "
     "policy may require… the power to coin money includes the "
     "power to forbid mutilation, melting and exportation of gold "
     "and silver coin'; point (f) — 'Private contracts must be "
     "understood as having been made subject to the possible "
     "exercise of the rightful authority of the Government; and "
     "their impairment, resulting from such exercise, is not a "
     "taking of private property… without due process of law'.",
     ("E13_051", "E13_052"), None),
    ("doc-perry", "doc-perry.jpg", "document",
     "Perry v. United States · 294 U.S. 330", GOV,
     "Region crop of the syllabus page of Perry v. United States "
     "(294 U.S. 330, decided February 18, 1935): the caption and "
     "syllabus points 1–3 — the Joint Resolution of June 5, 1933 "
     "cannot invalidate the Government's own obligations; "
     "'Congress cannot use its power to regulate the value of "
     "money so as to invalidate the obligations which the "
     "Government has theretofore incurred'.",
     ("E13_053",), None),
    ("doc-perry-syllabus2", "doc-perry-syllabus2.jpg", "document",
     "Perry v. United States · 294 U.S. 331", GOV,
     "Syllabus page 331 of Perry v. United States: points 4–12, "
     "point 12 beginning — 'The holder of a Liberty Bond, which "
     "was issued when gold was in circulation and when the "
     "standard of value was the gold dollar of 25.8 grains, "
     "nine-tenths fine, and which promised payment in gold of "
     "that standard, claimed payment after the Government… had "
     "withdrawn all gold coin…'.",
     ("E13_055",), None),
    ("doc-perry-p332", "doc-perry-p332.jpg", "document",
     "Perry v. United States · 294 U.S. 332", GOV,
     "Syllabus page 332 of Perry v. United States: the bondholder "
     "'demanded payment in an amount exceeding the face of the "
     "bond… or $1.69 of currency for every dollar of the bond'; "
     "Held (a) — 'the Government's repudiation of the gold clause "
     "of the bond is unconstitutional [but] does not entitle the "
     "plaintiff to recover more than the loss he has actually "
     "suffered'; (b) — no authority to entertain an action for "
     "nominal damages.",
     ("E13_053",), None),
    # ---- the Federal Reserve's own record ----
    ("doc-bulletin-review", "doc-bulletin-review.jpg", "document",
     "Federal Reserve Bulletin · April 1933", GOV,
     "Federal Reserve Bulletin, April 1933, printed p. 209, "
     "'REVIEW OF THE MONTH': the return flow of currency between "
     "March 10 and April 5, 1933 — of the $1,225,000,000 that "
     "came back, '$645,000,000 consisted of gold coin and gold "
     "certificates'; the 'Beginning of the crisis' hoarding "
     "narrative below.",
     ("E13_008",), None),
    ("doc-bulletin-760", "doc-bulletin-760.jpg", "document",
     "Federal Reserve Bulletin · April 1933", GOV,
     "Federal Reserve Bulletin, April 1933, printed p. 213: left "
     "column — gold certificates in circulation rose to "
     "$760,000,000 on March 4, and 'Between March 4 and March 31, "
     "$260,000,000 of gold coin and $370,000,000 of gold "
     "certificates were returned to the Federal reserve banks and "
     "the Treasury'; right column, top — 'On March 31 the total "
     "amount of gold and gold certificates outside the Treasury "
     "and the Federal reserve banks was $760,000,000, the lowest "
     "figure since 1923'; below, the Bulletin reprints the order "
     "under the head 'Executive order forbidding hoarding of "
     "gold'.",
     ("E13_009",), None),
    ("doc-frbny-gold-moves", "doc-frbny-gold-moves.jpg", "document",
     "Federal Reserve Bank of New York · 1934", GOV,
     "Twentieth Annual Report of the Federal Reserve Bank of New "
     "York (1934), printed p. 31, 'Foreign Exchanges and Gold "
     "Movements': the President's proclamation of January 31, "
     "1934 fixing the gold dollar at 59.06 per cent of its former "
     "weight and the Treasury's $35 buying rate; and, under the "
     "Gold Reserve Act, the Reserve Banks deposited all gold coin "
     "and bullion with the Treasury for credits payable in gold "
     "certificates — 'Payment was made at the old rate of $20.67 "
     "an ounce'.",
     ("E13_046",), None),
    ("doc-frbny-goldstock", "doc-frbny-goldstock.jpg", "document",
     "Federal Reserve Bank of New York · 1934", GOV,
     "Twentieth Annual Report (1934), printed p. 35: the table of "
     "'additions to the monetary gold stock of the United States "
     "during 1934 (in millions of dollars)' — Imports 1,153.8 at "
     "the new value; 'Increment resulting from reduction in "
     "weight of gold dollar on Jan. 31, 1934: 2,805.5'; 'Total "
     "increase: 4,205.3'.",
     ("E13_048",), None),
    ("doc-frbny-statement", "doc-frbny-statement.jpg", "document",
     "Federal Reserve Bank of New York · 1934", GOV,
     "Twentieth Annual Report (1934), printed p. 41, Statement of "
     "Condition: 'Gold certificates on hand and due from U.S. "
     "Treasury' — $1,836,675,210.83 at December 31, 1934 against "
     "$266,839,000.00 at December 31, 1933.",
     ("E13_059",), None),
    ("doc-frbny-reserves", "doc-frbny-reserves.jpg", "document",
     "Federal Reserve Bank of New York · 1934", GOV,
     "Twentieth Annual Report (1934), printed p. 11: the excess-"
     "reserves discussion — including 'the profit resulting from "
     "the revaluation of the monetary gold stock at the end of "
     "January' — over the report's own chart, 'Reserve Position "
     "of New York City Member Banks, 1929–1934', with its 'BANK "
     "HOLIDAY' marker at 1933. Backdrop to the gold-stock chart "
     "beat: the Bank's own published figures.",
     ("E13_059",), None),
    ("doc-frbny-liabilities", "doc-frbny-liabilities.jpg", "document",
     "Federal Reserve Bank of New York · 1934", GOV,
     "Twentieth Annual Report (1934), printed p. 42, the "
     "liabilities side of the statement of condition: Federal "
     "Reserve notes in actual circulation $680,934,570.00 (Dec. "
     "31, 1934) against $651,086,245.00 (Dec. 31, 1933); total "
     "liabilities $2,856,414,505.53 against $2,059,627,908.18.",
     ("E13_061", "E13_062"), None),
    # ---- photographs ----
    ("photo-bank-run", "photo-bank-run.jpg", "photograph",
     "National Archives", GOV,
     "Crowds outside the Guardian Trust Company and National City "
     "Bank, Detroit, after the Clearing House limited withdrawals "
     "to 5 per cent — February 28, 1933 (the Archives' own "
     "caption). The file is 587×477: PhotoCard use only.",
     ("E13_007",), "face_none"),
    ("photo-fdr-fireside", "photo-fdr-fireside.jpg", "photograph",
     "National Archives", GOV,
     "Franklin D. Roosevelt at his desk before two network "
     "microphones — the first fireside chat, March 12, 1933.",
     ("E13_010",), ("photo-fdr-fireside.jpg", 0)),
    ("photo-fdr-morgenthau", "photo-fdr-morgenthau.jpg", "photograph",
     "National Archives", GOV,
     "Franklin D. Roosevelt and Henry Morgenthau Jr. in an open "
     "car before a crowd; the print is inscribed 'For him from "
     "one of two of a kind, Franklin D. Roosevelt' and dated "
     "February 9, 1934 in the DPLA record. The enumerator finds "
     "twelve faces — the two principals in the foreground (both "
     "boxes in face-measurements.json) and the crowd behind the "
     "car; the recorded box is the largest foreground face.",
     ("E13_045",), ("photo-fdr-morgenthau.jpg", 0)),
    ("photo-gold-escort", "photo-gold-escort.jpg", "photograph",
     "US Postal Service", GOV,
     "U.S. Mail trucks carrying gold crossing a cobblestone "
     "intersection under motorcycle escort, 1941 (Postal Service "
     "photograph of the protected gold shipments to the Bullion "
     "Depository).",
     ("E13_019", "E13_020", "E13_021"), "face_none"),
    ("photo-gold-unload", "photo-gold-unload.jpg", "photograph",
     "US Postal Service", GOV,
     "Night, 1941: two men pull a hand truck loaded with 'U.S. "
     "MAIL' bullion boxes out of mail truck 7021 while a "
     "uniformed guard stands by (Postal Service photograph).",
     ("E13_025", "E13_026", "E13_027"), ("photo-gold-unload.jpg", 0)),
    ("photo-gold-train", "photo-gold-train.jpg", "photograph",
     "US Postal Service", GOV,
     "Army trucks backed to a railway mail car at Fort Knox, "
     "Kentucky, soldiers standing by — gold being transferred "
     "from train to trucks for the United States Bullion "
     "Depository, 1941 (Postal Service photograph).",
     ("E13_030",), "face_none"),
    ("photo-assay-truck", "photo-assay-truck.jpg", "photograph",
     "US Postal Service", GOV,
     "A U.S. Mail truck leaving the New York Assay Office with "
     "gold, a police officer walking alongside and a motorcycle "
     "officer behind, 1941 (Postal Service photograph).",
     ("E13_060",), "face_none"),
    ("photo-assay-storage", "photo-assay-storage.jpg", "photograph",
     "US Postal Service", GOV,
     "Hundreds of 'U.S. MAIL' bullion boxes stacked on skids at "
     "the New York Assay Office, 1941 (Postal Service "
     "photograph).",
     ("E13_065",), None),
    ("photo-fort-knox", "photo-fort-knox.jpg", "photograph",
     "Library of Congress", GOV,
     "The United States Bullion Depository from outside its "
     "gated entrance, 1939 (Library of Congress, cph.3c34603, no "
     "known restrictions; the negative's film border is cropped "
     "out).",
     ("E13_064",), None),
    ("photo-supreme-court", "photo-supreme-court.jpg", "photograph",
     "Harris & Ewing · Library of Congress", GOV,
     "A crowd queueing inside the Supreme Court's marble hall, "
     "October 5, 1936 (Harris & Ewing, Library of Congress).",
     ("E13_074", "E13_075"), "face_none"),
    # ---- coins and certificates (NNC) ----
    ("photo-indian-eagle", "photo-indian-eagle.jpg", "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of a 1907 Indian Head eagle ($10 gold): Liberty in "
     "a feathered headdress, thirteen stars, 1907 (National "
     "Numismatic Collection photograph). The enumerator resolves "
     "no face on the profile relief — face_none record.",
     ("E13_002",), "face_none"),
    ("photo-indian-eagle-rev", "photo-indian-eagle-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the 1907 Indian Head eagle: a standing eagle on "
     "arrows and an olive branch, 'UNITED STATES OF AMERICA / "
     "TEN DOLLARS' (National Numismatic Collection photograph).",
     ("E13_063",), None),
    ("photo-gold-cert-20", "photo-gold-cert-20.jpg", "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of a $20 gold certificate, Series 1922: Washington "
     "portrait, gold seal, 'TWENTY DOLLARS IN GOLD COIN PAYABLE "
     "TO THE BEARER ON DEMAND' (National Numismatic Collection "
     "photograph). The recorded face is the engraved portrait.",
     ("E13_003",), ("photo-gold-cert-20.jpg", 0)),
    ("photo-gold-cert-20-rev", "photo-gold-cert-20-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the $20 gold certificate, Series 1922: the "
     "orange reverse — 'TWENTY DOLLARS' over the shield of the "
     "Great Seal (National Numismatic Collection photograph).",
     ("E13_016",), None),
    ("photo-double-eagle-1907", "photo-double-eagle-1907.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of a 1907 high-relief Saint-Gaudens double eagle: "
     "Liberty striding with torch and olive branch, the Capitol "
     "at lower left, the Roman-numeral date MCMVII (National "
     "Numismatic Collection photograph). The recorded face is "
     "the relief's head.",
     ("E13_022", "E13_023"), ("photo-double-eagle-1907.jpg", 0)),
    ("photo-double-eagle-1907-rev", "photo-double-eagle-1907-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the 1907 high-relief double eagle: an eagle in "
     "flight over the rising sun (National Numismatic Collection "
     "photograph).",
     ("E13_069",), None),
    ("photo-double-eagle-1908", "photo-double-eagle-1908.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of a 1908-D Saint-Gaudens double eagle (no motto): "
     "Liberty striding with torch and olive branch (National "
     "Numismatic Collection photograph). The recorded face is "
     "the relief's head (the enumerator's second detection; its "
     "first is an artefact on the reverse-side rim lettering of "
     "the combined scan, adjudicated at pool build).",
     ("E13_047",), ("photo-double-eagle-1908.jpg", 1)),
    ("photo-double-eagle-1908-rev", "photo-double-eagle-1908-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the 1908-D double eagle: an eagle in flight "
     "over the rising sun, 'IN GOD WE TRUST' in the rays "
     "(National Numismatic Collection photograph).",
     ("E13_005", "E13_006"), None),
    ("photo-double-eagle-1933", "photo-double-eagle-1933.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of the 1933 Saint-Gaudens double eagle: Liberty "
     "striding with torch and olive branch, Capitol at lower "
     "left, 48 stars (National Numismatic Collection "
     "photograph).",
     ("E13_067", "E13_068"), None),
    ("photo-double-eagle-1933-rev", "photo-double-eagle-1933-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the 1933 double eagle: an eagle in flight over "
     "the sun, 'UNITED STATES OF AMERICA / TWENTY DOLLARS' "
     "(National Numismatic Collection photograph).",
     ("E13_054",), None),
    ("photo-gold-cert-10000", "photo-gold-cert-10000.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Obverse of a $10,000 gold certificate, Series 1934: Salmon "
     "P. Chase portrait; 'TEN THOUSAND DOLLARS IN GOLD PAYABLE TO "
     "BEARER ON DEMAND AS AUTHORIZED BY LAW'; signatures of "
     "W. A. Julian, Treasurer, and Henry Morgenthau Jr., "
     "Secretary of the Treasury (National Numismatic Collection "
     "photograph). Private ownership of this series was itself "
     "unlawful. The recorded face is the engraved portrait.",
     ("E13_066",), ("photo-gold-cert-10000.jpg", 0)),
    ("photo-gold-cert-10000-rev", "photo-gold-cert-10000-rev.jpg",
     "photograph",
     "Smithsonian National Numismatic Collection", GOV,
     "Reverse of the $10,000 gold certificate, Series 1934: the "
     "orange reverse with '10,000' counters and the obligation "
     "text (National Numismatic Collection photograph).",
     ("E13_070", "E13_071"), None),
    # ---- map ----
    ("map-fed-sun", "map-fed-sun.jpg", "map",
     "The Sun · April 3, 1914", GOV,
     "'NEW U.S. BANK SYSTEM ANNOUNCED — Map Showing the Federal "
     "Reserve Districts and Cities', The Sun (New York), April 3, "
     "1914, via Chronicling America: the twelve districts "
     "numbered, reserve-bank cities dotted, bold line art. A "
     "different map from all three used in E12.",
     ("E13_028", "E13_029"), None),

    # ---- added at the validator fix round (statement caps) ----
    ("doc-res-preamble", "doc-res-preamble.jpg", "document",
     "Joint Resolution of June 5, 1933 · 48 Stat. 112", GOV,
     "First page of the joint resolution of June 5, 1933 "
     "(48 Stat. 112): the preamble recitals rehearsing the "
     "banking emergency and the gold clauses in public and "
     "private contracts, ahead of the operative clause at "
     "48 Stat. 113.",
     ("E13_011", "E13_012"), None),
    ("doc-eo6073", "doc-eo6073.jpg", "document",
     "Executive Order 6073 · March 10, 1933", GOV,
     "First page of Executive Order No. 6073, March 10, 1933, "
     "as printed in the appendix to the respondent's brief in "
     "Norman v. Baltimore & Ohio R. Co. (294 U.S. 240): issued "
     "under Section 5(b) as amended by the Act of March 9, 1933; "
     "the Secretary of the Treasury is empowered to license "
     "member banks to resume their usual banking functions, "
     "applications filed through the Federal Reserve Banks.",
     ("E13_017", "E13_018"), None),
    ("doc-norman", "doc-norman.jpg", "document",
     "Norman v. Baltimore & Ohio R. Co. · 294 U.S. 240", GOV,
     "Syllabus page 240 of Norman v. Baltimore & Ohio Railroad "
     "Co., 294 U.S. 240 (decided February 18, 1935): the Gold "
     "Clause Cases caption (with United States v. Bankers Trust "
     "Co.); syllabus points 1-3 — a gold-clause bond is a "
     "contract for payment in money, not in gold coin as a "
     "commodity, and the Joint Resolution of June 5, 1933 is to "
     "be considered 'in its legislative setting, with other "
     "measures in pari materia'; the footnote names Nortz "
     "(p. 317) and Perry (p. 330).",
     ("E13_043", "E13_044"), None),
    ("doc-frbny-imports", "doc-frbny-imports.jpg", "document",
     "Federal Reserve Bank of New York · Annual Report 1934", GOV,
     "Federal Reserve Bank of New York, Twentieth Annual Report "
     "(1934), printed page 8: the substantial increase in the "
     "price of gold stimulating the mining of new gold (new gold "
     "produced in the United States during 1934 about "
     "$108,000,000; scrap gold purchased by assay offices and "
     "mints close to $100,000,000), above the report's Silver "
     "Purchases section.",
     ("E13_054",), None),
    ("photo-fort-knox-vault", "photo-fort-knox-vault.jpg",
     "photograph",
     "Kevyn Jacobs (public domain)", GOV,
     "The United States Bullion Depository at Fort Knox from "
     "outside, photograph dated January 6, 1998, released into "
     "the public domain by the photographer. A modern view, "
     "used as the building's present-day portrait, never as "
     "period evidence.",
     ("E13_073",), "face_none"),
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
                           "crowd/distant figures or relief "
                           "artefacts, adjudicated at pool build)"),
            "checked_on": "2026-12-02",
            "identity_audit_ref": aid}
    assets.append(e)

# Highlight bands: the assets whose DocPage shots carry a derived
# band (spec.py PASSAGES) must carry the measurer's whole-page
# text_block in the pool — the validator grounds props.passage in
# its line inventory and re-derives the band from it (v2.11,
# Class I). Measurements: scenes/textblocks/<asset_id>.json
# (frozen measure_text_block.py, whole page).
import hashlib as _hl
BANDED_ASSETS = ("doc-eo6102-p1", "doc-eo6102-p2", "doc-eo6102-p3")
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
