"""Check real workflow text and synthetic artifacts. No generation or model calls."""
import json
from pathlib import Path
import re
from unittest import TestCase, main

HERE = Path(__file__).resolve().parent
AGENTS = HERE.parents[1] / "agents"
CASE = HERE / "cases/boundary"
FIRST, SECOND = ("plot/book1/chapter0" + n for n in "12")
SEED, OUT = (c + "/reader-state.json" for c in (FIRST, SECOND))
EARLY, LAST, ENTRY, END = (
    f"{c}/storyboards/scene0{n}-beat01-storyboard.md"
    for c in (FIRST, SECOND) for n in "12"
)
REPORT = SECOND + "/storyboards/storyboard-review.md"
BELL = "One bell promises safe passage."
CHANGE = "Two bells now required."
AUTHOR, REVIEW = "steps/storyboarding.md", "steps/storyboard-review.md"
LAYOUT, RULES = "project-layouts.md", "reader-state.md"


def field(block, heading):
    return block.partition("## " + heading + "\n")[2].split("\n## ")[0].strip()


class Boundary(TestCase):
    def setUp(self):
        self.docs = {p: (AGENTS / p).read_text() for p in
                     (AUTHOR, REVIEW, LAYOUT, RULES, "steps/drafting.md")}
        self.files = {p.relative_to(CASE).as_posix(): p.read_text()
                      for p in CASE.rglob("*") if p.is_file()}

    def contract(self, docs):
        def inputs(path):
            return docs[path].partition("inputs:\n")[2].split("outputs:")[0].splitlines()

        self.assertIn("`<prior-reader-state>` resolves to `reader-state.json` directly "
                      "in that same preceding chapter folder", docs[LAYOUT])
        self.assertIn("preceding book's final chapter", docs[LAYOUT])
        rules = " ".join(docs[RULES].partition("## Ordered pass")[2].split())
        for phrase in ("`<prior-reader-state>` as resolved in `project-layouts.md`",
                       "Include older items", "Retain through silence",
                       "Replace a changed value and source", "only on reader-visible resolution",
                       "emit only survivors", "output under review only", "IDs replaced or retired",
                       "known stale", "Storyboarding blocks", "UNVERIFIABLE (reader_state_in)"):
            self.assertIn(phrase, rules)
        self.assertIn("**8192 bytes** and **32 live items**", " ".join(docs[RULES].split()))
        for name in (AUTHOR, REVIEW):
            for path in ("<prior-reader-state>", "<prior-scene-storyboards>",
                         "<chapter-folder>/scene-list.md", "<chapter-folder>/summary.md",
                         "<chapter-folder>/storyboards-planning.md"):
                self.assertIn("  - " + path, inputs(name))
            self.assertIn("path: <prior-reader-state>\n    kind: source\n    required: false", docs[name])
            self.assertNotIn("draft", str(inputs(name)))
        output = "  - <chapter-folder>/reader-state.json"
        self.assertIn(output, docs[AUTHOR].partition("outputs:\n")[2].split("preconditions:")[0])
        self.assertNotIn(output, inputs(AUTHOR))
        self.assertIn(output, inputs(REVIEW))
        author = docs[AUTHOR].partition("## Behavior")[2]
        self.assertIn("Follow the ordered pass and blocker rules in `agents/reader-state.md`", author)
        self.assertIn("Seed the rolling ledger with `<prior-reader-state>`", author)
        self.assertIn("Select from the rolling ledger", author)
        review = docs[REVIEW].partition("## Behavior")[2]
        check4 = review.partition("#### Check 4:")[2]
        self.assertIn("Replay `agents/reader-state.md`", check4)
        self.assertIn("`<prior-scene-storyboards>` and `<prior-reader-state>`", check4)
        self.assertIn("`INCOMPLETE` for omitted relevant context", check4)
        self.assertIn("Never follow snapshot citations", check4)
        check2 = review.partition("#### Check 2:")[2].split("#### Check 3:")[0]
        for phrase in ("every `beat_type: reveal`", "A snapshot never proves reveal setup",
                       "earlier block in the current chapter", "Ordinary carry-forward alone never",
                       "every** reviewed block"):
            self.assertIn(phrase, check2)
        self.assertEqual(inputs("steps/drafting.md"),
                         ["  - <chapter-folder>/storyboards/*-storyboard.md", "  - voice.md"])
        self.assertNotIn("reader-state.json", docs["steps/drafting.md"])

    def snapshot(self, data, chapter):
        self.assertLessEqual(len(data.encode()), 8192)
        obj = json.loads(data)
        self.assertEqual(obj["chapter"], chapter)
        self.assertLessEqual(len(obj["live"]), 32)
        self.assertEqual(len({r["id"] for r in obj["live"]}), len(obj["live"]))
        return obj["live"]

    def artifacts(self, files):
        self.assertNotIn("reveals.md", files)
        for chapter in (FIRST, SECOND):
            self.assertIn("signal", files[chapter + "/summary.md"])
            plan = files[chapter + "/scene-list.md"]
            self.assertEqual(re.findall(r"^## (scene\d+)$", plan, re.M), ["scene01", "scene02"])
            for scene in ("scene01", "scene02"):
                block = files[f"{chapter}/storyboards/{scene}-beat01-storyboard.md"]
                self.assertIn(f'scene_ref: "{chapter}/scene-list.md#{scene}"', block)
                self.assertIn("beat_index: 1\n", block)
                self.assertIn("beat_type: action\n", block)
                self.assertEqual(block.count("## Reader state in\n"), 1)
                self.assertEqual(block.count("## Since previous scene\n"), 1)
                self.assertTrue(field(block, "Beat"))
        self.assertIn("rely on the existing signal", files[SECOND + "/scene-list.md"])
        self.assertIn(SEED, files, "missing predecessor")
        rows = self.snapshot(files[SEED], FIRST)
        self.assertEqual(len(rows), 1, "dropped promise or retained gate")
        item = rows[0]
        self.assertEqual(item["source"], EARLY)
        self.assertEqual(item["id"], "bell")
        self.assertEqual(item["fact"], BELL)
        self.assertIn(item["fact"], field(files[item["source"]], "Reader takeaway").splitlines())
        self.assertNotRegex(files[LAST].replace("## Craft signal", "").lower(), "bell|passage|signal")
        self.assertIn("gate is open", field(files[LAST], "Reader takeaway"))
        self.assertEqual(field(files[ENTRY], "Reader state in"), item["fact"])
        self.assertIn("gate to the crossing", field(files[ENTRY], "Since previous scene"))
        self.assertIn(CHANGE, field(files[ENTRY], "Reader takeaway").splitlines())
        self.assertEqual(field(files[END], "Reader state in"), CHANGE)
        self.assertIn("ends permanently", field(files[END], "Reader takeaway"))
        self.assertIn(OUT, files)
        self.assertEqual(self.snapshot(files[OUT], SECOND), [], "retired rule survived")
        report, _, audit = files[REPORT].partition("## Context consulted")
        self.assertEqual(re.findall(r"^### Block (.*)$", report, re.M), ["001 — CLEAN", "002 — CLEAN"])
        summary = self.docs[REVIEW].partition("### Summary\n")[2].split("\n[")[0]
        self.assertIn(summary.replace("N of N", "2 of 2").replace(": N", ": 0").strip(), report)
        for path in (FIRST + "/scene-list.md", LAST, SECOND + "/summary.md",
                     SECOND + "/scene-list.md", SEED + "#bell", "origin label " + EARLY,
                     ENTRY + " (bell replaced", END + " (bell retired", OUT + " (output only"):
            self.assertIn(path, audit)

    def test_workflows(self):
        self.contract(self.docs)

    def test_two_chapters(self):
        self.artifacts(self.files)

    def test_workflow_mutations(self):
        self.contract(self.docs)
        for path, marker in ((RULES, "## Ordered pass"), (AUTHOR, "## Behavior"),
                             (REVIEW, "## Behavior"), (REVIEW, "#### Check 4:")):
            with self.subTest(path=path, marker=marker), self.assertRaises(AssertionError):
                self.contract({**self.docs, path: self.docs[path].split(marker)[0]})
        with self.assertRaises(AssertionError):
            self.contract({**self.docs, LAYOUT: self.docs[LAYOUT].replace(
                "same preceding chapter folder", "current chapter folder")})
        for path, old, new in (
            (REVIEW, "Ordinary carry-forward alone never", "Ordinary carry-forward always"),
            (AUTHOR, "Seed the rolling ledger with `<prior-reader-state>`", "Start empty"),
            ("steps/drafting.md", "  - voice.md", "  - <chapter-folder>/reader-state.json"),
        ):
            with self.subTest(change=new), self.assertRaises(AssertionError):
                self.contract({**self.docs, path: self.docs[path].replace(old, new)})

    def test_artifact_mutations(self):
        f = self.files
        self.artifacts(f)
        for case, path, replacement in (
            ("missing seed", SEED, None), ("missing output", OUT, None),
            ("dropped live item", SEED, f[OUT].replace(SECOND, FIRST)),
            ("wrong chapter", SEED, f[SEED].replace(FIRST, SECOND)),
            ("stale source", EARLY, f[EARLY].replace(BELL, CHANGE)),
            ("wrong origin", SEED, f[SEED].replace(EARLY, LAST)),
            ("leaked into close", LAST, f[LAST] + BELL),
            ("omitted", ENTRY, f[ENTRY].replace(BELL, "")),
            ("premature", ENTRY, f[ENTRY].replace(BELL, CHANGE)),
            ("stale value", END, f[END].replace(CHANGE, BELL)),
            ("retired survives", OUT, f[SEED].replace(FIRST, SECOND)),
            ("missing audit", REPORT, f[REPORT].replace("bell retired", "")),
            ("uncovered reveal marked clean", ENTRY, f[ENTRY].replace("beat_type: action", "beat_type: reveal")),
        ):
            bad = f.copy()
            if replacement is None:
                del bad[path]
            else:
                bad[path] = replacement
            with self.subTest(case=case), self.assertRaises(AssertionError):
                self.artifacts(bad)

    def test_series_size(self):
        seed = json.loads(self.files[SEED])
        for book in range(2, 1002):
            chapter = f"plot/book{book}/chapter01"
            data = json.dumps(dict(seed, chapter=chapter))
            self.assertLess(len(data.encode()), 256)
            self.assertEqual(self.snapshot(data, chapter), seed["live"])

    def test_limits(self):
        row = json.loads(self.files[SEED])["live"][0]
        rows = [dict(row, id=str(i)) for i in range(33)]
        full = json.dumps(dict(chapter=FIRST, live=rows[:32]))
        self.snapshot(full.ljust(8192), FIRST)
        for bad in (full.ljust(8192) + "é", json.dumps(dict(chapter=FIRST, live=rows)),
                    json.dumps(dict(chapter=FIRST, live=[row, row]))):
            with self.assertRaises(AssertionError):
                self.snapshot(bad, FIRST)


if __name__ == "__main__":
    main()
