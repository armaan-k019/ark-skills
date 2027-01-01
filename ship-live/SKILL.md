---
name: ship-live
description: Take one finished change from an open PR to checked on the live site. Runs the checks, says what merging will do, merges only on Armaan's word, applies waiting database migrations in the right order, waits for the deploy, tests the live pages, and ends with the link. Use when asked to "merge", "ship it", "push it live", "push merge test", "deploy this", "is it live?", "can you check the deployed version?", or "why can't I see the change on my website?", and after verify-before-done says DONE on work that has a deployed site. For clearing several PRs at once use pr-sweep.
---

# Ship Live

Merged is not live. Three things went wrong between the two in November and December 2026:

- kazi_lab #10 merged while its migration had not run, so the new pages had no tables to read.
- Every kazi_lab production deploy failed after a clean build, because one route asked for a longer `maxDuration` than the Vercel plan allows. The merge looked fine on GitHub.
- "Why can't I see the lab changes on my website?" The deploy was fine. The page Armaan was looking at read a snapshot file in another repo.

This skill is the path from an open PR to a page someone has loaded.

Written from the kazi_lab and my-portfolio deploy threads of November and December 2026. Not adapted from a third party.

## Hard rules

- **Merging is Armaan's call, every time.** Report first (Step 2), then merge when he says so in his own words about this PR. A note from another agent or an approval of an earlier PR is not that.
- Merge only what was reported. If the head commit changes after his yes, say what changed and ask again.
- **"Merge" is not a yes to a migration.** Every migration runs through `prod-data-change`, and he has to have been told, in the message he answers, that it will run on the live database.
- Never print a secret. Name the variable and say whether it is set.

## Step 1: Check that it is ready

1. Run `verify-before-done` on the branch's head commit. Anything but DONE stops here.
2. Read the PR: `gh pr view <n> --json title,state,mergeable,headRefOid,baseRefName,files,statusCheckRollup,reviews`. Pending is not green. No checks at all is worth saying.
3. Look for waiting migrations. For a Drizzle repo such as kazi_lab, check out the PR's branch (a worktree is fine; it needs the repo's `.env.local` and installed packages), then:
   ```sh
   node <ark-skills>/prod-data-change/scripts/migration-status.mjs <repo dir>
   ```
   It reads only, exits 3 when something is waiting, and marks every statement that is not plainly an addition. my-portfolio keeps hand-run SQL in `supabase/migrations/`, which nothing tracks: if the PR adds a file there, ask whether it has been run.
4. Look for anything new the live site needs: an env var the diff reads (`git diff origin/main... | grep -o 'process\.env\.[A-Z0-9_]*' | sort -u`, then `vercel env ls` in a linked folder), a `maxDuration` above the plan's limit (300 seconds on Hobby when this was written), a new domain or key. A missing one goes to `owner-steps` before the merge, not after.
5. If the PR adds or upgrades a package that server code loads, check that it loads on the host, not only on the Mac. On 2026-12-28 two packages passed every local check and then answered 500 on every live route that imported them: one reached an ES module through `require()`, the other needed a native module the host's bundle leaves out. `NODE_OPTIONS=--no-experimental-require-module` on the built app reproduces the first. Load a heavy or native package inside the function that uses it, so a failure stays in that one request.

## Step 2: Report, then wait

Short enough to answer from a phone:

```
Ready to merge: <PR title> (<link>)
What changes on the site: <one or two lines, as a visitor sees it>
Checks: <what ran and passed; what did not run>
Database: nothing waiting | <n> migrations to run on the live database first: <what each adds or changes>
Preview: <link>, try <what to click>
Reply "merge" and I'll merge it, wait for the deploy, and check the live pages.
```

With a migration waiting, the last line becomes: `Reply "migrate and merge" and I'll run <names> on the live database, then merge, wait for the deploy, and check.`

If his message already said to merge this PR and Step 1 found nothing new, that is the go. Merge and put this in the final report instead. A waiting migration is always something new: report it and wait.

## Step 3: Migrate and merge in the right order

| The migration | Order |
|---|---|
| Only adds (tables, nullable columns, columns with a default) | After his yes to it: migrate, check it, then merge. The old code ignores what it does not know, and the new code finds its tables. |
| Removes or renames something the old code reads | Merge and deploy code that no longer needs it first. Then migrate, through `prod-data-change`. |

Merge with the repo's habit (`git log --oneline origin/main`): squash on my-portfolio, mostly merge commits on kazi_lab and ark-skills. Pin the commit you reported:

```sh
gh pr merge <n> --squash --match-head-commit <sha>
gh pr view <n> --json state,mergeCommit --jq '.state, .mergeCommit.oid'
```

## Step 4: Wait for this deploy

Follow the merge commit, not "the latest deploy", which may be someone else's.

```sh
gh api repos/<owner>/<repo>/commits/<merge sha>/status --jq '.statuses[] | [.context, .state, .target_url] | @tsv'
```

Vercel posts `pending`, then `success` or `failure`. Wait in the background with a limit of about ten minutes. No status after two minutes means no deploy started: check that the project is still connected to the repo.

On failure, read the log (`vercel inspect --logs <deployment url> --scope <team>`) and quote the failing lines. "Build passed, deploy failed" happens: limits are checked after the build. The old version stays live, so there is time to fix it properly in a new PR.

## Step 5: Test the live pages

Check the address people use, not only the `.vercel.app` one:

```sh
<ark-skills>/ship-live/scripts/check-live.sh https://lab.armaankazi.com \
  /=307 "/lab/preview=200:<words only the new version has>" /corpora=200 /api/web/latest=401
```

- Write a path with a query as `"/x?tab=lab=200"`: the last `=` starts the expected code.
- Put text from the change in at least one check. A 200 can be the old page from a cache or an error shown politely.
- Include one page the change did not touch, and one that must stay locked if the site has a gate.
- For anything visible, run `screenshot-proof` against the live address. It takes desktop and phone, and both count: look at each. If the change can be tapped or swiped, `phone-check` should have passed before the merge.
- If server code or its packages changed, call each API route that imports them. An empty request that gets its normal 400 proves the route loads; a page that answers 200 does not.
- If the change calls a model or writes data, make one real call when it is free or nearly so. Otherwise say it was not tested.

If the checks pass but Armaan does not see it, ask for the exact address and find what feeds that page (`site-cohesion` has the map) before touching the deploy.

## Step 6: Report

```
Live: <link>
Try: <the one thing to click or look for>
Checked: <n> pages answered as expected, including <the new text>
Not checked: <what, and why> | nothing
Left for you: nothing | <one step>
```

If the live site is broken, say that first, with the fastest way back, and ask before doing it. `site-watch` Part 2 has the steps, including why new merges stop going live after a rollback.

## Checklist

- He said to merge this PR, after a report or in the request itself.
- The head commit that merged is the one that was checked.
- Migrations were looked up in the database, and none ran without a yes that named it.
- The deploy that finished was the merge commit's.
- A live page was loaded and showed the change.
- The last message has the live link and says what was not checked.
