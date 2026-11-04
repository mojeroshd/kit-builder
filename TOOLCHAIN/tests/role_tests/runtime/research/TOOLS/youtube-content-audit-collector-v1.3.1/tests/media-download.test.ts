import { mkdtemp, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { downloadAsset, downloadFirstAvailable } from "../src/collector.js";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("media download hardening", () => {
  it("retries 5xx and then succeeds", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(new Response("busy", { status: 500 }))
      .mockResolvedValueOnce(
        new Response(new Uint8Array([1, 2, 3]), {
          status: 200,
          headers: { "content-type": "image/jpeg" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);
    const directory = await mkdtemp(join(tmpdir(), "yt-media-"));
    const path = join(directory, "image.jpg");
    await downloadAsset("https://example.test/image.jpg", path, {
      retries: 1,
    });
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect((await readFile(path)).byteLength).toBe(3);
  });

  it("falls back to a lower-resolution thumbnail", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(new Response("missing", { status: 404 }))
      .mockResolvedValueOnce(
        new Response(new Uint8Array([9]), {
          status: 200,
          headers: { "content-type": "image/png" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);
    const directory = await mkdtemp(join(tmpdir(), "yt-media-"));
    const result = await downloadFirstAvailable(
      [
        { url: "https://example.test/high.jpg", width: 1920, height: 1080 },
        { url: "https://example.test/low.jpg", width: 640, height: 360 },
      ],
      join(directory, "thumbnail.jpg"),
    );
    expect(result.downloadedCandidate?.width).toBe(640);
    expect(result.failures).toHaveLength(1);
  });
});
