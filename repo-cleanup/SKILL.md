---
name: repo-cleanup
description: Go through a whole project, remove what it no longer needs, and prove nothing broke. Reads every file, takes a baseline, checks each removal against the ways a file can be used without being imported, commits in small groups, and lists what it was unsure about instead of deleting it. Use when asked to "clean up the repo", "go through all my files and remove what's unneeded", "delete dead code", "remove unused files or packages", or "this project is a mess". For one change's leftovers use simplify; for over-engineered code that is still used, use ponytail.
---

# Repo Cleanup

The goal is a smaller project that does exactly what it did before. Finding unused files is easy, since tools do it in seconds. The work is in the files that look unused and are not.

Written from my-portfolio's own rules and cleanup branches and kazi_lab's structure, checked on 2026-12-28. Not adapted from a third party.

## Hard rules

- Run `solo-repo-check` first. If the repo is not his alone, stop at the list and change nothing.
- Work on a branch in a new worktree from `origin/main`. Never in a checkout with someone's uncommitted work.
- Only delete what git can bring back. **An untracked or ignored file has no second copy**: list it, never delete it. That includes `.env*`, data folders, and stray PDFs.
- When unsure, keep it and list it.
- The repo's own CLAUDE.md wins. my-portfolio asks for a yes before tracked content is deleted, and kazi_lab wants a person to review changes before a commit. Step 4 ends with that yes.
- Cleanup changes no behavior and adds no features. A bug found on the way goes in the report, or to `repo-tuneup` if he asked for fixes and speed.
- No database rows, no branches, no deployments. Those are separate requests (`prod-data-change`).

## Step 1: Know what the project is

Read its CLAUDE.md, README, package scripts, and config, then list what must keep working: each route, command, scheduled job, and public address. Check open PRs and other worktrees too (`gh pr list`, `git worktree list`). A file nothing uses on `main` may be half of a branch in progress.

## Step 2: Take a baseline

Run every check the project has (`verify-before-done` finds them) and save the output: build, types, lint, tests, and the list of routes the build prints. Record existing failures, so they are not blamed on the cleanup. Record file count, package count, and size.

If there are no tests, screenshot the main pages now with `screenshot-proof`, to compare later.

## Step 3: Read everything, then list candidates

Read every tracked source file. In a large repo, split the folders between read-only subagents that return only a list with reasons. A scanner helps find leads: `npx knip` for JavaScript and TypeScript, `vulture` for Python. Its output is a list of questions, not a list of deletions.

Sort each candidate:

| Kind | Example |
|---|---|
| Dead | No reference of any sort, and nothing outside could call it |
| Duplicate | Two copies of one helper, or a folder copied elsewhere |
| Leftover | The API route, images, and types of a page that was removed |
| Stale | A doc describing something that is gone, a finished run's scratch files |
| Heavy | An image far larger than it is ever shown |

## Step 4: Try to prove each one is used

Search for the file name, the export name, the route, and the folder, across code, content, docs, config, and scripts. Then go through how things get used without an import:

- **By convention.** Next's `page`, `layout`, `route`, `loading`, `not-found`, `sitemap`, `opengraph-image`, and `proxy` files. Anything in `public/` can be linked from outside.
- **By a built string.** `/logos/${slug}.png`, dynamic imports, or a folder read with `fs`. Search for the folder, not only the file.
- **On purpose, unlisted.** my-portfolio has demos and project pages with no card, reached by a code or a direct link. They look orphaned. They are not.
- **By name from a shell.** kazi_lab's scheduler starts agents as command lines, so many files are used only through a `package.json` script.
- **By another repo.** `/setup` reads this repo's graph file, and Corvid reads my-portfolio's `/api/research`. Search the sibling repos in `~/dev`.
- **By a person.** A script run by hand twice a year. Check `git log -1 -- <file>` and ask.
- **As history.** Applied database migrations, `licenses/`, notices, decision records, lessons. Never remove these.

A package needs the same care: look for it in config files, scripts, and as another package's peer dependency.

Found a use: keep it. Found none and it is tracked: remove it. Anything between goes on the unsure list.

**Then show him the removal list and wait**: grouped, with counts and sizes, one reason per group, and the unsure items numbered. If he said in the request to go ahead without asking, skip the wait and put the list in the PR.

## Step 5: Remove in small groups

One kind of thing per commit (assets, then components, then packages), with the reason in the message. After each group run the build and the types; after the last, everything. If something breaks, revert that commit and move its files to the unsure list. Do not patch around it.

- Remove packages with the package manager, so the lockfile follows.
- After removing a file, look again: what it imported may now be unused.
- When you remove a page or a feature, note the last commit that had it, so it can be found again.
- Do not reformat or rename. It hides the deletions.

## Step 6: Prove it is the same

Run every baseline check again and compare. The route list must match except for routes removed on purpose. Load the main pages, plus at least one of each unusual kind from Step 4 (an unlisted demo, a page whose images are built from strings). Look for missing images: a build does not notice a deleted file in `public/`.

## Step 7: Report

```
Cleaned: <project>, PR <link>
Removed: <n> files, <n> packages, <size>. By group: ...
Still works: <checks, before and after>; <pages loaded>
Not sure, kept: 1. <file>: <why it looks unused, what would settle it>
Only on this Mac, not touched: <untracked files>
Found but not fixed: <bugs>
```

Put a suggested answer next to each unsure item, so he can reply "yes to 1, 3, 4". Do not merge.

## Checklist

- The baseline was saved before the first deletion.
- Every removal survived Step 4, not only a scanner, and he saw the list.
- Nothing untracked was deleted.
- Each commit is one kind of removal and builds.
- The route list and pages match the baseline.
- The unsure list is numbered, with a suggestion for each.
