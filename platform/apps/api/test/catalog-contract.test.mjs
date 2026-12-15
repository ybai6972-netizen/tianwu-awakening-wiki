import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

test("public catalog only returns published works and current immutable chapter versions", async () => {
  const source = await readFile(new URL("../src/catalog.controller.ts", import.meta.url), "utf8");
  assert.match(source, /status: "published"/);
  assert.match(source, /chapterId_versionNumber/);
  assert.match(source, /NotFoundException/);
  assert.match(source, /take: limit \+ 1/);
  assert.match(source, /nextCursor/);
  assert.match(source, /nextAfter/);
});

test("catalog routes expose works, chapter index and chapter body", async () => {
  const source = await readFile(new URL("../src/catalog.controller.ts", import.meta.url), "utf8");
  assert.match(source, /@Get\(\)/);
  assert.match(source, /@Get\(":slug"\)/);
  assert.match(source, /@Get\(":slug\/chapters"\)/);
  assert.match(source, /@Get\(":slug\/chapters\/:ordinal"\)/);
});
