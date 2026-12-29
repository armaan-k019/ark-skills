"""Tests for graph.py. Run: python3 -m unittest discover agent-graph/scripts"""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graph  # noqa: E402


def agent(name, inputs, outputs, **more):
    return dict(id=name, role="r", model="sonnet", tools="Read", inputs=inputs, outputs=outputs, done_when="d", **more)


GOOD = {
    "inputs": ["task"],
    "final": ["report.md"],
    "nodes": [
        agent("scout_a", ["task"], ["a.md"], writes=["a.md"]),
        agent("scout_b", ["task"], ["b.md"], writes=["b.md"]),
        {"id": "approve", "kind": "gate", "asks": "Build it?", "inputs": ["a.md", "b.md"], "outputs": ["yes"]},
        agent("build", ["yes"], ["report.md"]),
    ],
}


def problems(change):
    broken = copy.deepcopy(GOOD)
    change(broken)
    return graph.problems_and_waves(broken)[0]


class GraphTest(unittest.TestCase):
    def test_good_graph_runs_scouts_together_then_waits(self):
        found, waves = graph.problems_and_waves(GOOD)
        self.assertEqual(found, [])
        self.assertEqual(waves, [["scout_a", "scout_b"], ["approve"], ["build"]])

    def test_cycle(self):
        found = problems(lambda g: g["nodes"][0]["inputs"].append("report.md"))
        self.assertTrue(any(p.startswith("cycle") for p in found), found)

    def test_input_nothing_makes(self):
        found = problems(lambda g: g["nodes"][3]["inputs"].append("ghost.md"))
        self.assertEqual(found, ["build: nothing makes its input ghost.md"])

    def test_unused_output(self):
        found = problems(lambda g: g["nodes"][0]["outputs"].append("extra.md"))
        self.assertEqual(found, ["extra.md (from scout_a) is never used"])

    def test_parallel_nodes_writing_one_folder(self):
        def change(g):
            g["nodes"][0]["writes"] = ["src/"]
            g["nodes"][1]["writes"] = ["src/app/*.ts"]
        self.assertEqual(problems(change), ["scout_a and scout_b can run at once and both write src/ / src/app/*.ts"])

    def test_same_folder_is_fine_in_sequence(self):
        def sequence(g):
            g["nodes"][0]["writes"] = g["nodes"][3]["writes"] = ["src/"]
        self.assertEqual(problems(sequence), [])

    def test_worktrees_do_not_excuse_an_overlap(self):
        def change(g):
            for node in g["nodes"][:2]:
                node.update(writes=["src/a.ts"], worktree=True)
        self.assertEqual(problems(change), ["scout_a and scout_b can run at once and both write src/a.ts"])

    def test_paths_that_name_the_same_place(self):
        for x, y in [("src/api*.ts", "src/apiClient.ts"), ("./src/a.ts", "src/a.ts"), ("src/A.ts", "src/a.ts"), ("*.md", "src/a.ts")]:
            self.assertTrue(graph.overlaps(x, y), (x, y))
        for x, y in [("src/a.ts", "src/b.ts"), ("src/app/", "src/apple/"), ("docs/*.md", "src/a.ts")]:
            self.assertFalse(graph.overlaps(x, y), (x, y))

    def test_overlap_across_waves(self):
        # late is in wave 2, but nothing makes it wait for scout_b in wave 1.
        def change(g):
            g["nodes"][1]["writes"] = ["src/"]
            g["nodes"].append(agent("late", ["a.md"], ["c.md"], writes=["src/x.ts"]))
            g["nodes"][3]["inputs"].append("c.md")
        self.assertEqual(problems(change), ["scout_b and late can run at once and both write src/ / src/x.ts"])

    def test_agent_without_model_or_finish_line(self):
        def change(g):
            del g["nodes"][0]["model"], g["nodes"][0]["done_when"]
        self.assertEqual(problems(change), ["scout_a: no model", "scout_a: no done_when"])

    def test_diagram_has_every_handoff(self):
        drawn = graph.mermaid(GOOD)
        for line in ("in_task --> scout_a", 'scout_b -->|"b.md"| approve', 'approve -->|"yes"| build', 'approve{"Build it?"}'):
            self.assertIn(line, drawn)


if __name__ == "__main__":
    unittest.main()
