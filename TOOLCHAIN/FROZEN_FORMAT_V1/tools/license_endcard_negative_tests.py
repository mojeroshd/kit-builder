#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 5 — license allowlist + titled
card: planted-defect proofs (standing rule: every
successful attack becomes a standing test).

(a) D4 LICENSE ALLOWLIST. D4 (PD, CC0, CC BY, CC BY-SA)
was an attestation: the pool recorded a license string
per asset and nothing compared it to the allowlist, so a
non-commercial 'CC BY-NC' asset passed every gate. The
validator now checks EVERY pool asset
(check_license_allowlist). Proofs: CC BY-NC -> FAIL in
any era (a recorded disallowed license is a positive
defect); a missing license -> FAIL from episode 14 on
(the completeness era — E14's pool is 74/74) and NOT
retro-failed for sealed earlier episodes (E8's pool
carries licenses on 4 of 61 assets); PD / CC0 /
CC BY 2.0 / CC BY-SA 4.0 / the generated in-house
special case -> PASS; E12's real pool (Public domain
x76, CC BY 2.0 x1) -> PASS.

(b) TITLED CARD. The EndCard gate recorded an untitled
card as NO_CARD — a pass shape — so a real episode could
ship a closing card the gate never judged. In a shotlist
declaring its episode identity, an EndCard shot with an
empty title now FAILs the preflight layer; lab/fixture
shotlists keep NO_CARD. Proofs both ways, plus the real
catalogue's correct card still PASSes in an episode
shotlist.

Usage: python3 tools/license_endcard_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import validate_shotlist as vs  # noqa: E402
import still_preflight as sp  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


class V:
    def __init__(self):
        self.items = []
        self.incomplete = []

    def add(self, msg, **_kw):
        self.items.append(msg)

    def add_incomplete(self, msg, **_kw):
        self.incomplete.append(msg)


def pool_with(lic, aid="A1", file="a.jpg"):
    return {"assets": {aid: {"file": file, "license": lic}}}


# --- (a) license allowlist -----------------------------------
v = V()
vs.check_license_allowlist(v, pool_with("CC BY-NC 4.0"))
expect("planted 'CC BY-NC 4.0' asset FAILs",
       len(v.items) == 1 and "item 5" in v.items[0],
       "; ".join(v.items))

v = V()
gap_pool = {"assets": {
    "A1": {"file": "a.jpg", "license": "Public domain"},
    "A2": {"file": "b.jpg"}}}
vs.check_license_allowlist(v, gap_pool,
                           {"episode": "e14-panic-1893"})
expect("a missing license FAILs from episode 14 on "
       "(the completeness era)",
       len(v.items) == 1 and "A2" in v.items[0],
       "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, gap_pool,
                           {"episode": "e8-panic-1792"})
expect("the same gap in a sealed earlier episode is "
       "not retro-failed (era discipline)",
       not v.items, "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, pool_with("CC BY-NC 4.0"),
                           {"episode": "e8-panic-1792"})
expect("a recorded 'CC BY-NC' FAILs in any era",
       len(v.items) == 1, "; ".join(v.items))

v = V()
vs.check_license_allowlist(v, pool_with(None))
expect("a fixture pool with no episode identity and no "
       "license is outside the completeness half",
       not v.items, "; ".join(v.items))

v = V()
good = {"assets": {
    "A1": {"license": "Public domain"},
    "A2": {"license": "CC0"},
    "A3": {"license": "CC BY 2.0"},
    "A4": {"license": "CC BY-SA 4.0"},
    "A5": {"license": "generated in-house"}}}
vs.check_license_allowlist(v, good)
expect("PD / CC0 / CC BY 2.0 / CC BY-SA 4.0 / in-house "
       "all PASS", not v.items, "; ".join(v.items))

e12_pool = json.loads(
    (ROOT / "docs/ledger/task/e12-jekyll-island/pool.json")
    .read_text())
v = V()
vs.check_license_allowlist(v, e12_pool)
expect("E12's real pool PASSes the allowlist",
       not v.items, "; ".join(v.items[:3]))

e8_pool = json.loads(
    (ROOT / "docs/ledger/task/e8-panic-1792/pool.json")
    .read_text())
e8_shotlist = json.loads(
    (ROOT / "docs/ledger/task/e8-panic-1792/shotlist.json")
    .read_text())
v = V()
vs.check_license_allowlist(v, e8_pool, e8_shotlist)
expect("E8's sealed pool (licenses on 4 of 61 assets) "
       "is not retro-failed by the completeness era",
       not v.items, "; ".join(v.items[:3]))

# --- (b) titled card -----------------------------------------
CAT = ROOT / "docs" / "series-catalogue.json"


def endcard_shot(title):
    return {"shot_id": "S99", "template": "EndCard",
            "props": {"card": {"title": title}}}


layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [endcard_shot("")]}, CAT)
expect("real episode + untitled EndCard -> layer FAIL",
       layer["status"] == "FAIL"
       and "item 5" in (layer.get("reason") or ""),
       layer.get("reason") or "")

layer = sp.run_endcard_layer(
    {"shots": [endcard_shot("")]}, CAT)
expect("fixture shotlist (no episode field) + untitled "
       "card -> NO_CARD, not a failure",
       layer["state"] == "NO_CARD"
       and layer["status"] == "PASS", layer["state"])

layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [endcard_shot("THE BANK HOLIDAY")]}, CAT)
expect("real episode + the queue head's title -> PASS",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS",
       json.dumps(layer["cards"]))

# --- round 5: the promised title itself ---------------
# Prongs (a)/(b2) police names the catalogue KNOWS; a
# marker-carried promise naming an INVENTED title
# matched nothing and passed. The extracted title must
# BE the effective queue head.
def card_shot(template, card):
    return {"shot_id": "S98", "template": template,
            "props": {"card": card}}


layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("EndCard", {
         "kicker": "NEXT", "title": "THE BANK HOLIDAY",
         "subline": "Next: THE GLASS STEAGALL ACT"})]},
    CAT)
expect("round 5: an invented title promised in the "
       "subline FAILs NOT_NEXT_IN_QUEUE (matched_field "
       "subline)",
       layer["status"] == "FAIL"
       and "NOT_NEXT_IN_QUEUE"
       in layer["cards"][0]["violations"]
       and layer["cards"][0].get("matched_field")
       == "subline", json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE TREASURY BUILDING",
         "subline": "Next: THE GLASS STEAGALL ACT"})]},
    CAT)
expect("round 5: the same promise on a non-NEXT "
       "PhotoCard FAILs too",
       layer["status"] == "FAIL"
       and "NOT_NEXT_IN_QUEUE"
       in layer["cards"][0]["violations"],
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("EndCard", {
         "kicker": "NEXT: THE GLASS STEAGALL ACT",
         "title": "THE BANK HOLIDAY"})]}, CAT)
expect("round 5: an invented title promised in the "
       "kicker FAILs",
       layer["status"] == "FAIL"
       and "NOT_NEXT_IN_QUEUE"
       in layer["cards"][0]["violations"],
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("EndCard", {
         "kicker": "NEXT", "title": "THE BANK HOLIDAY",
         "subline": "Next: THE BANK HOLIDAY"})]}, CAT)
expect("round 5 control: the head promised in the "
       "subline PASSes",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS",
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("EndCard", {
         "kicker": "NEXT", "title": "THE BANK HOLIDAY",
         "subline": "Next morning, the chain held."})]},
    CAT)
expect("round 5 control: prose after a marker word "
       "(no extracted title) keeps its PASS",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS",
       json.dumps(layer["cards"]))

# --- round 7: the closing surface ---------------------
# (b3) triggers on the marker machinery's extraction,
# so the same invented title BARE on a non-NEXT card
# extracted nothing and passed — but only in the
# CLOSING position is a bare title a promise. The
# last card surface is a promise surface whatever
# template stands there (prong (b4)); a bare title
# mid-episode is content and keeps its PASS.
layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE GLASS STEAGALL ACT"})]},
    CAT)
expect("round 7: a BARE invented title on a PhotoCard "
       "in the CLOSING position FAILs "
       "NOT_NEXT_IN_QUEUE (matched_field title)",
       layer["status"] == "FAIL"
       and "NOT_NEXT_IN_QUEUE"
       in layer["cards"][0]["violations"]
       and layer["cards"][0].get("matched_field")
       == "title"
       and layer["cards"][0].get("is_closing") is True,
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE TREASURY BUILDING"}),
        card_shot("PhotoCard", {
            "title": "THE GLASS STEAGALL ACT"})]},
    CAT)
expect("round 7: the bare invented title FAILs in "
       "the closing position even after a plain card",
       layer["status"] == "FAIL"
       and layer["cards"][0]["state"] == "PASS"
       and "NOT_NEXT_IN_QUEUE"
       in layer["cards"][1]["violations"],
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE GLASS STEAGALL ACT"}),
        {"shot_id": "S99", "template": "EndCard",
         "props": {"card": {"kicker": "NEXT",
                            "title": "THE BANK HOLIDAY"}}}]},
    CAT)
expect("round 7 control: the same bare title "
       "MID-EPISODE keeps its PASS (content, not a "
       "closing promise)",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS"
       and layer["cards"][0].get("is_closing") is False,
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE BANK HOLIDAY"})]},
    CAT)
expect("round 7 control: the head's own title bare "
       "on a closing PhotoCard PASSes (it IS the "
       "promise)",
       layer["status"] == "PASS"
       and layer["cards"][0]["state"] == "PASS",
       json.dumps(layer["cards"]))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "THE 1929 CRASH"})]},
    CAT)
expect("round 7 control: a bare PUBLISHED title in "
       "the closing position FAILs on prong (a) "
       "alone — (b4) does not double-report it",
       layer["status"] == "FAIL"
       and layer["cards"][0]["violations"]
       == ["ALREADY_PUBLISHED"],
       json.dumps(layer["cards"]))

# --- round 7, item 4: the woven reorder ---------------
# The round-4 reorder kept the base's leading
# article ("The Crime of 1873" -> "1873 THE CRIME"),
# a phrase nobody writes; the natural woven form
# drops the stopwords ("1873 CRIME") and the
# alias-free E5 escaped prong (a) under it (E9's
# "1971 CLOSING GOLD WINDOW" likewise). The woven
# form now joins every name's derived forms.
layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [card_shot("PhotoCard", {
         "title": "1873 CRIME"})]},
    CAT)
expect("round 7 item 4: '1873 CRIME' on a non-NEXT "
       "PhotoCard FAILs ALREADY_PUBLISHED, matched to "
       "E5",
       layer["status"] == "FAIL"
       and "ALREADY_PUBLISHED"
       in layer["cards"][0]["violations"]
       and layer["cards"][0].get("matched_published")
       == 5,
       json.dumps(layer["cards"]))

import endcard_check as _ec7
import re as _re7
_real_cat = _ec7.load_catalogue(CAT)
_woven_bad = []
for _entry, _names in _ec7._published_names(_real_cat):
    for _n in _names:
        if not _n:
            continue
        _m = _re7.match(r"^(?P<base>.+?)[,\s]+"
                        r"(?:OF\s+)?(?P<year>\d{4})$",
                        str(_n).rstrip(), _re7.IGNORECASE)
        if not _m:
            continue
        _base = _m.group("base")
        if _base.upper().endswith(" OF"):
            _base = _base[:-3].rstrip()
        _woven = _ec7.normalise(
            f"{_m.group('year')} " + " ".join(
                w for w in _base.split()
                if _ec7.normalise(w)
                not in _ec7._WOVEN_STOPWORDS))
        _lay = sp.run_endcard_layer(
            {"episode": "e15-bank-holiday",
             "shots": [card_shot("PhotoCard",
                                 {"title": _woven})]},
            CAT)
        _card = _lay["cards"][0] if _lay["cards"] else {}
        if not (_card.get("state") == "FAIL"
                and _card.get("matched_published")
                == _entry.get("n")):
            _woven_bad.append(
                (_entry.get("n"), _n, _woven,
                 _card.get("matched_published")))
expect("round 7 item 4: EVERY published name's woven "
       "form (year front, stopwords dropped) is "
       "matched to its own episode over the whole "
       "real catalogue",
       not _woven_bad, repr(_woven_bad))

layer = sp.run_endcard_layer(
    {"episode": "e15-bank-holiday",
     "shots": [{"shot_id": "S99", "template": "EndCard",
                "props": {"card": {
                    "kicker": "NEXT",
                    "title": "THE BANK HOLIDAY",
                    "subline": "In 1873, the mint "
                               "stopped."}}}]},
    CAT)
expect("round 7 item 4 control: a bare year in prose "
       "is not a woven form — the correct NEXT card "
       "keeps its PASS",
       layer["status"] == "PASS",
       json.dumps(layer["cards"]))

# ============================================================
# ROUND 3 — licence exact matching (fix 3 + P3), episode
# identity (fix 4 + P5), loose NEXT promises (P4).
# ============================================================

# --- fix 3/P3: garbage fails, real statements pass -------
for attack in ("CC BY THIS IS NOT A LICENSE",
               "Public domain claim, unverified",
               "CC BY 4.0 NoDerivatives",
               "CC BY 4.0 — all commercial reuse prohibited"):
    v = V()
    vs.check_license_allowlist(v, pool_with(attack),
                               {"episode": "e14-panic-1893"})
    expect(f"licence attack {attack!r} FAILs",
           len(v.items) == 1, "; ".join(v.items))

# Every licence string in every pool in the repo resolves
# to an allowed family (the two directions of P3).
import glob  # noqa: E402

seen_licences = set()
for pool_path in glob.glob(
        str(ROOT / "docs/ledger/task/*/pool.json")) + \
        glob.glob(str(HERE / "**/pool*.json"),
                  recursive=True):
    try:
        pool_doc = json.loads(
            Path(pool_path).read_text())
    except (OSError, ValueError):
        continue
    for asset in (pool_doc.get("assets") or {}).values():
        if isinstance(asset, dict) and asset.get("license"):
            seen_licences.add(asset["license"])
unresolved = [lic for lic in sorted(seen_licences)
              if vs._license_family(lic) is None]
expect("every licence string in every repo pool "
       "resolves to an allowed family",
       not unresolved, "; ".join(unresolved))

# E14's real licence strings (its pool lives on the
# episode branch; embedded verbatim from it) — the
# pre-fix allowlist REFUSED six of these assets.
E14_LICENCES = [
    "Public domain",
    "Public domain (Library of Congress)",
    "Public domain (Detroit Publishing Co., Library of "
    "Congress)",
    "Public domain (U.S. Government Printing Office, "
    "1893)",
    "No known restrictions (Library of Congress)",
    "No restrictions (Flickr Commons, Deseronto "
    "Archives, via Wikimedia Commons)",
    "CC0 (photograph by Daderot, Wikimedia Commons; "
    "coin held by the National Museum of American "
    "History)",
    "CC BY-SA 4.0 (Portable Antiquities Scheme, via "
    "Wikimedia Commons)",
    "Syndicate book scan (Morgan Library ARC 108), as "
    "carried in Episode 11's pool",
]
for lic in E14_LICENCES:
    v = V()
    vs.check_license_allowlist(v, pool_with(lic),
                               {"episode": "e14-panic-1893"})
    expect(f"E14 real licence PASSes: {lic[:44]!r}",
           not v.items, "; ".join(v.items))

# --- verification round (2026-12-05), item 1: the
# version token is pinned to the versions that exist.
# The round-3 grammar's any-number token admitted
# invented versions as their families.
for attack in ("CC BY 9.9", "CC0 9.9", "CC BY-SA 9.9",
               "CC BY 999999"):
    v = V()
    vs.check_license_allowlist(v, pool_with(attack),
                               {"episode": "e14-panic-1893"})
    expect(f"item 1: invented version {attack!r} FAILs",
           len(v.items) == 1, "; ".join(v.items))

for good_lic in ("CC BY 1.0", "CC BY 2.5", "CC BY 3.0",
                 "CC BY-SA 2.0", "CC BY-SA 2.5",
                 "CC0 1.0"):
    v = V()
    vs.check_license_allowlist(v, pool_with(good_lic),
                               {"episode": "e14-panic-1893"})
    expect(f"item 1 control: real version {good_lic!r} "
           f"PASSes", not v.items, "; ".join(v.items))

# --- verification round 2 (2026-12-05), item 1
# extended: the trailing parenthetical may carry only
# provenance. A parenthetical carrying a rights or
# uncertainty statement changes the licence's meaning
# and refuses; E13's owner-decision newspaper string
# passes EXACTLY as written, under its own enumerated
# family; and the remaining real E14 strings (embedded
# verbatim from the episode branch pool) pass.
for attack in ("CC BY 4.0 (NonCommercial)",
               "CC BY 4.0 (non-commercial use)",
               "Public domain (probably)",
               "CC0 (pending confirmation)",
               "CC BY-SA 4.0 (NC)",
               "Public domain (rights unverified)"):
    v = V()
    vs.check_license_allowlist(v, pool_with(attack),
                               {"episode": "e14-panic-1893"})
    expect(f"item 1x: parenthetical attack {attack!r} "
           f"FAILs", len(v.items) == 1,
           "; ".join(v.items))

E13_NEWSPAPER_LICENCE = (
    "1933 US newspaper via Internet Archive microfilm "
    "collection; renewal-era copyright not documented "
    "— owner decision 2026-12-02: evidence use inside "
    "the video only, never thumbnail/promotion")
v = V()
vs.check_license_allowlist(
    v, pool_with(E13_NEWSPAPER_LICENCE,
                 aid="doc-postdispatch-19330405",
                 file="doc-postdispatch-19330405.jpg"),
    {"episode": "e13-eo-6102"})
expect("item 1x: E13's owner-decision newspaper "
       "licence PASSes on its keyed asset",
       not v.items, "; ".join(v.items))
v = V()
vs.check_license_allowlist(
    v, pool_with(E13_NEWSPAPER_LICENCE),
    {"episode": "e13-eo-6102"})
expect("item 1x: the E13 string on any other asset "
       "refuses (exception keyed, seventh verdict D)",
       len(v.items) == 1, "; ".join(v.items))
expect("item 1x: the E13 string resolves to its own "
       "enumerated family, not a loosened grammar",
       vs._license_family(E13_NEWSPAPER_LICENCE)
       == "owner-decision evidence use (enumerated)")

for lic in (
        "Public domain (Detroit Photographic Co., "
        "Library of Congress)",
        "Public domain (DPLA, via Wikimedia Commons)",
        "Public domain (Library of Congress, Geography "
        "& Map Division)",
        "Public domain (Library of Congress, Prints & "
        "Photographs Division)",
        "Public domain (National Numismatic Collection, "
        "Smithsonian Institution)",
        "Public domain (U.S. Government Printing "
        "Office, 1895)",
        "Public domain (Wikimedia Commons)"):
    v = V()
    vs.check_license_allowlist(v, pool_with(lic),
                               {"episode": "e14-panic-1893"})
    expect(f"item 1x control: real E14 licence PASSes: "
           f"{lic[:44]!r}", not v.items,
           "; ".join(v.items))

# --- fix 4 + P5: episode identity fail-closed -------------
def shots_of(prefix, n=3):
    return [{"shot_id": f"{prefix}_{i:02d}"}
            for i in range(1, n + 1)]


v = V()
n = vs._episode_number_checked(
    v, {"episode": "e14panic-1893", "shots": shots_of("E14")})
expect("P5: 'e14panic-1893' (missing hyphen) still "
       "engages episode 14 via the shot ids, INCOMPLETE",
       n == 14 and len(v.incomplete) == 1 and not v.items,
       f"n={n} inc={v.incomplete} items={v.items}")

v = V()
n = vs._episode_number_checked(
    v, {"shots": shots_of("E15")})
expect("P5: episode field deleted + E15 ids -> "
       "engages 15, INCOMPLETE",
       n == 15 and len(v.incomplete) == 1 and not v.items,
       f"n={n} inc={v.incomplete} items={v.items}")

v = V()
n = vs._episode_number_checked(
    v, {"episode": "e13-eo-6102", "shots": shots_of("E14")})
expect("fix 4: declared e13 with E14 ids -> hard "
       "violation, engages 14",
       n == 14 and len(v.items) == 1,
       f"n={n} items={v.items}")

v = V()
n = vs._episode_number_checked(
    v, {"episode": "e14-panic-1893",
        "shots": shots_of("E14")})
expect("fix 4 control: consistent identity engages "
       "silently", n == 14 and not v.items
       and not v.incomplete, f"n={n}")

v = V()
n = vs._episode_number_checked(
    v, {"shots": [{"shot_id": "T-ALC"},
                  {"shot_id": "grid-01"}]})
expect("fix 4 control: episode-less fixture ids stay "
       "disengaged", n is None and not v.items
       and not v.incomplete, f"n={n}")

# --- P4: a loose NEXT promise is judged -------------------
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [{"shot_id": "E14_76",
                "template": "KineticStatement",
                "props": {"statement": {
                    "text": "NEXT\nTHE PANIC OF 1907",
                    "groups": [], "words": []}}}]}, CAT)
expect("P4: NEXT promise in a statement text FAILs "
       "with ALREADY_PUBLISHED (1907 is published)",
       layer["status"] == "FAIL"
       and any("ALREADY_PUBLISHED" in c.get("violations",
                                            [])
               for c in layer["cards"]),
       json.dumps(layer)[:400])

layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [{"shot_id": "E14_76",
                "template": "KineticStatement",
                "props": {"statement": {
                    "text": "Next morning, the chain "
                            "tightened again.",
                    "groups": [], "words": []}}}]}, CAT)
expect("P4 control: prose 'Next morning…' is not a "
       "promise (no card is found)",
       layer["state"] == "NO_CARD", layer["state"])

# --- Round 6 (re-attack A on ad282c6, 2026-12-05):
# invisibles, marker variants, the comma tease, split
# names, the alias-less topic. All through the real
# adapter against the real catalogue.
def _stmt(text, sid="R6S"):
    return {"shot_id": sid, "template": "KineticStatement",
            "props": {"statement": {"text": text,
                                    "groups": [],
                                    "words": []}}}


def _caption(text, sid="R6C"):
    return {"shot_id": sid, "template": "DocPage",
            "props": {"caption": text}}


def _ec(title, subline=None, sid="R6EC"):
    card = {"title": title}
    if subline is not None:
        card["subline"] = subline
    return {"shot_id": sid, "template": "EndCard",
            "props": {"card": card}}


def _fails_with(shot, code, episode="e14-panic-1893"):
    layer = sp.run_endcard_layer(
        {"episode": episode, "shots": [shot]}, CAT)
    return (layer["status"] == "FAIL"
            and any(code in c.get("violations", [])
                    for c in layer["cards"])), layer


ok, layer = _fails_with(_caption("N\u00adEXT: THE BLACK "
                                 "FRIDAY"),
                        "NOT_NEXT_IN_QUEUE")
expect("R6-E1: a soft hyphen inside the marker no "
       "longer hides it (fold strips invisibles)",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_caption("NEXT\u200b: THE BLACK "
                                 "FRIDAY"),
                        "NOT_NEXT_IN_QUEUE")
expect("R6-E2: a zero-width space inside the marker "
       "no longer hides it", ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_caption("\u039dEXT: THE PANIC "
                                 "OF 1907"),
                        "ALREADY_PUBLISHED")
expect("R6-E3: a Greek Nu in the marker is folded — "
       "marker detection reads the folded text",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _ec("THE BANK HOLIDAY",
        "Then the Panic of 190\u200b7 again."),
    "ALREADY_PUBLISHED")
expect("R6-E4: a zero-width space inside a promised "
       "name no longer splits it", ok,
       json.dumps(layer)[:300])
ok, layer = _fails_with(
    _ec("THE BANK HOLIDAY",
        "Then the Pa\u00adnic of 1907 again."),
    "ALREADY_PUBLISHED")
expect("R6-E5: a soft hyphen inside a promised name "
       "no longer splits it", ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_stmt("Coming soon: The Panic "
                              "of 1907"),
                        "ALREADY_PUBLISHED")
expect("R6-E6: 'Coming soon:' is a promise marker",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_stmt("Next up: the Panic of "
                              "1907"),
                        "ALREADY_PUBLISHED")
expect("R6-E7: 'Next up:' is a promise marker",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_caption("Next \u203a the Panic "
                                 "of 1907"),
                        "ALREADY_PUBLISHED")
expect("R6-E8: '›' is a separator character",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_stmt("Next time, the Panic of "
                              "1907."),
                        "ALREADY_PUBLISHED")
expect("R6-E9: the comma-joined tease naming a "
       "published episode is extracted and judged "
       "(weak separator + a known name)",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(_stmt("Next time, the Black "
                              "Friday."),
                        "NOT_NEXT_IN_QUEUE")
expect("R6-E10: the comma-joined tease naming a "
       "queued-beyond-head episode FAILs",
       ok, json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_stmt("Next time, the auditors arrived."),
               _ec("THE BANK HOLIDAY")]}, CAT)
expect("R6-E11 control: 'Next time,' + prose naming "
       "nothing extracts no card — the correct card "
       "PASSes",
       layer["status"] == "PASS"
       and len(layer["cards"]) == 1,
       json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [{"shot_id": "R6PC", "template": "PhotoCard",
                "props": {"card": {"title": "THE PANIC",
                                   "subline": "OF 1907"}}}]},
    CAT)
expect("R6-E12: a published name split across title "
       "and subline FAILs on the joined field",
       layer["status"] == "FAIL"
       and any("ALREADY_PUBLISHED" in c.get("violations",
                                            [])
               and c.get("matched_field") == "joined"
               for c in layer["cards"]),
       json.dumps(layer)[:300])
ok, layer = _fails_with(
    _ec("THE BANK HOLIDAY", "The Debt Payoff, undone."),
    "ALREADY_PUBLISHED")
expect("R6-E13: the alias-less published topic is "
       "named by its woven-year base form (DEBT "
       "PAYOFF)", ok, json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_ec("THE BANK HOLIDAY",
                   "THE PANIC OF 1893")]}, CAT)
expect("R6-E14 control: E14_75's own shape — the "
       "current episode's name in the subline — still "
       "PASSes (no fragment form for PANIC, no joined "
       "false positive)",
       layer["status"] == "PASS",
       json.dumps(layer)[:300])

# ============================================================
# ROUND 8 (re-attack 3) — the fold by category, the
# widened separator/marker families, the comma form on
# card fields, and the band_none decoy. Report shapes
# N4-N9 (markers), N12-N16 (names), N24-N26 (decoys).
# ============================================================
ok, layer = _fails_with(
    _caption("N‌EXT: THE GLASS STEAGALL ACT"),
    "NOT_NEXT_IN_QUEUE")
expect("R8-E1: a ZWNJ (U+200C) inside the marker no "
       "longer hides it (the fold strips category Cf)",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _caption("NEXT: THE PA‍NIC OF 1907"),
    "ALREADY_PUBLISHED")
expect("R8-E2: a ZWJ (U+200D) inside a published name "
       "no longer splits it", ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    {"shot_id": "R8S", "template": "PhotoCard",
     "props": {"card": {"title": "THE PANIC OF 190⁣7"}}},
    "ALREADY_PUBLISHED")
expect("R8-E3: U+2063 inside a published name no "
       "longer splits it", ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    {"shot_id": "R8S", "template": "PhotoCard",
     "props": {"card": {"title": "THE PA͏NIC OF 1907"}}},
    "ALREADY_PUBLISHED")
expect("R8-E4: U+034F (the combining grapheme joiner, "
       "combining class 0) is stripped by the fold",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    {"shot_id": "R8S", "template": "PhotoCard",
     "props": {"card": {"title": "THE PANIC OF 190᠎7"}}},
    "ALREADY_PUBLISHED")
expect("R8-E5: U+180E inside a published name no "
       "longer splits it", ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _caption("Next » The Glass Steagall Act"),
    "NOT_NEXT_IN_QUEUE")
expect("R8-E6: '»' is a separator character",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _caption("Next → The Glass Steagall Act"),
    "NOT_NEXT_IN_QUEUE")
expect("R8-E7: '→' is a separator character",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _caption("Next film: The Glass Steagall Act."),
    "NOT_NEXT_IN_QUEUE")
expect("R8-E8: 'NEXT FILM' is a promise marker",
       ok, json.dumps(layer)[:300])
ok, layer = _fails_with(
    _ec("THE BANK HOLIDAY",
        "Next time, the Glass Steagall Act."),
    "NOT_NEXT_IN_QUEUE")
expect("R8-E9: the comma form with an invented title "
       "on a NEXT card's field is judged by (b3)",
       ok, json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [{"shot_id": "R8S", "template": "PhotoCard",
                "props": {"card": {
                    "title": "Next time, The Glass "
                             "Steagall Act"}}},
               _ec("THE BANK HOLIDAY")]}, CAT)
expect("R8-E10: the comma form with a title-cased "
       "remainder makes a PhotoCard a NEXT card and "
       "FAILs", layer["status"] == "FAIL"
       and any("NOT_NEXT_IN_QUEUE" in c.get("violations",
                                            [])
               for c in layer["cards"]),
       json.dumps(layer)[:300])
for prose in ("Next morning, the chain held.",
              "Next time, the auditors arrived."):
    layer = sp.run_endcard_layer(
        {"episode": "e14-panic-1893",
         "shots": [_stmt(prose), _ec("THE BANK HOLIDAY")]},
        CAT)
    expect(f"R8-E11 control: prose {prose!r} extracts "
           "no card and the layer PASSes",
           layer["status"] == "PASS",
           json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [{"shot_id": "R8S", "template": "EndCard",
                "props": {"card": {
                    "kicker": "NEXT TIME",
                    "title": "THE BANK HOLIDAY"}}}]}, CAT)
expect("R8-E12 control: a bare multi-word marker as "
       "the kicker promises no title (its own tail is "
       "not a remainder) — the correct card PASSes",
       layer["status"] == "PASS",
       json.dumps(layer)[:300])


def _docpage(props, sid="R8D"):
    return {"shot_id": sid, "template": "DocPage",
            "props": props}


def _dead(layer):
    return any("DEAD_FIELD_PROMISE" in c.get("violations",
                                             [])
               for c in layer["cards"])


layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_docpage(
         {"band_none": "NEXT: THE BANK HOLIDAY",
          "caption": "NEXT: THE PANIC OF 1907"}),
         _ec("THE BANK HOLIDAY")]}, CAT)
expect("R8-E13: a band_none decoy no longer hides the "
       "rendered caption — the caption is judged "
       "(ALREADY_PUBLISHED) and the decoy itself is "
       "refused (DEAD_FIELD_PROMISE)",
       layer["status"] == "FAIL"
       and any("ALREADY_PUBLISHED" in c.get("violations",
                                            [])
               for c in layer["cards"])
       and _dead(layer), json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_docpage(
         {"band_none": "NEXT: THE BANK HOLIDAY",
          "caption": "NEXT: THE GLASS STEAGALL ACT"}),
         _ec("THE BANK HOLIDAY")]}, CAT)
expect("R8-E14: decoy + invented caption FAILs "
       "(NOT_NEXT) with the decoy refused",
       layer["status"] == "FAIL"
       and any("NOT_NEXT_IN_QUEUE" in c.get("violations",
                                            [])
               for c in layer["cards"])
       and _dead(layer), json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_docpage(
         {"band_none": "NEXT: THE BANK HOLIDAY",
          "caption": "Next time, the Panic of 1837."}),
         _ec("THE BANK HOLIDAY")]}, CAT)
expect("R8-E15: decoy + comma caption naming a "
       "queued-beyond-head episode FAILs (the weak scan "
       "is no longer shielded by the decoy)",
       layer["status"] == "FAIL"
       and any("NOT_NEXT_IN_QUEUE" in c.get("violations",
                                            [])
               for c in layer["cards"])
       and _dead(layer), json.dumps(layer)[:300])
layer = sp.run_endcard_layer(
    {"episode": "e14-panic-1893",
     "shots": [_docpage(
         {"band_none": "no band: the page is a table, "
                       "no passage is read",
          "caption": "The examiners' list, March 1933"}),
         _ec("THE BANK HOLIDAY")]}, CAT)
expect("R8-E16 control: a prose band_none reason is "
       "not a promise — no dead-field card, layer PASSes",
       layer["status"] == "PASS" and not _dead(layer),
       json.dumps(layer)[:300])

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all license/endcard expectations hold")
