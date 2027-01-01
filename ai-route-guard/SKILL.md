---
name: ai-route-guard
description: Check every public page or API route that calls a paid AI model, so a stranger or a script cannot run up the bill or misuse it. Use before a feature that calls a model goes public, when asked "can someone run up my API bill?", "rate limit this", or "are my demos safe to leave up?", or after a surprise charge. For a general security check of pending changes use the built-in security-review.
---

# AI Route Guard

A public route that calls a model is a wallet anyone can open. Hiding the key does not help, because the route spends it for them.

Written in January 2027 to fill a gap, before any misuse. Not adapted from a third party.

**Findings about a live site are private.** Give them to him, not to a public PR, issue, or commit message, until the fix is live.

## Step 1: List every way in

```sh
git grep -lE "@anthropic-ai/sdk|from ['\"](openai|ai)['\"]|@ai-sdk/|api\.(anthropic|openai)\.com" -- '*.ts' '*.tsx' '*.js' '*.mjs' '*.py'
```

Some hits are shared helpers, so trace each to the routes that import it. Add server actions, scheduled jobs, and paid services that are not models (maps, speech, email). List old demos too. They are still live.

## Step 2: Read each route

| Guard | What counts |
|---|---|
| Limit per visitor | counted in shared storage. A variable in memory resets and is separate on each serverless instance |
| Limit per day for the whole route | stops someone with many addresses. This is the one that caps the bill |
| Input size | length checked on the server before the call, including history, files, and lists |
| Output size | `max_tokens` set, and loops or tool turns counted |
| What the visitor controls | not the model, system prompt, tool list, or a URL the server fetches |
| What the answer can do | shown as text, never run as HTML or code, and no private data in the prompt |
| Order | the limit is checked before the model is called, and a failed limit check refuses |

These are not limits: CORS, an `Origin` or `Referer` check, a hidden address, or a disabled button. A script ignores all four.

Worst day per route = the daily limit times the cost of its largest call (longest input plus full `max_tokens`, at today's price from the provider's page). No daily limit means no number. Say "no limit".

## Step 3: Check the last line

The provider's own spending limit still holds when the code is wrong. Ask him what it is set to, or to set one (`owner-steps`). A separate key for each site shows which one is spending and lets one be switched off alone.

## Step 4: Fix, if asked

Worst day first. Usually that is one shared helper used by every route: count, compare, refuse with 429 and a plain message. Use storage the project already has. Keep addresses hashed, and expire them. Prefer a saved answer when many visitors ask the same thing.

## Step 5: Prove it without paying

Run the app locally with the model call faked and counted. Never flood the live site.

- One more request than the limit: the last gets 429, **and the fake was not called again**.
- The same after a restart, and from two copies of the server at once.
- Input one character over the limit: refused, fake not called.
- Storage for the counter switched off: refused.

## Report

```
Routes that spend: <n>   Guarded: <n>
<route>: <guards missing>, worst day <$ | no limit>
Provider spending limit: <amount | not set | unknown>
Fix first: <route>, because <reason>
Not checked: <...>
```

## Tested

On 2027-01-01 the search was run read only on a real web app and found its model routes. Step 5 was run on a throwaway local server with two copies and a fake model: over the limit, after a restart, too long, and storage off were all refused without a model call. No live site was called.
