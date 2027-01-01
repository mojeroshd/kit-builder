#!/usr/bin/env python3
"""e38_render3_fixes_tests.py — the three E38 Render #3 fixes (owner
order 2027-01-01; hard from Episode 38, the next unrendered episode;
E37 and earlier are sealed and never re-judged) block what they
promise and only that.

  A EXCERPT  the QuoteCard document highlight is TEXT-LOCKED: a raw
             props.excerpt.highlight rectangle refuses (validator and
             layout); props.excerpt.text must be a verbatim substring
             of the quote and the typeset quote marks exactly its
             character span; a box on the scan is the per-line union of
             the OCR words that spell the substring inside the crop —
             none without OCR, refused when the words do not spell it
             (the E38_27 02:49 whitespace class) or spell it twice.
  B CHARTS   quantitative charts (Bar/Line/Slope/AreaCompare/Donut/
             Waffle) are <= 25% of the non-EndCard shots and never more
             than 2 in a row; a 1-vs-1 AreaCompare, a non-percentage
             waffle and ANY flat slope line refuse.
  C VOICE    the TTS request carries the one episode decoding seed;
             voice_dispatch refuses a plan without it and a journal
             holding another seed, and journals it on every row; the
             two-part seam is measured (loudness, pitch, timbre, rate)
             and a shifted seam FAILS; the validator requires a PASS
             seam record bound to same-seed journal rows.
  Era: the same defects at Episode 37 produce no finding.
"""
import io
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "TOOLCHAIN/SYSTEM/scripts/python"))
import validate_shotlist as vs  # noqa: E402
import voice_hygiene as vh  # noqa: E402
import voice_dispatch as vd  # noqa: E402
from audioflow import providers  # noqa: E402

FAILS = []
RAN = [0]
N = vs.E38_DELTA_FROM_EPISODE
LAYOUT = (ROOT / "src" / "layout.mjs").as_uri()


def check(name, ok, detail=""):
    RAN[0] += 1
    print(("PASS  " if ok else "FAIL  ") + name
          + ("" if ok else f" — {detail}"))
    if not ok:
        FAILS.append(name)


def run(fn, *a, **k):
    v = vs.Violations()
    fn(v, *a, **k)
    return [f["text"] for f in v.findings]


def has(texts, needle):
    return any(needle in t for t in texts)


def shot(i, tpl, props, dur=6.0, **extra):
    s = {"shot_id": f"E{N}_{i:02d}", "template": tpl,
         "start": (i - 1) * dur, "end": i * dur, "duration_s": dur,
         "props": props}
    s.update(extra)
    return s


def node(js):
    r = subprocess.run(["node", "--input-type=module", "-e", js],
                       capture_output=True, text=True, cwd=str(ROOT))
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": r.stderr[-800:]}


check("era key: Episode 38", N == 38 and vs.VOICE_SEAM_FROM_EPISODE == 38,
      (N, vs.VOICE_SEAM_FROM_EPISODE))

# ============================================================ A EXCERPT
POOL = {"assets": {"doc1": {"file": "cftc.png",
                             "content_class": "document"}}}
QUOTE = "exempt from the automatic liquidation"
# OCR words of a scan page (fractions of the full image): the quoted
# line sits at y 0.50; a second, unrelated line at y 0.56.
WORDS = [
    {"text": "Alameda", "x": 0.10, "y": 0.50, "w": 0.12, "h": 0.03},
    {"text": "was", "x": 0.23, "y": 0.50, "w": 0.05, "h": 0.03},
    {"text": "exempt", "x": 0.29, "y": 0.50, "w": 0.10, "h": 0.03},
    {"text": "from", "x": 0.40, "y": 0.50, "w": 0.06, "h": 0.03},
    {"text": "the", "x": 0.47, "y": 0.50, "w": 0.05, "h": 0.03},
    {"text": "automatic", "x": 0.53, "y": 0.50, "w": 0.14, "h": 0.03},
    {"text": "liquidation", "x": 0.10, "y": 0.56, "w": 0.16, "h": 0.03},
    {"text": "protocol.", "x": 0.27, "y": 0.56, "w": 0.13, "h": 0.03},
]
CROP = {"x": 0.05, "y": 0.46, "w": 0.90, "h": 0.15}


def qcard(i, excerpt, quote=QUOTE):
    return shot(i, "QuoteCard", {
        "quote": {"text": quote, "reveal": [0.4, 0.8], "out": 5.6},
        "attribution": {"text": "CFTC COMPLAINT"},
        "excerpt": excerpt}, asset={"file": "cftc.png"},
        asset_id="doc1", credit="CFTC v. FTX complaint, 2022")


LOCKED = {"crop": CROP, "aspect": 4.28, "text": QUOTE,
          "ocr": {"words": WORDS}}
RAW = {"crop": {"x": 0.0899, "y": 0.2083, "w": 0.8203, "h": 0.1481},
       "highlight": {"x": 0.43, "y": 0.4436, "w": 0.42, "h": 0.2048},
       "aspect": 4.28}   # the exact E38_27 Render #3 props

check("excerpt: a text-locked OCR excerpt passes the validator",
      run(vs.check_quote_excerpt, [qcard(1, LOCKED)], N, POOL) == [])
t = run(vs.check_quote_excerpt, [qcard(2, RAW)], N, POOL)
check("excerpt: E38_27's raw pixel highlight refuses (no text lock)",
      has(t, vs.EXCERPT_RAW_HIGHLIGHT_REFUSAL), t)
check("excerpt: a missing excerpt.text refuses",
      has(t, "excerpt.text (the quoted substring"), t)
t = run(vs.check_quote_excerpt,
        [qcard(3, dict(LOCKED, text="exempt from automatic"))], N, POOL)
check("excerpt: text that is not a verbatim substring of the quote refuses",
      has(t, "not a verbatim substring"), t)
t = run(vs.check_quote_excerpt,
        [qcard(4, dict(LOCKED, ocr={"words": [{"text": "x"}]}))], N, POOL)
check("excerpt: a malformed OCR word layer refuses", has(t, "ocr.words"), t)
check("excerpt: Episode 37 is never re-judged",
      run(vs.check_quote_excerpt, [qcard(2, RAW)], 37, POOL) == [])
check("excerpt: python span mirrors layout (whitespace-loose, exact chars)",
      vs.excerpt_span("a  b c", "b c") == (3, 6)
      and vs.excerpt_span("Ab c", "ab") is None)

CASES = {
    "locked": qcard(1, LOCKED),
    "raw": qcard(2, RAW),
    "notsub": qcard(3, dict(LOCKED, text="automatic exemption")),
    "noocr": qcard(4, {"crop": CROP, "aspect": 4.28, "text": QUOTE}),
    # E38_27 class: the crop holds only blank page — no OCR word of the
    # quote lies inside it.
    "blank": qcard(5, dict(LOCKED, crop={"x": 0.05, "y": 0.20,
                                           "w": 0.90, "h": 0.15})),
    "twice": qcard(6, dict(LOCKED, text="the", quote="the")),
}
CASES["twice"]["props"]["excerpt"]["ocr"] = {"words": WORDS + [
    {"text": "the", "x": 0.41, "y": 0.56, "w": 0.05, "h": 0.03}]}
got = node(f"""
const m = await import({json.dumps(LAYOUT)});
const env = {{width: 1920, height: 1080, fps: 30}};
const cases = {json.dumps(CASES)};
const out = {{}};
for (const [k, q] of Object.entries(cases)) {{
  try {{
    const r = m.layoutShot(q, env);
    const bd = r.elements.find((e) => e.id === q.shot_id + ':backdrop');
    const quote = r.elements.find((e) => e.id === q.shot_id + ':quote');
    out[k] = {{ boxes: bd.excerpt.boxes, source: bd.excerpt.source,
               lineH: bd.excerpt.lineH, hl: quote.highlight,
               text: quote.text, raw: 'highlight' in bd.excerpt }};
  }} catch (e) {{ out[k] = {{ err: e.message }}; }}
}}
console.log(JSON.stringify(out));
""")
lk = got.get("locked") or {}
check("excerpt layout: the typeset quote marks exactly the substring span",
      lk.get("hl", {}).get("start") == 0
      and lk.get("hl", {}).get("end") == len(QUOTE)
      and lk["text"][lk["hl"]["start"]:lk["hl"]["end"]] == QUOTE, got)
bx = lk.get("boxes") or []
# expected: line 1 = exempt..automatic (x 0.29-0.67, y 0.50-0.53),
# line 2 = liquidation (x 0.10-0.26, y 0.56-0.59), in crop fractions
exp = [((0.29 - 0.05) / 0.90, (0.50 - 0.46) / 0.15, 0.38 / 0.90, 0.03 / 0.15),
       ((0.10 - 0.05) / 0.90, (0.56 - 0.46) / 0.15, 0.16 / 0.90, 0.03 / 0.15)]
check("excerpt layout: OCR boxes are the per-line union of the quoted words",
      len(bx) == 2 and all(
          abs(b["x"] - e[0]) < 1e-3 and abs(b["y"] - e[1]) < 1e-3
          and abs(b["w"] - e[2]) < 1e-3 and abs(b["h"] - e[3]) < 1e-3
          for b, e in zip(bx, exp)) and lk.get("source") == "ocr", got)
check("excerpt layout: no raw highlight field survives into the manifest",
      lk.get("raw") is False, got)
check("excerpt layout: E38_27's raw pixel highlight throws",
      "raw pixel highlight has no text lock" in str(got.get("raw")), got)
check("excerpt layout: a substring the quote does not contain throws",
      "not a verbatim substring" in str(got.get("notsub")), got)
nc = got.get("noocr") or {}
check("excerpt layout: no OCR layer = no box on the scan, the typeset "
      "mark still shows the words",
      nc.get("boxes") == [] and nc.get("source") == "none"
      and (nc.get("hl") or {}).get("end") == len(QUOTE), got)
check("excerpt layout: a crop holding none of the quoted words throws "
      "(the 02:49 whitespace box)",
      "0 times" in str(got.get("blank")), got)
check("excerpt layout: a substring the OCR spells twice throws",
      "2 times" in str(got.get("twice")), got)

# ============================================================= B CHARTS
def line(i):
    return shot(i, "AnimatedLineChart", {"chart": {}})


def photo(i):
    return shot(i, "PhotoCard", {}, asset={"file": f"p{i}.jpg"})


seq = [line(1), line(2), photo(3), line(4), photo(5), photo(6),
       photo(7), photo(8), shot(9, "EndCard", {})]
check("fatigue: 3 of 8 charts (37.5%) refuses the 25% cap",
      has(run(vs.check_chart_fatigue, seq, N), "over the 25% cap"))
ok_seq = [line(1), line(2)] + [photo(i) for i in range(3, 9)] \
    + [shot(9, "EndCard", {})]
check("fatigue: 2 of 8 charts (25%), 2 in a row passes",
      run(vs.check_chart_fatigue, ok_seq, N) == [],
      run(vs.check_chart_fatigue, ok_seq, N))
run3 = [line(1), line(2), shot(3, "NumberCard2", {"compare": {
    "mode": "bars", "items": [{"label": "A"}, {"label": "B"}]}})] \
    + [photo(i) for i in range(4, 14)]
t = run(vs.check_chart_fatigue, run3, N)
check("fatigue: 3 consecutive charts refuse (a bar-mode NumberCard "
      "compare counts as a Bar chart)", has(t, "3 quantitative charts "
                                             "in a row"), t)
check("fatigue: non-chart devices (Waterfall, MoneyFlow, Timeline, "
      "HeroObject, NumberCard) are not the six kinds",
      all(vs.quant_chart_kind(shot(1, tpl, {})) is None for tpl in (
          "WaterfallChart2", "MoneyFlow2", "TimelineChart2", "HeroObject",
          "NumberCard2", "QuoteCard", "KineticStatement")))
check("fatigue: every named kind maps onto its templates",
      {vs.quant_chart_kind(shot(1, t, {})) for t in (
          "BarChart", "LineChart", "DualLineChart2", "SlopeChart2",
          "AreaCompare", "ShareDonut2", "UnitGrid2")}
      == {"Bar", "Line", "Slope", "AreaCompare", "Donut", "Waffle"})
area = shot(1, "AreaCompare", {"chart": {
    "before": {"label": "ASSETS", "value": 14.6},
    "after": {"label": "LIABILITIES", "value": 8}}})
check("filler: an AreaCompare of exactly 2 items (1-vs-1) refuses",
      has(run(vs.check_chart_filler, [area], N), "1-vs-1"))
area3 = shot(2, "AreaCompare", {"chart": {"items": [
    {"label": "A"}, {"label": "B"}, {"label": "C"}]}})
check("filler: an AreaCompare of 3 items is not 1-vs-1",
      run(vs.check_chart_filler, [area3], N) == [])
months = shot(3, "UnitGrid2", {"chart": {"total": 36, "unit": "months",
                                         "valueText": "30 MONTHS",
                                         "states": [{"countText": "30"}]}})
t = run(vs.check_chart_filler, [months], N)
check("filler: a waffle counting months refuses", has(t, "waffle unit "
                                                      "is not a "
                                                      "percentage"), t)
bare = shot(4, "UnitGrid2", {"chart": {"total": 100, "valueText": "90",
                                       "states": [{"countText": "90"}]}})
check("filler: a 100-cell waffle printing '90' (no %) refuses (E38_87)",
      has(run(vs.check_chart_filler, [bare], N), "not a percentage"))
pct = shot(5, "UnitGrid2", {"chart": {"total": 100, "valueText": "98%",
                                      "states": [{"countText": "98%",
                                                  "valueText": "98%"}]}})
check("filler: a percentage waffle passes",
      run(vs.check_chart_filler, [pct], N) == [])


def slope(i, lines):
    return shot(i, "SlopeChart2", {"chart": {
        "beforeLabel": "NOV 2022", "afterLabel": "JUL 2026",
        "lines": lines}})


one_flat = slope(6, [
    {"label": "CLAIM TO CASH", "before": 100, "beforeText": "100%",
     "after": 105, "afterText": "105%"},
    {"label": "COINS BACK", "before": 0, "beforeText": "0%",
     "after": 0, "afterText": "0%"}])
t = run(vs.check_slope_change, [one_flat], N)
check("slope: ONE flat line refuses its chart (E38_51 'COINS BACK')",
      has(t, "slope line 'COINS BACK' is flat"), t)
text_flat = slope(7, [
    {"label": "A", "before": 8.0, "beforeText": "$8B", "after": 8.04,
     "afterText": "$8B"},
    {"label": "B", "before": 0, "beforeText": "$0B", "after": 11,
     "afterText": "$11B"}])
check("slope: identical printed endpoints are flat even if values differ",
      has(run(vs.check_slope_change, [text_flat], N), "'A' is flat"))
all_flat = slope(8, [{"label": "A", "before": 1, "after": 1},
                     {"label": "B", "before": 2, "after": 2}])
t = run(vs.check_slope_change, [all_flat], N)
check("slope: an all-flat chart is named as such (once)",
      has(t, "every slope line is flat") and not has(t, "slope line 'A'"),
      t)
moving = slope(9, [{"label": "A", "before": 1, "beforeText": "1",
                    "after": 2, "afterText": "2"}])
check("slope: a real change over time passes",
      run(vs.check_slope_change, [moving], N) == [])
check("charts: Episode 37 is never re-judged",
      run(vs.check_chart_fatigue, seq + run3, 37) == []
      and run(vs.check_chart_filler, [area, months, bare], 37) == []
      and run(vs.check_slope_change, [one_flat], 37) == [])

# ============================================================== C VOICE
sent = {}


def fake_send(url, headers, body):
    sent["payload"] = json.loads(body)
    raise providers.Blocked("stop after capture")


cfg = {"provider": "gemini_interactions_tts", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "api_key_env": "GEMINI_API_KEY",
       "max_characters_per_request": 16000,
       "style": "Investigative, conversational", "seed": 380101}
try:
    providers.gemini_tts("Hello there.", cfg, "FAKE", fake_send)
except providers.Blocked:
    pass
check("provider: the request carries generation_config.seed",
      (sent.get("payload") or {}).get("generation_config", {}).get("seed")
      == 380101, sent)
try:
    providers.gemini_tts("x", dict(cfg, seed="7"), "FAKE", fake_send)
    bad_seed = "no refusal"
except providers.Blocked as exc:
    bad_seed = str(exc)
check("provider: a non-integer seed is refused", "seed" in bad_seed,
      bad_seed)
sent.clear()
try:
    providers.gemini_tts("x", {k: v for k, v in cfg.items() if k != "seed"},
                         "FAKE", fake_send)
except providers.Blocked:
    pass
check("provider: without a seed the payload is unchanged (sealed route)",
      "seed" not in sent["payload"]["generation_config"], sent)


def wav_bytes(f0=110.0, gain=1.0, secs=24.0, rate=16000, pause_every=3.0):
    """A voiced harmonic signal with breath pauses (a stand-in read)."""
    import numpy as np
    t = np.arange(int(secs * rate)) / rate
    x = sum((0.5 / k) * np.sin(2 * math.pi * f0 * k * t) for k in range(1, 6))
    env = (np.mod(t, pause_every) < pause_every - 0.5).astype(float)
    x = 0.25 * gain * x * env
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def words(secs=24.0, step=0.4):
    out, t = [], 0.2
    while t + 0.3 < secs:
        out.append({"word": "word", "start": round(t, 3),
                    "end": round(t + 0.3, 3)})
        t += step
    return out


P1 = wav_bytes(110.0)
same = vh.seam_continuity(P1, wav_bytes(110.5), words(), words())
check("seam: the same read on both sides passes",
      same["verdict"] == "PASS", same)
shift = vh.seam_continuity(P1, wav_bytes(126.0), words(), words())
check("seam: a Part 2 pitched ~2.3 semitones up FAILS on pitch",
      shift["verdict"] == "FAIL" and any("median pitch" in p
                                         for p in shift["problems"]),
      shift)
quiet = vh.seam_continuity(P1, wav_bytes(110.0, gain=0.5), words(), words())
check("seam: a Part 2 6 dB quieter FAILS on loudness and names the gain",
      quiet["verdict"] == "FAIL" and abs(quiet["part2_gain_db"] - 6.02) < 0.3
      and any("loudness" in p for p in quiet["problems"]), quiet)
check("seam: seam_gain_db is the seam-window loudness match",
      abs(vh.seam_gain_db(P1, wav_bytes(110.0, gain=0.5), words(), words())
          - quiet["part2_gain_db"]) < 1e-9)
fast = vh.seam_continuity(P1, wav_bytes(110.0), words(),
                          words(step=0.32))
check("seam: a Part 2 read 25% faster FAILS on rate",
      fast["verdict"] == "FAIL" and any("speaking rate" in p
                                        for p in fast["problems"]), fast)

import hashlib  # noqa: E402
h1 = hashlib.sha256(P1).hexdigest()
h2 = same["parts"][1]["sha256"]
journal = [{"status": "OK", "part": 1, "sha256": h1, "seed": 7},
           {"status": "OK", "part": 2, "sha256": h2, "seed": 7}]
check("seam record: PASS record bound to same-seed journal rows passes",
      vh.seam_record_problems(same, journal) == [],
      vh.seam_record_problems(same, journal))
check("seam record: no record refuses",
      vh.seam_record_problems(None, journal) != [])
check("seam record: a FAIL record refuses",
      any("verdict" in p for p in vh.seam_record_problems(shift, journal)))
t = vh.seam_record_problems(same, journal[:1])
check("seam record: a part from another session/cache (not in the "
      "journal) refuses", any("another session" in p for p in t), t)
t = vh.seam_record_problems(same, [dict(journal[0], seed=None), journal[1]])
check("seam record: a part generated without a seed refuses",
      any("no decoding seed" in p for p in t), t)
t = vh.seam_record_problems(same, [journal[0], dict(journal[1], seed=8)])
check("seam record: parts generated with different seeds refuse",
      any("different seeds" in p for p in t), t)

t = run(vs.check_voice_continuity, N, journal, None, False, None, False)
check("validator: from E38 a packet with no vo-seam.json refuses",
      has(t, "voice seam: no seam record"), t)
t = run(vs.check_voice_continuity, 37, journal, None, False, None, False)
check("validator: Episode 37 is never re-judged", t == [], t)

with tempfile.TemporaryDirectory() as td:
    spec = {"episode": 38, "model": "gemini-3.8-flash-tts",
            "voice": "Charon",
            "max_characters_per_request": 16000,
            "parts": [{"part": i, "delivery": d, "chars": len(d),
                       "words": len(d.split()),
                       "style": "Investigative, conversational"}
                      for i, d in ((1, "The clerk checked the ledger "
                                    "again and wrote the total down. "
                                    * 24),
                                   (2, "The auditor read the page twice "
                                    "and signed the final report. " * 24))]}
    try:
        vd.dispatch(td, spec, 1, "main", send=lambda *a: P1)
        why = "dispatched"
    except vd.DispatchRefused as exc:
        why = str(exc)
    check("dispatch: a plan without an episode seed refuses",
          "decoding seed" in why, why)
    spec["seed"] = 7
    seen = {}

    def send(text, c, key):
        seen["cfg"] = c
        return P1

    try:
        res = vd.dispatch(td, spec, 1, "main", send=send)
    except Exception as exc:  # noqa: BLE001
        res = {"error": str(exc)}
    rows = vd.journal_rows(td)
    check("dispatch: the seed reaches the provider config",
          (seen.get("cfg") or {}).get("seed") == 7, (seen, res))
    check("dispatch: DISPATCH and OK rows journal the seed",
          [r.get("seed") for r in rows] == [7, 7], rows)
    check("dispatch: journaled seed rows keep the voice lock (seed is not "
          "a lock key; older rows without it still lock)",
          vh.voice_lock(rows + [{"status": "DISPATCH", "part": 1,
                                 "model": spec["model"], "voice": "Charon",
                                 "style": "Investigative, conversational"}]
                        )["verdict"] == "PASS")
    spec2 = dict(spec, seed=8)
    try:
        vd.dispatch(td, spec2, 2, "main", send=send)
        why = "dispatched"
    except vd.DispatchRefused as exc:
        why = str(exc)
    check("dispatch: a second part under another seed refuses",
          "one seed per episode" in why, why)


# ---- temperature lock (owner 2027-01-01, parity with Blueprint Error) ----
sent.clear()
try:
    providers.gemini_tts("x", dict(cfg, temperature=0.7), "FAKE", fake_send)
except providers.Blocked:
    pass
check("provider: the request carries generation_config.temperature",
      sent["payload"]["generation_config"].get("temperature") == 0.7
      and sent["payload"]["generation_config"].get("seed") == 380101, sent)
for bad in ("0.7", 2.5, True):
    try:
        providers.gemini_tts("x", dict(cfg, temperature=bad), "FAKE",
                             fake_send)
        why = "no refusal"
    except providers.Blocked as exc:
        why = str(exc)
    check("provider: temperature %r is refused" % (bad,),
          "temperature" in why, why)

with tempfile.TemporaryDirectory() as td:
    base = {"model": "gemini-3.8-flash-tts", "voice": "Charon",
            "max_characters_per_request": 16000, "seed": 7,
            "parts": [{"part": i, "delivery": d, "chars": len(d),
                       "words": len(d.split()),
                       "style": "Investigative, conversational"}
                      for i, d in ((1, "The clerk checked the ledger "
                                    "again and wrote the total down. "
                                    * 24),
                                   (2, "The auditor read the page twice "
                                    "and signed the final report. " * 24))]}
    try:
        vd.dispatch(td, dict(base, episode=39), 1, "main",
                    send=lambda *a: P1)
        why = "dispatched"
    except vd.DispatchRefused as exc:
        why = str(exc)
    check("dispatch: from E39 a plan without a temperature refuses",
          "sampling temperature" in why, why)
    check("dispatch: E38 (in flight) without a temperature still passes",
          vd.temperature_refusal_or_value(dict(base, episode=38), [])
          is None)
    seen = {}

    def send_t(text, c, key):
        seen["cfg"] = c
        return P1

    vd.dispatch(td, dict(base, episode=39, temperature=0.7), 1, "main",
                send=send_t)
    rows = vd.journal_rows(td)
    check("dispatch: the temperature reaches the provider with the seed",
          seen["cfg"].get("temperature") == 0.7
          and seen["cfg"].get("seed") == 7, seen)
    check("dispatch: DISPATCH and OK rows journal the temperature",
          [r.get("temperature") for r in rows] == [0.7, 0.7], rows)
    try:
        vd.dispatch(td, dict(base, episode=39, temperature=1.0), 2, "main",
                    send=send_t)
        why = "dispatched"
    except vd.DispatchRefused as exc:
        why = str(exc)
    check("dispatch: a second part at another temperature refuses",
          "one sampling session" in why, why)

t = vh.seam_record_problems(same, [dict(journal[0], temperature=0.7),
                                   dict(journal[1], temperature=1.0)])
check("seam record: parts at different temperatures refuse",
      any("different temperatures" in p for p in t), t)
legacy = [{"status": "DISPATCH", "part": 1, "take": "main", "seed": 7},
          {"status": "OK", "part": 1, "take": "main", "sha256": h1},
          {"status": "DISPATCH", "part": 2, "take": "main", "seed": 7},
          {"status": "OK", "part": 2, "take": "main", "sha256": h2}]
check("seam record: an OK row inherits its session from its DISPATCH row",
      vh.seam_record_problems(same, legacy) == [],
      vh.seam_record_problems(same, legacy))


# ---- live seed probe (tts_seed_probe.py), exercised with a fake provider ----
import base64 as _b64  # noqa: E402
import tts_seed_probe as probe  # noqa: E402


def _fake_provider(waves):
    it = iter(waves)

    def send(url, headers, body):
        data = _b64.b64encode(next(it)).decode()
        return json.dumps({"steps": [{"type": "model_output", "content": [
            {"type": "audio", "data": data}]}]}).encode()
    return send


_pspec = {"model": "gemini-tts", "voice": "Charon", "seed": 11,
          "temperature": 0.7, "parts": [{"part": 1, "style": "calm"}]}
_r = probe.run(_pspec, "hello", 2, "FAKE",
               _fake_provider([wav_bytes(110.0)] * 2 + [wav_bytes(140.0)]))
check("probe: identical same-seed takes read BYTE_IDENTICAL",
      _r["verdict"] == "BYTE_IDENTICAL" and _r["temperature"] == 0.7, _r)
_r = probe.run(_pspec, "hello", 2, "FAKE",
               _fake_provider([wav_bytes(110.0), wav_bytes(110.4),
                               wav_bytes(140.0)]))
check("probe: near-identical takes read ACOUSTIC_MATCH",
      _r["verdict"] == "ACOUSTIC_MATCH", _r)
_r = probe.run(_pspec, "hello", 2, "FAKE",
               _fake_provider([wav_bytes(110.0), wav_bytes(126.0),
                               wav_bytes(140.0)]))
check("probe: a same-seed pitch drift reads SEED_NOT_HONOURED",
      _r["verdict"] == "SEED_NOT_HONOURED", _r)

print(f"e38_render3_fixes_tests: {'ALL PASS' if not FAILS else 'FAIL'} "
      f"({RAN[0]} cases)")
sys.exit(1 if FAILS else 0)
