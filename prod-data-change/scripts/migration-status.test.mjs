// Run: node --test prod-data-change/scripts/migration-status.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { pendingMigrations, riskyStatements } from "./migration-status.mjs";

const why = (sql) => riskyStatements(sql).map((r) => r.why);

test("a migration that only adds is not flagged", () => {
  assert.deepEqual(
    why(`CREATE TABLE "studies" ("id" uuid PRIMARY KEY NOT NULL, "note" text);--> statement-breakpoint
ALTER TABLE "projects" ADD COLUMN "slug" text;--> statement-breakpoint
ALTER TABLE "projects" ADD COLUMN "public" boolean DEFAULT false NOT NULL;--> statement-breakpoint
CREATE UNIQUE INDEX "u" ON "studies" USING btree ("note");--> statement-breakpoint
ALTER TABLE "projects" ADD COLUMN "study_id" uuid;--> statement-breakpoint
ALTER TABLE "projects" ADD CONSTRAINT "fk2" FOREIGN KEY ("study_id") REFERENCES "studies"("id") ON DELETE set null ON UPDATE no action;--> statement-breakpoint
ALTER TABLE "studies" ADD CONSTRAINT "fk" FOREIGN KEY ("id") REFERENCES "projects"("id") ON DELETE cascade ON UPDATE no action;`),
    [],
  );
});

test("each kind of change to existing data is flagged", () => {
  const cases = [
    'DROP TABLE "papers" CASCADE',
    'ALTER TABLE "papers" DROP COLUMN "year"',
    'TRUNCATE "papers"',
    "delete from papers where title = 'x'",
    'UPDATE "papers" SET "year" = 2000',
    "WITH x AS (select 1) UPDATE papers SET year = 1",
    'ALTER TABLE "papers" ALTER COLUMN "year" SET DATA TYPE integer',
    'ALTER TABLE "papers" ALTER COLUMN "year" SET NOT NULL',
    'ALTER TABLE "papers" RENAME COLUMN "year" TO "published"',
    'ALTER TABLE "papers" ADD COLUMN "doi" text NOT NULL',
    "DO $$ BEGIN UPDATE papers SET year = 1; END $$",
    "INSERT INTO papers (id) VALUES (1) ON CONFLICT (id) DO UPDATE SET year = 1",
    "MERGE INTO papers USING x ON true WHEN MATCHED THEN UPDATE SET year = 1",
    'ALTER TABLE "papers" DROP CONSTRAINT "c"',
    'DROP INDEX "i"',
    'DROP POLICY "p" ON "papers"',
    'CREATE UNIQUE INDEX "i" ON "papers" ("doi")',
    'ALTER TABLE "papers" ADD CONSTRAINT "c" UNIQUE ("doi")',
    'ALTER TABLE "papers" ADD CONSTRAINT "c" CHECK (year > 0)',
    'ALTER TABLE "papers" ADD COLUMN "a" text NOT NULL, ADD COLUMN "b" integer DEFAULT 1',
    'ALTER TABLE "papers" ADD CONSTRAINT "c" FOREIGN KEY ("old_col") REFERENCES "x"("id")',
    "SELECT something_unknown()",
  ];
  for (const sql of cases) assert.ok(why(sql).length >= 1, sql);
});

test("a commented-out statement is not flagged", () => {
  assert.deepEqual(why("-- DROP TABLE papers;\n/* TRUNCATE papers; */ CREATE INDEX i ON papers (year);"), []);
});

test("pending is everything newer than the last one applied", () => {
  const entries = [{ tag: "0000", when: 10 }, { tag: "0001", when: 20 }, { tag: "0002", when: 30 }];
  assert.deepEqual(pendingMigrations(entries, 20).map((e) => e.tag), ["0002"]);
  assert.deepEqual(pendingMigrations(entries, 30), []);
  assert.equal(pendingMigrations(entries, null).length, 3);
});
