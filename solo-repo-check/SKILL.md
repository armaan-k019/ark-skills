---
name: solo-repo-check
description: Check that a GitHub repo belongs to Armaan alone (no collaborators, pending invitations, or other people's commits or pull requests) before changing anything in it. Read only, one script, fails safe when it cannot tell. Use before cleaning up, optimizing, or opening PRs across several repos, before working in a repo this session has not touched, and when asked "is this repo only mine?", "who else works on this?", or "only touch my own repos".
---

# Solo Repo Check

A cleanup PR in your own repo is a gift. The same PR in a shared repo is a surprise for someone who did not ask. GitHub's collaborator list alone does not settle it: an invited person is not on it yet, and someone who left still wrote half the code.

Written from a pass over many repos on 2026-12-28, where the first question for each was whether it was safe to touch. Not adapted from a third party.

## Run it

```sh
python3 <ark-skills>/solo-repo-check/scripts/solo_check.py owner/repo [owner/repo ...]
```

| Result | What to do |
|---|---|
| `SOLO` | Go ahead with what was asked. |
| `NOT SOLO`, people named | No commits, branches, pushes, PRs, issues, or comments. Say who was found and move on. |
| `NOT SOLO`, only "no GitHub account found" | Usually his own old laptop address. Show him the lines and ask. A familiar name is not proof. After he confirms, run it again with `--me <email>` for each. |
| `COULD NOT TELL` | Treat it as not solo. Never read an error as "nobody". |
| `OFF LIMITS` | Do not open it, even to read. |

Exit codes: 0 all solo, 3 at least one is not, 1 something could not be read.

## Rules

- Run it before the first write in each repo, and again if the work resumes on another day. Invitations change.
- Only Armaan can lift a "not solo" result, by naming that repo. "Clean up all my repos" does not.
- **Off limits means off limits.** When he names an employer, a client, or a project to stay out of, that covers its repos, folders, services, and data, whatever this check says. If he wants it to stick, he can put one word per line in `~/.config/ark-skills/off-limits`, which stays on his machine. Never write those names in this repo or in any PR.
- The output has names and email addresses. Keep it out of PRs, commits, and public files.

## What it cannot see

- Someone who only reviews, opens issues, or uses the code. A public package can have many users and one author.
- People with access through a deploy key or an installed app.
- Work that was never pushed, and authors erased by a history rewrite.
- Someone who committed under his email.

## Tested

The rules have tests (`cd solo-repo-check/scripts && python3 test_solo_check.py`). On 2026-12-29 it ran against real repos: it passed two solo ones, named every collaborator of a shared one, stopped on old laptop addresses in two others, and gave "could not tell" for a repo owned by someone else.
