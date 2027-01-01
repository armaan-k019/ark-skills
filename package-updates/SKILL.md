---
name: package-updates
description: Update a project's packages in small tested batches, with security fixes first and every step easy to undo. Use when asked to "update dependencies", "fix the npm audit warnings", "upgrade Next / React / Python packages", when GitHub flags a vulnerable package, or before returning to a project left alone for months. To add a new outside tool or skill use vet-third-party.
---

# Package Updates

Updating everything at once works until it does not, and then the cause is one of eighty packages. Never updating leaves known holes open. Small batches avoid both.

Written in January 2027 to fill a gap. Not adapted from a third party.

## Hard rules

- Run `solo-repo-check` first. Own branch, one PR, no merge without his word.
- Never `npm audit fix --force`, and never delete the lockfile to clear an error. Both change far more than you asked for.
- An update is not a reason to loosen a test, a type, or a lint rule.

## Step 1: Baseline

Install exactly what the lockfile says (`npm ci`, `pnpm install --frozen-lockfile`, `uv sync --locked`) and run every check (`verify-before-done`). If it is red now, stop and fix that first. A project with no tests needs at least a build and a look at its main pages.

Then list, changing nothing:

```sh
npm outdated; npm audit          # or pnpm
uv pip list --outdated           # Python
```

Both npm commands exit 1 when they find something. They also send the package list to the registry.

## Step 2: Sort

| Batch | What | How |
|---|---|---|
| 1. Security | a hole this project can reach | each alone, smallest version that fixes it |
| 2. Small | patch and minor versions | together, split if anything fails |
| 3. Large | a new major version, or any 0.x minor | one at a time, or leave |
| Skip | unused packages | remove them instead (`repo-cleanup`) |

- **Can it be reached?** A flaw in a build tool that only reads your own files can wait. One in the code that answers visitors cannot. Say which, rather than quoting the count.
- **Deep packages:** `npm ls <name>` shows who brings it in. Update the parent before forcing a version with `overrides`.
- **Packages that move together** (react and react-dom, next and its eslint config) go in one batch.

## Step 3: Wait a week, except for security

Hijacked releases are usually caught within hours or days. Let new versions age:

- npm 11.10 or later: `--min-release-age=7` (days)
- pnpm 10.16 or later: `minimumReleaseAge: 10080` (minutes)
- uv: `--exclude-newer "7 days"`

For a security fix younger than that, read what changed first. Look at any new install script before letting it run.

## Step 4: One batch, one commit

1. Read the changelog between the two versions for a large one. Look for "breaking", "removed", and the lowest Node or Python version, and compare that with the host's.
2. Update by name: `npm install <package>@<version>`.
3. Read the lockfile diff. Packages you did not expect are a question, not noise.
4. For a security fix, run `npm audit` again. In the trial below, the first version that looked fixed still had a hole.
5. Run every check. For a web app, load the pages that use it, with `screenshot-proof` for anything visible.
6. Commit package file and lockfile together. If it fails and the fix is not small, go back to the last commit, `npm ci`, and list it as left.

## Step 5: PR

```
Updated: <package> <old> -> <new>: <why>
Security: <n> fixed, <n> left (<cannot be reached | no fix yet>)
Left: <package>: <what it would take>
Checks: before and after, same commands
Undo: revert <commit> for <batch>
```

After the merge, `ship-live` calls a route that loads each updated server package. Some install fine and fail only on the host.

**Automatic updates** (Dependabot, Renovate) suit a project with real tests. Without them they only make a pile of PRs. Offer them grouped and monthly, and turn them on only if he says so.

## Tested

On 2027-01-01 the npm steps were run once on a throwaway project with an old lodash: baseline, list, one update with a 7 day wait, checks, and undo. The pnpm, Python, and pull request steps were not run.
