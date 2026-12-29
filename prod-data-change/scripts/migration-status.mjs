// Which Drizzle migrations has this database not run yet? Read only.
//
// Usage: node migration-status.mjs <repo dir> [--files-only]
//
// Reads DATABASE_URL from the repo's .env.local and prints the host and
// database it names (never the user or password), the last migration applied,
// the ones waiting, and every waiting statement that is not plainly an addition. --files-only skips the database and scans every migration.
// Exits 0 when nothing is waiting, 3 when something is, 1 on an error or when the
// database and the repo do not line up (usually a checkout that needs a pull).
import { createRequire } from "node:module";
import { existsSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

// Why a statement needs a person to read it. The first match names the reason.
const REASONS = [
  [/\bDROP\b/i, "removes something"],
  [/\bTRUNCATE\b/i, "empties a table"],
  [/\bDELETE\s+FROM\b/i, "deletes rows"],
  [/\bUPDATE\b[\s\S]*\bSET\b/i, "rewrites rows"],
  [/\bALTER\s+COLUMN\s+\S+\s+(SET\s+DATA\s+)?TYPE\b/i, "converts a column"],
  [/\bRENAME\b/i, "breaks code that uses the old name"],
  [/\bNOT\s+NULL\b/i, "fails if existing rows have no value"],
  [/\b(UNIQUE|CHECK|FOREIGN\s+KEY|PRIMARY\s+KEY)\b/i, "fails if existing rows break the rule"],
];

const NAME = String.raw`((?:"[^"]+"|\w+)(?:\.(?:"[^"]+"|\w+))?)`;
const bare = (name) => name.replace(/"/g, "").replace(/^public\./, "").toLowerCase();

/**
 * Statements that are not plainly additive. Only a short list of harmless forms
 * passes; anything unknown (a DO block, a MERGE, an INSERT) is reported, so a
 * form nobody thought of gets read instead of waved through.
 */
export function riskyStatements(sql) {
  const statements = sql
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/--.*$/gm, "")
    .split(";")
    .map((s) => s.trim().replace(/\s+/g, " "))
    .filter(Boolean);
  // A rule on a table or column this same migration creates cannot meet old rows.
  const newTables = new Set();
  const newColumns = new Set();
  const adds = (s) => {
    let m = s.match(new RegExp(`^CREATE TABLE (?:IF NOT EXISTS )?${NAME} \\(`, "i"));
    if (m) return newTables.add(bare(m[1])), true;
    if (/^CREATE (TYPE|EXTENSION|SCHEMA|SEQUENCE) /i.test(s) || /^CREATE INDEX /i.test(s)) return true;
    m = s.match(new RegExp(`^CREATE UNIQUE INDEX .*?\\bON (?:ONLY )?${NAME}`, "i"));
    if (m) return newTables.has(bare(m[1]));
    m = s.match(new RegExp(`^ALTER TABLE (?:IF EXISTS )?(?:ONLY )?${NAME} (.*)$`, "i"));
    if (!m) return false;
    const [, table, action] = m;
    // One action per statement, as Drizzle writes them. More than one gets read.
    if ((action.match(/\b(ADD|ALTER|DROP|RENAME)\b/gi) ?? []).length !== 1) return false;
    const column = action.match(/^ADD COLUMN (?:IF NOT EXISTS )?("[^"]+"|\w+) (.*)$/i);
    if (column) {
      newColumns.add(`${bare(table)}.${bare(column[1])}`);
      return newTables.has(bare(table)) || (!/\b(UNIQUE|CHECK|PRIMARY KEY)\b/i.test(column[2]) && (!/\bNOT NULL\b/i.test(column[2]) || /\bDEFAULT\b/i.test(column[2])));
    }
    if (!/^ADD CONSTRAINT /i.test(action)) return false;
    const key = action.match(/\bFOREIGN KEY \(("[^"]+"|\w+)\)/i);
    return newTables.has(bare(table)) || Boolean(key && newColumns.has(`${bare(table)}.${bare(key[1])}`));
  };
  return statements
    .filter((s) => !adds(s))
    .map((s) => ({ why: REASONS.find(([re]) => re.test(s))?.[1] ?? "not on the short list of statements that only add", sql: s.slice(0, 160) }));
}

/** Drizzle runs every journal entry newer than the last one it recorded. */
export function pendingMigrations(entries, lastApplied) {
  return entries.filter((e) => lastApplied === null || e.when > lastApplied);
}

function report(folder, entries) {
  for (const { tag } of entries) {
    const risky = riskyStatements(readFileSync(join(folder, `${tag}.sql`), "utf8"));
    console.log(`  ${tag}: ${risky.length ? "READ THIS ONE" : "only adds"}`);
    for (const r of risky) console.log(`    ${r.why}: ${r.sql}`);
  }
}

async function main([repoArg, flag]) {
  if (!repoArg) throw new Error("usage: node migration-status.mjs <repo dir> [--files-only]");
  const repo = resolve(repoArg);
  const pkg = ["packages/db", "."].find((d) => existsSync(join(repo, d, "drizzle/meta/_journal.json")));
  if (!pkg) throw new Error(`no drizzle/meta/_journal.json in ${repo} or ${repo}/packages/db`);
  const folder = join(repo, pkg, "drizzle");
  const { entries } = JSON.parse(readFileSync(join(folder, "meta/_journal.json"), "utf8"));

  if (flag === "--files-only") {
    console.log(`${entries.length} migrations in the repo (database not checked)`);
    report(folder, entries);
    return 0;
  }

  const line = readFileSync(join(repo, ".env.local"), "utf8").split("\n").find((l) => l.startsWith("DATABASE_URL="));
  const url = line?.slice("DATABASE_URL=".length).trim().replace(/^(["'])(.*)\1$/, "$2");
  if (!url) throw new Error("DATABASE_URL is not in .env.local");
  const { host, pathname } = new URL(url);
  console.log(`database: ${pathname.slice(1)} on ${host}`);

  const { Client } = createRequire(join(repo, pkg, "package.json"))("pg");
  const client = new Client({ connectionString: url, options: "-c default_transaction_read_only=on" });
  await client.connect();
  let applied;
  try {
    const { rows: found } = await client.query("select to_regclass('drizzle.__drizzle_migrations') as t");
    applied = found[0].t
      ? (await client.query("select count(*)::int as n, max(created_at)::text as last from drizzle.__drizzle_migrations")).rows[0]
      : { n: 0, last: null };
  } finally {
    await client.end();
  }

  const last = applied.last === null ? null : Number(applied.last);
  const waiting = pendingMigrations(entries, last);
  const lastTag = entries.find((e) => e.when === last)?.tag ?? (last === null ? "none" : "one this checkout does not have (pull first)");
  console.log(`applied: ${applied.n}, last: ${lastTag}`);
  if (applied.n + waiting.length !== entries.length) {
    throw new Error(`${applied.n} applied + ${waiting.length} waiting is not the ${entries.length} in this checkout. Pull, then find out why before migrating.`);
  }
  console.log(`waiting: ${waiting.length}`);
  report(folder, waiting);
  return waiting.length ? 3 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  main(process.argv.slice(2)).then(
    (code) => (process.exitCode = code),
    (err) => {
      console.error(`could not check: ${err.message}`);
      process.exitCode = 1;
    },
  );
}
