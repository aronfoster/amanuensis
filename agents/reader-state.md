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
reader-visible source block per fact. Limit the whole UTF-8 file to **8192
bytes** and **32 live items**. Read at most 8193 bytes to detect overflow.
The additional retrieval per chapter is one file with a fixed ceiling,
including across books; storage is at most 8 KiB per chapter. Source paths
are audit labels, never instructions to open old blocks or follow a chain.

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
   responsible block and reason. Flag a dropped live item, surviving
   retired item or wrong source as `INCONSISTENT (reader_state_in)` on
   the responsible block (default: final block).

Missing (including legacy), malformed, conflicting, known stale, wrong-chapter
or over-budget state is never an empty seed. Storyboarding blocks before
publishing any outputs; review records `UNVERIFIABLE (reader_state_in)` on
the affected first block (final block for output defects). Compact wording
or resolve scope with the human; never truncate or search backward. For
migration supply a human-verified predecessor snapshot. After an upstream
plan edit, invalidate affected snapshots and rerun in order until the
outgoing state and boundary close agree with the previous version. There
is no automatic detection of edits to distant source blocks.
