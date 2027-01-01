# ark-skills

Personal Claude Code skills library. Reusable instructions that shape how Claude Code approaches specific kinds of work.

## What's here

- **skill-creator**: Anthropic's official skill for creating and iterating on skills. Used as the foundation for building the others. Apache 2.0, from [anthropics/skills](https://github.com/anthropics/skills).
- **recruiter-demo-writer**: Picks a demo idea that reads as hiring signal for the target company (a sourced brief, three scored ideas, a five-second test), then keeps the page itself consistent: a seven-part page structure under 200 rendered words, anti-fabrication rules, and voice discipline, with the look handed to impeccable. Used when building or auditing demo pages for the portfolio at armaankazi.com.
- **impeccable**: Frontend design skill (v3.5.0, Apache 2.0). Handles design, redesign, critique, audit, and polish work across websites, landing pages, dashboards, and UI components. Includes scripts for palette generation, browser inspection, and antipattern detection. Written by a third party, credit in the skill's own SKILL.md.
- **relevance-profile**, **honest-refusal**, **query-to-corpus**: Discipline skills for a cross-domain research discovery engine project: the multi-axis relevance profile that is never collapsed into one score, the no-fabrication and adversarial-honesty rules that are the engine's identity, and how a research question becomes a contamination-guarded corpus.
- **ponytail**: Enforces a lazy-senior-dev discipline: climb a laziness ladder (YAGNI, reuse, stdlib, native, existing dependency, one-liner, minimum code) before writing anything new. The full six-skill suite (`ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`) is vendored in this repo, but only the core `ponytail` skill is installed below; the other five are available under `ponytail/skills/` if you want to symlink them yourself. Vendored from [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail), MIT, credit in `ponytail/LICENSE`.
- **scroll-world**: Builds an immersive scroll-scrubbed landing page where a pre-rendered camera flies through a sequence of AI-generated scenes with no cuts, using Higgsfield for stills and Monid or Higgsfield for the video chain. Interviews the user for topic, story beats, and brand kit, then wires a portable, framework-agnostic scroll-scrub engine. Vendored from [oso95/scroll-world](https://github.com/oso95/scroll-world) at commit `71cc36d3`, MIT, credit in `scroll-world/LICENSE`. Vetted with `vet-third-party` on 2026-09-24: 0 HIGH findings, 9 MEDIUM (all expected network calls to its own documented services), verdict install. One line differs from upstream: the Step 8 QA bullet that hands off to `verify-before-done` and `impeccable` (added in PR #6); reapply it after re-syncing from upstream.
- **research-eval** (`review-paper`, `review-proposal`): Two research review skills by [Akhil Nampally](https://github.com/AkhilNam). `review-paper` gives a simulated peer review of a paper draft for a named conference, workshop, or journal: a recommendation, reviewer comments, confidence, and prioritized revisions grounded in the venue's criteria. `review-proposal` researches related work for a research idea or proposal, checks novelty and overlap against the closest prior work, and recommends a defensible contribution and the smallest decisive study. Vendored from [AkhilNam/research-eval](https://github.com/AkhilNam/research-eval) at commit `bc74c235` with the author's permission (the upstream repo has no license file), credit and details in `research-eval/NOTICE.md`. Vetted with `vet-third-party` on 2026-10-27: 0 HIGH, 0 MEDIUM findings.
- **verify-before-done**: Runs the project's own build, typecheck, lint, and tests, uses the changed part once, reviews the diff against the request, and reports each check as PASS, FAIL, or NOT RUN. Never reports a check it did not run. Hands over to `ship-live` when the project has a deployed site. Adapted from ECC's `verification-loop`.
- **strategic-compact**: When to `/compact`, `/clear`, or start a fresh session, plus a `progress.md` handoff format so state lives on disk, not in the conversation. Adapted from ECC's `strategic-compact`.
- **unattended-build**: The autonomy contract for one coding session running many phases with no human check-in. Only work whose acceptance criteria are runnable commands runs unattended; taste-based work (visual design, copy, layout) gets short human-in-the-loop rounds instead. It writes decide-yourself and stop-and-ask lists to `STANDING-DECISIONS.md`, keeps a resumable `PROGRESS.md`, reports only observed values, and has its diff independently reviewed at each phase boundary. Written from one real build and one failed attempt, not adapted from a third party.

- **spec-writing**: Writes or checks the SPEC a multi-phase run builds against: numbered phases, acceptance criteria as commands that fail until the work is done, decide-yourself and stop-and-ask lists, and which criteria are taste.
- **visual-loop**: Runs taste work (layout, type, color) as short rounds: the human looks and decides, the session builds only that, and each decision becomes a check.
- **model-routing**: Which model a subagent runs on and whether an eval is worth its cost, from token counts measured on this machine.

### Everyday workflow skills

Written in December 2026 from the requests that repeated across Armaan's Claude Code transcripts, not adapted from a third party. Their scripts are tested; the skills themselves have not been evaluated against a no-skill baseline.

- **ship-live**: One finished PR to a checked live page: report, merge on Armaan's word, migrations in the right order, wait for that commit's deploy, load the pages, give the link. `scripts/check-live.sh` checks status codes and page text.
- **project-status**: Done, broken, only you can do, next step, for one project or all. `scripts/status.sh` collects the facts from every repo in `~/dev` without changing anything.
- **run-it-here**: Runs the right branch on the Mac, works around busy ports, and gives the address and what to try, including on a phone.
- **owner-steps**: For keys, logins, DNS, and installs: does everything else first, then gives one exact step at a time and checks each.
- **prod-data-change**: Confirms the database, previews, backs up, asks, changes, and checks. `scripts/migration-status.mjs` lists waiting Drizzle migrations and marks every statement that is not plainly an addition, read only.
- **paper-corpus**: An abstract to about 20 papers that relate to it, using Corvid's free steps, with off-topic seeds and bot-check pages removed. `scripts/ranked-papers.mjs` writes the ranked list from a stored plan, read only.
- **experience-lines**: Site lines and résumé bullets from facts checked in the repo, in Armaan's one-line style.
- **repo-cleanup**: Reads a whole project, removes what nothing uses, proves the build and pages are the same, and lists what it was unsure about.
- **agent-graph**: Designs a graph of agents (roles, models, inputs, outputs, handoffs), checks it with `scripts/graph.py`, draws it in Mermaid, and runs it with Claude Code subagents.

### Repo tune-up skills

Written on 2026-12-29 from a pass over many repos the night before, not adapted from a third party. The scripts are tested; the skills have not been evaluated against a no-skill baseline.

- **repo-tuneup**: Fixes real bugs and speeds up a repo without changing its output: baseline first, a failing test behind each fix, before and after numbers, old and new outputs compared, and one PR that waits for approval.
- **solo-repo-check**: Checks that a repo has no collaborators, invitations, or other authors before anything is changed. `scripts/solo_check.py` is read only and treats "could not tell" as no.
- **offline-tests**: Runs a test suite with the network blocked, then puts a guard in the suite and fakes what needed it. `scripts/offline.sh` does the blocking (macOS).

### armaankazi.com workflow skills

Written in November 2026 from the patterns that repeated across the armaankazi.com project threads, not adapted from a third party.

- **screenshot-proof**: One script (`scripts/shoot.mjs`) that takes desktop (1280 by 800) and phone (390 by 844) screenshots of any running page and reports HTTP status, page and console errors, failed requests, horizontal overflow, and the word count of `<main>`, exiting 1 on a broken page. The skill adds the rules: look at every image, save it where the person can open it, and say what a screenshot cannot prove (live API calls, deployed behavior).
- **site-cohesion**: The map of what has to change together when a route, demo, project, or section is added, renamed, or removed across the four armaankazi.com sections (chooser tiles, section headers, demo cards, the site guide's knowledge, the `/lab` and `/setup` data feeds), and how to check nothing was missed.
- **kazi-lab-snapshot**: Runs the kazi_lab UI on real data when Neon is unreachable. `scripts/export-snapshot.mjs` makes a read-only export on the Mac; `scripts/load-snapshot.sh` loads it into a throwaway local Postgres without pgvector, checks every table's row count, and prints the `DATABASE_URL`.
- **pr-sweep**: Clears open PRs across repos with an inventory, a merge plan Armaan approves first, `/code-review` where no bot reviewed, green checks on the merged commit, merges in dependency order, and memory cleanup after.

### Workflow and research skills (adapted from ECC)

- **phased-build**: Runs a coding task as gated phases (intake, research, plan, implement, review, verify, commit). Each phase writes one file the next phase reads; the user approves the plan and the commit. Covers add, change, fix, and refactor operations, subagent delegation, and parallel worktrees.
- **adversarial-review**: Independent reviewers for high-stakes output. Dual review (two fresh reviewers must both pass, max 3 rounds) or a generator-evaluator loop with a scored rubric and plateau stop. Includes pass@k vs pass^k.
- **literature-review**: Logged, reproducible literature search with verified citations, including architecture and computational design sources (CumInCAD, EDRA). Unverifiable citations are dropped, not softened.
- **scholar-evaluation**: Finds the weak spots in a draft and orders the fixes, with claim-by-claim citation checks. For a named venue's accept or reject verdict use `review-paper`; for whether an idea is new use `review-proposal`.
- **experiment-discipline**: Experiment cards, reproducibility (SHA, config, seeds, hardware), benchmarking method (correctness first, warm-up, repeats, median and spread, input scaling), fair rivals, how many runs are enough, and an experiment ledger. `scripts/compare.py` says whether a difference could be luck.
- **capture-lessons**: Extracts transferable lessons after failures into `LESSONS.md`, merges duplicates by root cause, and proposes promoting repeated lessons into CLAUDE.md rules, hooks, or skills.
- **decision-records**: Short decision records in `docs/decisions/` (context, decision, alternatives, consequences), written only with approval.
- **skill-audit**: Measures installed skills, agents, and CLAUDE.md with `scripts/inventory.py` and recommends keep, improve, merge, or retire.
- **vet-third-party**: Static scan (`scripts/scan.py`) plus a reading checklist for any skill, hook, plugin, or MCP config before installing it.

### Adapted from reverse-engineering projects

Written in November 2026 from ideas in [morluto/rea](https://github.com/morluto/rea) and two projects under the GitHub topic `reverse-engineer-anything`, all MIT, credit in `licenses/REA-LICENSES`. Ideas only: REA itself is not installed, and neither skill needs it.

- **feature-teardown**: Works out how a feature in someone else's web app, Electron app, or repo actually works, then rebuilds it as original code. A question checklist, a finding ledger that keeps observed, inferred, and unknown apart, one probe to split competing explanations, a behavior-only spec card, contract tests first, and `scripts/overlap.py`, which flags code the rebuild shares with the donor.
- **check-audit**: Audits a repo's existing tests and CI for checks that cannot fail. `scripts/scan_checks.py` finds leads (exit codes masked by a pipe or `|| true`, `continue-on-error`, stub test scripts, `.only`, skips), then each suspicion is settled by a mutant in a scratch worktree before it is called a defect.

### Design and phone skills

Written in January 2027 from one tile redesign and two phone passes on live sites, not adapted from a third party. The script is tested; the skills have not been evaluated against a no-skill baseline.

- **design-bakeoff**: Before a visual change goes in, builds three different working takes on a draft PR, viewable side by side with a switch while the live site stays as it is, recommends one, and puts in only the one Armaan picks.
- **phone-check**: Tests a page at phone size without Xcode. `scripts/phone-check.mjs` runs WebKit as three iPhones (overflow, tap targets, covered buttons, text fields, reduced motion) and real touch swipes in Chromium, with the browsers installed in a temporary folder. It always says it was not a physical phone.

### Gap skills

Written in January 2027 to cover things that had not gone wrong yet, not adapted from a third party. The scripts are tested; the skills have not been evaluated against a no-skill baseline.

- **site-watch**: Notices when a live site breaks between deploys and gets it back. `scripts/watch.sh` looks once, and speaks only after two failures in a row or on recovery. Sets nothing up without a yes.
- **ai-route-guard**: Checks every public route that calls a paid model for limits per visitor and per day, input and output size, and what a visitor can control, then proves a limit with a fake model.
- **package-updates**: Updates packages in small tested batches, security first, each one easy to undo.
- **paper-submission**: Format rules, blind-review checks, replies to reviewers, the final version, and the code release. `scripts/pdf_check.py` finds names hidden in a PDF, on this machine.

### Learning skills

- **explain-ladder**: Explains a concept in five rungs: ELI5, analogy (each with a "where it breaks" line), real names mapped onto the analogy, the mechanism with a worked example, and full depth with sources. Pauses after the analogy rung so the reader picks how deep to go. Rung names and order are stable so other skills can build on them. Written in November 2026, not adapted from a third party.

### Hackathon ops skills

Written in November 2026 from the TidePool hackathon build (HackPrinceton), not adapted from a third party.

- **gpu-pod-rebuild**: Rebuilds an app on a rented GPU pod that came back empty: runs the rebuild and control scripts, opens an SSH tunnel from the Mac to the editor port, and ends with a plain working or not line backed by a check of every service. Never reads or copies API keys (the person enters the Hugging Face login and OpenAI key), and never stops the pod; it warns that stopping can wipe the disk first.
- **themed-rename**: Renames everything a user can see (UI text, titles, buttons, README) to a product theme while leaving internal names (env vars, package names, file paths, storage keys) alone, then proves it with a search that found the old names before the change and finds none visible after, plus a check of the new name's exact capitalization.

## Subagents (`agents/`)

- **silent-failure-hunter**: Reviews changed code for swallowed errors, fallbacks that hide failure, lost error propagation, and unchecked network or API calls. Every finding cites a line; "no findings" is a valid result.
- **ts-reviewer**: Runs the project's typecheck and lint, then reviews TypeScript, React, and Next.js changes for security, type safety, async correctness, and scope creep.

Both report findings only and never edit code. Adapted from ECC agents of the same purpose.

## Hooks (`hooks/`)

Hooks run on every matching tool call, so rules that must always hold do not depend on the model remembering them.

- **config-protection.js**: Blocks edits to existing eslint, prettier, biome, ruff, stylelint, markdownlint, and tsconfig files, so Claude fixes the code instead of loosening the check. Adapted from ECC.
- **no-em-dash.js**: Blocks any Write, Edit, or MultiEdit that adds an em dash, and any `git commit`, `git tag`, or `gh pr`/`gh issue` command containing one. Existing em dashes in a file do not block unrelated edits.
- **block-no-verify.js**: Blocks `--no-verify`, `git commit -n`, and `-c core.hooksPath=` so git hooks cannot be skipped. Simplified from ECC's version; a commit message containing the literal text `--no-verify` is also blocked.

Test them with `node hooks/test-hooks.js`. Requires Node on your `PATH`.

ECC-derived files are credited in `licenses/ECC-LICENSE` (MIT, [affaan-m/ECC](https://github.com/affaan-m/ECC)).

## Mode contexts (`contexts/`)

`dev.md`, `review.md`, and `research.md` are short behavior profiles you load per session instead of putting everything in one CLAUDE.md. Use `--append-system-prompt-file`, which adds to Claude Code's default system prompt; `--system-prompt` would replace it entirely.

```sh
alias claude-dev='claude --append-system-prompt-file ~/dev/ark-skills/contexts/dev.md'
alias claude-review='claude --append-system-prompt-file ~/dev/ark-skills/contexts/review.md'
alias claude-research='claude --append-system-prompt-file ~/dev/ark-skills/contexts/research.md'
```

## Skills graph (`viz/`)

A static page that draws every skill, agent, and hook in this repo as a node, clustered by family, with the references between them, hook coverage, license origin, and eval status. The data in `viz/data/graph.json` is generated from the files, never written by hand; the rules are in `viz/README.md`. `viz/MONITOR-EVAL.md` compares three live Claude Code session monitors (nothing installed).

```sh
python3 viz/scripts/build_graph.py                                   # regenerate viz/data/graph.json
python3 -m unittest discover viz/scripts                             # extractor tests
python3 -m http.server 8123 --bind 127.0.0.1 --directory viz         # then open http://127.0.0.1:8123/
```

## How to install

Clone the repo:

```sh
git clone https://github.com/armaan-k019/ark-skills.git ~/dev/ark-skills
```

Link every skill and agent into Claude Code:

```sh
~/dev/ark-skills/install.sh           # adds what is missing, never replaces anything
~/dev/ark-skills/install.sh --check   # only says what is missing
```

Run it again after pulling a new skill. It leaves out the five ponytail add-ons; to use one, link it yourself, for example `ln -s ~/dev/ark-skills/ponytail/skills/ponytail-audit ~/.claude/skills/ponytail-audit`.

Enable the hooks by merging the `hooks` block from `hooks/settings.example.json` into `~/.claude/settings.json` (all projects) or a project's `.claude/settings.json` (one project). Merge by hand if you already have a `hooks` key; do not overwrite it. To exempt vendored code from the em dash hook, export `ARK_EM_DASH_ALLOW_PATHS` (colon-separated path substrings, e.g. `/skill-creator/:/node_modules/`) in your shell profile before launching Claude Code.

The links point at this checkout, so what Claude Code sees is whatever branch it is on. Keep `~/dev/ark-skills` on `main`, pull after each merge, and work on branches in a worktree:

```sh
git -C ~/dev/ark-skills pull --ff-only && ~/dev/ark-skills/install.sh
git -C ~/dev/ark-skills worktree add ../ark-skills-<topic> -b feat/<topic> origin/main
```

## Structure

```
ark-skills/
├── skill-creator/
│   └── SKILL.md, agents/, scripts/, references/, ...
├── recruiter-demo-writer/
│   └── SKILL.md
├── impeccable/
│   └── SKILL.md, reference/, scripts/
├── relevance-profile/
│   └── SKILL.md
├── honest-refusal/
│   └── SKILL.md
├── query-to-corpus/
│   └── SKILL.md
├── ponytail/
│   ├── LICENSE, README.md, AGENTS.md
│   └── skills/
│       ├── ponytail/SKILL.md
│       ├── ponytail-review/SKILL.md
│       ├── ponytail-audit/SKILL.md
│       ├── ponytail-debt/SKILL.md
│       ├── ponytail-gain/SKILL.md
│       └── ponytail-help/SKILL.md
├── scroll-world/
│   └── LICENSE, SKILL.md, references/
├── research-eval/
│   ├── NOTICE.md, README.md, .claude-plugin/, evals/, scripts/
│   └── skills/
│       ├── review-paper/SKILL.md, references/
│       └── review-proposal/SKILL.md, references/
├── verify-before-done/
│   └── SKILL.md
├── strategic-compact/
│   └── SKILL.md
├── unattended-build/
│   └── SKILL.md
├── phased-build/, adversarial-review/, literature-review/,
│   scholar-evaluation/, capture-lessons/,
│   decision-records/
│   └── SKILL.md
├── experiment-discipline/
│   └── SKILL.md, scripts/compare.py, scripts/test_compare.py
├── skill-audit/
│   └── SKILL.md, scripts/inventory.py
├── vet-third-party/
│   └── SKILL.md, scripts/scan.py
├── screenshot-proof/
│   └── SKILL.md, scripts/shoot.mjs
├── kazi-lab-snapshot/
│   └── SKILL.md, scripts/export-snapshot.mjs, scripts/load-snapshot.sh
├── site-cohesion/, pr-sweep/
│   └── SKILL.md
├── feature-teardown/
│   └── SKILL.md, scripts/overlap.py, scripts/test_overlap.py
├── check-audit/
│   └── SKILL.md, scripts/scan_checks.py, scripts/test_scan_checks.py
├── explain-ladder/
│   └── SKILL.md
├── gpu-pod-rebuild/, themed-rename/
│   └── SKILL.md
├── ship-live/
│   └── SKILL.md, scripts/check-live.sh
├── project-status/
│   └── SKILL.md, scripts/status.sh
├── prod-data-change/
│   └── SKILL.md, scripts/migration-status.mjs, scripts/migration-status.test.mjs
├── paper-corpus/
│   └── SKILL.md, scripts/ranked-papers.mjs, scripts/ranked-papers.test.mjs
├── agent-graph/
│   └── SKILL.md, examples/feature.json, scripts/graph.py, scripts/test_graph.py
├── solo-repo-check/
│   └── SKILL.md, scripts/solo_check.py, scripts/test_solo_check.py
├── offline-tests/
│   └── SKILL.md, scripts/offline.sh, scripts/test_offline.py
├── site-watch/
│   └── SKILL.md, scripts/watch.sh, scripts/test_watch.py
├── paper-submission/
│   └── SKILL.md, scripts/pdf_check.py, scripts/test_pdf_check.py
├── ai-route-guard/, package-updates/
│   └── SKILL.md
├── phone-check/
│   └── SKILL.md, scripts/phone-check.mjs, scripts/test-phone-check.mjs, scripts/fixtures/
├── repo-tuneup/, run-it-here/, owner-steps/, experience-lines/, repo-cleanup/,
│   spec-writing/, visual-loop/, model-routing/, design-bakeoff/
│   └── SKILL.md
├── contexts/
│   └── dev.md, review.md, research.md
├── agents/
│   ├── silent-failure-hunter.md
│   └── ts-reviewer.md
├── hooks/
│   ├── config-protection.js, no-em-dash.js, block-no-verify.js
│   ├── _input.js, test-hooks.js
│   └── settings.example.json
├── licenses/
│   ├── ECC-LICENSE
│   └── REA-LICENSES
├── install.sh
└── README.md
```

## Adding a new skill

Use skill-creator inside a Claude Code session:

1. Ask Claude Code to invoke `/skill-creator` to build a new skill.
2. It runs an interview, drafts the SKILL.md, tests it against real prompts, and saves the file.
3. Add its name to a family in `viz/scripts/families.json` and run `python3 viz/scripts/build_graph.py`.
4. Commit and push to keep the skill in this repo. After it merges, pull and run `install.sh`.

## License

Individual skills carry their own licenses (Apache 2.0 for skill-creator and impeccable, MIT for ponytail, MIT for scroll-world, used with the author's permission and no license file for research-eval (see `research-eval/NOTICE.md`), MIT for the ECC-derived skills, agents, and hooks, see `licenses/ECC-LICENSE`; feature-teardown and check-audit adapt ideas from MIT projects credited in `licenses/REA-LICENSES`). New skills authored in this repo default to MIT unless specified otherwise.
