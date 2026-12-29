// The papers an evaluated kazi_lab query plan would build, best first, as Markdown.
// Read only: it never approves, confirms, or ingests anything.
//
// Usage: node ranked-papers.mjs <kazi_lab repo dir> <plan id> [how many, default 20] > papers.md
//
// The order is the build's own (each field's next best in turn), so the first
// 20 here are the 20 a build capped at 20 would take.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const BOT_PAGE = /client challenge|captcha|just a moment|access denied|attention required|are you a robot|verify you are|checking your browser|enable javascript/i;

export function render(plan, seeds, top) {
  const ev = plan.evaluation;
  const active = seeds.filter((s) => s.status === "active");
  const bySeed = new Map(active.map((s) => [s.s2_paper_id, s]));
  const papers = [...(ev.newlyRelevant ?? [])];
  const suspect = papers.filter((p) => BOT_PAGE.test(p.title));
  const good = papers.filter((p) => !BOT_PAGE.test(p.title));

  const line = (p, i) => {
    const seedLinks = (p.linkedSeedIds ?? []).map((id) => bySeed.get(id)).filter(Boolean);
    const yours = seedLinks.filter((s) => s.added_by === "human");
    const why = [
      `cited by or citing ${seedLinks.length} seed${seedLinks.length === 1 ? "" : "s"}${yours.length ? ` (${yours.length} of yours)` : ""}`,
      p.gate?.check === "title_only" ? "judged on its title only, no abstract found" : null,
      p.reachedAtHop === 2 ? "two steps from a seed" : null,
    ].filter(Boolean).join("; ");
    const link = p.doi ? `https://doi.org/${p.doi}` : p.arxivId ? `https://arxiv.org/abs/${p.arxivId}` : `https://www.semanticscholar.org/paper/${p.s2PaperId}`;
    return `${i + 1}. **${p.title}** (${p.year ?? "year unknown"}). ${p.field ?? "field unknown"}. ${why}. ${link}`;
  };

  const out = [`# Papers for: ${plan.question}`, ""];
  if (plan.evaluated_revision !== plan.seeds_revision) out.push("**Out of date: the seeds changed after this evaluation. Run evaluate again.**", "");
  if (ev.failed) out.push(`**The evaluation failed: ${ev.failed}**`, "");
  out.push(
    `Evaluated ${String(ev.evaluatedAt).slice(0, 10)}. ${active.length} seeds (${active.filter((s) => s.added_by === "human").length} yours), ` +
      `${ev.counts?.evaluated ?? "?"} candidates, ${ev.counts?.admitted ?? "?"} passed every filter, ${papers.length} listed here` +
      `${ev.overCapCount ? `, ${ev.overCapCount} more past the build's cap (titles not stored)` : ""}. ${(ev.cached ?? []).length} already in the corpus.`,
    "",
  );
  const count = (list) => plan.fields.map((f) => `${f} ${list.filter((p) => p.field === f).length}`).join(", ");
  out.push(`By field, top ${Math.min(top, good.length)}: ${count(good.slice(0, top))}`, "");
  const empty = plan.fields.filter((f) => !good.some((p) => p.field === f));
  if (empty.length) out.push(`Nothing passed for: ${empty.join(", ")}. Check whether lookups failed before calling that a gap.`, "");
  out.push(`## Top ${Math.min(top, good.length)}`, "", ...good.slice(0, top).map(line), "");
  if (good.length > top) out.push("## Also passed", "", ...good.slice(top).map((p, i) => line(p, i + top)), "");
  if (suspect.length) out.push("## Left out: these look like bot-check pages", "", ...suspect.map((p) => `- ${p.title}`), "");
  return out.join("\n");
}

async function main([repoArg, planId, topArg]) {
  if (!repoArg || !planId) throw new Error("usage: node ranked-papers.mjs <kazi_lab repo dir> <plan id> [how many]");
  const top = topArg === undefined ? 20 : Number(topArg);
  if (!Number.isInteger(top) || top < 1) throw new Error(`how many must be a whole number, not ${topArg}`);
  const repo = resolve(repoArg);
  const line = readFileSync(join(repo, ".env.local"), "utf8").split("\n").find((l) => l.startsWith("DATABASE_URL="));
  const url = line?.slice("DATABASE_URL=".length).trim().replace(/^(["'])(.*)\1$/, "$2");
  if (!url) throw new Error("DATABASE_URL is not in .env.local");
  const { Client } = createRequire(join(repo, "packages/db/package.json"))("pg");
  const client = new Client({ connectionString: url, options: "-c default_transaction_read_only=on" });
  await client.connect();
  try {
    const { rows: plans } = await client.query("select * from query_plans where id = $1", [planId]);
    if (!plans.length) throw new Error(`no plan ${planId}`);
    if (!plans[0].evaluation) throw new Error("this plan has not been evaluated yet: run query-plan evaluate first");
    const { rows: seeds } = await client.query("select s2_paper_id, title, status, added_by from query_plan_seeds where plan_id = $1", [planId]);
    console.log(render(plans[0], seeds, top));
  } finally {
    await client.end();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  main(process.argv.slice(2)).catch((err) => {
    console.error(`could not list the papers: ${err.message}`);
    process.exitCode = 1;
  });
}
