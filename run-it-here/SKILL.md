---
name: run-it-here
description: Get an app running on Armaan's Mac right now, on the right branch, and hand over the address and what to try, including on a phone. Handles busy ports, missing installs and env files, and stale servers. Use when asked to "run it locally", "launch localhost", "open it up so I can see", "put the new code on localhost", "how do I see it now?", "show me the mobile view", or "how can I view it on my phone?".
---

# Run It Here

"Run locally rn" means Armaan wants to be looking at it in a minute. What usually goes wrong is not starting the server: it is showing the wrong branch, landing on a port another project holds, or handing over an address with no hint about what changed.

Written from the localhost threads for kazi_lab, TidePool, and my-portfolio in October and November 2026. Not adapted from a third party.

## Step 1: Pick the right code

- Find which branch has the change he means. Usually it is the one just worked on or the open PR's; if he said "the site", it is `origin/main`. Say which one you chose.
- `git fetch` first, and compare. Local checkouts here fall behind quickly: my-portfolio's was 24 commits behind on 2026-12-28.
- **Do not switch branches in a checkout that has uncommitted work or that another session is using.** Check `git status --short` and `git worktree list`. If the branch already has a worktree, run it there. If not, make one: `git worktree add ../<repo>-<topic> <branch>`.

## Step 2: Find out how it runs

Read the project's CLAUDE.md, then `.claude/launch.json`, then `package.json`. Known ones:

| Project | From | Command |
|---|---|---|
| my-portfolio | the repo root | `npm run dev -- -p <port>` |
| kazi_lab (Corvid) | the repo root | `node apps/web/node_modules/next/dist/bin/next dev apps/web -p <port>` |
| ark-console | the repo root | `node lib/server.js` (port 7777) |

Install only if `node_modules` is missing or the lockfile changed since: `npm ci`, or `corepack pnpm install --frozen-lockfile` for kazi_lab (pnpm is not on the PATH).

A new worktree has no env file. Copy `.env.local` from the main checkout (kazi_lab has one in the root and one in `apps/web`), never print it, and check that git ignores it. **kazi_lab's points at the live database**, so clicking around locally can change real data. Say so when what he will try writes something.

## Step 3: Deal with the port

```sh
lsof -nP -iTCP:3000 -sTCP:LISTEN                        # who has it
lsof -a -p <pid> -d cwd -Fn | tail -1                   # which folder it runs from
```

- Same project and same folder: it may already be what he wants. Load it and check that it shows the change before starting a second one.
- Anything else: leave it alone and use the next free port. It may be another session's.
- Stop a server only if you started it or he asked, and only by that PID. `pkill -f "next dev"` kills every project's server.

## Step 4: Start it and look

Start it so that it outlives this turn (a background command or service), with its log in a file. Then wait for the page rather than sleeping:

```sh
curl -s -o /dev/null -w '%{http_code}\n' --retry 30 --retry-delay 1 --retry-connrefused http://localhost:<port>/<page>
```

Load the page that changed, not only `/`, and look at it (`screenshot-proof`). Read the log for errors. If a Next app reloads in a loop or reports a corrupt cache, delete that app's `.next` folder and start again.

If he asked to see it, open it: `open http://localhost:<port>/<page>`.

## Step 5: On a phone

`localhost` on a phone is the phone. Three ways, best first:

1. **A preview link**, when the branch is pushed and Vercel builds it. It works anywhere and has HTTPS, which cameras, microphones, and location need. He may have to be signed in to Vercel on the phone. Check that the preview is for the newest commit.
2. **The Mac's address on the same Wi-Fi.** Get it with `ipconfig getifaddr en0`. A Next dev server refuses its scripts to other addresses, so the page appears but does nothing. Serve a real build instead: `next build`, then `next start -p <port>`, which listens on the whole network. For Vite, use `npm run dev -- --host`. Test the address from the Mac first. If the phone cannot reach it, it is usually the macOS firewall prompt, or a campus or guest network that keeps devices apart, in which case use the preview link.
3. **Phone size on the Mac**, when he only wants to see the layout: `screenshot-proof --only phone`, or `phone-check` to test taps and swipes too. Say that it is a simulation.

Anyone on the same network can open option 2, so stop it when he is done. Do not use it for kazi_lab without its access gate.

## Step 6: Hand over

```
Running: http://localhost:<port>/<page>
Phone: <link> | same Wi-Fi: http://<address>:<port>/<page>
This is: <branch>, <what is in it that main does not have>
Try: 1. <click this> 2. <expect that>
Stop it: lsof -ti tcp:<port> -sTCP:LISTEN | xargs kill
```

Then wait for his reaction. Do not open or merge a PR because it ran.

## Checklist

- The branch is named and is the one with the change.
- No other session's files or server were touched.
- The changed page was loaded and looked at, not only the port.
- The message says what to try.
- A phone link, if asked for, was tested.
