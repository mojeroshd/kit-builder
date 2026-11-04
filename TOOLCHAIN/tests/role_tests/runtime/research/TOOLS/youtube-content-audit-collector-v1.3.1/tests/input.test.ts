import { describe, expect, it } from "vitest";
import { normalizeInputs, normalizeVideoInput } from "../src/input.js";

describe("input normalization", () => {
  const id = "gxaEcwIZv9I";
  it.each([
    id,
    `https://www.youtube.com/watch?v=${id}&t=3`,
    `https://youtu.be/${id}`,
    `https://youtube.com/shorts/${id}`,
    `https://m.youtube.com/watch?v=${id}`,
  ])("normalizes %s", (value) => expect(normalizeVideoInput(value)).toBe(id));

  it("rejects malformed values", () =>
    expect(() => normalizeVideoInput("not a valid video")).toThrow(/Invalid/));
  it("rejects duplicates after normalization", () =>
    expect(() => normalizeInputs([id, `https://youtu.be/${id}`])).toThrow(
      /Duplicate/,
    ));
});
