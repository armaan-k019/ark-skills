---
name: phone-check
description: Test a web page at phone size before saying it works, using Safari's engine as three iPhones and real touch swipes in Chromium, with no Xcode needed. Checks tap targets, covered buttons, sideways overflow, text fields that zoom or ignore typing, swipes that get stuck on a map or canvas, and reduced motion. Use after any visible change to a site, before calling a page done or live, when told "it's buggy on my phone", "does it work on mobile?", or "check it on a phone", and for any page with a canvas, map, modal, form, or fixed bar. For plain pictures use screenshot-proof; to open a page on his own phone use run-it-here.
---

# Phone Check

A phone-sized screenshot shows the layout. It does not show a button under an invisible layer, a map that swallows your swipe, or a field that makes the page jump. Those are what people mean by "buggy on my phone".

Written from two passes over live sites in December 2026, where desktop checks and phone screenshots had passed and the pages still broke in the hand. Not adapted from a third party.

## Step 1: Install the browsers in a temporary folder

Once per session, outside any repo, so no project gains a dependency (about 500 MB):

```sh
D=$(mktemp -d /tmp/phone-check.XXXXXX) && cd "$D"
export PLAYWRIGHT_BROWSERS_PATH="$D/browsers"
npm init -y >/dev/null && npm i --ignore-scripts playwright@1.63.0
npx playwright install webkit chromium-headless-shell
```

Shell variables may not last between calls. Write the folder down, and set `PLAYWRIGHT_BROWSERS_PATH` again in each one.

WebKit is Safari's engine, and every iPhone browser has long been built on it, so it comes first. Playwright can only make a true touch swipe in Chromium, so swipes run there.

## Step 2: Run it

Run the page as a production build (`run-it-here` starts it), then from that folder:

```sh
node <ark-skills>/phone-check/scripts/phone-check.mjs --out "$D/shots" http://localhost:3000/ "http://localhost:3000/map"
```

- `--wait <ms>` for pages that load 3D or data. The default is 1500.
- `--swipe <css>` for a carousel, map, or drawer that is not a canvas. Canvases are always tried.
- `--type` taps each text field and types in it. Use it on a local copy. On a live page, typing can search, save, or send.

Check every page that changed, and one that did not. Include the longest page and the one with the most controls.

| Check | FAIL | look (you decide) |
|---|---|---|
| Loading | HTTP error, page error | |
| Size | no `width=device-width` tag | pinch zoom blocked |
| Sideways overflow | page wider than the screen | something cut off at the edge |
| Tap targets | under 24 px, or covered by something | under 44 px |
| Fields | text under 16 px, so an iPhone zooms in; typing does nothing | |
| Swipes | page does not scroll, slides sideways, or sticks on a canvas | |
| Reduced motion | | first screen still moves |

24 px is the WCAG 2.2 minimum and 44 px is Apple's advice. Exit 1 means something failed. Exit 2 means it did not run, which is not a pass.

## Step 3: Look at every picture

Three phones: a small one (iPhone SE), a usual one (15), and one held sideways, each at the top and full length, plus one with reduced motion. Open them all. Look for:

- Text under a button, notch, or fixed bar, or broken one word to a line.
- Sideways: a map or modal taller than the screen with no way past it.
- Reduced motion: content that was meant to fade in and never appeared.
- A full-length picture can show blank parts that only load when scrolled to. Scroll there before calling it a bug.

## Step 4: Use the one thing the page is for

The script does not know what the page does. Write a short Playwright step for it, with `devices["iPhone 15"]` in WebKit and `tap()`, not `click()`:

- Open and close the menu and each modal. Can it be closed on the small phone?
- Tap something in the canvas or map, and check that the right thing opened. Taps that land a few pixels off are common after a page is scaled.
- Anything that appears on hover needs a tap that does the same.
- Fill in the form and send it, against a local copy.

## Step 5: Fix, then run it again

- Show the fault before fixing it, then the same check passing. A live site against a local fix makes a good pair.
- Keep fixes to phones (`@media (pointer: coarse)` or a width), and compare desktop before and after. It should not move.
- `touch-action: pan-y` lets a page scroll under a canvas that turns sideways.
- Grow a small control's tap area with padding, so it looks the same.
- **If a heavy feature cannot be made good on a phone**, a short line saying it works best on a computer is fine. The rest of the page still has to work.

## Report

```
Phone check: <pages>, on iPhone SE, 15, and 15 sideways (simulated, WebKit); swipes in Chromium
Failed: <page>: <what a person would notice> -> <fixed | open>
Left as is: <small targets and so on, and why>
Not checked: a physical phone, <anything else>
```

Always say it was simulated. It cannot show the on-screen keyboard covering a field, Safari's moving address bar, the notch's safe area, real speed or heat, or how a swipe feels. If one of those matters, get him a link with `run-it-here` Step 5 and name the one thing to try.

## When done

Delete only the folder you made in Step 1, once the pictures he needs are saved elsewhere.

## Tested

From the Step 1 folder: `node --test <ark-skills>/phone-check/scripts/test-phone-check.mjs`. It serves a good page that must pass and a bad one whose seven faults must each be named, all on this machine. On 2027-01-01 the install, the tests, and a run on this repo's skills graph page all worked on macOS 26. That page failed on its filter checkboxes, 20 px tall. The skill has not been compared with a no-skill baseline.
