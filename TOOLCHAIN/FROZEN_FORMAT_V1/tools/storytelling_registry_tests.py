#!/usr/bin/env python3
"""storytelling_registry_tests.py — the storytelling registry (owner
2027-01-01, src/templates/storytelling/) stays what it promises.

  * components.ts holds exactly one `export { entry as X } from './X';`
    line per standalone component file, and every such file is listed
    (it may be empty: the one standalone entry, LocatorMap, was retired
    2027-01-01 for the registered MapLocationZoom — an empty registry
    is `export {};`);
  * the contract re-exports the WARM UNIFIED palette from theme.ts and
    the palette values are unchanged; no component file types a colour;
  * the contract reads the safe margin from limits.json (64 px) and
    fixes 1920x1080 @ 30 fps;
  * no standalone storytelling id (components.ts) is a templates.tsx
    TEMPLATES name or in any validator allowlist, and from Episode 38
    the validator refuses one used as a shotlist template (untyped) —
    cadence is unchanged;
  * the registered shot templates (owner 2027-01-01: DossierCastGrid,
    PrimaryArtifactCard) are the only storytelling files templates.tsx
    imports (by file, never the index), are TEMPLATES names typed
    non-photo in the validator, and stay out of components.ts;
  * the frozen sync vendors the folder (recursive copy of src/), so the
    host bundle resolves those imports.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
REG = SRC / "templates" / "storytelling"
# Registered shot templates (owner order 2027-01-01): admitted through
# layout/contracts/limits/goldens/edge grid/validator, so they are
# TEMPLATES names, not standalone components.ts entries.
REGISTERED = ("DossierCastGrid", "PrimaryArtifactCard",
              "FlowNetworkDiagram", "MapLocationZoom", "CodeSpecTerminal")
sys.path.insert(0, str(HERE))
import validate_shotlist as vs  # noqa: E402

FAILS = []
RAN = [0]


def check(name, ok, detail=""):
    RAN[0] += 1
    print(("PASS  " if ok else "FAIL  ") + name
          + ("" if ok else f" — {detail}"))
    if not ok:
        FAILS.append(name)


LINE = re.compile(r"^export \{ entry as (\w+) \} from '\./(\w+)';$")
lines = [ln for ln in (REG / "components.ts").read_text().splitlines()
         if ln.strip() and not ln.lstrip().startswith("//")
         and ln.strip() != "export {};"]
ids = []
bad = []
for ln in lines:
    m = LINE.match(ln)
    if not m or m.group(1) != m.group(2):
        bad.append(ln)
    else:
        ids.append(m.group(1))
check("components.ts: one `export { entry as X } from './X';` line each",
      not bad, bad)
# LocatorMap retired (owner order 2027-01-01): MapLocationZoom is the
# storytelling family's one map, a registered shot template; MapShot
# stays registered (sealed episodes).
check("LocatorMap retired: no file, no registry line; MapLocationZoom "
      "registered in its place",
      not (REG / "LocatorMap.tsx").exists()
      and "LocatorMap" not in ids
      and (REG / "MapLocationZoom.tsx").is_file()
      and "MapShot" in json.loads((SRC / "contracts.json").read_text())[
          "templates"], ids)
files = sorted(p.stem for p in REG.glob("*.tsx") if p.stem not in REGISTERED)
check("components.ts lists every standalone component file and only "
      "those", sorted(ids) == files, (ids, files))
check("registered shot templates are not components.ts entries",
      not set(ids) & set(REGISTERED), ids)
for i in ids:
    body = (REG / f"{i}.tsx").read_text()
    check(f"{i}: exports `entry` with id {i!r} and status 'unregistered'",
          "export const entry" in body and f"id: '{i}'" in body
          and "status: 'unregistered'" in body)
    check(f"{i}: imports its visuals from ./contract, types no colour",
          "from './contract'" in body
          and not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", body))

theme = (SRC / "theme.ts").read_text()
PINNED = {"GOLD": "#c9aa73", "INK": "#f2ece1", "MUTED": "#b8b0a0",
          "CHARCOAL": "#14161a", "PLATE_BG": "rgba(12,13,16,0.88)",
          "PLATE_BG_FROSTED": "rgba(12,13,16,0.80)", "STAMP_RED": "#b3473a",
          "GRADE_FILTER": "contrast(1.02) brightness(0.97)"}
for k, v in PINNED.items():
    check(f"theme.ts {k} is unchanged ({v})",
          f"export const {k} = '{v}';" in theme)
contract = (REG / "contract.ts").read_text()
check("contract re-exports the palette from ../../theme",
      "from '../../theme'" in contract and all(
          k in contract for k in ("GOLD", "INK", "MUTED", "CHARCOAL")))
check("contract types no palette hex colour",
      not re.search(r"#[0-9a-fA-F]{6}\b", contract))
check("contract reads the safe margin from limits.json",
      "safe_margin_px_at_1080" in contract
      and json.loads((SRC / "limits.json").read_text())["global"][
          "safe_margin_px_at_1080"] == 64)
check("contract fixes 1920x1080 @ 30 fps",
      "width: 1920, height: 1080, fps: 30" in contract)
check("contract uses the library's baked spring",
      "from '../../camera.mjs'" in contract)

tpl = (SRC / "templates.tsx").read_text()
m = re.search(r"TEMPLATES[^=]*=\s*\{(.*?)\};", tpl, re.S)
registered = set(re.findall(r"\b([A-Z]\w+)\b", m.group(1)))
allow = (set(vs.CHART_TEMPLATES) | set(vs.VISUAL_PHOTO_TEMPLATES)
         | set(vs.VISUAL_NONPHOTO_TEMPLATES) | set(vs.ANIMATED_TEMPLATES)
         | set(vs.REAL_IMAGE_TEMPLATES))
for i in ids:
    check(f"{i}: not a TEMPLATES name and in no validator allowlist",
          i not in registered and i not in allow)
st_imports = sorted(re.findall(r"from '\./templates/storytelling([^']*)'", tpl))
check("templates.tsx imports only the registered shot templates, by file "
      "(never the registry index)",
      st_imports == sorted(f"/{n}" for n in REGISTERED), st_imports)
check("src/index.ts does not import the storytelling registry",
      "storytelling" not in (SRC / "index.ts").read_text())
for n in REGISTERED:
    check(f"{n}: a TEMPLATES name, typed non-photo in the validator",
          n in registered and n in vs.VISUAL_NONPHOTO_TEMPLATES
          and n in vs.STORY_TEMPLATES and (REG / f"{n}.tsx").is_file())
with tempfile.TemporaryDirectory() as td:
    r = subprocess.run([sys.executable, str(HERE / "sync_library.py"), td,
                        str(ROOT.parents[1])], capture_output=True, text=True)
    dest = Path(td) / "src" / "frozen"
    sync = json.loads((dest / "SYNC.json").read_text()) \
        if r.returncode == 0 else {"files": {}}
    want = ["templates.tsx", "layout.mjs",
            "templates/storytelling/story-geometry.mjs",
            "templates/storytelling/index.ts"] + [
        f"templates/storytelling/{n}.tsx" for n in REGISTERED]
    check("the frozen sync vendors src/ recursively (registry included)",
          r.returncode == 0 and all(w in sync["files"]
                                    and (dest / w).is_file() for w in want),
          r.stdout[-300:] + r.stderr[-300:])
for i in ids:
    v = vs.Violations()
    vs.check_visual_allowlist(v, [{"shot_id": "E38_01", "template": i,
                                   "start": 0, "end": 5}], 38, {})
    check(f"validator: {i} as a shotlist template is refused from E38",
          any("not typed" in f["text"] for f in v.findings),
          [f["text"] for f in v.findings])

print(f"storytelling_registry_tests: {'ALL PASS' if not FAILS else 'FAIL'} "
      f"({RAN[0]} cases)")
sys.exit(1 if FAILS else 0)
