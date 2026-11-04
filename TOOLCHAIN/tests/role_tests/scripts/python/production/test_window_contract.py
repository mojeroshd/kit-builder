"""Window contract: gate/runtime keys agree; non-adjacent component re-entry is rejected."""
import json
import tempfile
import unittest
from pathlib import Path

import check as C

BOARD = """# 02_STORYBOARD
Pipeline Version: Pipeline v4.2
Run Key: RUN-20261008-test-e1
Revision: 1
Status: DRAFT

### SHOT 1.1 [OBJECT]
Visual Route: SCENE
Narration Span: The plant runs all day.
Continuity Link: New Composition
Spec: A pipe rack feeds a tank.

### SHOT 1.2 [OBJECT]
Visual Route: BUILD
Narration Span: One valve opens.
Continuity Link: Builds on Composition 1.1
Spec: Using the previous composition, change only one valve. Keep every other subject, object, relationship and placement unchanged.

### SHOT 1.3 [OBJECT]
Visual Route: BUILD
Narration Span: Then a second line fills.
Continuity Link: Builds on Composition 1.2
Spec: Using the previous composition, change only the second line. Keep every other subject, object, relationship and placement unchanged.

### SHOT 1.4 [OBJECT]
Visual Route: HOLD
Narration Span: Nothing else moves.
Continuity Link: Hold Composition 1.3

### SHOT 1.5 [DIAGRAM]
Visual Route: SCENE
Narration Span: A wafer waits downstream.
Continuity Link: New Composition
Spec: A wafer sits on a chuck.

### SHOT 1.6 [DIAGRAM]
Visual Route: BUILD
Narration Span: Back at the tank, the level drops.
Continuity Link: Builds on Composition 1.3
Spec: Using the previous composition, change only the tank level. Keep every other subject, object, relationship and placement unchanged.
"""


def ts_from(spans, shots):
    rows = []
    for sp, sh in zip(spans, shots):
        link = sh["link_target"]
        extra = ""
        if sh["route"] == "BUILD" and link:
            extra = f", buildsOn: '{link}'"
        if sh["route"] == "HOLD" and link:
            extra = f", holdsFrom: '{link}'"
        rows.append(f"  {{ id: '{sp['shot_id']}', route: '{sh['route']}', layout: 'X', narration: 'n', "
                    f"continuityLink: 'c', compositionKey: '{sp['composition_key']}'{extra} }},")
    return "export const shots: Shot[] = [\n" + "\n".join(rows) + "\n];\n"


class WindowContract(unittest.TestCase):
    def setUp(self):
        self.shots, errors = C.shot_model(BOARD)
        self.assertEqual(errors, [])
        keys = C.composition_owners(self.shots)
        self.spans = [{"shot_id": s["shot_id"], "route": s["route"], "composition_key": keys[s["shot_id"]]}
                      for s in self.shots]

    def test_chained_adjacent_build_and_hold_resolve_to_base_window(self):
        keys = {s["shot_id"]: s["composition_key"] for s in self.spans}
        self.assertEqual([keys[k] for k in ("1.1", "1.2", "1.3", "1.4")], ["Shot_1_1"] * 4)
        self.assertEqual(keys["1.5"], "Shot_1_5")
        self.assertEqual(keys["1.6"], "Shot_1_1")   # ownership resolves; re-entry is rejected separately
        errors = C.nonadjacent_window_reentries(self.shots)
        self.assertTrue(any("1.6" in error and "unsupported" in error for error in errors), errors)

    def test_gate_windows_equal_runtime_mirror(self):
        ts = C.storyboard_ts_shots(ts_from(self.spans, self.shots))
        runtime = C.runtime_window_keys([s["shot_id"] for s in self.spans], ts)
        self.assertEqual(C.window_keys(self.spans), runtime)
        self.assertEqual(runtime, ["Shot_1_1", "Shot_1_5", "Shot_1_1"])

    def test_remotion_gate_rejects_reopened_window_and_stale_keys(self):
        stale = [dict(s) for s in self.spans]
        stale[2]["composition_key"] = "Shot_1_2"     # old v4.2 export: immediate link target
        stale[3]["composition_key"] = "Shot_1_3"
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "src" / "data"
            data.mkdir(parents=True)
            (data / "spans.json").write_text(json.dumps({"spans": stale}))
            (data / "storyboard.ts").write_text(ts_from(stale, self.shots))
            rep = C.Report()
            C.check_window_contract(tmp, rep)
            self.assertTrue(any("gate expects" in e for e in rep.errors), rep.errors)
            (data / "spans.json").write_text(json.dumps({"spans": self.spans}))
            (data / "storyboard.ts").write_text(ts_from(self.spans, self.shots))
            rep = C.Report()
            C.check_window_contract(tmp, rep)
            self.assertTrue(any("reopens" in error for error in rep.errors), rep.errors)

    def test_storyboard_ts_key_drift_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "src" / "data"
            data.mkdir(parents=True)
            (data / "spans.json").write_text(json.dumps({"spans": self.spans}))
            drift = [dict(s) for s in self.spans]
            drift[1]["composition_key"] = "Shot_1_2"
            (data / "storyboard.ts").write_text(ts_from(drift, self.shots))
            rep = C.Report()
            C.check_window_contract(tmp, rep)
            self.assertTrue(any("compositionKey mismatch" in e for e in rep.errors), rep.errors)

    def test_empty_or_unreadable_storyboard_ts_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "src" / "data"
            data.mkdir(parents=True)
            (data / "spans.json").write_text(json.dumps({"spans": self.spans}))
            for source in ("export const shots: Shot[] = [];\n",
                           "import data from './storyboard.json'; export const shots = data;\n"):
                (data / "storyboard.ts").write_text(source)
                rep = C.Report()
                C.check_window_contract(tmp, rep)
                self.assertTrue(any("non-empty literal shots array" in error for error in rep.errors), rep.errors)
            (data / "storyboard.ts").unlink()
            rep = C.Report()
            C.check_window_contract(tmp, rep)
            self.assertTrue(any("cannot read spans.json/storyboard.ts" in error for error in rep.errors), rep.errors)


if __name__ == "__main__":
    unittest.main()
