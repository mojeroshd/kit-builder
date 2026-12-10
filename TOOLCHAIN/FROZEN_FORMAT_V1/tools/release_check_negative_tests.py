#!/usr/bin/env python3
"""WS4 release-recompute negative tests (2026-12-10).

Every polarity of verdict 6 attack 10 / verdict 5 A4, plus
the render-route gate shape: a C1 FAIL refuses despite a
declared PASS; final_gates FAIL refuses; a REJECTED cold
pass refuses; approved=false refuses; a missing field
refuses; a hash mismatch refuses; duplicate/unknown ids
refuse; the cold pass may not be the cutter or the owner;
uncommitted packet bytes refuse. The honest packet passes
and the snapshot it judged is the snapshot returned.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lean_contract as lc  # noqa: E402
import release_check as rc  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail and not cond else ''}")
    if not cond:
        FAILURES.append(name)


FILM = b"fake film bytes for the release recompute"


def all_pass_verdicts():
    """Every deciding/precondition/carve-out member PASS —
    the honest packet. final_gates verdicts are deliberately
    absent: the re-run supplies them."""
    out = {}
    for rid, entry in lc.CHECK_REGISTRY.items():
        if entry["role"] in ("core", "subordinate",
                             "precondition") \
                or entry.get("disposition") == "carve_out":
            if rid.startswith("final_gates."):
                continue
            out[rid] = "PASS"
    return out


def fake_gates(verdict="PASS", sha=None):
    def runner(snapshot, plan_frames, audio_master=None,
               spec=None):
        return {
            "verdicts": {rid: verdict
                         for rid in rc.FINAL_GATES_IDS},
            "exit_code": 0 if verdict == "PASS" else 1,
            "file_sha256": sha,
            "output": "",
        }
    return runner


class Packet:
    def __init__(self, root):
        self.root = Path(root)
        self.film = self.root / "film.mp4"
        self.film.write_bytes(FILM)
        self.sha = hashlib.sha256(FILM).hexdigest()
        self.verdicts = all_pass_verdicts()
        self.release = {
            "film": {"sha256": self.sha},
            "cutter": {"by": "agent"},
            "cold_pass": {"verdict": "PASS",
                          "film_sha256": self.sha,
                          "by": "Gemini QC"},
            "owner_view": {"approved": True,
                           "film_sha256": self.sha,
                           "by": "Saeed"},
            # Declared categories: must be IGNORED.
            "categories": {"claim_binding": "PASS"},
        }

    def write(self, release=None, verdicts=None,
              verdict_text=None):
        rp = self.root / "release.json"
        rp.write_text(json.dumps(
            release if release is not None else self.release))
        vp = self.root / "verdicts.json"
        vp.write_text(verdict_text if verdict_text is not None
                      else json.dumps(
                          {"verdicts": verdicts
                           if verdicts is not None
                           else self.verdicts,
                           "findings": [], "incomplete": [],
                           "unmapped": []}))
        return rp, [vp]

    def check(self, rp, vps, runner=None, **kw):
        return rc.release_check(
            rp, self.film, vps, 100,
            audio_master="master.m4a",
            final_gates_runner=runner or fake_gates(),
            **kw)


def refused(packet, name, needle, **kw):
    rp, vps = packet.write(
        release=kw.pop("release", None),
        verdicts=kw.pop("verdicts", None),
        verdict_text=kw.pop("verdict_text", None))
    try:
        packet.check(rp, vps, **kw)
    except rc.ReleaseRefused as exc:
        expect(name, needle in str(exc), str(exc))
        return
    expect(name, False, "release_check accepted")


def main():
    with tempfile.TemporaryDirectory() as td:
        p = Packet(td)

        rp, vps = p.write()
        result = p.check(rp, vps, keep_snapshot=True,
                         snapshot_dir=td)
        expect("honest packet passes the recompute",
               result["ok"] and result["film_sha256"] == p.sha
               and all(v == "PASS" for v in
                       result["categories"].values()))
        snap = Path(result["snapshot_path"])
        expect("snapshot carries the exact film bytes",
               snap.read_bytes() == FILM)
        snap.unlink()

        # C1 FAIL under a declared PASS refuses.
        v = dict(p.verdicts)
        v["validator.claim_value_binding"] = "FAIL"
        refused(p, "C1 FAIL refuses despite declared PASS",
                "claim_binding recomputes FAIL", verdicts=v)

        # Missing deciding verdict -> INCOMPLETE refuses.
        v = dict(p.verdicts)
        del v["validator.licence_allowlist"]
        refused(p, "missing licence verdict refuses",
                "licence_record recomputes INCOMPLETE",
                verdicts=v)

        # Carve-out FAIL refuses.
        v = dict(p.verdicts)
        v["stage.a4_proof_narration"] = "FAIL"
        refused(p, "carve-out FAIL refuses",
                "carve-out stage.a4_proof_narration",
                verdicts=v)

        # Precondition FAIL refuses.
        v = dict(p.verdicts)
        v["validator.episode_identity"] = "FAIL"
        refused(p, "precondition FAIL refuses",
                "preconditions recompute FAIL", verdicts=v)

        # final_gates FAIL on the exact bytes refuses, even
        # when the packet declares final_gates PASS.
        v = dict(p.verdicts)
        v["final_gates.loudness"] = "PASS"
        rp, vps = p.write(verdicts=v)
        try:
            p.check(rp, vps, runner=fake_gates("FAIL"))
            expect("final_gates FAIL refuses", False,
                   "accepted")
        except rc.ReleaseRefused as exc:
            expect("final_gates FAIL refuses",
                   "final_gates FAIL" in str(exc), str(exc))

        # final_gates judging other bytes refuses.
        rp, vps = p.write()
        try:
            p.check(rp, vps,
                    runner=fake_gates(sha="0" * 64))
            expect("final_gates hash mismatch refuses",
                   False, "accepted")
        except rc.ReleaseRefused as exc:
            expect("final_gates hash mismatch refuses",
                   "not the snapshot" in str(exc), str(exc))

        def rel(**over):
            r = json.loads(json.dumps(p.release))
            for key, value in over.items():
                if value is None:
                    r.pop(key, None)
                else:
                    r[key] = value
            return r

        refused(p, "REJECTED cold pass refuses",
                "cold_pass.verdict is 'REJECTED'",
                release=rel(cold_pass={
                    "verdict": "REJECTED",
                    "film_sha256": p.sha, "by": "Gemini QC"}))
        refused(p, "approved=false refuses",
                "owner_view.approved is False",
                release=rel(owner_view={
                    "approved": False,
                    "film_sha256": p.sha, "by": "Saeed"}))
        refused(p, "approved as string refuses",
                "owner_view.approved is 'true'",
                release=rel(owner_view={
                    "approved": "true",
                    "film_sha256": p.sha, "by": "Saeed"}))
        refused(p, "missing cold_pass refuses",
                "no cold_pass", release=rel(cold_pass=None))
        refused(p, "missing owner_view refuses",
                "no owner_view", release=rel(owner_view=None))
        refused(p, "missing cutter refuses",
                "names no cutter", release=rel(cutter=None))
        refused(p, "film hash mismatch refuses",
                "film hash mismatch",
                release=rel(film={"sha256": "0" * 64}))
        refused(p, "cold pass on other bytes refuses",
                "cold_pass does not bind",
                release=rel(cold_pass={
                    "verdict": "PASS",
                    "film_sha256": "0" * 64,
                    "by": "Gemini QC"}))
        refused(p, "owner approval on other bytes refuses",
                "owner_view does not bind",
                release=rel(owner_view={
                    "approved": True,
                    "film_sha256": "0" * 64, "by": "Saeed"}))
        refused(p, "cold pass by the cutter refuses",
                "person who cut the film",
                release=rel(cold_pass={
                    "verdict": "PASS",
                    "film_sha256": p.sha, "by": " Agent "}))
        refused(p, "cold pass by the owner refuses",
                "recorded by the owner",
                release=rel(cold_pass={
                    "verdict": "PASS",
                    "film_sha256": p.sha, "by": "saeed"}))

        # Duplicate / unknown ids refuse.
        dup = ('{"verdicts": {"validator.claim_value_binding"'
               ': "FAIL", "validator.claim_value_binding": '
               '"PASS"}, "findings": [], "incomplete": [], '
               '"unmapped": []}')
        refused(p, "duplicate verdict key refuses",
                "duplicate", verdict_text=dup)
        v = dict(p.verdicts)
        v["validator.licence_allowlistt"] = "PASS"
        refused(p, "unknown check id refuses",
                "unknown registry id", verdicts=v)
        # Duplicate across two documents refuses.
        rp, vps = p.write()
        try:
            p.check(rp, vps + vps)
            expect("duplicate across documents refuses",
                   False, "accepted")
        except rc.ReleaseRefused as exc:
            expect("duplicate across documents refuses",
                   "duplicate verdict" in str(exc), str(exc))
        # Unmapped finding refuses.
        doc = {"verdicts": p.verdicts, "findings": [],
               "incomplete": [],
               "unmapped": ["gone (focal-face audit)"]}
        refused(p, "unmapped finding refuses",
                "unmapped findings",
                verdict_text=json.dumps(doc))

    # Committed-bytes binding: the packet judged is the
    # packet committed.
    with tempfile.TemporaryDirectory() as td:
        p = Packet(td)
        rp, vps = p.write()
        env = ["git", "-C", td]
        subprocess.run(env + ["init", "-q"], check=True)
        subprocess.run(env + ["add", "release.json",
                              "verdicts.json"], check=True)
        subprocess.run(env + ["-c", "user.email=t@t",
                              "-c", "user.name=t",
                              "commit", "-qm", "packet"],
                       check=True)
        commit = subprocess.run(
            env + ["rev-parse", "HEAD"], check=True,
            capture_output=True, text=True).stdout.strip()
        result = p.check(rp, vps, repo=td, commit=commit)
        expect("committed packet passes", result["ok"])
        # Working-tree edit after the commit refuses.
        v = dict(p.verdicts)
        v["validator.claim_value_binding"] = "FAIL"
        p.write(verdicts=v)
        try:
            p.check(rp, vps, repo=td, commit=commit)
            expect("uncommitted verdict edit refuses",
                   False, "accepted")
        except rc.ReleaseRefused as exc:
            expect("uncommitted verdict edit refuses",
                   "differs from the bytes committed"
                   in str(exc), str(exc))

    # Render route: every job runs the gate; the inputs hash
    # is compared in every job.
    repo = HERE.parents[2]
    wf_a = (HERE.parent / "workflows" / "render.yml") \
        .read_text()
    wf_b = (repo / ".github" / "workflows" / "render.yml") \
        .read_text()
    expect("render.yml copies identical", wf_a == wf_b)
    expect("render.yml gate runs in plan+render+join",
           wf_a.count("--verify-inputs inputs") >= 3,
           str(wf_a.count("--verify-inputs inputs")))
    expect("render.yml inputs hash verified in every job",
           wf_a.count("EXPECTED_SHA256") >= 3)

    print()
    if FAILURES:
        print(f"release_check_negative_tests: "
              f"{len(FAILURES)} FAILURES")
        return 1
    print("release_check_negative_tests: ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
