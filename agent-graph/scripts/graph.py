"""Check an agent graph and print its run plan and Mermaid diagram.

Usage: python3 graph.py <graph.json>          plan, then diagram
       python3 graph.py <graph.json> --mermaid  diagram only

The file format is in agent-graph/SKILL.md. Exits 1 and lists every problem if
the graph cannot run as drawn. Standard library only.
"""

import json
import posixpath
import re
import sys

KINDS = {"agent", "gate"}
MODELS = {"haiku", "sonnet", "opus", "fable", "inherit"}


def problems_and_waves(graph):
    """Return (problems, waves). Waves are lists of node ids that can run together."""
    problems = []
    nodes = graph.get("nodes") or []
    by_id = {}
    for node in nodes:
        name = node.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name == "end":
            problems.append(f"bad id {name!r}: use lowercase letters, digits, and _ (and not 'end')")
        if name in by_id:
            problems.append(f"two nodes are called {name}")
        by_id[name] = node
    if not nodes:
        return ["the graph has no nodes"], []

    given = set(graph.get("inputs") or [])
    maker = {}
    for name, node in by_id.items():
        kind = node.get("kind", "agent")
        if kind not in KINDS:
            problems.append(f"{name}: kind {kind!r} is not one of {sorted(KINDS)}")
        if kind == "agent":
            for field in ("role", "model", "tools", "outputs", "done_when"):
                if not node.get(field):
                    problems.append(f"{name}: no {field}")
            if node.get("model") and node["model"] not in MODELS:
                problems.append(f"{name}: model {node['model']!r} is not one of {sorted(MODELS)}")
        elif not node.get("asks"):
            problems.append(f"{name}: a gate needs 'asks', the question the person answers")
        for output in node.get("outputs") or []:
            if output in maker or output in given:
                problems.append(f"{output} is made by {maker.get(output, 'the inputs')} and by {name}")
            maker[output] = name

    needs = {}
    used = set()
    for name, node in by_id.items():
        needs[name] = set()
        for item in node.get("inputs") or []:
            used.add(item)
            if item in maker:
                needs[name].add(maker[item])
            elif item not in given:
                problems.append(f"{name}: nothing makes its input {item}")
        for other in node.get("after") or []:
            if other in by_id:
                needs[name].add(other)
            else:
                problems.append(f"{name}: 'after' names {other}, which is not a node")

    final = set(graph.get("final") or [])
    if not final:
        problems.append("no 'final': name the output the whole graph is for")
    for item in sorted(final - set(maker)):
        problems.append(f"final output {item} is not made by any node")
    for item in sorted(set(maker) - used - final):
        problems.append(f"{item} (from {maker[item]}) is never used")

    waves, done = [], set()
    while len(done) < len(by_id):
        ready = [n for n in by_id if n not in done and needs[n] <= done]
        if not ready:
            stuck = sorted(set(by_id) - done)
            problems.append(f"cycle: {', '.join(stuck)} wait on each other; cap a retry loop inside one node")
            break
        waves.append(ready)
        done.update(ready)

    # Two nodes can overlap in time unless one waits, directly or not, on the other.
    before = {}
    for wave in waves:
        for name in wave:
            before[name] = set(needs[name]).union(*(before[n] for n in needs[name]))
    placed = list(before)
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            if a in before[b] or b in before[a]:
                continue
            for x in by_id[a].get("writes") or []:
                for y in by_id[b].get("writes") or []:
                    if overlaps(x, y):
                        problems.append(f"{a} and {b} can run at once and both write {x if x == y else f'{x} / {y}'}")
    return problems, waves


def overlaps(x, y):
    """True when two paths are the same or one holds the other.

    A glob counts as the folder it is in. Case is ignored, as the Mac's disk does.
    """
    x, y = place(x), place(y)
    return x == y or "." in (x, y) or x.startswith(y + "/") or y.startswith(x + "/")


def place(path):
    fixed = re.split(r"[*?\[{]", path)[0]
    if fixed != path:
        fixed = fixed.rpartition("/")[0]
    return posixpath.normpath(fixed or ".").lower()


def mermaid(graph):
    def text(value):
        return str(value).replace('"', "'")

    maker = {o: n["id"] for n in graph["nodes"] for o in n.get("outputs") or []}
    lines = ["flowchart TD"]
    for item in graph.get("inputs") or []:
        lines.append(f'  in_{re.sub(r"[^a-z0-9]", "_", item.lower())}[/"{text(item)}"/]')
    for node in graph["nodes"]:
        if node.get("kind") == "gate":
            lines.append(f'  {node["id"]}{{"{text(node["asks"])}"}}')
        else:
            lines.append(f'  {node["id"]}["{node["id"]}<br/>{text(node["role"])}<br/><i>{node["model"]}</i>"]')
    for node in graph["nodes"]:
        carried = {}
        for item in node.get("inputs") or []:
            source = maker.get(item) or "in_" + re.sub(r"[^a-z0-9]", "_", item.lower())
            carried.setdefault(source, []).append(item)
        for source, items in carried.items():
            label = f'|"{text(", ".join(items))}"|' if source in maker.values() else ""
            lines.append(f'  {source} -->{label} {node["id"]}')
        for other in node.get("after") or []:
            if other not in carried:
                lines.append(f'  {other} --> {node["id"]}')
    return "\n".join(lines)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    with open(argv[0], encoding="utf-8") as handle:
        graph = json.load(handle)
    problems, waves = problems_and_waves(graph)
    if problems:
        print("This graph cannot run as drawn:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    if "--mermaid" not in argv:
        by_id = {n["id"]: n for n in graph["nodes"]}
        agents = sum(n.get("kind", "agent") == "agent" for n in graph["nodes"])
        print(f"{agents} agents in {len(waves)} waves, widest {max(map(len, waves))}\n")
        for number, wave in enumerate(waves, 1):
            print(f"Wave {number}")
            for name in wave:
                node = by_id[name]
                if node.get("kind") == "gate":
                    print(f"  {name}: STOP and ask: {node['asks']}")
                else:
                    tree = ", own worktree" if node.get("worktree") else ""
                    print(f"  {name} ({node['model']}{tree}): {node['role']} -> {', '.join(node['outputs'])}")
        print()
    print(mermaid(graph))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
