---
name: design-bakeoff
description: Before a visual change goes in, build three genuinely different working takes of it, viewable side by side on a preview with a switch while the live site stays as it is, recommend one, then put in only the one Armaan picks. Use when asked to redo, redesign, or replace a tile, hero, section, mascot, or page look, when a design was called bad, generic, templated, or "vibe coded", when he is "not a fan" of something without saying what he wants, or when asked for options, versions, takes, or a few directions. Not for small tweaks with known values or rounds on a look already chosen (visual-loop).
---

# Design Bake-off

One redesign at a time is slow: he says no, you guess again. Three real takes side by side let him point at one. It only works if they are different ideas, all finished, and nothing reaches the live site before he picks.

Written from a tile on armaankazi.com redone in January 2027. Two single redesigns had been turned down. Three takes on one preview got a pick the same day. Not adapted from a third party.

`visual-loop` takes over after the pick, one numbered item at a time. `impeccable` has the design craft.

## Step 1: Find out what was already tried

- Read the history of that part: `git log --follow -p -- <file>`, and the closed and merged PRs that touched it. Look at the screenshots in them.
- Write one line for each past version: what it was, and what he said about it. None of the new takes may be one of those with new colors.
- Write down what stays fixed: the text, links, size, the parts around it, load time. Change only what he named.
- Look for raw material that is only his: drawings, photos, data, research, characters already on the site. A take built from that cannot look like a template. Use only what is already public or what he said to use, since a preview link can be passed on.

If the fixed part is unclear, ask that one question. Do not ask him what style he wants. The takes are the question.

## Step 2: Choose three ideas, in words first

One sentence each: what it shows, what it is made from, and what it does when you touch it. Then test them:

- **Different idea, not different finish.** If two sentences differ only in color, font, or an adjective, they are one take.
- **Could be anyone's?** If the sentence would suit any other person's site, drop it. Usual signs: a gradient blob, glass cards, an icon in a rounded square, a row of three equal cards, a dark footer of links.
- **Not a decoy.** Each must be one you would be glad to ship. Never pad with a weak one to make another look good.
- Spread the risk: one close to what the page already does, one further out, one you are least sure he will like.

## Step 3: Build all three for real

- Work in a worktree on one branch. Check the repo with `solo-repo-check` first.
- Each take is its own file behind one shared interface, so the losers can be deleted in one go.
- Real code with real content, in place on the real page. A picture of a design hides how it moves, loads, and fits.
- Each works at desktop and phone size, by touch and by keyboard, holds still under reduced motion, and has a fallback if it needs WebGL.
- The same effort for each. An unfinished take loses for the wrong reason.
- No new paid service or generated art without a yes.

## Step 4: Put in the switch

One address parameter, read in one place:

| Address | Shows |
|---|---|
| `/page` | the design that is live today, unchanged |
| `/page?take=a`, `b`, `c` | that take, in place on the page |
| `/page?take=all` | today's design and all three, side by side, labeled |

- Add a small bar on the `?take=` pages to move between them. Put it in the page flow above the takes, not fixed to the screen: a fixed bar covers the design at some width, and lands across the middle of a full-length picture.
- An unknown value shows today's design.
- On a phone, `all` stacks them.
- Give each a plain name ("Islands", "Ink"), so he can answer in a word.

Push the branch and open a **draft** PR titled "three takes, do not merge". A draft cannot be merged by accident, and the host builds a preview from it. Never deploy it to production. If the preview needs his login, say so and leave that protection on.

## Step 5: Judge your own work first

Take pictures of `/page` and every take with `screenshot-proof`, then run `phone-check` on them. Open every image and look for what is wrong:

- Does it read at a glance, at the size it is really seen? Shrink it to a thumbnail.
- Does it belong with what is around it, in every theme or time of day the page has?
- Blurry or slanted text, empty space, things cut off, an animation caught mid-step.
- Cover the name. Would you know whose site this is?
- Does today's page still match the live one?

Fix what you find, or replace a take that does not hold up. Then open the real preview once. A build that works locally can fail there.

## Step 6: Show them, and recommend one

```
Three takes on <part>. The live site has not changed.
Preview: <link>?take=all  (needs your Vercel login)
1. <Name>: <one sentence>
2. <Name>: <one sentence>
3. <Name>: <one sentence>
I'd pick <Name>, because <reason>. Against it: <its weak point>.
Made up: <anything invented, not from your material>
Not checked: <a physical phone, ...>
```

Attach one picture or short clip for each. Then stop. Do not start on the favorite while he decides.

## Step 7: Put in only the pick

- **He picks one:** delete the other takes, their images, the switch, and the old design it replaces. Search the repo for `take`, each loser's name, and its files, and expect nothing. Check `package.json` for packages only a loser used.
- **He picks one with changes, or parts of two:** treat each change as a numbered item in `visual-loop`.
- **He picks none:** keep today's design. Write down what he said about each, and start again at Step 2 with that as history.

Run `verify-before-done`, take new pictures, and retitle the PR for what it now does before marking it ready. The pick is a yes to the design, not to merging. `ship-live` waits for that word.

Save why he chose it with `decision-records` if the project keeps them, so the next redesign starts from it.

## Checklist

- Past versions were listed, and no take repeats one.
- The three sentences describe three ideas.
- `/page` without the parameter is unchanged.
- You looked at every take at desktop and phone size, and fixed what you saw.
- One recommendation, with its weak point.
- After the pick, nothing of the losers or the switch is left.

## Tested

On 2027-01-01 the switch, pictures, and cleanup were run once on a throwaway page with three takes. Today's design was unchanged without the parameter, and after the pick a search for the losers and the switch found nothing. The trial is where the rule about fixed bars comes from. It had no hosted preview or pull request. The skill has not been compared with a no-skill baseline.
