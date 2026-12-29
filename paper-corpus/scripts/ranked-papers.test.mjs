// Run: node --test paper-corpus/scripts/ranked-papers.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { render } from "./ranked-papers.mjs";

const paper = (title, field, more = {}) => ({ s2PaperId: title, title, field, year: 2020, linkedSeedIds: ["s1"], reachedAtHop: 1, ...more });
const seeds = [
  { s2_paper_id: "s1", title: "Seed", status: "active", added_by: "human" },
  { s2_paper_id: "s2", title: "Dropped", status: "dropped", added_by: "planner" },
];
const plan = (papers, more = {}) => ({
  question: "Q?", fields: ["walls", "air"], evaluated_revision: 2, seeds_revision: 2,
  evaluation: { evaluatedAt: "2026-11-04", counts: { evaluated: 9, admitted: papers.length }, newlyRelevant: papers, cached: [] },
  ...more,
});

test("keeps the build's order and splits at the asked number", () => {
  const out = render(plan([paper("B", "walls"), paper("A", "air"), paper("C", "walls")]), seeds, 2);
  assert.match(out, /## Top 2\n\n1\. \*\*B\*\*[^\n]*\n2\. \*\*A\*\*[^\n]*\n\n## Also passed\n\n3\. \*\*C\*\*/);
  assert.match(out, /1 seeds \(1 yours\)/);
});

test("a bot-check page never takes a place in the list", () => {
  const out = render(plan([paper("Client Challenge", "walls"), paper("Radware Bot Manager Captcha", "air"), paper("Real", "walls")]), seeds, 20);
  assert.match(out, /## Top 1\n\n1\. \*\*Real\*\*/);
  assert.match(out, /look like bot-check pages\n\n- Client Challenge\n- Radware Bot Manager Captcha/);
});

test("says when a field is empty and when the evaluation is out of date", () => {
  const out = render(plan([paper("Real", "walls")], { evaluated_revision: 1 }), seeds, 20);
  assert.match(out, /Nothing passed for: air\./);
  assert.match(out, /Out of date/);
  assert.doesNotMatch(render(plan([paper("Real", "walls")]), seeds, 20), /Out of date/);
});
