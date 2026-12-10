"""v2.11 Batch 10 — Singleton 43: the upload/visibility split.

Fixtures B10-1..B10-7 (batch-10.md §5). Both commands are driven
end-to-end through main() argv against a fake transport patched at
the module's http_request seam (resumable_upload's injectable http
is wired to the same fake). NO real YouTube calls, NO real uploads.

- B10-1 viewing upload succeeds with no approval anywhere; the
  insert body is private and carries no publishAt; the upload
  record states viewing != approval.
- B10-2 no flag combination produces a public upload: --approved,
  --publish-at, --privacy on `upload` all die at argparse with
  zero transport calls. (`--state` left this list in v2.12
  item 2: it is a legal upload argument — the private viewing
  upload may carry the state record. Since migration step 5
  the named record is also consulted for the upload-hash
  binding (identity, not approval): the file must be the
  checked file the sealed full_render record names, and an
  unreadable record refuses before any transport call. It
  can never make an upload public, and B10-2 asserts
  exactly that.)
- B10-3 an unapproved visibility change is REFUSED (unverifiable
  state record; missing --state) with zero videos.update calls.
- B10-4 a hash-mismatched approval record is REFUSED, zero updates.
- B10-5 an approved visibility change is PERMITTED: exactly one
  videos.update whose body sets privacyStatus public (asserted on
  the request body); the record binds the sealed hashes.
- B10-6 the scheduled form: publishAt rides the update body with
  privacyStatus private; a wrong-time publishAt is refused.
- B10-7 a tampered insert body carrying publishAt is refused
  before any request.
"""
import contextlib
import hashlib
from datetime import datetime, timezone
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SYSTEM_PY = ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"

spec = importlib.util.spec_from_file_location(
    "youtube_upload", SYSTEM_PY / "youtube_upload.py")
up = importlib.util.module_from_spec(spec)
spec.loader.exec_module(up)

sys.path.insert(0, str(SYSTEM_PY))
import episode_state as E  # noqa: E402

PACKAGE = """# Episode — Publication Package

## 1. Title options

1. **★ Recommended — "The Only Time America Paid Off Its Entire National Debt"**
   Angle: the impossible zero.
2. **"America Had a $17.9 Million Surplus. Then the Banks Broke."**
   Angle: the surplus.

---

## 2. Thumbnail concepts

### Thumbnail 1
- **On-image text:** `DEBT: ZERO`

---

## 3. Video description (ready to paste)

In January 1835 the United States paid off its interest-bearing national debt.

**Chapters**
0:00 The day America paid off its debt

**Suggested tags:** Panic of 1837 · national debt · Andrew Jackson

---

## 4. Package notes
"""

SESSION_URL = "https://upload.example/session"
VIDEO_BYTES = b"full.mp4-bytes"
VIDEO_SHA256 = hashlib.sha256(VIDEO_BYTES).hexdigest()


class FakeTransport:
    """The module's http_request seam, faked. Records every call;
    serves the channel/slot GETs, the resumable session and the
    videos.update call. Any other URL is a fixture failure."""

    def __init__(self):
        self.calls = []
        self.insert_body = None
        self.update_calls = []

    def __call__(self, method, url, headers=None, body=None):
        self.calls.append((method, url))
        if "/channels?part=id" in url:
            payload = {"items": [{"id": up.EXPECTED_CHANNEL_ID}]}
        elif "/channels?part=contentDetails" in url:
            payload = {"items": [{"contentDetails": {
                "relatedPlaylists": {"uploads": "PL1"}}}]}
        elif "/playlistItems" in url:
            payload = {"items": []}
        elif "/videos?part=status" in url and method == "GET":
            payload = {"items": []}
        elif url.startswith(up.UPLOAD_BASE + "/videos?uploadType=resumable"):
            self.insert_body = json.loads(body)
            return 200, {"location": SESSION_URL}, b""
        elif url == SESSION_URL and method == "PUT":
            return 200, {}, json.dumps({"id": "VID43"}).encode()
        elif url == up.API_BASE + "/videos?part=status" and method == "PUT":
            self.update_calls.append(json.loads(body))
            return 200, {}, json.dumps({"id": "VID43"}).encode()
        else:  # pragma: no cover - unexpected call
            raise AssertionError("unexpected URL: " + url)
        return 200, {}, json.dumps(payload).encode()


def run_cli(argv, transport):
    """Drive up.main(argv) end-to-end with the transport faked.
    Returns (rc, stdout); rc is a SystemExit instance when argparse
    refuses the invocation."""
    real_upload = up.resumable_upload

    def upload_wrapper(token, body, path, http=None, _gate=None):
        return real_upload(token, body, path,
                           http=http or transport, _gate=_gate)

    out = io.StringIO()
    with mock.patch.object(up, "access_token", return_value="tok"), \
            mock.patch.object(up, "http_request", transport), \
            mock.patch.object(up, "resumable_upload", upload_wrapper):
        with contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            try:
                rc = up.main(argv)
            except SystemExit as exc:
                rc = exc
    return rc, out.getvalue()


def record_line(stdout, kind):
    for line in stdout.splitlines():
        if line.startswith(kind + " "):
            return json.loads(line[len(kind) + 1:])
    raise AssertionError(f"no {kind} line in output:\n{stdout}")


def valid_package(**overrides):
    package = {
        "qc_status": "QC complete on the delivered bytes (fixture).",
        "gemini_qc_video_pass": {
            "attempts": ["Full-render attempt 1: HTTP 503, "
                         "0 requests consumed"],
            "budget_accounting": "Plan 4 generate requests; used 3; "
                                 "the video-pass attempts consumed 0.",
            "note": "Fixture accounting block.",
        },
        "deliverable": {"sha256": VIDEO_SHA256},
    }
    package.update(overrides)
    return package


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_state(base):
    """A fully sealed episode-state record over synthetic stage
    files (the existing suite's proven builder shape). The
    deliverable film's bytes are VIDEO_BYTES; the sealed
    full_render entry binds the render-record document whose
    deliverable.sha256 is VIDEO_SHA256 (B17-3 INV-2)."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    files = {"topic": "plan.md", "comparison": "comparison.md",
             "text_lock": "lock.json", "voice": "voice.md",
             "scene_sample": "sample.mp4",
             "full_render": "full-render-record.json",
             "final_package": "package.json"}
    for name in files.values():
        (base / name).write_bytes((name + "-bytes").encode())
    (base / "full.mp4").write_bytes(VIDEO_BYTES)
    (base / "package.json").write_text(json.dumps(valid_package()))
    # v2.11 Batch 15 migration (CE-B15-B1): the seal is the
    # real clock, so every record this builder makes is
    # GOVERNED and the era rules bind it in full — the
    # builder therefore carries the same evidence kit the
    # episode-state suite's governed chain uses: a clean-
    # prose lock artifact (the A4 proof reads the artifact
    # itself), role-checked text_lock evidence, a real
    # TTS journal + narration alignment for voice, and
    # cold/stills/preflight records for the render stages.
    (base / "lock.json").write_bytes(
        b"The bank organized the silver pool. "
        b"The window stayed shut.\n")
    (base / "claim-ledger.csv").write_text(
        "id,claim\nC1,The bank organized the silver pool.\n")
    (base / "review.md").write_text(
        "Independent review\n\n"
        "C1 — PASS: matches the ledger.\nOVERALL: PASS\n")
    (base / "quotes-plan.json").write_text("[]\n")
    evidence = {"claim_ledger": "claim-ledger.csv",
                "independent_review": "review.md",
                "quotes_plan": "quotes-plan.json",
                "reviewer": "fixture-reviewer"}
    journal = "".join(
        json.dumps({"seq": i, "status": "OK", "part": part,
                    "take": take, "text_sha256": "x"}) + "\n"
        for i, (part, take) in enumerate(
            [(1, "main"), (1, "r1"), (1, "r2"),
             (1, "r3")], start=1))
    (base / "tts-journal.jsonl").write_text(journal)
    na_spec = importlib.util.spec_from_file_location(
        "narration_alignment",
        ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
        / "narration_alignment.py")
    na = importlib.util.module_from_spec(na_spec)
    na_spec.loader.exec_module(na)
    lock_bytes = (base / "lock.json").read_bytes()
    words = lock_bytes.decode().replace(".", " ").split()
    asr = json.dumps({"words": [
        {"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35}
        for i, w in enumerate(words)]}).encode()
    (base / "alignment.json").write_text(json.dumps(na.seal(
        na.build_alignment(lock_bytes, asr))))
    # Era-rule شورا decision (2026-12-02): this fixture declares
    # the current date (a normally sealed episode of today), so
    # the single-take tier binds — one planned main, repairs
    # counted separately.
    voice_checks = {
        "synthesis_requests": 1, "repair_requests": 3,
        "repair_log": "voice.md",
        "tts_journal": {"artifact": "tts-journal.jsonl",
                        "sha256": _sha(base / "tts-journal.jsonl")},
        "narration_alignment": {
            "artifact": "alignment.json",
            "sha256": _sha(base / "alignment.json")}}
    (base / "shotlist.json").write_text('{"shots": []}\n')
    (base / "manifest.json").write_text("{}\n")
    (base / "pool.json").write_text("{}\n")
    _sec = {"status": "pass", "violations": []}
    # Batch 16 era evidence: the FULL v2.2 characteristic
    # shape, not the bare stamp (see test_episode_state).
    preflight = {
        "version": "2.2", "tool": "still_preflight.py",
        "created": "2026-11-25T00:00:00+00:00", "fps": 30,
        "pack_dir": "stills-pack", "stills_dir": "stills",
        "shotlist_sha256": _sha(base / "shotlist.json"),
        "manifest_sha256": _sha(base / "manifest.json"),
        "pool_sha256": _sha(base / "pool.json"),
        "adjudications_sha256": "0" * 64,
        "asr_words_sha256": "0" * 64,
        "cues_sha256": "0" * 64,
        "pack_sha256": "0" * 64,
        "probes": [], "stills": {},
        "layers": {name: dict(_sec) for name in (
            "geometry", "layout", "stills_pack", "validator",
            "window_gates", "word_sync")},
        "window_gates": {
            "text_hold": {"status": "pass", "min_margin_s": 0.42,
                          "violations": []},
            "plate_lead": dict(_sec),
            "first_reveal": dict(_sec),
            "count_window": dict(_sec),
            "band_draw": dict(_sec)},
        "asset_mix": {"text_flat_pct": 0.0}}
    preflight["record_sha256"] = hashlib.sha256(
        (json.dumps(preflight, sort_keys=True, indent=2) + "\n")
        .encode()).hexdigest()
    (base / "preflight-record.json").write_text(
        json.dumps(preflight, indent=2) + "\n")
    (base / "triage.md").write_text(
        "Triage\n\n- Finding one — ACCEPTED: fixed in the "
        "stills.\n")
    (base / "stills-pack.json").write_text("{}\n")
    # The Batch 15–17 full-render chain, minted through the
    # real recorder under the suite's throwaway seal key
    # (set in setUp): run record signed by render_chunks,
    # render record binding it by hash.
    rc_spec = importlib.util.spec_from_file_location(
        "render_chunks",
        ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
        / "render_chunks.py")
    rc = importlib.util.module_from_spec(rc_spec)
    rc_spec.loader.exec_module(rc)
    rc.record_gate_outcomes(base / "run-record.json", [{
        "gate": "final_gates", "check_id": "final_gates:final",
        "section": "", "outcome": "PASS",
        "file_sha256": VIDEO_SHA256,
        "spec_sha256": E._in_force_spec_sha256()}])
    (base / "full-render-record.json").write_text(json.dumps({
        "deliverable": {"file": "full.mp4",
                        "sha256": VIDEO_SHA256},
        "run_record": {"artifact": "run-record.json",
                       "sha256": _sha(base / "run-record.json")}}))

    def review(artifact_name):
        return {"file_sha256": _sha(base / artifact_name),
                "routes": ["gemini-web"],
                "triage_ref": "triage.md",
                "triage_sha256": _sha(base / "triage.md")}

    def stills():
        return {"pack_ref": "stills-pack.json",
                "pack_sha256": _sha(base / "stills-pack.json"),
                "routes": ["gemini-web"],
                "triage_ref": "triage.md",
                "triage_sha256": _sha(base / "triage.md"),
                "muted_probe": {"questions": 2, "results": [
                    {"qid": "Q-G5", "verdict": "match"},
                    {"qid": "Q-G4", "verdict": "mismatch",
                     "note": "triage note"}]}}
    state = base / "episode-state.json"
    for stage in E.STAGES:
        kw = {"attestations": [{"rule": r, "status": "done"}
                               for r in E.ATTESTATION_RULES[stage]]}
        if stage == "text_lock":
            kw["evidence"] = evidence
        if stage == "voice":
            kw["checks"] = voice_checks
        if stage in ("scene_sample", "full_render"):
            # The cold review binds the delivered film —
            # for full_render, the deliverable the render
            # record names (E8's sealed shape).
            kw["cold_review"] = review(
                "full.mp4" if stage == "full_render"
                else files[stage])
            kw["stills_review"] = stills()
            kw["preflight"] = "preflight-record.json"
        # v2.11 Batch 15 migration (CE-B15-B1): the seal
        # is the real clock now, so a fixed historical
        # declared date is a refused backfill; the
        # fixture's subject is a normally sealed episode,
        # so it declares the current date.
        E.record_stage(state, stage, files[stage], "test",
                       datetime.now(timezone.utc).date()
                       .isoformat(), **kw)
    return state, base / "full.mp4"


class Batch10Fixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        # Throwaway seal key for the fixture run records
        # (INV-3): build_state's recorder signs with it and
        # the seal verifies against it, all in-process.
        import os
        self._old_seal_env = os.environ.get(
            "TAL_SEAL_HMAC_KEY_FILE")
        key = base / "throwaway-seal-key.txt"
        key.write_text("batch10-throwaway-key\n", encoding="utf-8")
        os.environ["TAL_SEAL_HMAC_KEY_FILE"] = str(key)
        # The B17-3 upload record set-visibility requires:
        # the viewing upload's own identity for VID43.
        self.upload_record = base / "upload-record.json"
        self.upload_record.write_text(json.dumps({
            "kind": "youtube_upload_record",
            "video_id": "VID43", "video_sha256": VIDEO_SHA256,
            "checked_sha256": VIDEO_SHA256}))
        self.package = base / "package.md"
        self.package.write_text(PACKAGE, encoding="utf-8")
        self.client = base / "client.json"
        self.client.write_text(json.dumps({"installed": {
            "client_id": "cid", "client_secret": "sec"}}))
        self.video = base / "video.mp4"
        self.video.write_bytes(b"x" * 10)
        # WS4: --state is required on upload; the honest
        # fixture state binds this video as the checked
        # deliverable (the B10-2 construction).
        video_sha = hashlib.sha256(b"x" * 10).hexdigest()
        (base / "full-render-record.json").write_text(
            json.dumps({"deliverable": {"sha256": video_sha}}))
        state_doc = {
            "schema": E.SCHEMA, "episode": "b10-fixture",
            "stages": {"full_render": {
                "artifact": "full-render-record.json",
                "sha256": _sha(
                    base / "full-render-record.json")}}}
        state_doc["state_sha256"] = E._seal(state_doc)
        self.state = base / "episode-state.json"
        self.state.write_text(json.dumps(state_doc))
        self.transport = FakeTransport()

    def tearDown(self):
        import os
        if self._old_seal_env is None:
            os.environ.pop("TAL_SEAL_HMAC_KEY_FILE", None)
        else:
            os.environ["TAL_SEAL_HMAC_KEY_FILE"] = \
                self._old_seal_env
        self.tmp.cleanup()

    def upload_argv(self, *extra):
        return ["upload", "--package", str(self.package),
                "--video", str(self.video),
                "--state", str(self.state),
                "--client", str(self.client),
                "--token", str(Path(self.tmp.name) / "token.json"),
                *extra]

    def visibility_argv(self, state, video, *extra):
        return ["set-visibility", "--video-id", "VID43",
                "--state", str(state), "--video", str(video),
                "--upload-record", str(self.upload_record),
                "--client", str(self.client),
                "--token", str(Path(self.tmp.name) / "token.json"),
                *extra]

    # B10-1 ------------------------------------------------------
    def test_b10_1_viewing_upload_without_approval(self):
        rc, out = run_cli(self.upload_argv(), self.transport)
        self.assertEqual(rc, 0)
        body = self.transport.insert_body
        self.assertIsNotNone(body)
        self.assertEqual(body["status"]["privacyStatus"], "private")
        self.assertNotIn("publishAt", body["status"])
        record = record_line(out, "UPLOAD_RECORD")
        self.assertEqual(record["purpose"], "viewing")
        self.assertIs(record["approved"], False)
        self.assertEqual(record["video_id"], "VID43")
        self.assertEqual(record["privacyStatus"], "private")

    # B10-2 ------------------------------------------------------
    def test_b10_2_no_flag_combination_uploads_public(self):
        for extra in (["--approved"],
                      ["--publish-at", "2026-11-30T21:00:00Z"],
                      ["--privacy", "public"]):
            transport = FakeTransport()
            rc, _ = run_cli(self.upload_argv(*extra), transport)
            self.assertIsInstance(rc, SystemExit, extra)
            self.assertEqual(rc.code, 2, extra)
            self.assertEqual(transport.calls, [], extra)
        # --state is LEGAL on upload (v2.12 item 2 re-pin),
        # and since migration step 5 it BINDS: a named state
        # record is consulted for the upload-hash binding —
        # the file must be the checked file the sealed
        # full_render record names. With the honest record
        # the invocation runs and produces the private
        # viewing upload — never a public one. (The seal
        # verification itself is episode_state's tested
        # surface and is seamed here, the RulingRouteTests
        # precedent; the binding legs run for real.)
        base = Path(self.tmp.name)
        video_sha = hashlib.sha256(
            self.video.read_bytes()).hexdigest()
        (base / "full-render-record.json").write_text(
            json.dumps({"deliverable": {"sha256": video_sha}}))
        state_doc = {
            "schema": E.SCHEMA, "episode": "b10-2-fixture",
            "stages": {"full_render": {
                "artifact": "full-render-record.json",
                "sha256": _sha(
                    base / "full-render-record.json")}}}
        state_doc["state_sha256"] = E._seal(state_doc)
        state_path = base / "episode-state.json"
        state_path.write_text(json.dumps(state_doc))
        transport = FakeTransport()
        with mock.patch.object(E, "verify_stage",
                               lambda path, stage: None):
            rc, _ = run_cli(
                self.upload_argv("--state", str(state_path)),
                transport)
        self.assertEqual(rc, 0)
        body = transport.insert_body
        self.assertIsNotNone(body)
        self.assertEqual(body["status"]["privacyStatus"],
                         "private")
        self.assertNotIn("publishAt", body["status"])
        # A state record that cannot be read binds nothing:
        # the upload refuses before any transport call
        # (a missing recorded hash is a refusal, step 5).
        transport = FakeTransport()
        rc, _ = run_cli(self.upload_argv(
            "--state", str(base / "no-such-state.json")),
            transport)
        self.assertEqual(rc, 2)
        self.assertEqual(transport.calls, [])

    # B10-3 ------------------------------------------------------
    def test_b10_3_unapproved_visibility_change_refused(self):
        missing = Path(self.tmp.name) / "no-such-state.json"
        rc, _ = run_cli(
            self.visibility_argv(missing, self.video, "--publish"),
            self.transport)
        self.assertEqual(rc, 2)
        self.assertEqual(self.transport.update_calls, [])
        # --state itself is a required argument, not a flag value
        rc, _ = run_cli(
            ["set-visibility", "--video-id", "VID43",
             "--video", str(self.video), "--publish"],
            FakeTransport())
        self.assertIsInstance(rc, SystemExit)
        self.assertEqual(rc.code, 2)

    # B10-4 ------------------------------------------------------
    def test_b10_4_hash_mismatched_approval_refused(self):
        state, _sealed_video = build_state(
            Path(self.tmp.name) / "ep")
        other = Path(self.tmp.name) / "other.mp4"
        other.write_bytes(b"not the sealed render")
        rc, _ = run_cli(
            self.visibility_argv(state, other, "--publish"),
            self.transport)
        self.assertEqual(rc, 2)
        self.assertEqual(self.transport.update_calls, [])

    # B10-5 ------------------------------------------------------
    def test_b10_5_approved_visibility_change_permitted(self):
        state, video = build_state(Path(self.tmp.name) / "ep")
        rc, out = run_cli(
            self.visibility_argv(state, video, "--publish"),
            self.transport)
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.transport.update_calls), 1)
        sent = self.transport.update_calls[0]
        self.assertEqual(sent["id"], "VID43")
        self.assertEqual(sent["status"]["privacyStatus"], "public")
        self.assertNotIn("publishAt", sent["status"])
        record = record_line(out, "VISIBILITY_RECORD")
        sealed = json.loads(Path(state).read_text(encoding="utf-8"))
        self.assertEqual(record["final_package_sha256"],
                         sealed["stages"]["final_package"]["sha256"])
        self.assertEqual(record["video_sha256"], VIDEO_SHA256)
        # Migration step 5: both hashes ride in the record,
        # equal — the uploaded bytes are the checked bytes.
        self.assertEqual(record["checked_sha256"], VIDEO_SHA256)
        self.assertEqual(record["uploaded_sha256"], VIDEO_SHA256)

    # B10-6 ------------------------------------------------------
    def test_b10_6_scheduled_visibility_change(self):
        state, video = build_state(Path(self.tmp.name) / "ep")
        # Tue 2026-12-01 16:00 ET: the long lane is Tue/Thu/Sat
        # (2026-11-30 was a Monday — refused since the lane split).
        rc, _ = run_cli(
            self.visibility_argv(state, video, "--publish-at",
                                 "2026-12-01T21:00:00Z"),
            self.transport)
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.transport.update_calls), 1)
        status = self.transport.update_calls[0]["status"]
        self.assertEqual(status["privacyStatus"], "private")
        self.assertEqual(status["publishAt"], "2026-12-01T21:00:00Z")
        # a publishAt off the long-lane slot refuses before any update
        transport = FakeTransport()
        rc, _ = run_cli(
            self.visibility_argv(state, video, "--publish-at",
                                 "2026-12-01T20:00:00Z"),
            transport)
        self.assertEqual(rc, 2)
        self.assertEqual(transport.update_calls, [])

    # B10-7 ------------------------------------------------------
    def test_b10_7_insert_body_with_publish_at_refused(self):
        body = up.build_video_body(up.parse_publication_package(PACKAGE))
        body["status"]["publishAt"] = "2026-11-30T21:00:00Z"

        def forbidden(*a, **k):  # pragma: no cover - must never run
            raise AssertionError("http called despite the guard")

        with self.assertRaisesRegex(up.UploadError, "publishAt"):
            up._resumable_upload_stream("token", body, self.video,
                                http=forbidden)


if __name__ == "__main__":
    unittest.main()
