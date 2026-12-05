#!/usr/bin/env python3
"""Programme item (h) — truthful completion marker tests.

The defect (FRICTION 257): a golden regeneration run
wrote ALLDONE while five of its renders had failed — the
marker meant "the loop exited", and a false green was
relied on downstream. Pinned here, against
tools/completion_marker.py (the format's one marker
implementation) and tools/render_goldens.py:

  * a run whose every step succeeded and whose whole
    expected inventory exists writes ALLDONE.json — a
    JSON record carrying the per-step outcomes, not a
    bare boolean — and verify() passes it;
  * a planted failing step (the F257 shape: renders
    attempted, some failed) makes finalize REFUSE: no
    ALLDONE.json, a FAILURES.json naming the failed
    steps, exit 1 — and a stale ALLDONE.json from an
    earlier good run is removed by the failed re-run;
  * a missing expected output refuses even when every
    step reports ok (the inventory is re-derived);
  * verify() refuses every dishonest shape: a bare
    touched ALLDONE (the old marker), a marker whose
    step list contains a failure, counts that disagree
    with the step list, and a good marker whose expected
    output was deleted afterwards;
  * a run with zero recorded steps summarises nothing
    and refuses;
  * the CLI contract (the shape a shell driver calls)
    exits 0/1 truthfully;
  * render_goldens cannot-run path (a host with no
    node_modules) exits 3 and leaves a FAILURES marker
    naming the setup step — never a success marker.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import completion_marker as cm  # noqa: E402

fails = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


def _png(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n")


# --- the honest run ----------------------------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    outs = [d / f"G-{n}.png" for n in ("Alpha", "Beta")]
    for o in outs:
        _png(o)
    steps = [{"name": "G-Alpha", "ok": True},
             {"name": "G-Beta", "ok": True}]
    rc = cm.finalize(d, steps, outs)
    marker = d / cm.SUCCESS_NAME
    expect("an all-ok run with a complete inventory "
           "finalizes 0", rc == 0, f"rc={rc}")
    expect("ALLDONE.json is written", marker.is_file())
    doc = json.loads(marker.read_text()) if marker.is_file() \
        else {}
    expect("the marker carries the per-step outcomes, "
           "not a bare boolean",
           doc.get("status") == "complete"
           and doc.get("counts") == {"steps": 2, "ok": 2,
                                     "failed": 0}
           and [s["name"] for s in doc.get("steps", [])]
           == ["G-Alpha", "G-Beta"],
           f"got {doc}")
    expect("no FAILURES marker beside a good one",
           not (d / cm.FAILURE_NAME).exists())
    expect("verify() passes the honest marker",
           cm.verify(d, outs) == [],
           f"got {cm.verify(d, outs)}")

# --- the F257 shape: planted failing steps -----------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    names = ["G-DocPage", "G-DocPageBand", "G-DocPagePhoto",
             "G-DocPageQuote", "G-DocPageWide"]
    steps = [{"name": n, "ok": False,
              "detail": "LimitError: props.band is deleted"}
             for n in names]
    steps.append({"name": "G-NumberCard", "ok": True})
    outs = [d / "G-NumberCard.png"]
    _png(outs[0])
    # a stale success marker from an earlier run must not
    # survive this failed re-run
    (d / cm.SUCCESS_NAME).write_text("{}")
    rc = cm.finalize(d, steps, outs)
    expect("a run with five failed renders refuses "
           "(exit 1)", rc == 1, f"rc={rc}")
    expect("no ALLDONE.json survives a failed run",
           not (d / cm.SUCCESS_NAME).exists())
    fdoc = json.loads((d / cm.FAILURE_NAME).read_text())
    expect("FAILURES.json names every failed step",
           fdoc.get("status") == "failed"
           and fdoc.get("counts", {}).get("failed") == 5
           and [s["name"] for s in fdoc.get("steps", [])
                if not s["ok"]] == names,
           f"got {fdoc}")
    problems = cm.verify(d, outs)
    expect("verify() refuses a directory whose run "
           "failed", problems != []
           and any("FAILURES" in p for p in problems),
           f"got {problems}")

# --- a missing expected output refuses ----------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    present = d / "G-Alpha.png"
    _png(present)
    steps = [{"name": "G-Alpha", "ok": True},
             {"name": "G-Beta", "ok": True}]
    rc = cm.finalize(d, steps, [present, d / "G-Beta.png"])
    expect("steps ok but an expected output missing "
           "refuses (exit 1)", rc == 1, f"rc={rc}")
    fdoc = json.loads((d / cm.FAILURE_NAME).read_text())
    expect("the failure record names the missing output",
           fdoc.get("missing_outputs") == [str(d / "G-Beta.png")],
           f"got {fdoc.get('missing_outputs')}")

# --- zero steps summarises nothing --------------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    rc = cm.finalize(d, [], [])
    expect("a run with no recorded steps refuses",
           rc == 1 and not (d / cm.SUCCESS_NAME).exists(),
           f"rc={rc}")

# --- verify() refuses the dishonest shapes ------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    (d / cm.SUCCESS_NAME).write_bytes(b"")
    expect("verify() refuses a bare touched ALLDONE "
           "(the old marker shape)",
           cm.verify(d) != [])
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    forged = {"kind": "completion-marker", "version": 1,
              "status": "complete",
              "counts": {"steps": 2, "ok": 2, "failed": 0},
              "steps": [{"name": "a", "ok": True},
                        {"name": "b", "ok": False}],
              "expected_outputs": [], "missing_outputs": []}
    (d / cm.SUCCESS_NAME).write_text(json.dumps(forged))
    expect("verify() refuses a marker whose steps "
           "contain a failure under a complete status",
           cm.verify(d) != [])
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    forged = {"kind": "completion-marker", "version": 1,
              "status": "complete",
              "counts": {"steps": 9, "ok": 9, "failed": 0},
              "steps": [{"name": "a", "ok": True}],
              "expected_outputs": [], "missing_outputs": []}
    (d / cm.SUCCESS_NAME).write_text(json.dumps(forged))
    expect("verify() refuses counts that disagree with "
           "the step list", cm.verify(d) != [])
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    out = d / "G-Alpha.png"
    _png(out)
    cm.finalize(d, [{"name": "G-Alpha", "ok": True}], [out])
    out.unlink()
    expect("verify() refuses when an expected output "
           "vanished after the run",
           cm.verify(d, [out]) != [])

# --- the CLI contract ---------------------------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    out = d / "G-Alpha.png"
    _png(out)
    cli = str(HERE / "completion_marker.py")
    r = subprocess.run(
        [sys.executable, "-B", cli, "finalize", "--dir",
         str(d), "--step", "G-Alpha=ok", "--expect",
         str(out)], capture_output=True, text=True)
    expect("CLI finalize exits 0 on an honest run",
           r.returncode == 0,
           f"rc={r.returncode} err={r.stderr[-200:]}")
    r = subprocess.run(
        [sys.executable, "-B", cli, "verify", "--dir",
         str(d), "--expect", str(out)],
        capture_output=True, text=True)
    expect("CLI verify exits 0 on the honest marker",
           r.returncode == 0,
           f"rc={r.returncode} err={r.stderr[-200:]}")
    r = subprocess.run(
        [sys.executable, "-B", cli, "finalize", "--dir",
         str(d), "--step", "G-Alpha=fail:LimitError",
         "--expect", str(out)], capture_output=True,
        text=True)
    expect("CLI finalize exits 1 with a planted failure",
           r.returncode == 1,
           f"rc={r.returncode} err={r.stderr[-200:]}")
    r = subprocess.run(
        [sys.executable, "-B", cli, "verify", "--dir",
         str(d)], capture_output=True, text=True)
    expect("CLI verify exits 1 after the failed run",
           r.returncode == 1,
           f"rc={r.returncode} err={r.stderr[-200:]}")

# --- render_goldens cannot-run path --------------------------
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    host = d / "host"
    host.mkdir()
    out = d / "out"
    r = subprocess.run(
        [sys.executable, "-B",
         str(HERE / "render_goldens.py"), "--host",
         str(host), "--out", str(out)],
        capture_output=True, text=True)
    expect("render_goldens with a host that cannot "
           "render exits 3 (cannot-run)",
           r.returncode == 3,
           f"rc={r.returncode} out={r.stdout[-200:]}")
    expect("the cannot-run path leaves a FAILURES "
           "marker, never a success marker",
           (out / cm.FAILURE_NAME).is_file()
           and not (out / cm.SUCCESS_NAME).exists())

print()
if fails:
    print(f"completion_marker_negative_tests: "
          f"{len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("completion_marker_negative_tests: ALL PASS")
