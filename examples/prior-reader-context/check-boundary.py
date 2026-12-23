"""Check real workflow text and synthetic artifacts. No generation or model calls."""
import json
from pathlib import Path, PureWindowsPath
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
                     (AUTHOR, REVIEW, LAYOUT, RULES, "revision.md", "steps/drafting.md")}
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
                       "Missing (including legacy), malformed, conflicting, known stale, "
                       "wrong-chapter or over-budget state is never an empty seed",
                       "Exclude concealed, character-only and purely local detail",
                       "Never evict by age, immediate relevance or capacity",
                       "Storyboarding blocks", "UNVERIFIABLE (reader_state_in)",
                       "seed on the first block **and** for the outgoing snapshot on the final block",
                       "unestablished extra item, wrong ID or source, stale or incorrect `fact`",
                       "Do not draft from affected entries or use stale snapshots as seeds",
                       "Reader-state refresh blocked: <chapter-folder> onward",
                       "Treat every covered seed as invalid",
                       "Advance the warning as each chapter clears",
                       "Only then mark this warning resolved",
                       "Preserve all blocks; do not rerun `storyboarding`",
                       "Stop on invalid inputs, incomplete blocks, conflicts with the edited plan",
                       "Never infer prior facts from stale entries",
                       "Write only `<chapter-folder>/reader-state.json` after validation",
                       "changed from before the edits (or comparison is unavailable), repeat for "
                       "the next storyboarded chapter in order, including across books",
                       "Never skip a gap",
                       "Stop when both are unchanged"):
            self.assertIn(phrase, rules)
        revision = " ".join(docs["revision.md"].split())
        self.assertIn("ask to include conflicting lines outside the agreed scope", revision)
        self.assertIn("If declined, leave those lines intact and record the blocked refresh", revision)
        self.assertIn("never sweep results as reader evidence", revision)
        for path in (AUTHOR, REVIEW, "revision.md"):
            self.assertIn("snapshot-only refresh in `agents/reader-state.md`", docs[path])
        self.assertIn("**8192 bytes** and **32 live items**", " ".join(docs[RULES].split()))
        for name in (AUTHOR, REVIEW):
            for path in ("<prior-reader-state>", "<prior-scene-storyboards>",
                         "<chapter-folder>/scene-list.md", "<chapter-folder>/summary.md",
                         "<chapter-folder>/storyboards-planning.md"):
                self.assertIn("  - " + path, inputs(name))
            self.assertIn("path: <prior-reader-state>\n    kind: source\n    required: false", docs[name])
            self.assertIn("  - open-questions.md", inputs(name))
            self.assertIn("path: open-questions.md\n    kind: source\n    required: false", docs[name])
            self.assertIn("check unresolved refresh warnings", docs[name])
            self.assertNotIn("draft", str(inputs(name)))
        output = "  - <chapter-folder>/reader-state.json"
        self.assertIn(output, docs[AUTHOR].partition("outputs:\n")[2].split("preconditions:")[0])
        self.assertNotIn(output, inputs(AUTHOR))
        self.assertIn(output, inputs(REVIEW))
        author = docs[AUTHOR].partition("## Behavior")[2]
        self.assertIn("Follow the ordered pass and blocker rules in `agents/reader-state.md`", author)
        self.assertIn("Seed the rolling ledger with `<prior-reader-state>`", author)
        self.assertIn("Select from the rolling ledger", author)
        self.assertIn("Persist only the live chapter-close snapshot.", author)
        self.assertIn("do not use the opening sentinels, guess, scan earlier storyboards, "
                      "or read prior prose.", author)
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
        def path(value):
            self.assertFalse(PureWindowsPath(value).anchor)
            self.assertNotIn("\\", value)
            self.assertFalse({"", ".", ".."}.intersection(value.split("/")))

        def fields(obj, keys):
            self.assertIsInstance(obj, dict)
            self.assertEqual(set(obj), set(keys))
            for key in keys:
                if key != "live":
                    value = obj[key]
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip())
                    self.assertEqual(value.splitlines(), [value])

        self.assertLessEqual(len(data.encode()), 8192)
        obj = json.loads(data)
        fields(obj, ("chapter", "live"))
        path(obj["chapter"])
        self.assertEqual(obj["chapter"], chapter)
        self.assertIsInstance(obj["live"], list)
        self.assertLessEqual(len(obj["live"]), 32)
        ids = []
        for row in obj["live"]:
            fields(row, ("id", "source", "fact"))
            self.assertRegex(row["id"], r"\A[A-Za-z0-9_-]+\Z")
            path(row["source"])
            ids.append(row["id"])
        self.assertEqual(ids, sorted(set(ids)))
        return obj["live"]

    def artifacts(self, files, promise=BELL):
        self.assertNotIn("reveals.md", files)
        for chapter in (FIRST, SECOND):
            self.assertIn("signal", files[chapter + "/summary.md"])
            plan = files[chapter + "/scene-list.md"]
            self.assertEqual(re.findall(r"^## (scene\d+)$", plan, re.M), ["scene01", "scene02"])
            for scene in ("scene01", "scene02"):
                block = files[f"{chapter}/storyboards/{scene}-beat01-storyboard.md"]
                self.assertIn(f'scene_ref: "{chapter}/scene-list.md#{scene}"', block)
                self.assertIn("beat_index: 1\n", block)
                if chapter == SECOND and scene == "scene01" and "beat_type: reveal\n" in block:
                    self.assertNotIn("### Block 001 — CLEAN", files[REPORT],
                                     "uncovered opening reveal requires UNSETUP (reveal)")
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
        self.assertIn(promise, field(files[EARLY], "Reader takeaway").splitlines())
        self.assertEqual(item["fact"], promise, "chapter01 block 001: INCONSISTENT (reader_state_in)")
        self.assertNotRegex(files[LAST].replace("## Craft signal", "").lower(), "bell|passage|signal")
        self.assertIn("gate is open", field(files[LAST], "Reader takeaway"))
        self.assertEqual(field(files[ENTRY], "Reader state in"), item["fact"],
                         "chapter02 block 001: INCONSISTENT (reader_state_in)")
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

    def test_hand_edit(self):
        f = self.files.copy()
        edited = "Three bells promise safe passage."
        f[EARLY] = f[EARLY].replace(BELL, edited).replace("single-bell", "three-bell")
        with self.assertRaisesRegex(AssertionError, r"chapter01 block 001: INCONSISTENT"):
            self.artifacts(f, edited)
        # Model the snapshot-only refresh. Chapter 2 still has the old entry.
        f[SEED] = f[SEED].replace(BELL, edited)
        with self.assertRaisesRegex(AssertionError, r"chapter02 block 001: INCONSISTENT"):
            self.artifacts(f, edited)
        f[ENTRY] = f[ENTRY].replace(BELL, edited).replace("one toll", "three tolls")
        self.artifacts(f, edited)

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
            (RULES, "never an empty seed", "an empty seed"),
            (RULES, "Never evict", "Evict"),
            (RULES, "Exclude concealed", "Include concealed"),
            (RULES, "Preserve all blocks", "Regenerate all blocks"),
            (RULES, "Do not draft", "Draft"),
            (RULES, "Never infer prior facts", "Infer prior facts"),
            (RULES, "Never skip a gap", "Skip a gap"),
            (RULES, "repeat for", "do not repeat for"),
            (RULES, "incomplete blocks, conflicts", "incomplete blocks; ignore conflicts"),
            (RULES, "Treat every covered seed as invalid", "Trust every covered seed"),
            (RULES, "Only then mark this warning resolved", "Immediately clear the warning"),
            (AUTHOR, "check unresolved refresh warnings", "ignore refresh warnings"),
            (REVIEW, "check unresolved refresh warnings", "ignore refresh warnings"),
            ("revision.md", "ask to include conflicting lines", "rewrite conflicting lines"),
            ("revision.md", "never sweep results", "use sweep results"),
            ("revision.md", "snapshot-only refresh", "full rerun"),
            (REVIEW, "snapshot-only refresh", "full rerun"),
            (AUTHOR, "do not use the opening sentinels, guess, scan earlier storyboards, "
                     "or read prior prose.", "scan earlier storyboards."),
            (AUTHOR, "Persist only the live chapter-close snapshot.", ""),
            (REVIEW, "Ordinary carry-forward alone never", "Ordinary carry-forward always"),
            (AUTHOR, "Seed the rolling ledger with `<prior-reader-state>`", "Start empty"),
            ("steps/drafting.md", "  - voice.md", "  - <chapter-folder>/reader-state.json"),
        ):
            with self.subTest(change=new), self.assertRaises(AssertionError):
                self.contract({**self.docs, path: self.docs[path].replace(old, new)})

    def test_artifact_mutations(self):
        f = self.files
        self.artifacts(f)
        extra = json.loads(f[SEED])
        extra["live"].append(dict(id="ghost", source=EARLY, fact="Extra."))
        for case, path, replacement in (
            ("missing seed", SEED, None), ("missing output", OUT, None),
            ("dropped live item", SEED, f[OUT].replace(SECOND, FIRST)),
            ("unestablished item", SEED, json.dumps(extra)),
            ("wrong chapter", SEED, f[SEED].replace(FIRST, SECOND)),
            ("stale source", EARLY, f[EARLY].replace(BELL, CHANGE)),
            ("wrong origin", SEED, f[SEED].replace(EARLY, LAST)),
            ("leaked into close", LAST, f[LAST] + BELL),
            ("omitted", ENTRY, f[ENTRY].replace(BELL, "")),
            ("premature", ENTRY, f[ENTRY].replace(BELL, CHANGE)),
            ("stale value", END, f[END].replace(CHANGE, BELL)),
            ("retired survives", OUT, f[SEED].replace(FIRST, SECOND)),
            ("missing audit", REPORT, f[REPORT].replace("bell retired", "")),
        ):
            bad = f.copy()
            if replacement is None:
                del bad[path]
            else:
                bad[path] = replacement
            with self.subTest(case=case), self.assertRaises(AssertionError):
                self.artifacts(bad)

    def test_uncovered_reveal(self):
        bad = self.files.copy()
        bad[ENTRY] = bad[ENTRY].replace("beat_type: action", "beat_type: reveal")
        with self.assertRaisesRegex(AssertionError, "requires UNSETUP"):
            self.artifacts(bad)

    def test_schema(self):
        seed = json.loads(self.files[SEED])
        row = seed["live"][0]
        for bad in (dict(seed, extra=True), {"chapter": FIRST}, dict(seed, live={}),
                    dict(seed, chapter="/" + FIRST), dict(seed, chapter=FIRST + "/")):
            with self.subTest(snapshot=bad), self.assertRaises(AssertionError):
                self.snapshot(json.dumps(bad), bad["chapter"])
        for rows in ([dict(row, extra=True)], [{"id": "bell"}], [dict(row, fact=" ")],
                     [dict(row, fact="a\nb")], [dict(row, fact=1)], [dict(row, id="a b")],
                     [dict(row, id="a#b")], [dict(row, source="/" + EARLY)],
                     [dict(row, source=EARLY + "/")], [dict(row, source="../" + EARLY)],
                     [row, dict(row, id="a")]):
            with self.subTest(rows=rows), self.assertRaises(AssertionError):
                self.snapshot(json.dumps(dict(seed, live=rows)), FIRST)

    def test_series_size(self):
        seed = json.loads(self.files[SEED])
        for book in range(2, 1002):
            chapter = f"plot/book{book}/chapter01"
            data = json.dumps(dict(seed, chapter=chapter))
            self.assertLess(len(data.encode()), 256)
            self.assertEqual(self.snapshot(data, chapter), seed["live"])

    def test_limits(self):
        row = json.loads(self.files[SEED])["live"][0]
        rows = [dict(row, id=f"{i:02d}") for i in range(33)]
        full = json.dumps(dict(chapter=FIRST, live=rows[:32]))
        accented = full.replace(BELL, "Café.", 1)
        self.snapshot(accented.ljust(8191), FIRST)
        over = accented.ljust(8192)
        self.assertEqual((len(over), len(over.encode())), (8192, 8193))
        for bad in (over, json.dumps(dict(chapter=FIRST, live=rows)),
                    json.dumps(dict(chapter=FIRST, live=[row, row]))):
            with self.assertRaises(AssertionError):
                self.snapshot(bad, FIRST)


if __name__ == "__main__":
    main()
