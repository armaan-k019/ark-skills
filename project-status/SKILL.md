---
name: project-status
description: Say where a project stands in four short parts (done, broken, only you can do, next step), for one project or all of Armaan's, from the repos, PRs, deploys, and databases as they are right now. Use when asked "where are we", "what's the status", "what exactly are we doing right now", "what's left", "what do I need to do", "give me a next steps list", "catch me up", "status on everything", or when picking up a project after a break. Read only.
---

# Project Status

Armaan runs several projects at once, and comes back to one after days away or after other sessions have worked on it. The question is nearly always one of two: where is this, or what do I have to do? The 2026-11-09 list of "all the things I need to do across all of the projects" is the model: numbered, grouped by project, each item traced to a repo file, a PR, or something seen on the Mac.

Written from that report and the threads where Armaan asked "what exactly are we doing right now?" and "how can we check?". Not adapted from a third party.

## Step 1: Collect facts

```sh
<ark-skills>/project-status/scripts/status.sh                    # every repo in ~/dev
<ark-skills>/project-status/scripts/status.sh ~/dev/kazi-lab     # one
```

For each repo it prints the branch and how far behind it is, uncommitted files, commits that exist only on this Mac (branches whose PR was merged are left out), worktrees, open PRs, the deploy status of the main branch, and the open items in its progress files. It fetches and reads; it changes nothing.

Then look at what the script cannot see, for the projects being asked about:

- **Is it up?** Load the live pages (`ship-live/scripts/check-live.sh`). A green deploy is not a working page.
- **Does the database match the code?** `prod-data-change/scripts/migration-status.mjs <repo>` for kazi_lab.
- **What was he last told?** The newest report in the repo's `docs/runs/`, and the last session on this project if you can read it.

## Step 2: Check before repeating

Progress files keep old problems next to their fixes: kazi_lab's PROGRESS.md still has lines saying "blocked" for things solved months ago. For each item, read the lines around it and check that it is still true (the PR is still open, the page still fails). Drop what is settled. If you could not check, write "as of <date>".

An item is broken only if you saw it fail or a check says so. "Old" and "unfinished" are different words.

## Step 3: Sort

| Part | What goes in |
|---|---|
| **Done** | Merged and live since he last looked. Outcomes, not commits. |
| **Broken** | Failing now, and who it affects. Work at risk belongs here too: commits or edits that exist only on this Mac. |
| **Only you can do** | Needs his login, money, taste, or a decision, or another person he has to ask. Nothing an agent could do. |
| **Next step** | One. The thing that unblocks the most. |

The third part earns its place by being short. Before putting something in it, ask whether an agent could do it with the access it has. Merging a PR counts, since that is his call. Checking whether a PR is green does not.

## Step 4: Write it

One project:

```
**Corvid**: live, one page broken
Done: <up to three>
Broken: <what fails, for whom> | nothing
Only you: 1. <action, with the link or exact place>
Next: <one step>. Say "go" and I'll start.
```

All projects: one line each first, worst first, so it can be read on a phone. Then one numbered list of everything only he can do, across projects, most urgent first. Then the single next step you recommend, and why.

- Use the names he uses. Corvid is the kazi_lab repo.
- Plain words and links. No branch names or commit ids unless he has to act on them.
- Say what you did not check.
- Leave out projects with nothing to say, and name them in one line.

Do not start fixing things. The report ends with an offer.

## Checklist

- Every line comes from something read or loaded in this session, or carries a date.
- "Broken" items were seen failing.
- "Only you" has no item an agent could do.
- There is exactly one next step.
- Work that exists only on this Mac is mentioned.
