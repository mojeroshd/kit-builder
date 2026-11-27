#!/usr/bin/env python3
"""v2.11 Batch 9 fixtures — Class J (items 36/37), K1
(item 40a), K2b (item 33), and the Batch 9 adoptions
(pool_src runtime copies; K2a runtime byte-write sites).

J-1  the Batch 0 §3.2 probe packet, verbatim, through
     the promoted library builder AND its CLI: the
     compressed atom earns S3 no match -> INCOMPLETE,
     no span, no midpoint; S4 starts on its first
     matched atom; S5 (shot-final, matched) ends at
     TOTAL_END.
J-2  shot-final sentence unmatched: INCOMPLETE, and the
     preceding span is NOT dragged to TOTAL_END.
J-3  positive: an all-matched packet seals cleanly
     (exit 0, windows tile [0, TOTAL_END]).
J-4  doubled asset on NON-credit shots caught by the
     guard itself, over the full documents.
J-5  unused pool asset caught by the guard itself.
J-6  clean pair: the guard flags nothing (an
     always-flag guard fails here).
J-7  item 36's M3 signal: an independent count over the
     raw source JSON, computed in this fixture outside
     the guard, agrees with the guard on J-4/J-5/J-6.
K1-1 the variable-indirection plant through the byte
     assertion (also in test_fix3_packet_csv; repeated
     here so this suite is self-contained) + csv_io
     stream/path byte shapes.
K1-2 the raw-import ban over the real tree + a planted
     raw-import file makes it fail.
K1-3 migrated constructions byte-identical to the
     pre-migration constructions on the same rows; the
     migrated modules import clean.
K2b-2 a sweep suite that cannot find its inputs
     records INCOMPLETE (exit 3), never a skip/PASS.
K2b-4 skip classification: no register entry BLOCKS;
     entry without decider BLOCKS; expired entry
     BLOCKS; named decider + unexpired expiry STANDS.
AD-1 the promoted pool generator consumes Batch 2's
     membership contract: unrecorded removal refuses
     (exit 1, nothing written); recorded removal
     applies.
AD-2 promoted builders' artifacts are byte-stable:
     CRLF-free, deterministic across runs, and a
     simulated platform translation of the same payload
     digests differently (the byte writer is
     load-bearing).
"""
import collections
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SYS_PY = REPO / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(SYS_PY))

import csv_io  # noqa: E402
import episode_build  # noqa: E402
from test_fix3_packet_csv import csv_ban_violations, \
    SCAN_DIRS, HELPER  # noqa: E402
from test_chart_sweep import classify_skip  # noqa: E402

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))


def W(word, start, end):
    return {"word": word, "start": start, "end": end}


PROBE_SENTENCES = [
    {"id": "S1", "text": "The bell rang twice at the opening."},
    {"id": "S2", "text": "Silver futures opened limit down."},
    {"id": "S3", "text": "At ten eighty."},
    {"id": "S4", "text": "Bids vanished in seconds."},
    {"id": "S5", "text": "The exchange closed early that day."},
]
PROBE_WORDS = [
    W("the", 0.0, 0.3), W("bell", 0.3, 0.7),
    W("rang", 0.7, 1.1), W("twice", 1.1, 1.5),
    W("at", 1.5, 1.7), W("the", 1.7, 1.9),
    W("opening", 1.9, 2.3),
    W("silver", 2.5, 2.9), W("futures", 2.9, 3.4),
    W("opened", 3.4, 3.8), W("limit", 3.8, 4.1),
    W("down", 4.1, 4.4),
    W("at $10.80.", 4.5, 6.5),
    W("bids", 6.8, 7.1), W("vanished", 7.1, 7.7),
    W("in", 7.7, 7.9), W("seconds", 7.9, 8.4),
    W("the", 8.6, 8.8), W("exchange", 8.8, 9.4),
    W("closed", 9.4, 9.9), W("early", 9.9, 10.3),
    W("that", 10.3, 10.6), W("day", 10.6, 11.0),
]
PROBE_TOTAL = 11.0


def _write_probe_packet(td):
    td = Path(td)
    body = " ".join(s["text"] for s in PROBE_SENTENCES)
    (td / "narration.md").write_text(
        f"# Fixture narration\n\n{body}\n", encoding="utf-8")
    with open(td / "narration-map.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["sentence_id", "paragraph_id",
                    "beat_id", "sentence"])
        for s in PROBE_SENTENCES:
            w.writerow([s["id"], "P1", "B1", s["text"]])
    (td / "words.json").write_text(json.dumps(PROBE_WORDS))
    return td


def _run_make_cues(td):
    return subprocess.run(
        [sys.executable, str(REPO / "scripts" / "make_cues.py"),
         "--map", str(Path(td) / "narration-map.csv"),
         "--narration", str(Path(td) / "narration.md"),
         "--asr-words", str(Path(td) / "words.json"),
         "--total-end", str(PROBE_TOTAL),
         "--out-dir", str(Path(td) / "out")],
        capture_output=True, text=True)


def j_fixtures():
    res = episode_build.build_cue_spans(
        PROBE_SENTENCES, PROBE_WORDS, PROBE_TOTAL)
    spans = {s["id"]: s for s in res["spans"]}
    check("J-1 incomplete names S3 only",
          [i["id"] for i in res["incomplete"]] == ["S3"],
          str(res["incomplete"]))
    check("J-1 S3 emits no span", "S3" not in spans)
    check("J-1 S4 starts on its first matched atom (6.8)",
          spans.get("S4", {}).get("span_start") == 6.8,
          str(spans.get("S4")))
    check("J-1 S1 tiles from 0.0, S2 window covers the "
          "gap honestly",
          spans["S1"]["span_start"] == 0.0
          and spans["S1"]["span_end"] == 2.5
          and spans["S2"]["span_start"] == 2.5
          and spans["S2"]["span_end"] == 6.8)
    check("J-1 S5 (shot-final, matched) ends at TOTAL_END",
          spans["S5"]["span_end"] == PROBE_TOTAL)
    check("J-1 no midpoint anywhere (no span starts at "
          "the S3 midpoint 5.5)",
          all(s["span_start"] != 5.5 and s["span_end"] != 5.5
              for s in res["spans"]))

    with tempfile.TemporaryDirectory() as td:
        _write_probe_packet(td)
        r = _run_make_cues(td)
        cues = json.loads(
            (Path(td) / "out" / "cues.json").read_text())
        check("J-1 CLI exits INCOMPLETE (3) on the probe",
              r.returncode == 3, r.stdout + r.stderr)
        check("J-1 CLI cues.json records the incomplete",
              [i["id"] for i in cues.get("incomplete", [])]
              == ["S3"])
        cli_spans = {s["id"]: s for s in cues["spans"]}
        proj = ("id", "text", "span_start", "span_end")
        check("J-1 CLI spans agree with the library call",
              {k: {f: v[f] for f in proj}
               for k, v in cli_spans.items()}
              == {k: {f: v[f] for f in proj}
                  for k, v in spans.items()},
              str(cli_spans))

    res2 = episode_build.build_cue_spans(
        [{"id": "A", "text": "Silver rallied hard."},
         {"id": "B", "text": "Nobody saw it coming."}],
        [W("silver", 0.0, 0.5), W("rallied", 0.5, 1.0),
         W("hard", 1.0, 1.4)], 5.0)
    check("J-2 shot-final unmatched records INCOMPLETE",
          [i["id"] for i in res2["incomplete"]] == ["B"])
    check("J-2 preceding span NOT dragged to TOTAL_END",
          len(res2["spans"]) == 1
          and res2["spans"][0]["span_end"] == 1.4,
          str(res2["spans"]))

    res3 = episode_build.build_cue_spans(
        [{"id": "A", "text": "Silver rallied hard."},
         {"id": "B", "text": "Banks closed early."}],
        [W("silver", 0.0, 0.5), W("rallied", 0.5, 1.0),
         W("hard", 1.0, 1.4), W("banks", 1.6, 2.0),
         W("closed", 2.0, 2.5), W("early", 2.5, 2.9)], 2.9)
    check("J-3 all-matched: no incomplete, tiles "
          "[0, TOTAL_END]",
          res3["incomplete"] == []
          and res3["spans"][0]["span_start"] == 0.0
          and res3["spans"][0]["span_end"]
          == res3["spans"][1]["span_start"]
          and res3["spans"][1]["span_end"] == 2.9)


def _independent_counts(shotlist, pool):
    counts = collections.Counter(
        s["asset_id"] for s in shotlist["shots"]
        if s.get("asset_id"))
    pool_ids = set((pool["assets"] or {}).keys()) \
        if isinstance(pool["assets"], dict) else \
        {a["asset_id"] for a in pool["assets"]}
    return (sorted(a for a, n in counts.items() if n > 1),
            sorted(a for a in pool_ids
                   if counts.get(a, 0) == 0))


def j_guard_fixtures():
    shotlist = {"shots": [
        {"shot_id": "X1", "template": "BarChart",
         "asset_id": "dup"},
        {"shot_id": "X2", "template": "LineChart",
         "asset_id": "dup"},
        {"shot_id": "X3", "template": "KineticStatement"}]}
    pool = {"assets": {"dup": {}, "solo": {}}}
    verdict = episode_build.asset_guard(shotlist, pool)
    check("J-4 doubled NON-credit asset caught by the "
          "guard itself", verdict["duplicates"] == ["dup"],
          str(verdict))
    check("J-5 unused pool asset caught by the guard "
          "itself", verdict["unused"] == ["solo"])
    clean_sl = {"shots": [
        {"shot_id": "Y1", "asset_id": "a1"},
        {"shot_id": "Y2", "asset_id": "a2"}]}
    clean_pool = {"assets": {"a1": {}, "a2": {}}}
    clean = episode_build.asset_guard(clean_sl, clean_pool)
    check("J-6 clean pair flags nothing",
          clean == {"duplicates": [], "unused": []})
    for name, sl, pl in (("J-4/5", shotlist, pool),
                         ("J-6", clean_sl, clean_pool)):
        ind = _independent_counts(sl, pl)
        got = episode_build.asset_guard(sl, pl)
        check(f"J-7 independent count agrees ({name})",
              (got["duplicates"], got["unused"]) == ind,
              f"guard={got} independent={ind}")


def k1_fixtures():
    lt = "\r\n"
    buf = io.StringIO()
    w = csv.DictWriter(buf, ["a", "b"], lineterminator=lt)
    w.writeheader()
    w.writerow({"a": "1", "b": "2"})
    check("K1-1 indirection plant emits CRLF bytes",
          b"\r\n" in buf.getvalue().encode())
    sbuf = io.StringIO()
    csv_io.write_csv(sbuf, ["a", "b"], [{"a": "1", "b": "2"}])
    check("K1-1 csv_io stream form is LF-only",
          b"\r" not in sbuf.getvalue().encode()
          and sbuf.getvalue() == "a,b\n1,2\n")
    check("K1-2 ban over the real tree is clean",
          csv_ban_violations(SCAN_DIRS, allow={HELPER}) == [])
    with tempfile.TemporaryDirectory() as td:
        plant = Path(td) / "planted.py"
        plant.write_text("import csv\n\nX = 1\n")
        check("K1-2 planted raw import makes the ban fail",
              len(csv_ban_violations([td])) == 1)
        plant.write_text("import json\n\nX = 1\n")
        check("K1-2 clean plant passes the ban",
              csv_ban_violations([td]) == [])
    rows = [{"claim_id": "C1", "quantities_v2_json": "{}"},
            {"claim_id": "C2", "quantities_v2_json": "[]"}]
    fields = ["claim_id", "quantities_v2_json"]
    old = io.StringIO()
    ow = csv.DictWriter(old, fields, lineterminator="\n")
    ow.writeheader()
    for r in rows:
        ow.writerow(r)
    new = io.StringIO()
    csv_io.write_csv(new, fields, rows)
    check("K1-3 migrated construction byte-identical",
          old.getvalue() == new.getvalue())
    ok = True
    detail = ""
    for mod in ("front_quantities", "front_text",
                "evidence_tools", "front_handoff",
                "front_handoff_v2", "front_research",
                "ledger_quantity_cues", "research_bridge"):
        try:
            importlib.import_module(mod)
        except Exception as exc:  # noqa: BLE001
            ok = False
            detail = f"{mod}: {exc}"
    check("K1-3 migrated SYSTEM modules import clean",
          ok, detail)
    try:
        spec = importlib.util.spec_from_file_location(
            "unexpected_text_scan",
            REPO / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
            / "unexpected_text_scan.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        check("K1-3 FROZEN TSV reader imports clean "
              "(csv_io by file location)", True)
    except Exception as exc:  # noqa: BLE001
        check("K1-3 FROZEN TSV reader imports clean "
              "(csv_io by file location)", False, str(exc))


def k2b_fixtures():
    with tempfile.TemporaryDirectory() as td:
        bare = Path(td) / "scripts"
        bare.mkdir()
        (bare / "test_chart_sweep.py").write_bytes(
            (REPO / "scripts" / "test_chart_sweep.py")
            .read_bytes())
        r = subprocess.run(
            [sys.executable, str(bare / "test_chart_sweep.py")],
            capture_output=True, text=True)
        check("K2b-2 missing inputs record INCOMPLETE "
              "(exit 3), never a pass",
              r.returncode == 3 and "INCOMPLETE" in r.stdout,
              f"rc={r.returncode} out={r.stdout[:200]}")
    today = "2026-11-26"
    check("K2b-4 skip without a register entry BLOCKS",
          classify_skip(None, today) == "BLOCKS")
    check("K2b-4 entry without a decider BLOCKS",
          classify_skip({"expiry": "2027-01-01"}, today)
          == "BLOCKS")
    check("K2b-4 expired entry BLOCKS",
          classify_skip({"decided_by": "owner",
                         "expiry": "2026-01-01"}, today)
          == "BLOCKS")
    check("K2b-4 named decider + unexpired expiry STANDS",
          classify_skip({"decided_by": "owner",
                         "expiry": "2027-01-01"}, today)
          == "STANDS")


def adoption_fixtures():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        current = {"assets": [{"asset_id": "a1"},
                              {"asset_id": "a2"}]}
        proposed = {"assets": [{"asset_id": "a1"},
                               {"asset_id": "a3"}]}
        for name, obj in (("current", current),
                          ("proposed", proposed)):
            (td / f"{name}.json").write_text(json.dumps(obj))
        out = td / "pool-src.json"
        r = subprocess.run(
            [sys.executable,
             str(REPO / "scripts" / "gen_pool_src.py"),
             "--current", str(td / "current.json"),
             "--proposed", str(td / "proposed.json"),
             "--out", str(out)],
            capture_output=True, text=True)
        check("AD-1 unrecorded removal REFUSES (exit 1, "
              "nothing written)",
              r.returncode == 1 and not out.exists()
              and "REFUSED" in r.stdout,
              f"rc={r.returncode} {r.stdout[:200]}")
        (td / "deletions.json").write_text(json.dumps([
            {"asset_id": "a2", "by": "fixture",
             "date": "2026-11-26", "reason": "plant"}]))
        r = subprocess.run(
            [sys.executable,
             str(REPO / "scripts" / "gen_pool_src.py"),
             "--current", str(td / "current.json"),
             "--proposed", str(td / "proposed.json"),
             "--deletions", str(td / "deletions.json"),
             "--out", str(out)],
            capture_output=True, text=True)
        data = out.read_bytes() if out.exists() else b""
        expect = json.dumps(proposed, indent=1,
                            ensure_ascii=False).encode()
        check("AD-1 recorded removal applies, bytes are "
              "the byte-writer shape",
              r.returncode == 0 and data == expect,
              f"rc={r.returncode} {r.stdout[:200]}")

    with tempfile.TemporaryDirectory() as td:
        _write_probe_packet(td)
        _run_make_cues(td)
        first = {n: hashlib.sha256(
            (Path(td) / "out" / n).read_bytes()).hexdigest()
            for n in ("cues.json", "captions.srt")}
        raw = {n: (Path(td) / "out" / n).read_bytes()
               for n in first}
        _run_make_cues(td)
        second = {n: hashlib.sha256(
            (Path(td) / "out" / n).read_bytes()).hexdigest()
            for n in first}
        check("AD-2 promoted artifacts CRLF-free",
              all(b"\r" not in v for v in raw.values()))
        check("AD-2 promoted artifacts deterministic",
              first == second)
        simulated = raw["cues.json"].replace(b"\n", b"\r\n")
        check("AD-2 simulated platform translation "
              "digests differently (byte writer is "
              "load-bearing)",
              hashlib.sha256(simulated).hexdigest()
              != first["cues.json"])


def main():
    j_fixtures()
    j_guard_fixtures()
    k1_fixtures()
    k2b_fixtures()
    adoption_fixtures()
    failed = [n for n, ok in CHECKS if not ok]
    print(f"BATCH9: {len(CHECKS) - len(failed)}/"
          f"{len(CHECKS)} checks passed")
    if failed:
        print("FAILED:", "; ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
