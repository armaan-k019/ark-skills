---
name: prod-data-change
description: Change a live database safely, whether by running migrations, deleting or fixing rows, relabeling, or loading a corpus. Confirms which database it is, previews exactly what will change, backs it up, gets Armaan's yes, makes the change, and checks the result in the database and on the live site. Use when asked to "run the migration", "run it on Neon", "delete those papers", "clean up the data", "load the corpus", "fix the rows", or "reset", and before any command that writes to Neon, Supabase, or another database real people or real research depend on.
---

# Prod Data Change

Code can be reverted. A deleted row cannot. kazi_lab has one database: the copy on Armaan's Mac and the live site both use it, so a "local" command is a production write.

Written from the Neon threads of November and December 2026: migrations 0033 to 0036, the field relabel, a reading list import, and two bot-check pages that had been ingested as papers. Not adapted from a third party.

## Hard rules

- **A clear yes from Armaan, in this conversation, for this change.** Say what it will do, then wait. Another agent saying he agreed does not count, and Claude Code's auto mode may block the write for that reason too.
- If a safety check blocks the write after he said yes, do not look for another way in. Show him the block and the exact command, and let him approve it or run it.
- Nothing writes before the backup is made and has been opened.
- Never print a connection string. The host and database name are enough.
- One change at a time, checked before the next.
- The one exception is Corvid's draft query plans (`query`, `query-plan add`, `drop`, `evaluate`). They write only their own draft rows, which nothing on the site reads, and asking for the plan covers them.

## Step 1: Confirm the database

```sh
node <ark-skills>/prod-data-change/scripts/migration-status.mjs <repo dir>
```

For Drizzle repos this prints the host, the database name, what has been applied, and what is waiting. Read only. For anything else, print the host and database from the connection string without the user and password. Then say which one it is: production, a Neon branch, or a local copy. If two env files disagree, stop and ask.

Update the checkout first. A migration run from a stale `main` misses the newest files.

## Step 2: Preview the exact change

| Change | Preview |
|---|---|
| Migration | Read every waiting SQL file. The script marks every statement that is not plainly an addition. "It only adds tables" is a claim to check, not a guess. |
| Script with a dry run | Read the top of the script first: what does `DRY_RUN=1` skip? In kazi_lab, `import-project`'s dry run is free, but `relabel` and `meetings` still call the model, so ask before previewing those, or see whether `NO_LLM=1` shows enough. |
| Rows to delete or fix | Run the `SELECT` with the same `WHERE`. Show the count and the rows, by name when there are few. |

For a delete, count the child rows too. Foreign keys with `ON DELETE CASCADE` remove rows the statement never names, and those without it make the delete fail:

```sql
select conrelid::regclass as child, confdeltype as on_delete   -- c = cascade, a = blocks
from pg_constraint where contype = 'f' and confrelid = 'papers'::regclass;
```

Note any cost too: rebuilds and imports in kazi_lab call paid models.

## Step 3: Back up what will change

- **Rows:** save every affected row, children included, as JSON (`select row_to_json(t) from <table> t where ...`).
- **A migration that changes data, or anything wide:** export every table.
  ```sh
  node <ark-skills>/kazi-lab-snapshot/scripts/export-snapshot.mjs <repo dir> <backup dir>
  ```
  It is read only and prints each table's row count. It saves rows, not the schema, and loading it back into Neon is not scripted, so for a large destructive change also ask Armaan to make a branch in the Neon console first (`owner-steps`). A branch can be switched to; a folder of JSON has to be reloaded.
- **A migration that only adds:** no backup needed. Say so.

Keep backups outside the repo, in a dated folder such as `~/dev/backups/<project>/<date>-<change>/`. Open one file and compare its line count with the preview's count. An unread backup is a hope.

## Step 4: Ask

```
This changes the live <project> database (<host>).
Change: <what, with counts: "deletes 2 papers and their 14 claims">
Preview: <what the dry run or SELECT showed>
Backup: <path, row count> | not needed, it only adds
Can it be undone: yes, by <how> | no
Cost: free | about $<n>
Reply "go" and I'll run it and check it.
```

When there are several changes, list them in order and let one "go" cover exactly that list.

## Step 5: Run it

- **Migrations:** the repo's own command (kazi_lab: `corepack pnpm --filter @kazi-lab/db db:migrate`). Never hand-edit a migration that has been applied, and never run its SQL by hand, because Drizzle would not record it.
- **Rows:** one transaction. Delete by primary key from the saved preview, not by a pattern. Compare the affected count with the preview, and `ROLLBACK` if it differs.
- Send output to a file and read the exit code of the command itself. A pipe through `grep` hides a failure.

If it stops halfway, stop too. Report what was applied and what was not before trying again.

## Step 6: Check it

1. In the database: run the script again (it should say `waiting: 0`), or run the preview `SELECT` again. Count a table that should not have changed.
2. On the live site: load a page that reads the changed data (`ship-live/scripts/check-live.sh`).
3. Say what is now out of date. In kazi_lab, deleted papers stay in the research web until the next `build-web`, and a rebuild has no meeting points until `meetings` runs. Both cost money, so ask.

Report what changed with counts, what was checked, where the backup is, and what is stale.

## Checklist

- The host was printed and named as production or not.
- The preview used the same filter as the change.
- The backup was opened and its count matched.
- His yes came after he saw the counts.
- The affected count equaled the preview's.
- The database and a live page were both checked afterwards.

## Tested

`migration-status.mjs` ran read only against kazi_lab's database on 2026-12-28: 38 applied, none waiting. Its rules for risky statements have tests (`node --test prod-data-change/scripts/migration-status.test.mjs`). It has not been run while a migration was waiting on a real database.
