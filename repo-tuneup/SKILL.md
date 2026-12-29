---
name: repo-tuneup
description: Improve a working repo without changing what it produces, by finding and fixing real bugs, making the slow parts measurably faster, and proving the output is identical, all in one PR that waits for approval. Works on one repo or a batch. Use when asked to "optimize my repos", "make this faster", "find bugs and clean it up", "tune up this project", or "go through all my projects and improve them". For only removing unused files use repo-cleanup; for an algorithm benchmark or paper numbers use experiment-discipline.
---

# Repo Tuneup

The easy version of this job produces a large diff, a claimed speedup, and a behavior change nobody noticed. This version ends with a few fixes that each have a failing test behind them, speedups with numbers, and evidence that everything else is the same.

Written from a pass over nine repos (Python, Rust, C++, Go, TypeScript) on 2026-12-28. Not adapted from a third party.

## Hard rules

- `solo-repo-check` says SOLO before the first write. Otherwise leave the repo alone.
- Work in a new worktree from a fresh `origin/main`. One branch and **one PR per repo**, with a commit per kind of change.
- Do not merge. Armaan merges, or says "merge" about that PR. Never delete a branch, merged or not.
- Same input, same output. The only allowed differences are the bugs you fix, each listed.
- No live services: run the tests through `offline-tests` until you know they are safe.
- Do not touch frozen or recorded things: registered experiment code, pinned hashes, published results, benchmark tables. Search the docs for "frozen", "registered", and "pinned" first.
- Finding nothing worth changing is a good result. Say so and open no PR.

## Step 1: Baseline

Run every check on `origin/main` before editing and save the output (`verify-before-done` finds them). Write down what already fails or is flaky, so it is neither blamed on you nor quietly fixed. Read what CI runs too, since it may check things your machine cannot.

## Step 2: Find real bugs

Read the code. A linter finds style; these places held the bugs:

- **Edges of input:** empty, NaN, zero, negative, huge, invalid UTF-8, a size that wraps.
- **Failure paths:** one failed item that drops or shifts the rest, an error reported as "not found", a failure that exits 0.
- **Time:** timezone-less dates, tests that read the real clock, a timer started from a default instead of the setting.
- **Order:** renames applied one after another (a swap merges them), an old job's cleanup stopping the new one.
- **Doubles:** the same event handled twice, the same code in two files with only one fixed.
- **Checks that cannot fail** (`check-audit`).

A bug counts when you can show it. Write the test, watch it fail on `main` for the right reason, then fix it. If you cannot make it fail, it goes in the report as a suspicion, not in the diff.

## Step 3: Find what is slow

Profile a realistic input before choosing anything. Typical finds: the same file or query read again on every call, a scan inside a loop that an index or dictionary replaces, one call per item where a batch exists, work done at startup that most runs never use.

Skip a part that takes 2% of the time, however ugly. Skip a change that adds complexity for a gain within noise.

## Step 4: Capture the old output

Before changing a hot path, keep the old version runnable (a worktree of `origin/main`) and run both on the same inputs: real data, plus random and awkward cases, ties included. Compare bytes or hashes.

- If the old code gives different answers from run to run, find out why before comparing.
- If floats may move in the last digits, say so and by how much. "Identical" means identical.
- For a web app, compare responses, the route list, and screenshots.

## Step 5: Measure

`experiment-discipline` has the method. What this kind of pass adds:

- **Interleave** old and new runs, at least 5 each, and report medians with the input size.
- **On a busy machine, wall time lies**, and running several repos at once makes it busy. Report CPU time or retired instructions beside it (`/usr/bin/time -l` on macOS), and state the load.
- Measure a small input too. An index that wins at 100,000 items can lose at 100.
- Tried and no better: revert it, and list it so nobody tries again.

No measurement, no claim. "Should be faster" is not a result.

## Step 6: Check and open the PR

Run the whole baseline again. Every check that passed still passes, and no test was removed or loosened. Read the full diff once as a reviewer. Then open one PR:

```
<one or two lines: what got better, and that output is unchanged>
Bugs fixed: before, now, and the test that failed before
Faster: what, input, before, after, repetitions, machine load
Same output: what was compared, on how many inputs
Checks: main against this branch
Tried and dropped: ...
Not verified: <hardware, platforms, services not exercised>
Found, left alone: ...
```

"Not verified" matters most. Code for a GPU, another OS, or a microphone that this machine lacks was not tested, whatever compiled.

Then wait for CI on the head commit and read any failure. Pending is not green.

## Several repos

- Check all of them with `solo-repo-check` first, and show the list: doing, skipping, and why.
- One session or subagent per repo, each in its own worktree. Run timings when the others are idle, or use instruction counts.
- Report as a table: repo, PR, main gain, checks, what needs him. When he approves, merge with `pr-sweep`, or `ship-live` for one with a live site. An approval covers the PRs in the table, at the commits it was given for.

## Checklist

- The repo is his alone, and the baseline predates the first edit.
- Each bug fix has a test that failed on `main`.
- Each speedup has a before, an after, and an input size.
- Old and new outputs were compared, not assumed.
- One PR, CI green on its head commit, not merged, no branch deleted.
