---
name: site-watch
description: Notice when a live site breaks between deploys, and get it working again. Use when asked to monitor or watch a site, "tell me if it goes down", "is my site up?", or "the site is down / broken, fix it", and to plan or practice a rollback. Not for checking a deploy that just went out (ship-live).
---

# Site Watch

A deploy check proves the site worked that day. Keys expire, databases pause, providers change, and nobody looks. This covers noticing, then getting back.

Written in January 2027 to fill a gap, before it had been needed on a real outage. Not adapted from a third party.

## Part 1: Watch

**Choose few checks.** For each site: the front page, one page that reads the database, one that must stay locked, and one call through each outside service that is free to make. Give each a word only the right page has, since an error can answer 200. Never probe a route that costs money, writes data, or sends something.

Try one look, which is read only:

```sh
<ark-skills>/site-watch/scripts/watch.sh <state file> https://example.com "/=200:<words>" /locked=401
```

It speaks only when something changes: `DOWN` after two failed looks in a row, `UP` on recovery. One failed look says nothing, because alarms that cry wolf get muted. Keep the state file somewhere that lasts between runs.

**Choose where it runs.** Not a laptop that sleeps, and not the host being watched. Use a scheduler he already has before a new service. GitHub turns off scheduled workflows in a public repo after 60 days without activity. Every 10 to 15 minutes is plenty for a personal site.

**Ask before turning it on.** Say what it checks, how often, where alerts go, and what it costs. A new account is his to make (`owner-steps`). Then prove the alarm: point one check at words that are not there, see the alert arrive, and put it back.

**Watch the watcher.** One "still watching" message a month, or silence means nothing.

## Part 2: When it breaks

**1. Look, two minutes at most.** Run the checks by hand, from another network too if only he sees it. What fails: every page, pages with data, or one feature? What changed: the last deploy, a migration, a key, a provider's status page?

**2. Pick the way back by cause.**

| Cause | Way back |
|---|---|
| The last deploy | roll the host back to the one before |
| A migration or data change | stop. A rollback leaves the database as it is, and old code may not fit it. Use `prod-data-change` |
| A key or setting | fix it (`owner-steps`), then redeploy. A rollback does not restore settings |
| A provider is down | wait, or switch that feature off with a plain message |
| A spike in use or cost | `ai-route-guard` |

**3. Say it and ask.** What is broken, since when, the way back, and what it will undo. Roll back on his yes, unless he gave a standing one.

**4. On Vercel:**

```sh
vercel list --environment production
vercel rollback <deployment url> && vercel rollback status
```

On the free plan only the production deployment just before this one works. Afterwards **new merges do not go live** until a deployment is promoted, so the fix needs `vercel promote <url>`. Forgetting that looks like a second outage. Other hosts: redeploy the last good commit.

**5. Check it** with the same checks plus the thing that broke. Then fix the cause in a normal PR, starting with `git revert` on the bad commit so `main` matches what is live, and ship it with `ship-live`.

**6. Afterwards**, add the check that would have caught it, and run `capture-lessons`.

```
Broken: <what people saw>, <from> to <until>
Cause: <known | suspected>
Back by: <rollback to <commit> | fix>, checked with <checks>
Now: <live commit>; new merges go live: yes | not until <step>
Still open: <the real fix>
```

## Checklist

- Every check is free, read only, and looks for words.
- The alarm was seen to go off once.
- Nothing was switched on or rolled back without a yes.
- After a rollback, he was told whether new merges go live.

## Tested

`python3 site-watch/scripts/test_watch.py`: down, recovery, a single blip, and the wrong page with a 200, against a local server. The Vercel steps come from its documentation (November 2026) and were not run.
