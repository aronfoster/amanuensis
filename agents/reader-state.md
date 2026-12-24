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
   responsible block and reason. Match new items by source and fact; compare
   IDs only for items inherited from the seed, including updated values.
   With a valid seed and well-formed output outside a blocked range,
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
output alone gets that finding on the final block only, as does a blocked
output with a valid seed. Never truncate or search backward. For migration
supply a human-verified predecessor snapshot.

**Over the limits.** Both limits are fixed. For byte overflow compact
wording. If more than 32 items remain live at chapter close, recheck each
against step 3. If the count still exceeds 32, stop and list the live items
for the human, who chooses the plan change:

- visibly resolve or end a thread;
- establish a new thread in a later chapter; or
- add a reader-visible beat establishing one condition that preserves every
  live consequence of several items. At that block, update the first
  inherited ID in ASCII order (any one ID if none is inherited) and retire
  the others.

Then rerun or replay under the usual approval and refresh rules. Never merge
or drop items just to fit: without a plan change, replay restores them.

## Snapshot-only refresh after edits

For a `book` or `series` chapter with storyboards or storyboarded successors,
start at step 1 after a plan edit (by hand or `revise`) or `scene_generation`
rerun. After `storyboarding` publishes a validated replacement,
start at step 3. Treat affected snapshots as stale until refreshed or
cleared by an unchanged boundary below.
Do not draft from affected entries or use stale snapshots as seeds. There
is no automatic detection of edits to distant source blocks.

**Comparison.** Always replay the first storyboarded successor of each
directly edited or rerun chapter, even without a warning and even
if both files appear unchanged: they may already contain unrecorded edits.
Only a successor replayed in this pass and not itself directly edited
may stop propagation on equality. Use only a trustworthy pre-change snapshot and final close
that the successor was last checked against. For any chapter already covered
by a warning when this pass began, comparison is unavailable throughout
the pass, including on re-edit, replay, regeneration or restart after
interruption. Matching on-disk files cannot establish an unchanged boundary.
A warning newly created in this uninterrupted pass does not by itself
invalidate an untouched baseline. Compare one chapter at a time.

**Blocked refreshes.** Before publishing a change or rerun in a storyboarded chapter
or one with storyboarded successors, create or retain the warning below
at the earliest affected chapter (reason: refresh pending). If it cannot
be saved, do not publish. On any blocker, preserve the edits and keep one line
`Reader-state refresh blocked: <chapter-folder> onward — <reason>` in
project-root `open-questions.md`, starting at the first unrefreshed chapter.
Include any later independent edits still pending in the reason. If moving
the start earlier, retain the former start as independently pending.
Before using a snapshot, `storyboarding`, Check 4 and refresh must check
only unresolved lines with this prefix (if the file exists). This is a
status check, never reader evidence. Treat every covered seed as invalid,
even when its JSON looks valid. Within the range, block storyboarding and
flag the outgoing snapshot `UNVERIFIABLE` on the final block in review.
Identify any applicable warning in `## Context consulted`.
The human must check the same warnings before invoking drafting.

**First-blocked-chapter exception.** Default to correcting and replaying
existing blocks. Only at the first blocked chapter may `storyboarding`
run, and only with a valid predecessor outside the blocked range or the
true opening. If the chapter already has any blocks, replacing them also
requires explicit author approval, including any hand edits; a rerun request
alone is insufficient. With no blocks, no replacement approval is needed.
Keep the warning through validation and publication. Never regenerate later
chapters in the range. If interrupted, resume at the earliest uncertain
chapter; without the pre-change boundary treat comparison as unavailable,
even if the current files match replay.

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
   opening). Preserve unrelated questions and independently pending changes.
3. **After every validated publication**, including `storyboarding` reruns
   and authorized regeneration, use the comparison rule above to decide
   whether to continue. For a directly changed or rerun chapter, comparison
   is unavailable. If either the outgoing snapshot or the final scene's boundary close
   changed from before the edits (or comparison is unavailable), repeat for
   the next storyboarded chapter in order, including across books, using
   the refreshed predecessor. Never skip a gap.
   Stop when both are unchanged under the comparison rule or no storyboarded successor exists. Process
   any independently pending chapters even after an unchanged boundary.

   If continuing, move the warning to the next affected chapter before
   replaying it. Keep the old warning until the update succeeds.
   Verify the predecessor is valid and outside every blocked range before
   using it. If the update or check fails, stop and retain warning coverage
   from the earliest uncertain chapter. On replay failure leave the warning
   at the first unrefreshed chapter and stop.

   On success, confirm no work remains. Only then mark this warning resolved
   by replacing its prefix with
   `Reader-state refresh resolved:`.
