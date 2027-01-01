#!/usr/bin/env python3
"""broadcast_standard_tests.py — the broadcast standard (owner order
2026-12-31; hard from Episode 38, E37 and earlier sealed and never
re-judged) blocks what it promises and only that.

Planted defects that must FAIL through the real functions:
  1. AUDIO: a segment in another voice/style fails the voice lock
     (voice_hygiene + voice_dispatch); a per-segment VO chain record
     fails; the one VO chain runs through ffmpeg to the channel
     target; "11/12" is spoken "eleven-twelve" and technical
     abbreviations expand (case-sensitively); music acts out of order
     / a loud breath / 5 acts refuse, the act automation measures
     0 / -3 / +1 / -18 dB on a real tone; slap/shutter/whoosh SFX,
     unmotivated, on-the-cut or loud SFX refuse, a subtle motivated UI
     SFX passes.
  2. COPY: a callout without authored copy, a mid-phrase narration
     slice, a non-verbatim quote, a dropped negation, a positive
     stamp reading negative, a check over "NOT QUALIFIED", a cross
     over a positive line all refuse; layout refuses a negative node
     without the cross and tags the icon with its polarity.
  3. CHARTS: a comparison with no axis unit, a "+25%" bar, a count
     that is not the bars drawn, a mirrored actor order between
     shots, a flip flag, a box-beam / waves / conference-circle
     metaphor, placeholder nodes, 1 or 4 hero diagrams and an untimed
     quote refuse; the credit bbox rule runs in geometry_check from
     Episode 38.
  Era: the same defects at Episode 37 produce no finding.
"""
import json
import math
import re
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
import music_bed as mb  # noqa: E402
import voice_hygiene as vh  # noqa: E402
import voice_dispatch as vd  # noqa: E402
from audioflow import spoken  # noqa: E402

FAILS = []
RAN = [0]
N = vs.BROADCAST_STANDARD_FROM_EPISODE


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


check("era key: Episode 38", N == 38, N)

# ------------------------------------------------------ 1. AUDIO
seg = {"status": "DISPATCH", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "style": "Investigative, conversational"}
ok = vh.voice_lock([dict(seg, part=1), dict(seg, part=2),
                    {"status": "OK", "part": 1}])
check("voice lock: one voice/model/style passes", ok["verdict"] == "PASS",
      ok)
bad = vh.voice_lock([dict(seg, part=1), dict(seg, part=2, voice="Puck")])
check("voice lock: a second voice id fails",
      bad["verdict"] == "FAIL" and "voice" in bad["problems"][0], bad)
bad = vh.voice_lock([dict(seg, part=1),
                     dict(seg, part=2, style="Urgent")])
check("voice lock: a differing style fails", bad["verdict"] == "FAIL")
check("voice lock: no segments fails",
      vh.voice_lock([])["verdict"] == "FAIL")
spec = {"model": seg["model"], "voice": "Charon",
        "parts": [{"part": 1, "style": "A"}, {"part": 2, "style": "B"}]}
why = vd.voice_lock_refusal(spec, [], spec["parts"][0])
check("voice dispatch: a plan varying style per part refuses",
      why is not None and "locked voice session" in why, why)
spec["parts"][1]["style"] = "A"
check("voice dispatch: a locked plan dispatches",
      vd.voice_lock_refusal(spec, [], spec["parts"][0]) is None)
why = vd.voice_lock_refusal(spec, [dict(seg, style="A", voice="Kore")],
                            spec["parts"][0])
check("voice dispatch: a journal in another voice refuses",
      why is not None)

check("VO chain: per-segment scope refuses",
      any("whole_vo" in p for p in vh.vo_chain_problems(
          {"scope": "segment", "chain_id": vh.VO_CHAIN_ID,
           "loudness_target_lufs": vh.VO_LOUDNESS_TARGET_LUFS})))
check("VO chain: another target refuses",
      any("target" in p for p in vh.vo_chain_problems(
          {"scope": "whole_vo", "chain_id": vh.VO_CHAIN_ID,
           "loudness_target_lufs": -23.0})))
check("VO chain: no record refuses", vh.vo_chain_problems(None) != [])

with tempfile.TemporaryDirectory() as td:
    src, dst = Path(td) / "vo.wav", Path(td) / "vo-master.wav"
    with wave.open(str(src), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000)
        frames = bytearray()
        for n in range(48000 * 4):
            x = 0.3 * math.sin(2 * math.pi * 180 * n / 48000) * (
                1.0 if (n // 24000) % 2 == 0 else 0.0)
            frames += int(x * 32767).to_bytes(2, "little", signed=True)
        w.writeframes(bytes(frames))
    rec = vh.apply_vo_chain(src, dst)
    check("VO chain: whole-VO record passes its own check",
          vh.vo_chain_problems(rec) == [], vh.vo_chain_problems(rec))
    r = subprocess.run(["ffmpeg", "-i", str(dst), "-af",
                        "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    mins = re.search(r"mean_volume: (\S+)", r)
    check("VO chain: room tone fills the pauses (no digital silence)",
          "-inf" not in r and mins is not None, r[-300:])

d = spoken.tts_delivery("the 11/12 window at 3 bps, the SEC said",
                        spoken.channel_aliases())
check("TTS: '11/12' is spoken in its hyphen form",
      "eleven-twelve" in d["text"] and not d["unknown"], d)
check("TTS: abbreviations expand from the maintained table",
      "basis points" in d["text"] and "S E C" in d["text"], d["text"])
d2 = spoken.tts_delivery("a 30 sec clip", spoken.channel_aliases())
check("TTS: abbreviation match is case-sensitive ('sec' untouched)",
      "sec" in d2["text"] and "S E C" not in d2["text"], d2["text"])
d3 = spoken.tts_delivery("on 11/12/2022", spoken.channel_aliases())
check("TTS: a slash date with a year stays unresolved (never guessed)",
      bool(d3["unknown"]), d3)

ACTS = [{"role": "hook", "start": 0, "gain_db": 0},
        {"role": "build", "start": 5, "gain_db": -3},
        {"role": "tension", "start": 10, "gain_db": 1},
        {"role": "breath", "start": 15, "gain_db": -18,
         "covers": "casualties"}]
check("acts: hook/build/tension/breath passes",
      mb.validate_acts(ACTS, 20) == [], mb.validate_acts(ACTS, 20))
check("acts: 3 acts (no tension) pass",
      mb.validate_acts([ACTS[0], ACTS[1], ACTS[3]], 20) == [])
check("acts: out of order refuses",
      mb.validate_acts([ACTS[0], ACTS[2], ACTS[1], ACTS[3]], 20) != [])
check("acts: a loud breath refuses",
      mb.validate_acts(ACTS[:3] + [dict(ACTS[3], gain_db=-6)], 20) != [])
check("acts: a breath not on casualties/closing refuses",
      mb.validate_acts(ACTS[:3] + [dict(ACTS[3], covers="intro")], 20)
      != [])
check("acts: 5 acts refuse",
      mb.validate_acts(ACTS + [dict(ACTS[3], start=18)], 20) != [])
check("acts: missing music_acts refuses", mb.validate_acts(None, 20) != [])
check("acts: silent breath passes",
      mb.validate_acts(ACTS[:3] + [{"role": "breath", "start": 15,
                                    "silent": True,
                                    "covers": "closing"}], 20) == [])
with tempfile.TemporaryDirectory() as td:
    tone, out = Path(td) / "t.wav", Path(td) / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "sine=f=440:d=20:sample_rate=48000", str(tone)],
                   check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tone), "-af",
                    mb.act_volume_filter(ACTS), str(out)], check=True)
    lv = []
    for a, b in ((1, 4), (6, 9), (11, 14), (16, 19)):
        e = subprocess.run(["ffmpeg", "-ss", str(a), "-t", str(b - a), "-i",
                            str(out), "-af", "volumedetect", "-f", "null",
                            "-"], capture_output=True, text=True).stderr
        lv.append(float(re.search(r"mean_volume: (\S+) dB", e).group(1)))
    rel = [round(x - lv[0], 1) for x in lv]
    check("acts: automation measures 0/-3/+1/-18 dB on a real tone",
          all(abs(r - w) <= 0.3 for r, w in zip(rel, (0, -3, 1, -18))), rel)

FX = {"kind": "ui", "name": "soft tick", "motivated_by": "counter lands",
      "at": 2.0, "gain_db": -22}
check("sfx: one subtle motivated UI effect passes",
      run(vs.check_sfx_policy, [shot(1, "NumberCard2", {}, sfx=[FX])], N)
      == [])
for name, fx in (("slap", dict(FX, name="chapter slap")),
                 ("shutter", dict(FX, name="camera shutter")),
                 ("whoosh", dict(FX, kind="scene", name="whoosh")),
                 ("unmotivated", dict(FX, motivated_by="")),
                 ("on the cut", dict(FX, at=0.0)),
                 ("too loud", dict(FX, gain_db=-6)),
                 ("kind", dict(FX, kind="music"))):
    check(f"sfx: {name} refuses",
          run(vs.check_sfx_policy, [shot(1, "NumberCard2", {}, sfx=[fx])],
              N) != [])
check("sfx: no declared effects passes",
      run(vs.check_sfx_policy, [shot(1, "NumberCard2", {})], N) == [])
check("sfx: Episode 37 is never re-judged",
      run(vs.check_sfx_policy, [shot(1, "NumberCard2", {},
                                     sfx=[dict(FX, name="slap")])], 37)
      == [])

v = vs.Violations()
vs.check_voice_continuity(v, N, [dict(seg, part=1),
                                 dict(seg, part=2, voice="Puck")],
                          None, False)
check("validator: voice lock + missing VO chain refuse from Episode 38",
      has([f["text"] for f in v.findings], "voice lock")
      and has([f["text"] for f in v.findings], "VO chain"))
check("validator: music_acts missing refuses",
      has(run(vs.check_music_acts, {}, [shot(1, "PhotoCard", {})], N),
          "music_acts"))

# ------------------------------------------------------- 2. COPY
CUES = {"C1": {"text": "The exchange said customer funds were not "
                       "touched, and the auditors never checked."},
        "C2": {"text": "He wrote that it had an allow negative flag."}}
CP = {"role": "headline", "polarity": "neutral"}


def cshot(props, cue="C1", tpl="KineticStatement", **extra):
    return shot(1, tpl, props, narration={"cue_id": cue}, **extra)


t = run(vs.check_authored_copy,
        [cshot({"statement": {"text": "FUNDS UNTOUCHED"}})], N, CUES)
check("copy: a callout without authored copy refuses",
      has(t, "carries no authored copy"), t)
t = run(vs.check_authored_copy,
        [cshot({"caption": {"text": "customer funds were",
                            "copy": CP}})], N, CUES)
check("copy: a mid-phrase narration slice refuses", has(t, "sliced"), t)
t = run(vs.check_authored_copy,
        [cshot({"caption": {"text": "and the auditors never checked",
                            "copy": dict(CP, polarity="negative")}})],
        N, CUES)
check("copy: a whole spoken clause is not a slice", t == [], t)
t = run(vs.check_authored_copy,
        [cshot({"statement": {"text": "NO AUDIT", "copy": dict(
            CP, polarity="negative")}})], N, CUES)
check("copy: authored headline passes", t == [], t)
t = run(vs.check_authored_copy,
        [cshot({"quote": {"text": "allow negative flag", "copy": {
            "role": "quote", "polarity": "neutral",
            "source_line": "Alameda could run a negative balance"}},
            "scan_chip": True}, cue="C2", tpl="QuoteCard")], N, CUES)
check("copy: a quote not verbatim in its source line refuses",
      has(t, "not verbatim"), t)
t = run(vs.check_authored_copy,
        [cshot({"quote": {"text": "an allow negative flag", "copy": {
            "role": "quote", "polarity": "neutral",
            "source_line": "it had an allow negative flag in its code"}},
            "scan_chip": True}, cue="C2", tpl="QuoteCard")], N, CUES)
check("copy: a verbatim cited quote passes", t == [], t)
check("copy: Episode 37 is never re-judged",
      run(vs.check_authored_copy,
          [cshot({"statement": {"text": "customer funds were"}})], 37,
          CUES) == [])

t = run(vs.check_copy_polarity, [cshot({"card": {
    "title": "FUNDS TOUCHED", "copy": {
        "role": "status", "polarity": "neutral",
        "source_line": "customer funds were not touched"}}})], N)
check("polarity: a dropped negation refuses", has(t, "drops the negation"),
      t)
t = run(vs.check_copy_polarity, [cshot({"card": {
    "title": "FUNDS NOT TOUCHED", "copy": {
        "role": "status", "polarity": "negative",
        "source_line": "customer funds were not touched"}}})], N)
check("polarity: the negation preserved verbatim passes", t == [], t)
t = run(vs.check_copy_polarity, [cshot({"card": {
    "title": "QUALIFIED", "copy": {"role": "status",
                                   "polarity": "negative"}}})], N)
check("polarity: a negative stamp with no negative word refuses",
      has(t, "polarity mismatch"), t)
t = run(vs.check_copy_polarity, [cshot({"card": {
    "title": "MISSING RECORDS", "copy": {"role": "status",
                                         "polarity": "positive"}}})], N)
check("polarity: positive copy reading negative refuses",
      has(t, "polarity mismatch"), t)
DG = {"layout": "chain", "nodes": [
    {"text": "AUDIT", "sub": "NOT QUALIFIED", "icon": "check"},
    {"text": "LICENCE", "sub": "VERIFIED", "icon": "cross"},
    {"text": "RESERVES", "sub": "MISSING", "icon": "cross",
     "polarity": "negative"},
    {"text": "FILING", "sub": "ON TIME", "icon": "check",
     "polarity": "positive"}]}
t = run(vs.check_copy_polarity, [cshot({"diagram": DG})], N)
check("polarity: a check over NOT QUALIFIED refuses",
      has(t, "node 0") and has(t, "under a check mark"), t)
check("polarity: a cross over a positive line refuses", has(t, "node 1"), t)
check("polarity: correct red cross / gold check pass",
      not has(t, "node 2") and not has(t, "node 3"), t)

LAYOUT_PROBE = r"""
import('%s').then((m) => {
  const mk = (nodes) => ({shot_id: 'E38_01', template: 'KineticStatement',
    start: 0, end: 7, duration_s: 7, asset: {file: 'x.jpg'},
    props: {statement: {text: 'NO RESERVES', groups: [{text: 'NO RESERVES', at: 0.3}],
      zone: 'center', reveal: [0.05, 0.5], out: 7, headline: true},
      diagram: {layout: 'chain', title: 'THE CHECKS', titleAt: 0.1, purpose: 'flow',
        nodes, steps: [0.3, 1.5, 2.7], edges: [{from: 0, to: 1, at: 1.5}, {from: 1, to: 2, at: 2.7}], out: 7}}});
  const out = {};
  try {
    const sh = m.layoutShot(mk([{text: 'AUDIT', sub: 'PASSED', icon: 'check', polarity: 'positive'},
      {text: 'LICENCE', sub: 'ON FILE', icon: 'check', polarity: 'positive'},
      {text: 'RESERVES', sub: 'MISSING', icon: 'cross', polarity: 'negative'}]), {width: 1920, height: 1080, fps: 30});
    out.ok = sh.elements.filter((e) => e.kind === 'icon').map((e) => e.polarity);
  } catch (e) { out.ok = 'THREW ' + e.message; }
  try {
    m.layoutShot(mk([{text: 'AUDIT', sub: 'PASSED', icon: 'check', polarity: 'positive'},
      {text: 'LICENCE', sub: 'ON FILE', icon: 'check'},
      {text: 'RESERVES', sub: 'MISSING', icon: 'bank', polarity: 'negative'}]), {width: 1920, height: 1080, fps: 30});
    out.bad = 'no throw';
  } catch (e) { out.bad = e.message; }
  console.log(JSON.stringify(out));
});
""" % (ROOT / "src" / "layout.mjs").as_uri()
pr = subprocess.run(["node", "-e", LAYOUT_PROBE], capture_output=True,
                    text=True)
try:
    got = json.loads(pr.stdout.strip().splitlines()[-1])
except (ValueError, IndexError):
    got = {"ok": pr.stderr[-400:], "bad": ""}
check("layout: polarity nodes lay out with check/cross icons tagged",
      got.get("ok") == ["positive", "positive", "negative"], got)
check("layout: a negative node without the cross mark throws",
      "carries the cross mark" in str(got.get("bad")), got)

# ------------------------------------------------------ 3. CHARTS
CMP = {"mode": "bars", "title": "ESTIMATE VS ACTUAL · $B", "items": [
    {"label": "ESTIMATE", "value": 100, "text": "100", "at": 0.4},
    {"label": "ACTUAL", "value": 125, "text": "125", "at": 2.0}]}
check("charts: baseline vs total with an axis unit passes",
      run(vs.check_chart_scale, [shot(1, "NumberCard2", {"compare": CMP})],
          N) == [])
t = run(vs.check_chart_scale, [shot(1, "NumberCard2", {"compare": dict(
    CMP, title="ESTIMATE VS ACTUAL")})], N)
check("charts: no axis unit refuses", has(t, "axis unit"), t)
t = run(vs.check_chart_scale, [shot(1, "NumberCard2", {"compare": dict(
    CMP, items=[{"label": "BASE", "value": 100, "text": "100%"},
                {"label": "OVERESTIMATE", "value": 25, "text": "+25%"}])})],
    N)
check("charts: a '+25%' delta bar refuses (100 vs 125)", has(t, "100 vs 125"),
      t)
t = run(vs.check_chart_scale, [shot(1, "NumberCard2", {"compare": dict(
    CMP, title="THREE LENDERS · $B")})], N)
check("charts: a stated count unequal to the bars drawn refuses",
      has(t, "counts 3"), t)
t = run(vs.check_chart_scale, [shot(1, "NumberCard2", {"compare": dict(
    CMP, title="TWO LENDERS · $B")})], N)
check("charts: a stated count equal to the bars passes", t == [], t)
t = run(vs.check_chart_scale, [shot(1, "WaterfallChart2", {"chart": {
    "start": {"label": "START", "value": 10, "valueText": "10"},
    "steps": [{"label": "RISE", "value": 2, "valueText": "+20%"}]},
    "source": "x · $B"})], N)
check("charts: waterfall steps are deltas by design (exempt)", t == [], t)


def hero(i, accounts, lid=None):
    ch = {"kind": "ledger", "accounts": [{"label": a} for a in accounts]}
    if lid:
        ch["ledger_id"] = lid
    return shot(i, "HeroObject", {"chart": ch})


SL = {"spatial_lock": {"order": ["CUSTOMERS", "ALAMEDA", "ESTATE"],
                       "map": "north_up"}}
ok_shots = [hero(1, ["CUSTOMERS", "ALAMEDA"]),
            hero(2, ["CUSTOMERS", "ALAMEDA", "ESTATE"])]
check("spatial: consistent left-right order passes",
      run(vs.check_spatial_lock, SL, ok_shots, N) == [])
t = run(vs.check_spatial_lock, SL, [hero(1, ["CUSTOMERS", "ALAMEDA"]),
                                    hero(2, ["ALAMEDA", "CUSTOMERS"])], N)
check("spatial: a diagram mirrored between shots refuses",
      has(t, "mirror"), t)
t = run(vs.check_spatial_lock, {}, ok_shots, N)
check("spatial: no spatial_lock declared refuses", has(t, "spatial_lock"), t)
t = run(vs.check_spatial_lock, SL, [shot(1, "PhotoCard", {"flip": True})], N)
check("spatial: a flip flag refuses", has(t, "never mirror"), t)
t = run(vs.check_spatial_lock, SL, [shot(1, "MapShot", {"rotation": 180})],
        N)
check("spatial: a rotated map refuses under north_up", has(t, "north-up"), t)

for what, s_ in (
        ("box-beam", shot(1, "KineticStatement", {"motif": "snapping hollow box beam"})),
        ("waves", shot(1, "KineticStatement", {"motif": "water waves under the bridge"})),
        ("conference circles", shot(1, "KineticStatement", {
            "diagram": {"purpose": "empty conference circles"}})),
        ("placeholder nodes", shot(1, "KineticStatement", {"diagram": {
            "layout": "web", "nodes": [{"text": "PERSON"}, {"text": "?"}]}})),
        ("envelope for voicemail", shot(1, "KineticStatement", {"diagram": {
            "nodes": [{"text": "VOICEMAIL", "icon": "envelope"}]}}))):
    check(f"metaphor: {what} refuses",
          run(vs.check_generic_metaphors, [s_], N, {}) != [])
check("metaphor: named parties pass",
      run(vs.check_generic_metaphors, [shot(1, "KineticStatement", {
          "diagram": {"nodes": [{"text": "ALAMEDA"}, {"text": "FTX"}]}})],
          N, {}) == [])

Q = shot(3, "QuoteCard", {"quote": {"text": "x", "sync": {
    "cue": "C2", "word": "allow"}}}, asset_id="doc-1")
good = [hero(1, ["A", "B"], "ledger-1"), hero(2, ["A", "B"], "ledger-1"),
        hero(4, ["C", "D"], "flow-2"), Q]
check("hero: 2 hero diagrams + a timed quote passes",
      run(vs.check_hero_anchor, good, N, CUES) == [],
      run(vs.check_hero_anchor, good, N, CUES))
t = run(vs.check_hero_anchor, good[:2] + [Q], N, CUES)
check("hero: a single hero diagram refuses", has(t, "hero diagram"), t)
t = run(vs.check_hero_anchor, good + [hero(5, ["E", "F"], "h3"),
                                      hero(6, ["G", "H"], "h4")], N, CUES)
check("hero: 4 hero diagrams refuse", has(t, "hero diagram"), t)
t = run(vs.check_hero_anchor, good[:3] + [shot(3, "QuoteCard", {
    "quote": {"text": "x"}}, asset_id="doc-1")], N, CUES)
check("hero: an untimed quote refuses", has(t, "not timed"), t)
t = run(vs.check_hero_anchor, good[:3] + [shot(3, "QuoteCard", {
    "quote": {"text": "x", "sync": {"cue": "C2", "word": "bankrupt"}}},
    asset_id="doc-1")], N, CUES)
check("hero: a quote timed to an unspoken word refuses",
      has(t, "not spoken"), t)
check("hero: Episode 37 is never re-judged",
      run(vs.check_hero_anchor, good[:1], 37, CUES) == [])

with tempfile.TemporaryDirectory() as td:
    gp = json.loads((ROOT / "goldens" / "golden-props.json").read_text())
    gp["episode"] = "e38-probe"
    p38 = Path(td) / "g38.json"
    p38.write_text(json.dumps(gp))
    r = subprocess.run(["node", str(HERE / "geometry_check.mjs"), str(p38)],
                       capture_output=True, text=True)
    check("geometry: goldens keep credits in the title-safe corner clear "
          "of geometry at Episode 38", r.returncode == 0, r.stderr[-500:])
    src = (HERE / "geometry_check.mjs").read_text()
    check("geometry: credit bbox rule is wired from Episode 38",
          "BROADCAST_FROM_EPISODE = 38" in src
          and "credit collides with" in src)

print(f"broadcast_standard_tests: {'ALL PASS' if not FAILS else 'FAIL'} "
      f"({RAN[0]} cases)")
sys.exit(1 if FAILS else 0)
