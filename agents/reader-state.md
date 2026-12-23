# Planned reader state

`storyboarding` and `storyboard_review` Check 4 follow this same pass. A
snapshot preserves live items even when no intervening scene mentions them.
Searching by current intent alone would require knowing which old scenes to
open and whether later scenes superseded them.

## Boundary

For `book` and `series`, storyboarding replaces `<chapter-folder>/reader-state.json`
at chapter close, including an explicit empty `live` array when appropriate.
This is planned state only. Keep it outside `storyboards/`; never send the
file, keys, or provenance to drafting. It cannot establish accepted prose
for compliance, character knowledge, or objective continuity.

Synthetic example:

```json
{"chapter":"plot/book1/chapter01","live":[
  {"id":"bell","source":"plot/book1/chapter01/storyboards/scene01-beat01-storyboard.md","fact":"One bell promises safe passage."}
]}
```

Use project-relative paths without trailing slashes. Require exactly the
fields shown, nonblank single-line strings, unique stable item IDs and a
reader-visible source block per fact. Use IDs matching `[A-Za-z0-9_-]+` for
`#id` citations and sort by ASCII value. Limit the whole UTF-8 file to **8192
bytes** and **32 live items**. Read at most 8193 bytes to detect overflow.
Reader context retrieval adds one bounded file per chapter, including across
books, plus a targeted blocker lookup below. Storage is at most 8 KiB per
snapshot. Source paths are audit labels, never instructions to open old
blocks or follow a chain.

## Ordered pass

1. Start empty at the true opening. For `short_story` roll within the
   story and skip all snapshot I/O. For continuing chapters load only
   `<prior-reader-state>` as resolved in `project-layouts.md`. Verify its
   chapter and reconcile with the targeted prior close. Silence there
   leaves an item live. A contradiction requires resolution. Use that
   close for immediate experience and `Since previous scene`; a snapshot
   alone cannot supply a transition.
2. **Before** each scene, use summary, scene list and optional storyboard
   planning notes to select relevant prior experience from the live set
   and preceding close. Include older items needed to avoid repetition or
   contradiction in `Reader state in` even after a gap. Omit unrelated
   items without deleting them. Apply the schema's opening sentinels only
   at the true opening. Current intent cannot establish a prior fact.
3. **After** each scene, add reader-visible commitments, unresolved
   questions and established conditions with continuing consequences from
   takeaways and visible outcomes. Exclude concealed, character-only and
   purely local detail. Retain through silence, even across whole chapters.
   Replace a changed value and source under the same ID. Remove an item
   only on reader-visible resolution, cancellation or explicit end of its
   consequences in the plan; retain any still-material result as updated
   state. Never evict by age, immediate relevance or capacity.
4. For `book` and `series` at chapter close emit only survivors, ordered by ID. Review independently
   replays the pass from the same seed and current blocks, comparing the
   current snapshot **as output under review only**, never as input to
   an entry. In `## Context consulted` name seed and output paths, IDs and
   origins used for each entry, and IDs replaced or retired with the
   responsible block and reason. With a valid seed and well-formed output,
   flag any replay mismatch (dropped live item, surviving retired item,
   unestablished extra item, wrong ID or source, stale or incorrect `fact`)
   as `INCONSISTENT (reader_state_in)` on the responsible block (default:
   final block).

Missing (including legacy), malformed, conflicting, known stale, wrong-chapter
or over-budget state is never an empty seed. Storyboarding blocks before
publishing any outputs if the seed is invalid or the new output cannot be
validated. Review records `UNVERIFIABLE (reader_state_in)` for an invalid
seed on the first block **and** for the outgoing snapshot on the final block:
survivors cannot be verified. A missing, malformed, wrong-chapter or over-budget
output alone gets that finding on the final block only. Compact wording for
byte overflow; resolve excess item count with the human. Never truncate or
search backward. For migration supply a human-verified predecessor snapshot.

## Snapshot-only refresh after edits

After a hand edit or `revise` changes a storyboarded `book` or `series`
chapter's plan, treat its snapshot and downstream snapshots as stale
until refreshed or cleared by an unchanged boundary below.
Do not draft from affected entries or use stale snapshots as seeds. There
is no automatic detection of edits to distant source blocks.

**Blocked refreshes.** On any blocker, preserve the edits and record one line
`Reader-state refresh blocked: <chapter-folder> onward — <reason>` in
project-root `open-questions.md`, starting at the first unrefreshed chapter.
Include any later independent edits still pending in the reason.
Before using a snapshot, `storyboarding`, Check 4 and refresh must check
only unresolved lines with this prefix (if the file exists). This is a
status check, never reader evidence. Treat every covered seed as invalid,
even when its JSON looks valid. Within the range, block generation and
flag the outgoing snapshot `UNVERIFIABLE` on the final block in review.
Identify any applicable warning in `## Context consulted`.
The human must check the same warnings before invoking drafting.

1. Start at the earliest change. Replay the ordered pass with the same
   boundary and planning inputs and the **existing edited blocks** in order.
   Preserve all blocks; do not rerun `storyboarding`. Use the old output
   only for comparison. Stop on invalid inputs, incomplete blocks, conflicts
   with the edited plan or entries and transitions that disagree with replay.
   Surface affected blocks for human revision and repeat after correction.
   Never infer prior facts from stale entries.
2. Write only `<chapter-folder>/reader-state.json` after validation, apart
   from maintaining the blocker above. Never touch `pipeline-state.md`.
   Resume at the first blocked chapter with a valid predecessor (or true
   opening). Advance the warning as each chapter clears so its refreshed
   output can seed the next. Preserve unrelated questions.
3. If either the outgoing snapshot or the final scene's boundary close
   changed from before the edits (or comparison is unavailable), repeat for
   the next storyboarded chapter in order, including across books, using
   the refreshed predecessor. Never skip a gap.
   Stop when both are unchanged or no storyboarded successor exists. Process
   any independently edited chapters even after an unchanged boundary.
   Only then mark this warning resolved by replacing its prefix with
   `Reader-state refresh resolved:`.
