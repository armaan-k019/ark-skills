---
name: paper-corpus
description: Turn an abstract or research question into a list of about 20 papers that really relate to it, using Corvid's (kazi_lab, formerly KaziLab) free search steps, with off-topic seeds and bot-check pages removed, and build the corpus only after Armaan approves the cost. Use when asked to "find papers that relate to my abstract", "make a corpus for this paper", "what should I read for this", "add these papers to Corvid", or to clean junk out of a corpus. For searching by hand outside Corvid use literature-review; for the rules on what may enter a corpus see query-to-corpus.
---

# Paper Corpus

The first time this ran, in November 2026, it was asked for papers related to an abstract and came back with 80. Armaan said "80 is way too many, we only need roughly 20ish", and later "what exactly are we doing right now?" This skill keeps the answer small and readable, and keeps the free part apart from the paid part.

`query-to-corpus` holds the rules: verified seeds, citation links only, no keyword scrapes, no padding. This is how to run it with Corvid's commands. If the two ever disagree, `query-to-corpus` wins.

Written from the earthen wall corpus threads of November and December 2026. Not adapted from a third party.

## What costs money

| Step | Cost |
|---|---|
| `query` (make a plan) | a few small planning calls to Claude |
| `query-plan` `show`, `add`, `drop`, `verify`, `evaluate` | free |
| `query-plan approve`, then `confirm` | **real money**: about $0.15 a paper plus discovery. That was $12.50 for 50 papers. |
| `import-project` | **real money**: $0.69 for 11 papers. `DRY_RUN=1` is free. |

Never run `approve`, `confirm`, or a real import without his yes to the number. They change the live corpus, so `prod-data-change` applies. The planning commands also write to the live database, but only to the draft plan's own rows, so asking for the list is enough for those.

Run everything on the Mac, in the kazi_lab checkout, on an up-to-date `main`. Use `corepack pnpm`.

## Step 1: The question and his own papers

1. Ask for the abstract, and for any papers he already has. **His reading list is the best input there is.** The planner's own seeds were often wrong.
2. Write the question in one sentence that names the thing studied, what is traded off or measured, and the setting. Show it to him in the same message as the list later. Do not hold up the work for it.
3. Find a DOI for each of his papers on Crossref (`https://api.crossref.org/works?query.bibliographic=<title>&rows=3`) and compare title, author, and year. If one cannot be found, say so. Never guess a DOI.

An unpublished abstract is private. Send services only the short question and paper titles, and keep it out of public repos.

## Step 2: Plan, then fix the seeds

```sh
corepack pnpm --filter @kazi-lab/scribe query -- "<question>"                       # prints the plan id
corepack pnpm --filter @kazi-lab/scribe query-plan add <plan> "<field>" --doi <doi>  # once per paper of his
corepack pnpm --filter @kazi-lab/scribe query-plan show <plan>
```

Read every seed the planner chose, and drop what does not belong. In the first run that was 16 of its 40: privacy papers about online shopping and smart meters, because the question said "privacy" and meant screens and views. Words with two meanings are the usual cause.

```sh
corepack pnpm --filter @kazi-lab/scribe query-plan drop <plan> <seed id> <seed id>
```

Never drop one of his. If one looks out of place, ask.

## Step 3: Evaluate

```sh
corepack pnpm --filter @kazi-lab/scribe query-plan verify <plan>
corepack pnpm --filter @kazi-lab/scribe query-plan evaluate <plan> > <log> 2>&1; echo "exit $?"
```

It takes 10 to 15 minutes, because Semantic Scholar limits how fast it can be asked. Run it in the background and let it finish; it was lost once when a session ended. If many lookups failed, wait a few minutes and run it again.

Changing the seeds makes the evaluation out of date. Evaluate again after the last `add` or `drop`.

**Empty is not the same as failed.** If a field has no papers, look for failed lookups in the log. If they all worked, the field really had nothing that passed, and that is worth telling him. It may be the gap his paper fills, or it may be a badly worded field.

## Step 4: Pick about 20

```sh
node <ark-skills>/paper-corpus/scripts/ranked-papers.mjs <kazi_lab dir> <plan> 20 > <file>.md
```

It lists the top 20 in the order the build itself would use, with field, year, link, and why each is there, puts the rest under "Also passed", and moves bot-check titles out of the list. Read only.

The filters are not perfect: kazi_lab's own calibration let 7 of 14 off-topic papers through. So read the 20 yourself, abstracts included where they exist, and look for:

- **Off topic**: it shares a word, not a problem. For each paper, finish the sentence "this matters to the abstract because...". If you can't, take it out.
- **Not a paper**: "Client Challenge", "Radware Bot Manager Captcha", "Just a moment", a title that is half a sentence, a publisher's home page. Two of these reached the live corpus in November, and each showed up as its own research field.
- **Duplicates**: a preprint and its published version.
- **Judged on the title only**: check these harder.

Fill the free places from "Also passed", if something there deserves it. If only 13 are good, the answer is 13.

## Step 5: Hand over

```
<n> papers for "<question>"
By field: <field n, field n>. Nothing found for: <field>, <why>
1. <title> (<year>): <why it matters to your abstract>. <link>
...
Took out: <n> off topic, <n> not real papers
Nothing has been spent or added to Corvid.
You can: read from this list (free), or say "build it" to add these to Corvid, about $<n>.
```

Put the full list in a file he can open, and the top five in the message.

## Step 6: Build it, if he says so

- **`confirm` takes everything within the build's cap (50), not your 20.** There is no option for a smaller number as of December 2026. To load exactly the chosen papers, use an import file (its shape is described in `packages/agents/scribe/src/import-project.ts`).
- Run it with `DRY_RUN=1` first. It shows which papers can be fetched, and whether as full text or only an abstract. In November 11 of 15 loaded, and 8 of those were abstracts only. Give him those numbers with the price.
- After his yes, load them. Then look at what was stored: the source title against the title you asked for, and the length of the text. `fetch-source.ts` rejects known bot-check pages, but a new kind will get past it. If one does, add its wording there with a test.
- Removing junk already in the corpus is a delete on the live database: `prod-data-change`.
- New papers show on the research web only after a rebuild, which also costs money. Ask.
- A corpus is private until he publishes it. Publishing shows the abstract and every author's name, so the co-authors should know first.

## Checklist

- His own papers were added and none was dropped.
- Every planner seed was read.
- The evaluation is newer than the last seed change, and failed lookups were told apart from empty fields.
- Each paper on the list has a real reason and a link that opens.
- The list is about 20 or fewer, and a short list is explained.
- Nothing paid ran without a yes to the amount.

## Tested

`ranked-papers.mjs` ran read only on the November plan on 2026-12-28 and gave the same top 20 order as the list made by hand then. It has tests: `node --test paper-corpus/scripts/ranked-papers.test.mjs`.
