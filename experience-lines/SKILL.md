---
name: experience-lines
description: Write or tighten the lines that describe Armaan's work (the Experience, Research, and Organizations entries on armaankazi.com, project one-liners, and résumé bullets) from facts checked in the repo, in the one-line style Armaan set. Use when asked for "a line for the site", "résumé bullets", "update my experience", "write up this project", "add this to my resume", "make this shorter", or when a finished project needs an entry. Not for demo pages (recruiter-demo-writer).
---

# Experience Lines

These lines get read in seconds and then asked about in an interview, so every word has to be something Armaan can defend. On this kind of copy the usual mistake is invention: a generic entry sits next to a dense one, and detail gets made up to match.

Written from the "one line per entry" change (my-portfolio #29), Armaan's own lines in `content/work.ts`, and the 2026-11-09 résumé draft. Not adapted from a third party.

## The rule

**Every method, number, tool, and claim traces to a source.** The repo, its results files, a merged PR, a published page, or something Armaan said. If the source is too thin for a good line, ask one question. Do not fill the gap.

## Step 1: Collect facts

Make a small table before writing anything (these rows are made up):

| Fact | Source | Safe to say? |
|---|---|---|
| 12,000 jobs a minute on 8 workers | a results file a benchmark wrote, with its commit | yes, measured |
| the GPU version works | it compiles, but has never run on a GPU | no, leave it out |

- Read the README, then check it against the code and results. READMEs describe plans too.
- Numbers come from the file a run wrote, with what they were compared to. Copy them exactly.
- On team projects, find what Armaan did (`git shortlog -sn`, `git log --author`, PRs), and say "team of four" where it matters. Agent-made commits can carry other author names, so ask when it is unclear.
- Check dates and titles against `content/work.ts` and the last résumé. When they disagree, show him both and ask.
- Employer work: only what is already public or that he says is fine to publish.

## Step 2: Write the site line

The `summary` field in `content/work.ts`. One line, no bullets, no sentences.

- Lowercase except proper nouns and acronyms.
- Noun phrases. No "built", "worked on", "responsible for".
- Semicolons between ideas. A colon before a list. `+` for "and".
- No hyphens: "mode seeking", "risk neutral", "AI native".
- Most specific idea first. Two to four ideas.
- No adjectives that praise: robust, scalable, seamless, cutting edge.

One of Armaan's own:

> mode seeking algorithms, clustering across different vector based mediums: points, lines, arcs; scaling geometric deduplication: spatial indexing, union find clustering, perceptual tolerance metrics + evals

Before and after:

> Before: Built a robust, scalable tool that leverages machine learning to help architects find relevant precedents.
> After: precedent search over architectural images: DINOv2 + CLIP embeddings, FAISS index; patch level retrieval

He writes these lines himself and cares about them. When he has written one, only fix what he asked about. When drafting, give one version, plus a second only if there is a real choice to make.

As of December 2026 the site hides these summaries (`SHOW_WORK_SUMMARIES = false`). They are still in a public repo, so keep them right. Do not turn the flag on unless asked.

## Step 3: Write the résumé bullet

Same facts, different shape: one printed line, starting with a verb, ending on the result.

> (made up) Measured 12,000 jobs a minute on 8 workers, 7 times one worker; killing a worker mid-run lost 0 of 5,000 jobs

- Say what it did and how much, not what it was "for". Cut "ensuring", "leveraging", "in order to".
- Two or three bullets per entry, strongest first. If the job posting is known, order by it and use its words only where they are true.
- Put anything he has to confirm in brackets, such as `[add users if you have a number]`, and list the brackets at the end. Never send a draft with brackets to anyone else.
- His résumé is a Word file. Edit a copy, and keep every version out of git, since these repos are public.

## Step 4: Place it

- Order each column by end date, newest first, with Present on top. Ties keep their order. Check the order; do not assume it.
- Date ranges use an en dash: "Nov 2025 – May 2026". Armaan asked for this. It is the one dash allowed; em dashes never are.
- A new entry can need more than one file (logo, link, project page, the guide): see `site-cohesion`. Check that every link loads.
- Then `verify-before-done`, a screenshot if it shows on the page, and a PR.

## Step 5: Check it

Read each line and ask: could someone ask "how?" or "compared to what?", and is there an answer in the table? If not, cut the claim. For a résumé about to be sent, run `adversarial-review` with the fact table as the source.

Hand over the lines, the source of each number, and the open questions. Nothing else.

## Checklist

- Every claim has a row in the fact table.
- Nothing planned, partial, or simulated is written as done.
- The site line follows the style: lowercase, no hyphens, no verbs, one line.
- Column order and date dashes were checked.
- Items to confirm are in brackets and listed.
