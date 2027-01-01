#!/usr/bin/env python3
"""e38_delta_tests.py — the E38 delta (owner order 2026-12-31; hard
from Episode 38, E37 and earlier sealed and never re-judged) blocks
what it promises and only that.

  1 TICKS     formatTick prints $2B / $1.5B / 200% / 150% (never $B2
              or %200); the AnimatedLineChart ticks use it; a unit
              with the scale first ('B$') refuses.
  2 SLOPE     non-time endpoints, identical endpoints, backwards time
              and all-flat lines refuse; a real change over time passes.
  3 BARS      duplicate and synonymous bars (REVENUE/SALES,
              CUSTOMER FUNDS/DEPOSITS) refuse; distinct bars pass.
  4 CENTRING  a single waffle and a bar chart are centred in 16:9.
  5 COPY      'OVER >$8B', 'TAKEN OVER', 'INVESTORS MEANWHILE' and
              'ONE HUNDRED EIGHTEEN %' refuse; '118% RETURN' passes.
  6 ARCHIVAL  a third use of one archival photo refuses; a use with
              no asset_sync, or words not spoken in its cue, refuses.
  7 EXCERPT   a scan chip / a document QuoteCard with no excerpt
              refuses from E38; layout draws a legible excerpt (panel
              >= 40% of the width, OCR-derived highlighted line >= 30 px
              @1080),
              throws on an illegible crop and on chip+excerpt, keeps
              the credit; spec parity classifies excerpt/scan_chip.
  Era: the same defects at Episode 37 produce no finding.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import validate_shotlist as vs  # noqa: E402
import spec_parity_check as spc  # noqa: E402

FAILS = []
RAN = [0]
N = vs.E38_DELTA_FROM_EPISODE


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
        return {"error": r.stderr[-600:]}


check("era key: Episode 38", N == 38, N)

# ------------------------------------------------------------ 1 TICKS
FMT = (ROOT / "src" / "format.mjs").as_uri()
LAYOUT = (ROOT / "src" / "layout.mjs").as_uri()
GOLD = (ROOT / "goldens" / "golden-props.json").as_posix()
CASES = [[2, "$B", "$2B"], [1.5, "$B", "$1.5B"], [200, "%", "200%"],
         [150, "%", "150%"], [-2, "$B", "-$2B"], [0, "$B", "$0B"],
         [1000, "", "1,000"], [2.5, "x", "2.5x"], [1.25, "$", "$1.25"],
         [200, "$M", "$200M"], [3, "million", "3 million"],
         [1.5, "£bn", "£1.5bn"]]
got = node(f"""
const f = await import({json.dumps(FMT)});
const cases = {json.dumps(CASES)};
console.log(JSON.stringify(cases.map(([v, u]) => f.formatTick(v, u))));
""")
check("ticks: formatTick prints broadcast figures",
      got == [c[2] for c in CASES], got)
check("ticks: never $B2 or %200",
      isinstance(got, list) and not any(
          t[:2] in ("$B", "$M") or t.startswith("%") for t in got), got)
got = node(f"""
import fs from 'fs';
const m = await import({json.dumps(LAYOUT)});
const gp = JSON.parse(fs.readFileSync({json.dumps(GOLD)}, 'utf8'));
const s = structuredClone((gp.shots || gp).find((x) => x.template === 'AnimatedLineChart'));
s.props.chart.unit = '%';
const r = m.layoutShot(s, {{width: 1920, height: 1080, fps: 30}});
const ch = r.elements.find((e) => e.kind === 'chart');
console.log(JSON.stringify(ch.geometry.ticks.map((t) => t.text)));
""")
check("ticks: AnimatedLineChart '%' ticks read 10% / 20%, never %10",
      isinstance(got, list) and got and all(t.endswith("%") for t in got)
      and not any(t.startswith("%") for t in got), got)
T = [shot(1, "AnimatedLineChart", {"chart": {"unit": "B$"}}),
     shot(2, "AnimatedLineChart", {"chart": {"unit": "$B"}}),
     shot(3, "AnimatedLineChart", {"chart": {"unit": "%"}})]
t = run(vs.check_tick_units, T, N)
check("ticks: unit 'B$' refuses", has(t, "E38_01"), t)
check("ticks: units '$B' and '%' pass",
      not has(t, "E38_02") and not has(t, "E38_03"), t)
check("ticks: Episode 37 is never re-judged",
      run(vs.check_tick_units, T, 37) == [])


# ------------------------------------------------------------ 2 SLOPE
def slope(i, bl, al, lines):
    return shot(i, "SlopeChart", {"chart": {
        "beforeLabel": bl, "afterLabel": al, "lines": [
            {"label": lb, "before": b, "after": a, "beforeText": str(b),
             "afterText": str(a)} for lb, b, a in lines]}})


MOVE = [("MICHIGAN", 40, 9), ("OHIO", 96, 88)]
FLAT = [("MICHIGAN", 40, 40), ("OHIO", 96, 96)]
good = slope(1, "OPEN · 1837", "OPEN · 1839", MOVE)
check("slope: a real change over time passes",
      run(vs.check_slope_change, [good], N) == [])
t = run(vs.check_slope_change, [slope(2, "BANKS", "TRUSTS", MOVE)], N)
check("slope: non-time endpoint labels refuse", has(t, "names no time"), t)
t = run(vs.check_slope_change, [slope(3, "1837", "1837", MOVE)], N)
check("slope: identical endpoints refuse", has(t, "same label"), t)
t = run(vs.check_slope_change, [slope(4, "1839", "1837", MOVE)], N)
check("slope: backwards time refuses", has(t, "time runs forward"), t)
t = run(vs.check_slope_change, [slope(5, "Q1 2022", "Q4 2022", FLAT)], N)
check("slope: all-flat lines refuse", has(t, "flat"), t)
check("slope: Q1 -> Q4 of one year is a time span",
      not has(t, "names no time") and not has(t, "time runs forward"), t)
check("slope: Episode 37 is never re-judged",
      run(vs.check_slope_change, [slope(2, "BANKS", "BANKS", FLAT)],
          37) == [])


# ------------------------------------------------------------- 3 BARS
def bars(i, labels):
    return shot(i, "BarChart", {"chart": {"bars": [
        {"label": lb, "value": 10 + j, "valueText": str(10 + j)}
        for j, lb in enumerate(labels)]}})


check("bars: distinct quantities pass",
      run(vs.check_duplicate_bars, [bars(1, ["REVENUE", "PROFIT",
                                             "DEBT"])], N) == [])
t = run(vs.check_duplicate_bars, [bars(2, ["REVENUE", "Sales"])], N)
check("bars: REVENUE vs SALES (synonyms) refuse", has(t, "synonym"), t)
t = run(vs.check_duplicate_bars,
        [bars(3, ["CUSTOMER FUNDS", "DEPOSITS"])], N)
check("bars: CUSTOMER FUNDS vs DEPOSITS refuse", has(t, "E38_03"), t)
t = run(vs.check_duplicate_bars, [bars(4, ["1837", "1837"])], N)
check("bars: identical labels refuse", has(t, "E38_04"), t)
t = run(vs.check_duplicate_bars,
        [bars(5, ["LIABILITIES", "the debt"])], N)
check("bars: plural/article folding (LIABILITIES vs THE DEBT) refuses",
      has(t, "E38_05"), t)
cmp_ = shot(6, "NumberCard2", {"compare": {"items": [
    {"label": "US", "value": 1, "text": "1"},
    {"label": "UNITED STATES", "value": 2, "text": "2"}]}})
check("bars: compare items US vs UNITED STATES refuse",
      has(run(vs.check_duplicate_bars, [cmp_], N), "E38_06"))
check("bars: Episode 37 is never re-judged",
      run(vs.check_duplicate_bars, [bars(2, ["REVENUE", "SALES"])],
          37) == [])

# --------------------------------------------------------- 4 CENTRING
got = node(f"""
import fs from 'fs';
const m = await import({json.dumps(LAYOUT)});
const gp = JSON.parse(fs.readFileSync({json.dumps(GOLD)}, 'utf8'));
const env = {{width: 1920, height: 1080, fps: 30}};
const find = (t) => structuredClone((gp.shots || gp).find((x) => x.template === t));
const out = {{}};
let g = m.layoutShot(find('UnitGrid'), env).elements.find((e) => e.kind === 'chart').geometry;
let lo = Math.min(...g.cells.map((c) => c.x));
let hi = Math.max(...g.labels.map((l) => l.x + l.w));
out.waffle = (lo + hi) / 2;
g = m.layoutShot(find('BarChart'), env).elements.find((e) => e.kind === 'chart').geometry;
lo = Math.min(...g.rects.map((r) => r.x));
hi = Math.max(...g.rects.map((r) => r.x + r.w));
out.bars = (lo + hi) / 2;
const u2 = find('UnitGrid'); u2.template = 'UnitGrid2';
try {{
  const r2 = m.layoutShot(u2, env);
  g = r2.elements.find((e) => e.kind === 'chart').geometry;
  lo = Math.min(...g.cells.map((c) => c.x));
  hi = Math.max(...g.labels.map((l) => l.x + l.w));
  out.waffle2 = (lo + hi) / 2;
  const pl = r2.elements.find((e) => e.id.endsWith(':chart-plate')).bbox;
  const cap = r2.elements.find((e) => e.role === 'chart-caption').bbox;
  out.capInPlate = cap.x >= pl.x && cap.x + cap.w <= pl.x + pl.w;
}} catch (e) {{ out.waffle2 = 'THREW ' + e.message; }}
out.fn = m.unitGridGroupX({{x: 100, y: 0, w: 1720, h: 700}}, 600, 300, 1);
console.log(JSON.stringify(out));
""")
check("centring: a single waffle (grid + count) centres in the frame",
      abs(got.get("waffle", 0) - 960) <= 4, got)
check("centring: a single UnitGrid2 waffle centres in the frame",
      isinstance(got.get("waffle2"), (int, float))
      and abs(got["waffle2"] - 960) <= 4, got)
check("centring: the fitted UnitGrid2 plate still holds its caption",
      got.get("capInPlate") is True, got)
check("centring: a bar chart centres in the frame",
      abs(got.get("bars", 0) - 960) <= 4, got)
check("centring: unitGridGroupX centres the group in the plot",
      abs(got.get("fn", 0) - (100 + (1720 - 942) / 2)) < 0.01, got)

# ------------------------------------------------------------- 5 COPY
BAD = {"OVER >$8B": "double qualifier",
       "MORE THAN $8B+": "double qualifier",
       "TAKEN OVER": "dangling label",
       "INVESTORS MEANWHILE": "keyword-chunk",
       "ONE HUNDRED EIGHTEEN %": "spelled-out numeral",
       "EIGHTEEN PERCENT": "spelled-out numeral"}
for text, what in BAD.items():
    p = vs.copy_hygiene_problems(text)
    check(f"copy: {text!r} refuses ({what})", any(what in x for x in p), p)
for text in ("118% RETURN", "OVER $8B", ">$8B", "TAKEN OVER BY FTX",
             "SEVENTEEN WERE COIN — THE REST WAS PAPER AND LEAD",
             "BANKS CHARTERED IN MICHIGAN", "NOT QUALIFIED"):
    p = vs.copy_hygiene_problems(text)
    check(f"copy: {text!r} passes", p == [], p)
C = [shot(1, "KineticStatement", {"statement": {"text": "INVESTORS MEANWHILE"}}),
     shot(2, "QuoteCard", {"quote": {"text": "We were taken over", "copy":
                                     {"role": "quote"}}}),
     shot(3, "BarChart", {"chart": {"bars": [
         {"label": "OVER >$8B", "value": 8, "valueText": "8"},
         {"label": "LOANS", "value": 3, "valueText": "3"}]}}),
     shot(4, "HeroObject", {"diagram": {"nodes": [
         {"text": "FTX", "sub": "TAKEN OVER"}]}})]
t = run(vs.check_copy_hygiene, C, N)
check("copy: a statement box with MEANWHILE refuses", has(t, "E38_01"), t)
check("copy: a verbatim document quote is not re-worded",
      not has(t, "E38_02"), t)
check("copy: a bar label with a double qualifier refuses",
      has(t, "E38_03"), t)
check("copy: a diagram node sub 'TAKEN OVER' refuses", has(t, "E38_04"), t)
check("copy: Episode 37 is never re-judged",
      run(vs.check_copy_hygiene, C, 37) == [])

# --------------------------------------------------------- 6 ARCHIVAL
CUES = {"c1": {"text": "Bankman-Fried testified in Washington."},
        "c2": {"text": "He returned to the Bahamas in November."},
        "c3": {"text": "Then the exchange collapsed."}}


def photo(i, cue, words, file="sbf.jpg"):
    return shot(i, "PhotoCard", {}, asset={"file": file},
                narration={"cue_ids": [cue]},
                asset_sync={"cue": cue, "words": words})


A2 = [photo(1, "c1", "testified in Washington"),
      photo(2, "c2", "returned to the Bahamas")]
check("archival: two synced uses pass",
      run(vs.check_archival_reuse, A2, N, CUES) == [])
t = run(vs.check_archival_reuse, A2 + [photo(3, "c3", "the exchange "
                                             "collapsed")], N, CUES)
check("archival: a third use of one photo refuses",
      has(t, "used 3 times"), t)
noline = shot(4, "PhotoFull", {}, asset={"file": "bahamas.jpg"})
t = run(vs.check_archival_reuse, [noline], N, CUES)
check("archival: a use with no asset_sync refuses",
      has(t, "not linked to its spoken line"), t)
t = run(vs.check_archival_reuse, [photo(5, "c1", "in the Bahamas")], N, CUES)
check("archival: asset_sync words not spoken in the cue refuse",
      has(t, "not spoken in cue"), t)
chart_bg = shot(6, "BarChart", {}, asset={"file": "sbf.jpg"})
check("archival: a chart backdrop is not an archival use",
      run(vs.check_archival_reuse, A2 + [chart_bg], N, CUES) == [])
check("archival: Episode 37 is never re-judged",
      run(vs.check_archival_reuse, A2 + [photo(3, "c3", "x"), noline], 37,
          CUES) == [])

# ---------------------------------------------------------- 7 EXCERPT
POOL = {"assets": {"doc1": {"file": "memo.jpg",
                             "content_class": "document"}}}
# Text-locked since 2027-01-01 (e38_render3_fixes_tests.py covers the
# lock itself): the quoted substring plus the scan's OCR words; the box
# is derived from the words, never typed.
EXC = {"crop": {"x": 0.05, "y": 0.30, "w": 0.90, "h": 0.22},
       "aspect": 3.2, "text": "customer funds",
       "ocr": {"words": [
           {"text": "We", "x": 0.10, "y": 0.38, "w": 0.06, "h": 0.05},
           {"text": "do", "x": 0.17, "y": 0.38, "w": 0.05, "h": 0.05},
           {"text": "not", "x": 0.23, "y": 0.38, "w": 0.07, "h": 0.05},
           {"text": "hold", "x": 0.31, "y": 0.38, "w": 0.09, "h": 0.05},
           {"text": "customer", "x": 0.41, "y": 0.38, "w": 0.17, "h": 0.05},
           {"text": "funds.", "x": 0.59, "y": 0.38, "w": 0.12, "h": 0.05}]}}


def qcard(i, **props):
    p = {"quote": {"text": "We do not hold customer funds.",
                   "reveal": [0.4, 1.4], "out": 5.8},
         "attribution": {"text": "FTX TERMS OF SERVICE"}}
    p.update(props)
    return shot(i, "QuoteCard", p, asset={"file": "memo.jpg"},
                asset_id="doc1", credit="FTX Terms of Service, 2022")


check("excerpt: a document QuoteCard with a legible excerpt passes",
      run(vs.check_quote_excerpt, [qcard(1, excerpt=EXC)], N, POOL) == [])
t = run(vs.check_quote_excerpt, [qcard(2, scan_chip=True)], N, POOL)
check("excerpt: the scan chip is retired from Episode 38",
      has(t, "scan_chip is retired"), t)
check("excerpt: a document QuoteCard without props.excerpt refuses",
      has(t, "carries no props.excerpt"), t)
bad = dict(EXC, crop={"x": 0.5, "y": 0.2, "w": 0.9, "h": 0.2})
t = run(vs.check_quote_excerpt, [qcard(3, excerpt=bad)], N, POOL)
check("excerpt: a crop outside the image refuses",
      has(t, "excerpt.crop"), t)
nocred = qcard(4, excerpt=EXC)
nocred["credit"] = ""
check("excerpt: the citation (credit) is kept",
      has(run(vs.check_quote_excerpt, [nocred], N, POOL), "citation"))
check("excerpt: Episode 37 keeps the S23 scan chip",
      run(vs.check_quote_excerpt, [qcard(2, scan_chip=True)], 37,
          POOL) == [])
t = run(vs.check_document_quote_format, [qcard(5, excerpt=EXC)], N, POOL)
check("excerpt: S23 document-quote format accepts the excerpt at E38",
      t == [], t)
t = run(vs.check_authored_copy,
        [qcard(6, excerpt=EXC, quote={"text": "We do not hold customer "
                                      "funds.", "copy": {
                                          "role": "quote",
                                          "polarity": "negative",
                                          "source_line": "We do not hold "
                                          "customer funds."}})],
        N)
check("excerpt: an excerpt quote counts as a cited document",
      not has(t, "cites no document"), t)
leaves, uncl = spc.classify_carried(qcard(7, excerpt=EXC, scan_chip=False))
check("excerpt: spec parity declares excerpt and scan_chip as data",
      uncl == [], uncl)

q = qcard(8, excerpt=EXC)
got = node(f"""
const m = await import({json.dumps(LAYOUT)});
const env = {{width: 1920, height: 1080, fps: 30}};
const q = {json.dumps(q)};
const out = {{}};
try {{
  const r = m.layoutShot(q, env);
  const bd = r.elements.find((e) => e.id === q.shot_id + ':backdrop');
  out.ex = bd.excerpt; out.photo = r.elements.some((e) => e.kind === 'photo');
  out.credit = r.elements.some((e) => e.kind === 'credit');
  const quote = r.elements.find((e) => e.role === 'quote' || (e.kind === 'text' && e.id.endsWith(':quote')));
  out.quoteY = quote ? quote.bbox.y : null;
}} catch (e) {{ out.err = e.message; }}
const tall = structuredClone(q); tall.props.excerpt.aspect = 0.8;
try {{ m.layoutShot(tall, env); out.tall = 'no throw'; }} catch (e) {{ out.tall = e.message; }}
const thin = structuredClone(q); for (const w of thin.props.excerpt.ocr.words) w.h = 0.01;
try {{ m.layoutShot(thin, env); out.thin = 'no throw'; }} catch (e) {{ out.thin = e.message; }}
const both = structuredClone(q); both.props.scan_chip = true;
try {{ m.layoutShot(both, env); out.both = 'no throw'; }} catch (e) {{ out.both = e.message; }}
console.log(JSON.stringify(out));
""")
ex = got.get("ex") or {}
bb = ex.get("bbox") or {}
check("excerpt layout: the panel is at least 40% of the frame width",
      bb.get("w", 0) >= 0.40 * 1920, got)
check("excerpt layout: the highlighted line is at least 30 px @1080",
      ex.get("lineH", 0) >= 30, got)
check("excerpt layout: centred, never a corner thumbnail",
      abs(bb.get("x", 0) + bb.get("w", 0) / 2 - 960) < 1, got)
check("excerpt layout: the scan is not the full-frame backing, credit kept",
      got.get("photo") is False and got.get("credit") is True, got)
check("excerpt layout: the quote seats below the excerpt",
      got.get("quoteY") is not None
      and got["quoteY"] >= bb.get("y", 0) + bb.get("h", 0), got)
check("excerpt layout: a tall narrow crop under the legible width throws",
      "legible minimum" in str(got.get("tall")), got)
check("excerpt layout: a highlighted line under 30 px throws",
      "legible" in str(got.get("thin")), got)
check("excerpt layout: excerpt + scan chip throws",
      "not both" in str(got.get("both")), got)

print(f"e38_delta_tests: {'ALL PASS' if not FAILS else 'FAIL'} "
      f"({RAN[0]} cases)")
sys.exit(1 if FAILS else 0)
