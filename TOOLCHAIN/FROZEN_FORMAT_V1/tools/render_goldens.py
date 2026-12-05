#!/usr/bin/env python3
"""FROZEN FORMAT — the golden render driver (programme
item (h); FRICTION 257).

THE DEFECT THIS CLOSES: golden regeneration used to run
as an ad-hoc script in the pilot host. In the v2.12
admission render, all five DocPage goldens failed
(LimitError: props.band is deleted) and the loop still
wrote its ALLDONE marker and exited 0 — the marker meant
"loop exited", and the false green was relied on
downstream. The v2.12 round fixed that script by
convention; this driver is the in-repo harness the
convention pointed at, and its completion record is
written by tools/completion_marker.py — the format's one
truthful-marker implementation — so the marker can only
ever mean "every registered golden rendered and its PNG
exists".

WHAT IT DOES:
  * reads the registry (goldens/goldens.json): the
    expected inventory is exactly its file set;
  * copies the host project (node_modules symlinked,
    the caller's project is never modified), syncs the
    library in (tools/sync_library.py, the edge-grid
    tier-2 mechanism), and writes the host's data.json
    from goldens/golden-props.json;
  * renders one still per registered golden through the
    host, each render individually attempted and recorded
    (a render that throws is a failed STEP, never a
    crashed loop that loses the other verdicts);
  * finalizes via completion_marker.finalize: ALLDONE
    .json (with the per-golden outcomes inside) only when
    every golden rendered AND every registered PNG
    exists in --out; otherwise FAILURES.json naming the
    failed goldens and exit 1. A run that cannot start
    (no host node_modules, sync failure) writes FAILURES
    .json naming the setup step and exits 3 — cannot-run
    is distinct from ran-and-failed, and neither is ever
    a success marker.

The host must carry the golden assets in its public/img
(the standing pilot host does — it is the golden venue).
Registering the rendered set (copying PNGs into goldens/
and updating goldens.json hashes) stays the recorded
library-version step it has always been; this driver
proves the render, it does not register it.

Usage:
  python3 -B tools/render_goldens.py --host PILOT_HOST \
      --out RENDER_DIR [--goldens-dir DIR] [--frame N]

Exit 0 = every registered golden rendered, inventory
complete, truthful marker written. Exit 1 = the run
completed with failures (named in FAILURES.json).
Exit 3 = the run could not start.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import completion_marker as cm  # noqa: E402

HERE = Path(__file__).resolve().parent
FF = HERE.parent
SYNC = HERE / "sync_library.py"

RENDER_MJS = """
import { bundle } from '@remotion/bundler';
import { renderStill, getCompositions } from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';
const outDir = process.argv[2];
const frame = Number(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.tsx') });
const comps = await getCompositions(serveUrl);
const data = JSON.parse(fs.readFileSync('src/data.json', 'utf8'));
const wanted = new Map(data.goldens.map((g) => [g.id, g]));
const results = [];
for (const comp of comps) {
  if (!wanted.has(comp.id)) continue;
  try {
    await renderStill({ composition: comp, serveUrl, frame,
                        output: path.join(outDir, comp.id + '.png') });
    results.push({ id: comp.id, ok: true, error: '' });
    console.log('rendered', comp.id);
  } catch (e) {
    results.push({ id: comp.id, ok: false,
                   error: String(e && e.message || e).slice(0, 400) });
    console.log('FAILED', comp.id);
  }
}
for (const id of wanted.keys()) {
  if (!results.some((r) => r.id === id)) {
    results.push({ id, ok: false,
                   error: 'no composition with this id in the host' });
  }
}
fs.writeFileSync(path.join(outDir, 'render-results.json'),
                 JSON.stringify(results, null, 1));
console.log('DONE');
"""


def _run(cmd, cwd=None):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True,
                          cwd=cwd)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True,
                    help="the pilot host project (the "
                         "golden venue; never modified)")
    ap.add_argument("--out", required=True,
                    help="where the rendered PNGs and the "
                         "completion marker land")
    ap.add_argument("--goldens-dir",
                    default=str(FF / "goldens"))
    ap.add_argument("--frame", type=int, default=None,
                    help="frame to render (default: the "
                         "registry's env.frame)")
    args = ap.parse_args(argv)
    host = Path(args.host)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    goldens_dir = Path(args.goldens_dir)
    registry = json.loads((goldens_dir / "goldens.json")
                          .read_text())
    props = json.loads((goldens_dir / "golden-props.json")
                       .read_text())
    frame = args.frame if args.frame is not None \
        else int((registry.get("env") or {}).get("frame", 150))
    files = registry["files"]
    shots = {s["shot_id"]: s for s in props["shots"]}
    expected = [out_dir / name for name in sorted(files)]

    def cannot_run(detail):
        steps = [{"name": "setup", "ok": False,
                  "detail": detail}]
        cm.finalize(out_dir, steps, expected)
        print(f"render_goldens: cannot run — {detail}")
        print(f"render_goldens: FAILURES marker written "
              f"to {out_dir}")
        return 3

    nm = host / "node_modules"
    if not nm.exists():
        return cannot_run(f"host {host} has no "
                          f"node_modules — cannot render")
    work = Path(tempfile.mkdtemp(prefix="golden-render-"))
    try:
        proj = work / "host-copy"
        ignore = shutil.ignore_patterns("node_modules",
                                        "out-*", ".git")
        shutil.copytree(host, proj, ignore=ignore)
        (proj / "node_modules").symlink_to(
            nm, target_is_directory=True)
        kit_root = FF.parent.parent
        r = _run([sys.executable, SYNC, proj, kit_root])
        if r.returncode != 0:
            return cannot_run("sync_library failed:\n"
                              + (r.stdout + r.stderr)[-800:])
        goldens = []
        for name in sorted(files):
            sid = files[name]["shot_id"]
            if sid not in shots:
                return cannot_run(
                    f"registry file {name} names shot "
                    f"{sid}, which golden-props.json does "
                    f"not carry")
            goldens.append({"id": sid, "shot": shots[sid]})
        (proj / "src" / "data.json").write_bytes(json.dumps(
            {"fps": int((registry.get("env") or {})
                        .get("fps", 30)),
             "goldens": goldens, "segments": []},
            indent=1).encode("utf-8"))
        (proj / "render-goldens.mjs").write_bytes(
            RENDER_MJS.encode("utf-8"))
        r = _run(["node", "render-goldens.mjs", out_dir,
                  frame], cwd=proj)
        results_path = out_dir / "render-results.json"
        if r.returncode != 0 or not results_path.is_file():
            return cannot_run(
                "the host render script did not complete:"
                "\n" + (r.stdout + r.stderr)[-800:])
        results = {x["id"]: x
                   for x in json.loads(results_path
                                       .read_text())}
        steps = []
        for name in sorted(files):
            sid = files[name]["shot_id"]
            res = results.get(sid)
            png = out_dir / name
            if res and res.get("ok") and png.is_file():
                steps.append({"name": sid, "ok": True,
                              "detail": f"{name} rendered"})
            elif res and res.get("ok"):
                steps.append({"name": sid, "ok": False,
                              "detail": f"render reported "
                                        f"ok but {name} is "
                                        f"missing"})
            else:
                steps.append({"name": sid, "ok": False,
                              "detail": (res or {}).get(
                                  "error",
                                  "no render result "
                                  "recorded")})
        rc = cm.finalize(out_dir, steps, expected)
        ok = sum(1 for s in steps if s["ok"])
        print(f"render_goldens: {ok}/{len(steps)} goldens "
              f"rendered; completion marker "
              f"{'ALLDONE.json' if rc == 0 else 'FAILURES.json'}"
              f" written to {out_dir}")
        return rc
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
