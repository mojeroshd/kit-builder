import { cp, mkdtemp, readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { importTranscripts } from "../src/importer.js";
import { validatePackage } from "../src/validate.js";

const source = process.env.E2E_SOURCE_PACK;
const transcripts = process.env.E2E_TRANSCRIPT_DIR;

async function transcriptHash(root: string): Promise<string> {
  const manifest = JSON.parse(
    await readFile(join(root, "manifest.json"), "utf8"),
  );
  const hash = createHash("sha256");
  for (const videoId of manifest.input_video_ids)
    hash.update(
      await readFile(join(root, "videos", videoId, "transcript.jsonl")),
    );
  hash.update(await readFile(join(root, "combined", "transcripts.jsonl")));
  return hash.digest("hex");
}

describe.skipIf(!source || !transcripts)(
  "supplied 12-video transcript import",
  () => {
    it("imports all 12, is idempotent, validates, and detects inconsistency", async () => {
      const parent = await mkdtemp(join(tmpdir(), "yt-e2e-"));
      const root = join(parent, "source-pack");
      await cp(source!, root, { recursive: true });
      const first = await importTranscripts(root, transcripts!);
      expect(first.imported).toBe(12);
      const firstHash = await transcriptHash(root);
      const second = await importTranscripts(root, transcripts!);
      expect(second.imported).toBe(12);
      expect(await transcriptHash(root)).toBe(firstHash);

      const validation = await validatePackage(root);
      expect(validation.integrity_valid).toBe(true);
      const combined = (
        await readFile(join(root, "combined", "transcripts.jsonl"), "utf8")
      )
        .trim()
        .split("\n")
        .map((line) => JSON.parse(line));
      expect(new Set(combined.map((segment) => segment.video_id)).size).toBe(
        12,
      );

      const videoId = first.video_ids[0]!;
      await writeFile(
        join(root, "videos", videoId, "transcript.txt"),
        "inconsistent\n",
      );
      const broken = await validatePackage(root);
      expect(broken.integrity_valid).toBe(false);
      expect(
        broken.issues.some((issue) => issue.message.includes("transcript.txt")),
      ).toBe(true);
    }, 60_000);
  },
);
