// Runs phone-check.mjs on a page with nothing wrong and one with one of each fault.
// From the folder that has Playwright: node --test <ark-skills>/phone-check/scripts/test-phone-check.mjs
import { after, describe, test } from "node:test";
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { createServer } from "node:http";
import { mkdtempSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const server = createServer((req, res) => {
  try {
    const body = readFileSync(join(here, "fixtures", req.url.slice(1).replace(/[^a-z.]/g, "")));
    res.writeHead(200, { "content-type": "text/html" }).end(body);
  } catch {
    res.writeHead(404).end("no");
  }
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}`;
after(() => server.close());

const run = (...args) => new Promise((done) => {
  const out = mkdtempSync(join(tmpdir(), "phone-check-"));
  execFile(process.execPath, [join(here, "phone-check.mjs"), "--out", out, ...args], (e, stdout, stderr) =>
    done({ code: e ? e.code : 0, text: stdout + stderr, files: readdirSync(out) }));
});

describe("phone-check", { concurrency: true }, () => {
  test("a good page passes, and every screenshot is written", async () => {
    const r = await run("--type", `${base}/good.html`);
    assert.equal(r.code, 0, r.text);
    assert.doesNotMatch(r.text, /FAIL/);
    assert.match(r.text, /typed in "Name"/);
    assert.match(r.text, /swiping up scrolls the page/);
    assert.match(r.text, /swiping over canvas scrolls the page/);
    assert.match(r.text, /holds still/);
    assert.equal(r.files.length, 7);
  });

  test("each fault on the bad page is named", async () => {
    const r = await run("--type", `${base}/bad.html`);
    assert.equal(r.code, 1, r.text);
    for (const want of [
      /FAIL .*too wide: .*<div> Too wide/, /FAIL .*covers it.*<button> Zoom under <div> Lock/, /FAIL .*under 24 px: <button> Close 16x16/,
      /FAIL .*under 16 px.*Email 13px/, /FAIL .*typing in "Dead" does nothing/, /FAIL .*swiping over canvas does not scroll/, /look .*still moves/,
    ]) assert.match(r.text, want);
  });

  test("a missing page fails, and so does a selector that matches nothing", async () => {
    assert.match((await run("--only", "webkit", `${base}/none.html`)).text, /FAIL .*HTTP 404/);
    assert.match((await run("--only", "swipes", "--swipe", ".nope", `${base}/good.html`)).text, /FAIL .*\.nope matches nothing/);
  });

  test("a server that is down is exit 2, not a pass", async () => {
    const gone = createServer();
    await new Promise((r) => gone.listen(0, "127.0.0.1", r));
    const url = `http://127.0.0.1:${gone.address().port}/`;
    await new Promise((r) => gone.close(r));
    assert.equal((await run(url)).code, 2);
  });
});
