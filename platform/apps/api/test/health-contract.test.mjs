import test from "node:test";
import assert from "node:assert/strict";
test("health endpoint contract remains under the versioned API prefix", async () => {
  const { readFile } = await import("node:fs/promises");
  const source = await readFile(new URL("../src/main.ts", import.meta.url), "utf8");
  assert.match(source, /setGlobalPrefix\("api\/v1"\)/);
  assert.match(source, /SwaggerModule\.setup\("api\/docs"/);
});
