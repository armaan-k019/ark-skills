#!/usr/bin/env node
// Checks pages at phone size: WebKit (Safari's engine) as three iPhones, then
// real touch swipes in Chromium, the only engine here that can make them.
//
// Usage:
//   node phone-check.mjs --out <dir> [--wait <ms>] [--swipe <css>]... [--type] [--only webkit|swipes] <url> [<url> ...]
//
//   --swipe <css>  also swipe over this element (canvases are always tried)
//   --type         tap each text field and type in it. Off by default, because a
//                  live page may search, save, or send as you type.
//
// Prints FAIL (broken), look (a person decides), and ok lines, and writes screenshots.
// Exits 1 if anything failed, 2 if it could not run.
// Loads Playwright from the folder you run it in. Simulated phones, never a real one.

import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import { join, resolve } from "node:path";

const stop = (msg) => { console.error(msg); process.exit(2); };

let pw;
try {
  pw = createRequire(join(process.cwd(), "package.json"))("playwright");
} catch {
  stop("playwright not found in this folder. See Step 1 of phone-check/SKILL.md.");
}

const opts = { out: null, wait: 1500, swipe: [], type: false, only: null, urls: [] };
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === "--out") opts.out = argv[++i];
  else if (a === "--wait") opts.wait = Number(argv[++i]);
  else if (a === "--swipe") opts.swipe.push(argv[++i]);
  else if (a === "--type") opts.type = true;
  else if (a === "--only") opts.only = argv[++i];
  else if (a.startsWith("--")) stop(`unknown flag ${a}`);
  else opts.urls.push(a);
}
if (!opts.out || !opts.urls.length || !Number.isFinite(opts.wait) || ![null, "webkit", "swipes"].includes(opts.only)) {
  stop("usage: phone-check.mjs --out <dir> [--wait ms] [--swipe css]... [--type] [--only webkit|swipes] <url> ...");
}
const out = resolve(opts.out);
mkdirSync(out, { recursive: true });

const PHONES = { se: "iPhone SE (3rd gen)", "iphone-15": "iPhone 15", sideways: "iPhone 15 landscape" };
const labelFor = (url) => {
  const u = new URL(url);
  return (u.pathname + u.search).replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "").toLowerCase() || "root";
};

let failed = 0;
// The checks on a page run at once, so each keeps its own lines and prints them together.
function report(title) {
  const lines = [`\n${title}`];
  return {
    fail: (s) => { failed++; lines.push(`  FAIL  ${s}`); },
    look: (s) => lines.push(`  look  ${s}`),
    ok: (s) => lines.push(`  ok    ${s}`),
    print: () => console.log(lines.join("\n")),
  };
}
const list = (a) => `${a.slice(0, 8).join("; ")}${a.length > 8 ? `; and ${a.length - 8} more` : ""}`;

// Opens a page and gives back what broke while loading.
async function open(browser, context, url) {
  const ctx = await browser.newContext(context);
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message.slice(0, 160)));
  const res = await page.goto(url, { waitUntil: "load", timeout: 60000 });
  await page.waitForTimeout(opts.wait);
  return { ctx, page, errors, status: res?.status() ?? 0 };
}

// Runs in the page. Scrolls each control into view, since a control can only be
// covered where a finger would meet it.
function measure() {
  const wide = document.documentElement.clientWidth;
  const shown = (e) => {
    const r = e.getBoundingClientRect();
    return r.width > 1 && r.height > 1 && e.checkVisibility({ opacityProperty: true, visibilityProperty: true });
  };
  const name = (e) => {
    const t = (e.getAttribute("aria-label") || e.innerText || e.labels?.[0]?.innerText || e.placeholder || e.name || e.id || "").trim().replace(/\s+/g, " ");
    return `<${e.tagName.toLowerCase()}> ${t.slice(0, 30)}`.trim();
  };
  // How an ancestor cuts off what sticks out: "scrolls" is fine, "hidden" is not.
  const cut = (e) => {
    for (let x = e.parentElement; x; x = x.parentElement) {
      const o = getComputedStyle(x).overflowX;
      if (o === "auto" || o === "scroll") return "scrolls";
      if (o === "hidden" || o === "clip") return "hidden";
    }
    return "none";
  };
  const past = [...document.querySelectorAll("body *")].filter((e) => {
    if (!shown(e) || e.parentElement.closest("svg")) return false;
    const r = e.getBoundingClientRect();
    return r.right > wide + 1 || r.left < -1;
  });
  const controls = [...document.querySelectorAll(
    "a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[role=link],[role=checkbox],[role=switch]"
  )].filter((e) => shown(e) && !e.disabled);
  const tiny = [], small = [], covered = [];
  for (const e of controls) {
    // A link inside a sentence is as tall as its line, and WCAG exempts it.
    const inText = e.tagName === "A" && getComputedStyle(e).display === "inline" &&
      [...e.parentElement.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 1);
    // Tapping a label works its checkbox or radio, so the label counts as the target.
    const box = ["checkbox", "radio"].includes(e.type) && e.labels?.[0] ? e.labels[0] : e;
    e.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
    const r = box.getBoundingClientRect();
    const size = `${name(e)} ${Math.round(r.width)}x${Math.round(r.height)}`;
    if (!inText) {
      if (r.width < 24 || r.height < 24) tiny.push(size);
      else if (r.width < 44 || r.height < 44) small.push(size);
    }
    const f = e.getClientRects()[0];
    const top = f && document.elementFromPoint(f.left + f.width / 2, f.top + f.height / 2);
    if (top && !e.contains(top) && !top.contains(e) && ![...(e.labels ?? [])].some((l) => l.contains(top))) {
      covered.push(`${name(e)} under ${name(top)}`);
    }
  }
  scrollTo({ top: 0, behavior: "instant" });
  const notText = ["checkbox", "radio", "range", "file", "color", "submit", "button", "reset", "image"];
  const zooms = controls.filter((e) => /^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName) && !notText.includes(e.type) &&
    parseFloat(getComputedStyle(e).fontSize) < 16).map((e) => `${name(e)} ${getComputedStyle(e).fontSize}`);
  const meta = document.querySelector("meta[name=viewport]")?.content ?? null;
  return {
    wide, over: document.documentElement.scrollWidth - wide, meta, tiny, small, covered, zooms, controls: controls.length,
    past: past.filter((e) => cut(e) === "none").map(name), hidden: past.filter((e) => cut(e) === "hidden").map(name),
  };
}

async function phone(browser, url, label, id) {
  const device = PHONES[id];
  const { ctx, page, errors, status } = await open(browser, pw.devices[device], url);
  await page.screenshot({ path: join(out, `${label}-${id}.png`) });
  const m = await page.evaluate(measure);
  await page.screenshot({ path: join(out, `${label}-${id}-full.png`), fullPage: true });
  const { fail, look, ok, print } = report(`${url} as ${device}, ${m.wide} px wide`);
  if (!status || status >= 400) fail(`HTTP ${status}`);
  if (errors.length) fail(`page errors: ${list(errors)}`);
  if (!/width\s*=\s*device-width/.test(m.meta ?? "")) fail("no width=device-width viewport tag, so a phone shrinks the desktop page");
  else if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\s*(,|$)/.test(m.meta)) look("the viewport tag blocks pinch zoom");
  if (m.over > 1) fail(`page is ${m.over} px too wide: ${list(m.past)}`);
  else ok("no sideways overflow");
  if (m.hidden.length) look(`runs past the edge and is cut off: ${list(m.hidden)}`);
  if (m.covered.length) fail(`something covers it, so a tap misses: ${list(m.covered)}`);
  if (m.tiny.length) fail(`under 24 px: ${list(m.tiny)}`);
  if (m.small.length) look(`under Apple's 44 px: ${list(m.small)}`);
  if (!m.covered.length && !m.tiny.length) ok(`${m.controls} controls, none covered or under 24 px`);
  if (m.zooms.length) fail(`text under 16 px, so an iPhone zooms in on tap: ${list(m.zooms)}`);
  if (opts.type && id === "iphone-15") await type(page, fail, ok);
  await ctx.close();
  return print;
}

async function type(page, fail, ok) {
  const fields = page.locator("input:visible:enabled:not([readonly]), textarea:visible:enabled:not([readonly])");
  for (const f of await fields.all()) {
    const kind = (await f.getAttribute("type")) ?? "text";
    if (!["text", "search", "email", "url", "tel", "password"].includes(kind)) continue;
    const who = (await f.getAttribute("aria-label")) || (await f.getAttribute("placeholder")) || (await f.getAttribute("name")) || kind;
    try {
      await f.tap({ timeout: 3000 });
      const before = await f.inputValue();
      await page.keyboard.type("123");
      const after = await f.inputValue();
      if (after === before) fail(`typing in "${who}" does nothing`);
      else ok(`typed in "${who}"`);
      await f.fill(before);
    } catch (e) {
      fail(`could not tap and type in "${who}": ${e.message.split("\n")[0]}`);
    }
  }
}

// With reduced motion on, two pictures a second apart should be the same.
async function still(browser, url, label) {
  const { ctx, page } = await open(browser, { ...pw.devices[PHONES["iphone-15"]], reducedMotion: "reduce" }, url);
  const first = await page.screenshot({ path: join(out, `${label}-reduced.png`), caret: "hide" });
  await page.waitForTimeout(1000);
  const same = first.equals(await page.screenshot({ caret: "hide" }));
  const { look, ok, print } = report(`${url} with reduced motion`);
  if (same) ok("the first screen holds still");
  else look("the first screen still moves. Fine for a clock or a video someone started, not for decoration");
  await ctx.close();
  return print;
}

async function swipes(browser, url) {
  const { ctx, page } = await open(browser, pw.devices[PHONES["iphone-15"]], url);
  const cdp = await ctx.newCDPSession(page);
  const { fail, look, ok, print } = report(`${url}, swiping`);
  const at = () => page.evaluate(() => ({ x: scrollX, y: scrollY }));
  const swipe = async (x, y, d) => {
    const a = await at();
    await cdp.send("Input.synthesizeScrollGesture", { x, y, ...d, speed: 800, gestureSourceType: "touch" });
    await page.waitForTimeout(400);
    const b = await at();
    return { x: Math.round(b.x - a.x), y: Math.round(b.y - a.y) };
  };
  const view = page.viewportSize();
  const room = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  if (room < 20) {
    look("the page fits on one screen or scrolls inside a box, so swiping was not tested");
    await ctx.close();
    return print;
  }
  const mid = await swipe(view.width / 2, view.height * 0.7, { yDistance: -250 });
  if (mid.y > 0) ok(`swiping up scrolls the page ${mid.y} px`);
  else fail("swiping up in the middle of the screen does not scroll the page");

  const side = await swipe(view.width * 0.7, view.height / 2, { xDistance: -200 });
  if (side.x) fail(`swiping sideways drags the whole page ${side.x} px`);

  for (const css of ["canvas", ...opts.swipe]) {
    const all = await page.locator(css).all();
    if (!all.length && css !== "canvas") fail(`--swipe ${css} matches nothing`);
    for (const [i, el] of all.entries()) {
      // In the middle of the screen, so the swipe lands on it and not on a fixed header.
      await el.evaluate((e) => e.scrollIntoView({ block: "center", behavior: "instant" }));
      await page.waitForTimeout(300);
      const b = await el.boundingBox();
      if (!b || b.width < 40 || b.height < 40) continue;
      const x = Math.min(view.width - 10, Math.max(10, b.x + b.width / 2));
      const y = Math.min(view.height - 20, Math.max(20, b.y + b.height / 2));
      const { y: top } = await at();
      const down = room - top > 20; // swipe the other way at the end of the page
      const r = await swipe(x, y, { yDistance: down ? -150 : 150 });
      const what = `${css}${all.length > 1 ? ` ${i + 1}` : ""}`;
      if (r.y) ok(`swiping over ${what} scrolls the page`);
      else fail(`swiping over ${what} does not scroll the page, so a finger gets stuck on it`);
    }
  }
  await ctx.close();
  return print;
}

async function start(engine, install) {
  try {
    return await engine.launch();
  } catch (e) {
    stop(`could not start ${engine.name()}: ${e.message.split("\n")[0]}\nInstall it with: npx playwright install ${install}`);
  }
}

try {
  const wk = opts.only !== "swipes" && await start(pw.webkit, "webkit");
  const cr = opts.only !== "webkit" && await start(pw.chromium, "chromium-headless-shell");
  for (const url of opts.urls) {
    const label = labelFor(url);
    const jobs = wk ? [...Object.keys(PHONES).map((id) => phone(wk, url, label, id)), still(wk, url, label)] : [];
    if (cr) jobs.push(swipes(cr, url));
    for (const print of await Promise.all(jobs)) print();
  }
  await Promise.all([wk, cr].map((b) => b && b.close()));
} catch (e) {
  stop(`stopped early: ${e.message}`);
}
console.log(`\n${failed ? `${failed} failed` : "Nothing failed"}. Screenshots: ${out}\nSimulated phones, not a physical one.`);
process.exit(failed ? 1 : 0);
