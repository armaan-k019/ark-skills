---
name: agent-graph
description: Design a graph of agents for a task and run it. Nodes are agents with a role, model, tools, inputs, and outputs; edges are the handoffs between them; independent work runs side by side. Produces a checked graph file, a Mermaid diagram, and a run plan, then carries it out with Claude Code subagents or a workflow. Use when asked to "make an agent graph", "design a multi-agent workflow", "split this across agents", "run agents in parallel on this", "orchestrate this", or when a task has several parts that do not depend on each other. Not the skills graph in viz/, which draws this repo.
---

# Agent Graph

A group of agents fails at the handoffs, not inside the agents: two of them edit one file, one starts before its input exists, or the last one gets five reports in five shapes. Drawing the graph first makes those mistakes visible while they are cheap, and a script can check for them.

On 2026-11-14 the TidePool build ran this way without a drawing: a coordinator, several threads each building a feature as a patch, and one thread that alone could deploy to the GPU server. It worked, and its rough spots became the rules here. Patches waited in line for the one deployer, some needed merging by hand because they touched the same files, and threads sharing one checkout had to be told not to switch branches under each other.

Written from that build, the pm-options worktrees (one each for data, analysis, math, and literature), and Claude Code's documentation as of 2026-12-28. Not adapted from a third party.

## Where it fits

| Skill | What it decides |
|---|---|
| **agent-graph** | Which agents there are, what each hands to the next, what runs together |
| `model-routing` | Which model a node gets, and whether the tokens are worth it |
| `phased-build` | The order of steps for one feature, with approval gates. Its phases can be nodes. |
| `unattended-build` | The rules when nobody is watching the run |
| `spec-writing` | The task file the first node reads |
| `adversarial-review` | How to set up a pair of reviewer nodes |

## Step 1: Decide whether it needs a graph

Stay with one agent when the steps depend on each other in a line, when everything edits the same files, or when it is under about an hour of work. Every agent starts without your conversation, must be briefed, and gives back a summary with something missing.

A graph earns its cost for one of three reasons. Name which:

- **Speed:** parts that do not need each other.
- **Clean context:** a lot of reading that only needs a short answer.
- **A second opinion:** a reviewer who did not write it.

Aim for 3 to 7 agents. More than 10 needs Armaan's yes, with a rough cost.

## Step 2: Find the nodes

Work backwards from the final output. What does it need? Who makes that? Stop when you reach what you already have.

A piece of work is its own node if it has one output that can be named and one test for being finished. If you cannot write its `done_when`, it is not a node yet. Split where the work is independent, not where the job titles differ: "frontend agent" and "backend agent" editing one feature together is one node, unless a written contract lets them work apart.

Common shapes:

- **Fan out, fan in:** several scouts read different things, one agent combines them.
- **Contract, then parallel:** one node writes the interface, two build against it, one joins them.
- **Make, then check:** a builder, then reviewers who see the result and not the builder's reasoning.
- **Gate:** a person answers before money is spent, something is published or merged, or the expensive half begins.

## Step 3: Write the graph

Save it as `docs/runs/<date>-<slug>/graph.json`, or in the session's scratch folder for a one-off. `examples/feature.json` is a full one.

```json
{
  "goal": "one sentence",
  "inputs": ["task.md"],
  "final": ["report.md"],
  "nodes": [
    {"id": "scout_a", "role": "what it does", "agent": "Explore", "model": "sonnet", "tools": "read only",
     "inputs": ["task.md"], "outputs": ["a.md"], "done_when": "a test someone could fail"},
    {"id": "approve", "kind": "gate", "asks": "the question for Armaan",
     "inputs": ["a.md"], "outputs": ["approval"]},
    {"id": "build", "role": "what it does", "model": "opus", "tools": "all", "worktree": true,
     "writes": ["src/feature/"], "inputs": ["approval"], "outputs": ["report.md"], "done_when": "..."}
  ]
}
```

- `inputs` and `outputs` are names, and they are the edges: a node waits for whoever makes its inputs. Use file names wherever you can. A file can be opened, checked, and handed to a new agent. A chat reply cannot.
- `writes` lists the project files and folders a node may change. Leave it out for a node that only reads.
- `agent` is a named agent when one fits: `Explore`, `silent-failure-hunter`, `ts-reviewer`, or one from `.claude/agents/`. **These three cannot write files.** They reply, and you save the reply, unchanged, at the output's path.
- `model` is an alias. Checking and collecting go to a cheaper model; planning, building, and judging go to the strongest (`model-routing`, step 1).
- `after` adds an order with no handoff, for shared things such as a port or a server.
- No loops. Put "fix, at most two rounds" inside one node.

## Step 4: Check it and draw it

```sh
python3 <ark-skills>/agent-graph/scripts/graph.py <graph.json>
```

It refuses a graph with a missing input, an unused output, a cycle, two nodes making one thing, an agent with no model or finish line, or two agents that could write the same files at the same time. Otherwise it prints the waves (what runs together) and a Mermaid diagram.

Then look at what a script cannot judge: the longest chain, which sets the total time; the node everything waits on; and what happens if one node fails.

## Step 5: Show the plan

```
Goal: ...
<the diagram, in a mermaid block>
<n> agents in <n> waves, up to <n> at once. Why a graph: <reason>
Stops to ask you: <gate, gate>
Will not: merge, deploy, or spend past <limit>
```

If Armaan asked for it to be run, and it has no spending and at most about 7 agents, start. Otherwise wait for his yes.

## Step 6: Run it

You are the conductor. You start nodes, check outputs, and keep the state. You do not do a node's work.

**With subagents (the default).** For each wave, start every node in it with the Agent tool, all in one message so that they run together. Pass `subagent_type`, the `model`, and `isolation: "worktree"` where the graph says so. Each brief has six parts:

1. The goal of the whole graph, in one sentence, and why this piece matters to it.
2. The job, and what is not part of it.
3. The full paths of its inputs, to read first.
4. The full path of its output, and its shape (headings, or a small JSON example). For a read-only agent, ask for that shape as its whole reply.
5. `done_when`, and an order to say plainly if it could not get there.
6. The rules that bind it: which files it may write, no merging, no em dashes, report only what it saw.

Facts to plan around, from the Claude Code docs:

- A subagent sees CLAUDE.md, but not this conversation or the skills you loaded. Name the skill it should use. `Explore` and `Plan` do not even see CLAUDE.md, so put the rules that matter in their briefs.
- `isolation: worktree` starts from the default branch, **not from your current branch**. If a node needs an earlier node's commits, give it the branch name and have it switch to that first.
- Subagents run in the background and report when they finish. Do not check on them in a loop, and do not guess at their results.
- Background subagents have fewer tools, and ask for permission through your session. Allow what they will need before starting, or the run stops at the first prompt.
- Subagents can start their own, three layers deep. Avoid it: what the graph does not show, nobody can check.

**As a workflow**, when the same step runs over many items (20 files, 50 papers) or the graph will be used again. A script then holds the plan and the results. Armaan has to ask for one ("use a workflow"), and it cannot stop for an answer, so end one workflow at each gate and start another after it.

**As separate sessions**, when a branch lasts for days or he wants to talk to it himself. Give each its own worktree, and one place for reports.

## Step 7: Check each handoff

Before starting the next wave, open every output. Is the file there? Does it meet `done_when`? Are its claims backed by a path or a command's output? Then:

- **Missing one thing:** send that agent one specific follow-up, or start a new one with the old output and what is missing.
- **Wrong or empty:** run it once more with a better brief. If that fails too, stop that branch, let the branches that do not need it finish, and say so.
- **The plan was wrong:** change the graph file, run the check again, and tell him what changed.

Keep a `status.md` beside the graph: each node, its state, its output, and the time from `date`. A new session can then continue from the files.

Join parallel branches one at a time, with the project's checks after each. The final checks run on the joined result: two halves that pass alone can fail together.

## Step 8: Report

The result first, then the diagram with each node marked done, failed, or skipped. Then what was checked on the joined result, what was dropped and why, and how many agents ran. If the graph worked well, offer to save it as an example.

## Checklist

- The reason for a graph is one of the three.
- `graph.py` passed on the version that ran.
- No two agents could write the same file at once.
- Every brief had its inputs, output, finish line, and limits.
- Each output was opened before anything used it.
- Gates waited for a person.
- The final checks ran on the joined result.

## Tested

The checker has tests (`python3 -m unittest discover agent-graph/scripts`), and the example passes it. No full graph has been run from this skill yet.
