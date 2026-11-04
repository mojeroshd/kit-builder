import { mkdtemp, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { atomicWrite, redactSecrets, sanitize } from "../src/util.js";

describe("reliability and privacy", () => {
  it("atomically writes a file", async () => {
    const dir = await mkdtemp(join(tmpdir(), "yt-audit-"));
    const path = join(dir, "nested", "file.txt");
    await atomicWrite(path, "complete");
    expect(await readFile(path, "utf8")).toBe("complete");
  });
  it("redacts known secret patterns", () => {
    expect(redactSecrets("Authorization: Bearer abc.def")).not.toContain(
      "abc.def",
    );
    expect(
      sanitize({
        cookie: "SID=secret",
        nested: { authorization: "Bearer secret" },
      }),
    ).toEqual({
      cookie: "[REDACTED]",
      nested: { authorization: "[REDACTED]" },
    });
  });

  it("removes signed timedtext URLs from nested raw responses", () => {
    const leaked =
      "https://www.youtube.com/api/timedtext?v=x&expire=123&signature=secret";
    const output = JSON.stringify(
      sanitize({ captions: { base_url: leaked, nested: leaked } }),
    );
    expect(output).not.toContain("signature=secret");
    expect(output).not.toContain("timedtext");
    expect(output).toContain("SIGNED_TEMPORARY_URL_REMOVED");
  });
});
