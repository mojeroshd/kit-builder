"""v4.2 cinema gate: blocks the measurable symptoms of a "PowerPoint" edit."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

import check as C

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "EPISODE_SKELETON" / "src" / "cinema"


def ts_union(path, name):
    text = path.read_text(encoding="utf-8")
    body = re.search(rf"export type {name}\s*=([^;]+);", text).group(1)
    return set(re.findall(r"'([a-z-]+)'", body))


GOOD_SHOT = """import React from 'react';
import { CinemaShot, StudioRig, GlossFloor, Pipe, Tank, orbit, TitleSlam } from '../cinema';
import type { SceneProps } from '../lib/windows';
export const {KEY}: React.FC<SceneProps> = ({ window: win }) => (
  <CinemaShot compositionKey={win.compositionKey} camera={orbit({ target: [0, 1, 0] })}
    overlay={() => <TitleSlam text="{TITLE}" />}>
    <StudioRig target={[0, 1, 0]} />
""" + "\n".join(f"    <Tank position={{[{i}, 0, 0]}} radius={{0.5}} height={{1.5}} fill={{0.{i}}} />" for i in range(1, 22)) + """
    <Pipe points={[[0, 1, 0], [1, 1, 0]]} />
    <GlossFloor />
  </CinemaShot>
);
"""
VARIED = [("hero-reveal", "reveal-rise", "center-slam", "cut"),
          ("process-flow", "truck", "anchored", "whip-left"),
          ("data-sculpture", "orbit", "fullbleed-number", "flash"),
          ("top-down-map", "top-down", "lower-third", "zoom-through"),
          ("establishing-wide", "crane-up", "split-right", "light-sweep"),
          ("impact", "dolly-zoom", "visual-only", "dip-to-black"),
          ("macro-detail", "macro-slide", "anchored", "cut"),
          ("comparison-lineup", "push-in", "top-caption", "glitch"),
          ("orbit-showcase", "orbit", "center-slam", "whip-right"),
          ("exploded-view", "pull-out", "split-left", "push-up")]


class CinemaGate(unittest.TestCase):
    def build(self, rows, shot_text=None, extra_files=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "src" / "data").mkdir(parents=True)
        (root / "src" / "scenes").mkdir(parents=True)
        keys = [f"Shot_{i + 1}_1" for i in range(len(rows))]
        spans = [{"shot_id": f"{i + 1}.1", "composition_key": k} for i, k in enumerate(keys)]
        (root / "src" / "data" / "spans.json").write_text(json.dumps({"spans": spans}))
        windows = {k: {"shot": s, "camera": c, "layout": l, "transition_in": t, "props": ["Pipe", "Tank"]}
                   for k, (s, c, l, t) in zip(keys, rows)}
        (root / "src" / "data" / "cinema.json").write_text(json.dumps(
            {"schema_version": "cinema-1.0", "grade": "commercial", "windows": windows}))
        for i, k in enumerate(keys):
            text = (shot_text or GOOD_SHOT).replace("{KEY}", k).replace("{TITLE}", f"Title {i}")
            (root / "src" / "scenes" / f"{k}.tsx").write_text(text)
        for rel, text in (extra_files or {}).items():
            (root / rel).write_text(text)
        return root, windows

    def run_gate(self, root):
        report = C.Report()
        C.check_cinema(str(root), report)
        return report

    def test_vocabulary_matches_the_kit(self):
        self.assertEqual(C.CINEMA_SHOTS, ts_union(KIT / "direction.ts", "ShotType"))
        self.assertEqual(C.CINEMA_TRANSITIONS, ts_union(KIT / "direction.ts", "TransitionKind"))
        self.assertEqual(C.CINEMA_SFX, ts_union(KIT / "direction.ts", "SfxKind"))
        self.assertEqual(C.CINEMA_LAYOUTS, ts_union(KIT / "type.tsx", "Layout"))
        self.assertEqual(C.CINEMA_CAMERAS - {"coverage"}, ts_union(KIT / "camera.ts", "CameraKind"))

    def test_varied_directed_episode_passes(self):
        root, _ = self.build(VARIED)
        self.assertEqual(self.run_gate(root).errors, [])

    def test_thin_wrapper_generic_template_is_blocked(self):
        wrapper = ("import React from 'react';\nimport { HubScene } from './HubScene';\n"
                   "export const {KEY} = () => <HubScene id=\"{TITLE}\" />;\n")
        root, _ = self.build(VARIED, shot_text=wrapper)
        text = "\n".join(self.run_gate(root).errors)
        self.assertIn("code lines", text)
        self.assertIn("local module './HubScene'", text)
        self.assertIn("render with the cinema kit", text)

    def test_episode_prop_library_may_be_shared(self):
        shot = GOOD_SHOT.replace("import type { SceneProps }", "import { Hub } from './props/Hub';\nimport type { SceneProps }")
        self.assertEqual(self.run_gate(self.build(VARIED, shot_text=shot)[0]).errors, [])

    def test_one_layout_everywhere_is_blocked(self):
        rows = [(s, c, "split-left", t) for s, c, _, t in VARIED]
        text = "\n".join(self.run_gate(self.build(rows)[0]).errors)
        self.assertIn("windows in a row share one layout", text)
        self.assertIn("fills 100% of windows", text)
        self.assertIn("first window must not open on the split-left", text)

    def test_hard_cuts_and_one_camera_are_blocked(self):
        rows = [(s, "orbit", l, "cut") for s, _, l, _ in VARIED]
        text = "\n".join(self.run_gate(self.build(rows)[0]).errors)
        self.assertIn("hard cuts", text)
        self.assertIn("share one camera move", text)
        self.assertIn("distinct camera moves", text)

    def test_missing_direction_bad_vocab_and_abstract_props(self):
        root, windows = self.build(VARIED[:3])
        windows["Shot_2_1"]["layout"] = "left-text"
        windows["Shot_3_1"]["props"] = ["Cubes"]
        windows["Shot_3_1"]["shot"] = "impact"
        del windows["Shot_1_1"]
        (root / "src" / "data" / "cinema.json").write_text(json.dumps(
            {"schema_version": "cinema-1.0", "grade": "commercial", "windows": windows}))
        text = "\n".join(self.run_gate(root).errors)
        self.assertIn("Shot_1_1 has no shot direction", text)
        self.assertIn("Shot_2_1.layout", text)
        self.assertIn("abstract props", text)

    def test_cubes_allowed_for_data_sculpture(self):
        root, windows = self.build(VARIED[:3])
        windows["Shot_3_1"]["props"] = ["Cubes"]
        (root / "src" / "data" / "cinema.json").write_text(json.dumps(
            {"schema_version": "cinema-1.0", "grade": "commercial", "windows": windows}))
        self.assertEqual(self.run_gate(root).errors, [])

    def test_internal_ids_and_duplicates_are_blocked(self):
        shot = GOOD_SHOT.replace('text="{TITLE}"', 'text="Output CLM-014 confirmed"')
        text = "\n".join(self.run_gate(self.build(VARIED[:3], shot_text=shot)[0]).errors)
        self.assertIn("internal id on screen", text)
        self.assertIn("identical apart from the name", text)

    def test_internal_ids_in_display_data_are_blocked_but_trace_keys_allowed(self):
        root, _ = self.build(VARIED[:3])
        (root / "src" / "data" / "shotConfig.json").write_text(json.dumps(
            {"shots": [{"proof": "CLM-01 / CLM-06 · schematic", "claims": ["CLM-01"]}]}))
        self.assertIn("key 'proof'", "\n".join(self.run_gate(root).errors))
        (root / "src" / "data" / "shotConfig.json").write_text(json.dumps(
            {"shots": [{"source": "World Bank 2023", "claims": ["CLM-01"]}]}))
        self.assertEqual(self.run_gate(root).errors, [])

    def test_cinematography_language_is_allowed_in_specs(self):
        ok = "Macro close-up of the wafer, shallow depth of field, rim lighting, slow dolly push-in."
        self.assertEqual(C.prompt_hygiene_errors(ok), [])
        for bad in ("a photorealistic factory", "stock footage of a port", "a miniature diorama", "a slideshow"):
            self.assertTrue(C.prompt_hygiene_errors(bad), bad)

    def test_internal_id_scan_covers_thumbnails_and_case_insensitive_tokens(self):
        root, _ = self.build(VARIED[:3])
        (root / "src" / "data" / "thumbnails.json").write_text(
            json.dumps({"titles": ["Claim CLM-EXAMPLE"]}))
        (root / "src" / "Episode.tsx").write_text('const visible = "calc-example";\n')
        report = C.Report()
        C.check_internal_ids(str(root), report)
        self.assertTrue(any("thumbnails.json" in error and "CLM-EXAMPLE" in error
                            for error in report.errors), report.errors)
        self.assertTrue(any("Episode.tsx" in error and "calc-example" in error
                            for error in report.errors), report.errors)

    def test_local_props_template_import_is_not_exempt(self):
        self.assertIsNone(C.SHARED_OK.match("./props/Template"))

    def test_props_folder_thin_template_wrapper_is_blocked(self):
        wrapper = (
            "import React from 'react';\n"
            "import { Template } from './props/Template';\n"
            "export const {KEY} = () => <Template title=\"{TITLE}\" />;\n"
        )
        root, _ = self.build(VARIED, shot_text=wrapper)
        errors = "\n".join(self.run_gate(root).errors)
        self.assertIn("local module './props/Template'", errors)
        self.assertIn("thin wrapper", errors)

    def test_legitimate_title_slam_words_are_not_placeholder_sentinels(self):
        for phrase in ("WHO PAYS?", "THE BOTTLENECK", "FLOW STOPS"):
            self.assertIsNone(C.PLACEHOLDER_TEXT.search(phrase))

    def test_skeleton_has_no_css_cube_kit(self):
        skeleton = ROOT / "EPISODE_SKELETON" / "src"
        self.assertFalse((skeleton / "components").exists())
        for folder, _, files in os.walk(skeleton):
            for name in files:
                if name.endswith((".ts", ".tsx")):
                    self.assertNotIn("Box3D", (Path(folder) / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
