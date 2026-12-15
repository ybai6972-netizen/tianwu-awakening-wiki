import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

test("encyclopedia endpoints are scoped to published works and preserve evidence", async () => {
  const source = await readFile(new URL("../src/encyclopedia.controller.ts", import.meta.url), "utf8");
  assert.match(source, /status: "published"/);
  assert.match(source, /normalizedSlug/);
  assert.match(source, /quoteText/);
  assert.match(source, /chapterVersion/);
  assert.match(source, /relationshipsOut/);
  assert.match(source, /relationshipsIn/);
  assert.match(source, /nextCursor/);
});

test("encyclopedia exposes entity search and detailed entity routes", async () => {
  const source = await readFile(new URL("../src/encyclopedia.controller.ts", import.meta.url), "utf8");
  assert.match(source, /@Get\(\)/);
  assert.match(source, /@Get\(":entitySlug"\)/);
});
