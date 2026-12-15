import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

test("web reader pages call the published catalogue and immutable chapter APIs", async () => {
  const library = await readFile(new URL("../src/app/library/page.tsx", import.meta.url), "utf8");
  const work = await readFile(new URL("../src/app/works/[slug]/page.tsx", import.meta.url), "utf8");
  const reader = await readFile(new URL("../src/app/works/[slug]/chapters/[ordinal]/page.tsx", import.meta.url), "utf8");
  const api = await readFile(new URL("../src/lib/api.ts", import.meta.url), "utf8");
  assert.match(library, /\/works\?limit=50/);
  assert.match(work, /\/chapters\?limit=100/);
  assert.match(reader, /chapter\.body/);
  assert.match(api, /cache: "no-store"/);
  assert.match(library, /書庫服務尚未連線/);
});
