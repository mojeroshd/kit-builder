#!/usr/bin/env python3
"""storytelling_registry_tests.py — the storytelling registry (owner
2027-01-01, src/templates/storytelling/) stays what it promises.

  * components.ts holds exactly one `export { entry as X } from './X';`
    line per component file, and every component file is listed;
  * the contract re-exports the WARM UNIFIED palette from theme.ts and
    the palette values are unchanged; no component file types a colour;
  * the contract reads the safe margin from limits.json (64 px) and
    fixes 1920x1080 @ 30 fps;
  * no storytelling id is a templates.tsx TEMPLATES name or in any
    validator allowlist, the frozen sync does not vendor the folder,
    and from Episode 38 the validator refuses a storytelling id used
    as a shotlist template (untyped) — cadence is unchanged.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
REG = SRC / "templates" / "storytelling"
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
         if ln.strip() and not ln.lstrip().startswith("//")]
ids = []
bad = []
for ln in lines:
    m = LINE.match(ln)
    if not m or m.group(1) != m.group(2):
        bad.append(ln)
    else:
        ids.append(m.group(1))
check("components.ts: one `export { entry as X } from './X';` line each",
      not bad and ids, bad)
files = sorted(p.stem for p in REG.glob("*.tsx"))
check("components.ts lists every component file and only those",
      sorted(ids) == files, (ids, files))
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
check("index.ts is not imported by templates.tsx or index.ts (not rendered)",
      "storytelling" not in tpl
      and "storytelling" not in (SRC / "index.ts").read_text())
vendored = [p.name for p in sorted(SRC.iterdir()) if p.is_file()]
check("the frozen sync (top-level src files only) does not vendor the "
      "registry", "templates" not in vendored and all(
          not n.endswith(".tsx") or n == "templates.tsx" for n in vendored),
      vendored)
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
