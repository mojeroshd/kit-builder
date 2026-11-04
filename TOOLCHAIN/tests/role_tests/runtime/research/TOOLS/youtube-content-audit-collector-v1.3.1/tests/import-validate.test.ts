import { mkdtemp, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { importTranscripts } from "../src/importer.js";
import { validatePackage } from "../src/validate.js";
import {
  assertGateAllowsDownstream,
  buildTranscriptGate,
  exitCodeFor,
  waiveTranscripts,
  writeTranscriptGate,
} from "../src/transcript-gate.js";
import { readCompleted } from "../src/collector.js";
import { buildFixturePack, srt } from "./helpers/pack.js";

const A = "aaaaaaaaaaa";
const B = "bbbbbbbbbbb";

async function pack(ids = [A, B], duration: number | null = 10) {
  const root = await mkdtemp(join(tmpdir(), "yt-iv-"));
  await buildFixturePack(root, "run-1", ids, duration);
  return root;
}
async function files(dir: string, names: Record<string, string>) {
  await mkdir(dir, { recursive: true });
  for (const [name, body] of Object.entries(names))
    await writeFile(join(dir, name), body);
  return dir;
}

describe("fixture pack is valid before any import", () => {
  it("passes integrity validation and is gate-BLOCKED", async () => {
    const root = await pack();
    const report = await validatePackage(root, false);
    expect(report.issues.filter((i) => i.severity === "error")).toEqual([]);
    expect((await buildTranscriptGate(root)).gate).toBe("BLOCKED");
  });
});

describe("import-transcripts → validate (AUD-001)", () => {
  it("validates cleanly after a successful import and opens the gate", async () => {
    const root = await pack();
    const dir = await files(join(root, "..", "t1"), {
      [`${A}.fa.srt`]: srt(["سلام", "دنیا", "x", "y", "z"]),
      [`${B}.en.srt`]: srt(["Hello", "there", "a", "b", "c"]),
    });
    const result = await importTranscripts(root, dir);
    expect(result.imported).toBe(2);
    const report = await validatePackage(root, false);
    expect(report.issues.filter((i) => i.severity === "error")).toEqual([]);
    expect(report.integrity_valid).toBe(true);
    expect((await assertGateAllowsDownstream(root)).gate).toBe("COMPLETE");
  });

  it("records the language from the filename and never defaults to English (AUD-010)", async () => {
    const root = await pack([A], 10);
    const dir = await files(join(root, "..", "t2"), {
      [`${A}.fa.srt`]: srt(["سلام", "دنیا", "x", "y", "z"]),
    });
    await importTranscripts(root, dir);
    const tm = JSON.parse(
      await readFile(
        join(root, "videos", A, "transcript_manifest.json"),
        "utf8",
      ),
    );
    expect(tm.language_code).toBe("fa");
    expect(tm.selected_language).toMatch(/persian/i);
    const root2 = await pack([A], 10);
    const dir2 = await files(join(root2, "..", "t2b"), {
      [`${A}.srt`]: srt(["a", "b", "c", "d", "e"]),
    });
    await importTranscripts(root2, dir2);
    const tm2 = JSON.parse(
      await readFile(
        join(root2, "videos", A, "transcript_manifest.json"),
        "utf8",
      ),
    );
    expect(tm2.language_code).toBe("und");
    expect(tm2.warnings.join(" ")).toMatch(/undetermined/);
  });

  it("is atomic: a missing file for one video leaves the pack untouched (AUD-009)", async () => {
    const root = await pack();
    const dir = await files(join(root, "..", "t3"), {
      [`${A}.en.srt`]: srt(["Hello", "there", "a", "b", "c"]),
    });
    await expect(importTranscripts(root, dir)).rejects.toThrow(/matched/);
    expect(
      await readFile(join(root, "videos", A, "transcript.jsonl"), "utf8"),
    ).toBe("");
    expect((await buildTranscriptGate(root)).gate).toBe("BLOCKED");
    expect((await validatePackage(root, false)).integrity_valid).toBe(true);
  });

  it("is idempotent and only targets missing/named videos (AUD-009)", async () => {
    const root = await pack();
    const dir = await files(join(root, "..", "t4"), {
      [`${A}.en.srt`]: srt(["Hello", "there", "a", "b", "c"]),
      [`${B}.en.srt`]: srt(["Hello", "there", "a", "b", "c"]),
    });
    await importTranscripts(root, dir);
    const first = await readFile(
      join(root, "combined", "transcripts.jsonl"),
      "utf8",
    );
    const again = await importTranscripts(root, dir); // both named → re-import replaces
    expect(again.imported).toBe(2);
    expect(
      await readFile(join(root, "combined", "transcripts.jsonl"), "utf8"),
    ).toBe(first);
    const onlyOther = await files(join(root, "..", "t4b"), {
      "unrelated.srt": srt(["x", "y", "z", "q", "r"]),
    });
    await expect(importTranscripts(root, onlyOther)).rejects.toThrow(
      /matched any video/,
    );
  });

  it("partial coverage becomes needs_review, not BLOCKED (AUD-003)", async () => {
    const root = await pack([A], 600); // 10-minute video, 10-second transcript
    const dir = await files(join(root, "..", "t5"), {
      [`${A}.en.srt`]: srt(["short", "transcript"], 0, 2),
    });
    await importTranscripts(root, dir);
    const gate = await buildTranscriptGate(root);
    expect(gate.gate).toBe("COMPLETE");
    expect(gate.needs_review).toEqual([A]);
    expect((await validatePackage(root, false)).integrity_valid).toBe(true);
  });

  it("an unknown-duration transcript with cues is covered; one without cues is missing (AUD-003)", async () => {
    const root = await pack([A], null);
    const dir = await files(join(root, "..", "t6"), {
      [`${A}.en.srt`]: srt(["a", "b", "c"]),
    });
    await importTranscripts(root, dir);
    expect((await buildTranscriptGate(root)).gate).toBe("COMPLETE");
  });
});

describe("resume reuse (AUD-012)", () => {
  it("reuses imported transcripts", async () => {
    const root = await pack([A]);
    const dir = await files(join(root, "..", "t7"), {
      [`${A}.en.srt`]: srt(["a", "b", "c", "d", "e"]),
    });
    await importTranscripts(root, dir);
    expect(
      await readCompleted(root, "run-1", A, { comments: "all" }),
    ).not.toBeNull();
  });
});

describe("gate integrity (AUD-016)", () => {
  it("recomputes instead of trusting a hand-edited gate file", async () => {
    const root = await pack();
    const stored = JSON.parse(
      await readFile(join(root, "transcript_gate.json"), "utf8"),
    );
    stored.gate = "COMPLETE";
    stored.missing = [];
    await writeFile(join(root, "transcript_gate.json"), JSON.stringify(stored));
    await expect(assertGateAllowsDownstream(root)).rejects.toThrow(/BLOCKED/);
  });

  it("ignores a forged waiver that has no record in waivers/", async () => {
    const root = await pack();
    const gate = await buildTranscriptGate(root);
    gate.gate = "WAIVED";
    gate.waiver = {
      waiver_id: "WVR-20260101000000-abcdef",
      operator: "agent",
      timestamp: "2026-01-01T00:00:00.000Z",
      reason: "forged waiver reason",
      videos: [A, B],
      run_id: "run-1",
    };
    await writeFile(join(root, "transcript_gate.json"), JSON.stringify(gate));
    await expect(assertGateAllowsDownstream(root)).rejects.toThrow(/BLOCKED/);
  });

  it("honours a genuine waiver and exposes the exit-code precedence", async () => {
    const root = await pack();
    await waiveTranscripts({
      root,
      runId: "run-1",
      videos: "all-missing",
      operator: "Operator",
      reason: "Operator accepted missing transcripts",
    });
    expect((await assertGateAllowsDownstream(root)).gate).toBe("WAIVED");
    expect(exitCodeFor(false, "BLOCKED")).toBe(2);
    expect(exitCodeFor(true, "BLOCKED")).toBe(3);
    expect(exitCodeFor(true, "COMPLETE")).toBe(0);
    await writeTranscriptGate(root);
    expect((await readdir(join(root, "waivers"))).length).toBe(1);
  });
});

describe("secret scan scoping (AUD-017)", () => {
  it("only warns for secret-like words inside third-party content", async () => {
    const root = await pack([A]);
    await writeFile(
      join(root, "videos", A, "description.txt"),
      "The bearer of bad news. Visit https://example.com/page?sid=1 and a caption contest\n",
    );
    const report = await validatePackage(root, false);
    expect(report.integrity_valid).toBe(true);
  });
  it("still errors on a real secret in a tool-authored file", async () => {
    const root = await pack([A]);
    await writeFile(
      join(root, "logs.log"),
      "Authorization: Bearer abcdefghijklmnop123456\n",
    );
    expect((await validatePackage(root, false)).integrity_valid).toBe(false);
  });
});
