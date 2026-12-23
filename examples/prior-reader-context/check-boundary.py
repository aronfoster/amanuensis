"""Synthetic ordered pass over the published example; no model or project reads."""
import json
from pathlib import Path
from unittest import TestCase, main

AGENTS = Path(__file__).resolve().parents[2] / "agents"
RULES = (AGENTS / "reader-state.md").read_text()
SEED = RULES.split("```json\n")[1].split("```")[0].encode()
FIRST = "plot/book1/chapter01"
BELL = "One bell promises safe passage."


def load(data, predecessor):
    if len(data) > 8192:
        raise ValueError("oversize")
    snapshot = json.loads(data)
    rows = snapshot["live"]
    live = {row["id"]: row for row in rows}
    if snapshot["chapter"] != predecessor or len(live) != len(rows) or len(rows) > 32:
        raise ValueError("bad predecessor, duplicate or overflow")
    return live


def close(chapter, live):
    return json.dumps({"chapter": chapter, "live": [live[k] for k in sorted(live)]}).encode()


def scene(live, chapter, number, relevant, outcomes):
    # Relevance and visible outcomes are supplied judgments, in scene order.
    entry = [item["fact"] for key, item in live.items() if key in relevant]
    source = f"{chapter}/storyboards/scene{number:02}-beat01-storyboard.md"
    for key, fact in outcomes.items():
        if fact is None:
            del live[key]
        else:
            live[key] = dict(id=key, source=source, fact=fact)
    return "## Reader state in\n" + "\n".join(entry)


class Boundary(TestCase):
    def test_gap_and_retirement(self):
        live = {}
        scene(live, FIRST, 1, [], {"bell": BELL, "gate": "Gate locked."})
        # Only the gate matters at the close. Opening it resolves that obstacle.
        final = scene(live, FIRST, 2, ["gate"], {"gate": None})
        self.assertNotIn("bell", final)
        self.assertEqual(json.loads(close(FIRST, live)), json.loads(SEED))
        second = "plot/book1/chapter02"
        live = load(SEED, FIRST)
        entry = scene(live, second, 1, ["bell"], {"bell": "Two bells now required."})
        self.assertEqual(entry, "## Reader state in\n" + BELL)
        self.assertNotIn("source", entry)
        self.assertNotIn(BELL, scene({}, second, 1, ["bell"], {}))
        live = load(close(second, live), second)
        self.assertEqual(live["bell"]["fact"], "Two bells now required.")
        scene(live, second, 2, ["bell"], {"bell": None})
        self.assertEqual(load(close(second, live), second), {})

    def test_series(self):
        previous, data = FIRST, SEED
        for n in range(2, 1002):
            chapter = f"plot/book{n}/chapter01"
            live = load(data, previous)
            self.assertNotIn(BELL, scene(live, chapter, 1, [], {}))
            previous, data = chapter, close(chapter, live)
            self.assertLess(len(data), 256)
        self.assertEqual(load(data, previous)["bell"], json.loads(SEED)["live"][0])

    def test_caps(self):
        row = json.loads(SEED)["live"][0]
        rows = [dict(row, id=str(i)) for i in range(33)]
        full = json.dumps(dict(chapter=FIRST, live=rows[:32])).encode()
        self.assertEqual(len(load(full.ljust(8192), FIRST)), 32)
        for bad in (b"", b"{", full.ljust(8193), close("wrong", {}),
                    json.dumps(dict(chapter=FIRST, live=rows)).encode(),
                    json.dumps(dict(chapter=FIRST, live=[row, row])).encode()):
            with self.assertRaises(ValueError):
                load(bad, FIRST)

    def test_declared_access(self):
        def step(name):
            return (AGENTS / "steps" / (name + ".md")).read_text()

        def inputs(text):
            return text.split("inputs:\n")[1].split("outputs:")[0].splitlines()

        for name in ("storyboarding", "storyboard-review"):
            text = step(name)
            self.assertIn("agents/reader-state.md", text)
            for path in ("<prior-reader-state>", "<prior-scene-storyboards>",
                         "<chapter-folder>/scene-list.md", "<chapter-folder>/summary.md",
                         "<chapter-folder>/storyboards-planning.md"):
                self.assertIn("  - " + path, inputs(text))
            self.assertIn("path: <prior-reader-state>\n    kind: source\n    required: false", text)
            self.assertNotIn("draft", str(inputs(text)))
        current = "  - <chapter-folder>/reader-state.json"
        self.assertIn(current, step("storyboarding").split("outputs:\n")[1].split("preconditions:")[0])
        self.assertNotIn(current, inputs(step("storyboarding")))
        self.assertIn(current, inputs(step("storyboard-review")))
        self.assertEqual(inputs(step("drafting")),
                         ["  - <chapter-folder>/storyboards/*-storyboard.md", "  - voice.md"])


if __name__ == "__main__":
    main()
