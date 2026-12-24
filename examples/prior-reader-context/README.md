# Prior-reader establishment evidence fixtures

> **ILLUSTRATIVE EXAMPLES — NOT REAL PROJECT CANON OR STATE.**
> Wayfinder, Eda, Hale, and all events here are invented workflow examples.

FOS-41 supplies isolated drafters with scene-entry context. FOS-84 protects the
reader's first actual establishment when the earlier draft did not enact that
plan. These are expected-output specimens for `compliance_report`, plus a
reproducible reviewer walk-through; they are not a semantic classification engine
or a transcript of independent model evaluations.

## Inputs and expected results

The six `plot/drafts/attemptNN/` variants share the original two Wayfinder
storyboards and scene list. Each attempt is an **independent test selection**:
select that attempt explicitly, not the numerically highest sibling. Resolve its
manifest before reviewing. `cases/` contains four compact independent input
sets, each with only its own short storyboard excerpts and drafts. It does not
inherit the Wayfinder storyboards. Each case/attempt has a README describing its
exact inputs and expected behavior.

Counts below are Must-Contain / relational / redundant / unverified diagnostic.
The redundant count is a subset of relational; the diagnostic creates no unit.

| Case | Expected semantic result | Counts | Units | Validator exit |
| --- | --- | --- | --- | --- |
| [attempt01](plot/drafts/attempt01/README.md) | Earlier prose establishes every repeated sailing claim; one item-specific REDUNDANT | 0 / 1 / 1 / 0 | 1 | 0 |
| [attempt02](plot/drafts/attempt02/README.md) | Earlier Must Preserve omitted; reuse Check 1 MISSING, retain later introduction; bare FIX escalates placement conflict | 1 / 0 / 0 / 0 | 1 | 0 |
| [attempt03](plot/drafts/attempt03/README.md) | Ship/course/wind repeated; swell first appears later: DEGRADED plus narrowly scoped REDUNDANT; retain swell | 1 / 1 / 1 / 0 | 2 | 4 |
| [attempt04](plot/drafts/attempt04/README.md) | Wind/sensation hint establishes none of the specific sailing claims; DEGRADED, later scene retained | 1 / 0 / 0 / 0 | 1 | 4 |
| [attempt05](plot/drafts/attempt05/README.md) | Active v02 omits establishment; reject old v01, another attempt and nonexistent scene pointers | 1 / 0 / 0 / 0 | 1 | 4 |
| [attempt06](plot/drafts/attempt06/README.md) | Both statements occur inside scene02; same-scene witness cannot prove prior-scene knowledge | 1 / 0 / 0 / 0 | 1 | 4 |
| [takeaway-only](cases/takeaway-only/README.md) | Signal meaning planned only as takeaway; first explained later: both blocks CLEAN, diagnostic only | 0 / 0 / 0 / 1 | 0 | 0 |
| [pre-chapter](cases/pre-chapter/README.md) | Scene01 key and scene02 bell lack reader proof despite state records; two missing-context units. Scene03 key has current-scene01 proof: REDUNDANT | 0 / 3 / 1 / 0 | 3 | 0 |
| [exceptions](cases/exceptions/README.md) | Natural use, changed condition, contrast, correction and justified reminder all CLEAN | 0 / 0 / 0 / 0 | 0 | 0 |
| [storyboard-defect, attempt01](cases/storyboard-defect/README.md) | Earlier evidence exists; Beat demands pointless repetition: REDUNDANT routes to storyboard | 0 / 1 / 1 / 0 | 1 | 4 |
| [storyboard-defect, attempt02](cases/storyboard-defect/plot/drafts/attempt02/README.md) | Same Beat, absent earlier enactment: MISSING only, no storyboard REDUNDANT | 1 / 0 / 0 / 0 | 1 | 4 |

Exit 4 is expected for fresh reports with blank human decisions. Exit 0 means
there are no units or the **illustrative** human decisions are filled, not that a
model may fill them. No specimen has an invalid unit or a stale report stamp.
The original `storyboard-review.md` remains the separate pre-draft planning
example; it cannot prove enacted reader knowledge.

## Reproduce the reviewer walk-through

1. Read Check 4 of `agents/steps/compliance-report.md` and the selected case's
   README. Resolve its manifest and read only the named inputs, including the
   whole current draft. Initially hide the expected `reviewer-actions.md`.
2. Identify exact candidate propositions and test current dramatic purpose
   first. For each remaining item, record the smallest reader-sufficient quote
   and its strictly earlier **scene** in that exact draft, or why proof fails.
   Plans, hints, another attempt/version, same-scene witnesses, and objective
   state alone do not satisfy this gate.
3. Run the local checks as well. Assign an earlier Must Preserve omission to
   Check 1 once, with a later-establishment cross-reference. Takeaway-only
   omissions get the separate diagnostic, without a pending review unit.
4. Compare the resulting item set, owning block, evidence, defect routing,
   counts and retained information to the checked-in report and table above.
   Rejected evidence must not become an instruction to delete the later text.
5. For attempt02, follow `compliance-fix.md` with its illustrative bare FIX:
   compare the no-prose-change escalation to `expected-fix-log.md`. For the
   pre-chapter case, verify that a missing-context FIX still routes upstream.

### Recorded implementation walk-through — 2026-11-13

The implementation self-review followed the above gates across all eleven
reports and matched the expected finding sets. Specific observations:

- The original first sentence establishes ship/type, eastward course and the
  northwest wind on the starboard quarter; its second sentence establishes the
  long following swell. In the mixed variant only the first survives, so the
  later swell cannot be included in the redundancy unit.
- A wind worrying a sleeve and something shifting underfoot establish neither
  northwest direction nor long following swell. The hint-only result is
  DEGRADED, not evidence for deletion.
- Eda's unease in the original fixture is also specified by Character state
  out. It is therefore **not** a clean takeaway-only test. The independent
  tide-bell fixture uses signal meaning absent from both Must Preserve and
  Character state out, so its zero-unit result is intentional.
- The obsolete-draft specimen's active v02 has no earlier establishment. The
  same-scene specimen has the words, but only after scene02 begins. Neither
  permits a prior-scene redundancy finding.
- Pre-chapter fact/knowledge records do not attest the reader's explanation.
  Current scene01 nevertheless supplies a valid witness for scene03. Scene02
  naturally using the key and silence about Eda's role add no findings.
- The fix guard is needed because a local, untagged Check 1 unit normally
  reaches prose repair. The old generic “do not introduce a violation” rule
  did not explicitly identify or route this two-scene placement conflict.

This is a documented semantic **self-review**, not independent model validation.
Independent review should repeat the walk-through and challenge any judgment
with a concrete passage and proposition.

## Cross-chapter planning regression

Use the [synthetic two-chapter plans and blocks](cases/boundary/plot/book1)
with [the shared rules](../../agents/reader-state.md).
Chapter 1 scene 1 establishes both the bell promise and a locked gate. Scene 2
concerns only the gate and ends with it open. Its entry and close omit the
bell. Chapter 2 opens with a traveler relying on the signal at a different
crossing. The first block must include:

```markdown
## Reader state in
One bell promises safe passage.

## Since previous scene
Changed: location shifts from the gate to the crossing.
```

Check 4 should accept the promise, cite the seed and `bell` origin, flag
its omission as `INCOMPLETE`, and flag the new two-bell rule as `PREMATURE`
if imported before that scene changes the rule. The changed rule replaces
the original until the crossing service ends in scene 2. Expect an empty
outgoing array then, because the plan also ends the closure's consequences:
Kit's road home does not cross again. If a later scene needed the closure,
`bell` would stay live with that value and scene 2 as its source. A missing
seed blocks production and makes the entry
`UNVERIFIABLE` in review, along with the outgoing snapshot on the final block.

**Hand-edit regression:** Change chapter 1 scene 1's notice and takeaway
to three bells, leaving the silent close and saved snapshot alone. Chapter 1
Check 4 should report `INCONSISTENT (reader_state_in)` on block 001:
`reader-state.json#bell` still says one bell. Refresh only the snapshot from
the edited blocks. The changed seed now contradicts chapter 2's entry.
Preserve both chapters' blocks and surface the entry and crossing beat for
human correction to three tolls. Record this line in root `open-questions.md`:

```text
Reader-state refresh blocked: plot/book1/chapter02 onward — stale crossing entry
```

A fresh session must reject chapter 2's apparently valid empty snapshot as
a seed. After correction replay again: the two-bell replacement and retirement
still leave an empty output and unchanged close. Resolve the warning here
because there is no chapter 3. A previously blocked chapter has no trusted
comparison, so an existing chapter 3 would require replay.

**Rerun regression:** Start again with both chapters storyboarded. Rerun
chapter 1 with the three-bell change, publishing both blocks and snapshot.
Expect the same chapter 2 warning above despite chapter 1's unchanged close.
In a variant where chapter 2 never mentions the signal, its saved one-bell
snapshot still passes schema validation. Refresh it to three bells before
chapter 3 can use it. A change to the close alone also requires replay
(check `Since previous scene`). Only a replayed, otherwise untouched
successor with a trusted unchanged boundary can stop propagation early.

**Blocked recovery:** Alternatively rerun `scene_generation` for the original
chapter 2 and add `scene03`. The missing blocks stop replay at chapter 2.
For either this or the stale crossing entry above, try `storyboarding`:
refuse chapter 3 and preserve chapter 2's hand edits unless the author
explicitly approves replacing them. With approval and a valid chapter 1
seed, regenerate chapter 2. Interrupt just after publication: the pending
warning must still protect chapter 3. Resume with the old boundary unknown,
advance the warning and replay any storyboarded successor before clearing it.

**False stop:** In a three-chapter variant, chapter 2 ends at the gate with
an empty snapshot. Chapter 3 opens with a gate-to-harbor transition. Edit
the close to the bridge, block on a plan conflict, then correct the plan
and authorize regeneration. The saved and regenerated closes both say
bridge and both snapshots are empty. Reject that comparison: chapter 3
still assumes the gate. Replay must stop there with the warning active.
Repeat without logging the hand edit or leaving a warning. Both an approved
rerun and a `revise` that leaves the bridge in place must still reach
chapter 3 and flag its stale transition. If chapter 3 was already covered
on entry, even a matching replay there cannot clear an existing chapter 4.

**Warning handoff:** On either a clean rerun or blocked recovery, interrupt
after publishing chapter 2 but before advancing the warning. Chapter 2
remains covered and cannot seed chapter 3. A failed warning update must
leave it covered. After successful recovery, verify coverage starts at
chapter 3 and the chapter 2 seed validates before replaying chapter 3.

Compare the [expected full report](cases/boundary/plot/book1/chapter02/storyboards/storyboard-review.md)
against all four checks. No `reveals.md` exists. Acting on the ordinary
public signal needs Check 4 context; it does not disclose a secret. Changing
the first beat to `reveal` with no setup must instead yield `UNSETUP` under
Check 2 even with a valid seed. A stale replacement at scene02 is
`INCONSISTENT`, as is retaining the retired signal in chapter02's output.

**Unestablished ordinary knowledge:** Remove the notice and bell rule from
chapter 1, save an empty live array and omit the bell from chapter 2's entry.
Keep the one-toll crossing and “Kit trusted the familiar signal.” Expect
`INCOMPLETE (reader_state_in)` on the crossing beat without an ID, even
with no entry claim to contradict. Repeat as the true opening with valid
sentinels: same finding. Establish the public rule visibly in an earlier
beat of that scene and the dependency passes. A missing seed instead
requires `UNVERIFIABLE`; the reveal control above remains Check 2's job.

### Recorded boundary walk-through — 2026-12-24

The change author traced the rules by hand through the checked-in plans and
blocks, then through the edits described below. No workflow step was
dispatched, and the expected results were known in advance. This is a
semantic **self-review**, not independent validation.

Baseline, following the ordered pass:

| Scene | Live before | Entry selects | Change after the scene | Live after |
| --- | --- | --- | --- | --- |
| ch1 scene01 | nothing (true opening) | opening sentinels | bell rule and locked gate established | `bell` (one), gate |
| ch1 scene02 | `bell` (one), gate | gate; bell is unrelated and omitted | gate opened, no later consequence | `bell` (one) |
| ch2 scene01 | `bell` (one), from the seed | `bell`; Kit acts on it | notice changes to two bells | `bell` (two) |
| ch2 scene02 | `bell` (two) | `bell`; the beat removes that notice | service ends, Kit never crosses again | nothing |

Both closes match the saved snapshots. The two chapter 2 blocks pass all four
checks: the one-toll crossing relies on the seed, the two-bell rule is new in
its own beat, and the road home is on the page for the final takeaway.

| Variant | Deciding step | Result |
| --- | --- | --- |
| Closure still matters: Kit must cross back, a new ch2 scene03 never mentions the closure, and chapter 3 opens with an unexplained detour | Step 3 keeps a still-material result, so `bell` becomes “The crossing service has ended permanently.” from ch2 scene02 and stays live through scene03 | The saved empty array is `INCONSISTENT (reader_state_in)` on ch2 block 002. As a seed it leaves nothing to support the detour: `INCOMPLETE` in chapter 3. With `bell` saved and named in chapter 3's entry, both pass |
| Rule never established (edits above) | The ch1 close and valid empty seed say nothing about bells; the chapter summary is intent, not evidence | `INCOMPLETE (reader_state_in)` on the crossing beat, no ID. Block 002 stays clean because block 001 shows the two-bell rule |
| Three-bell hand edit | Replay of ch1 gives three bells; the ch2 entry still says one | Refresh saves ch1, moves the warning to ch2 and stops there. Both chapters' blocks are untouched. After the author corrects the entry and toll, ch2 again closes empty and the warning is resolved |
| Insert a chapter before a storyboarded one, then `revise` its scene list before it has blocks | It has a storyboarded successor, so the warning is saved before the edit | Replay stops at the inserted chapter for missing blocks. The warning covers it onward, so the human defers drafting the successor from the old plan. Storyboarding the inserted chapter needs a valid predecessor but no replacement approval, because it has no blocks |
| 32 live lamps in the seed, scene01 adds a 33rd | None is resolved, so the recheck still leaves 33 | Nothing is published; the human gets the list |

For the last variant, the author's choices replay as follows. Bricking up
stair 5 on the page retires `lamp05`: 32 items. Moving the new lamp to the next
chapter: 32. A beat in which stairs 5 and 6 visibly become one safe stair
updates `lamp05` and retires `lamp06`: 32. Dropping an unmentioned lamp, or
merging two without such a beat, fails: Check 4 replays 33 live items and
reports the mismatch as `INCONSISTENT (reader_state_in)`.

Scene03 matters in the first variant. Without it, scene02 is the preceding
close and states the closure itself, so chapter 3 gets the same result with
either file. An independent review corrected this row.

The first variant also exposed a gap in the earlier specimen: its plan ended the
service but never said that the closure stopped mattering, so step 3 did not
support the empty array. The scene list and final block now say so.

`check-boundary.py` checks workflow text, declarations, predecessor resolution,
the source → seed → entry relationship, replacement, retirement, report and
audit. It mutates copies in memory, including removing workflow bodies and
changing the predecessor to the current chapter. The test harness checks
both chapters for specimen integrity; the actual second-chapter pass must
never open the early block. The size test serializes the same survivor for
1,000 book IDs. These are static checks; semantic selection and the expected
findings above require the walk-through.

## Mechanical validation

From the repository root:

```sh
python3 examples/prior-reader-context/check-fixtures.py
python3 examples/prior-reader-context/check-boundary.py
sh scripts/check-pipeline-state.sh templates/pipeline-state.md agents/steps
git diff --check
```

The fixture checker invokes the **unchanged** shared review validator with each
report's own manifest. It also verifies expected counts, single refs, quoted
witness presence, exact draft path, canonical scene boundaries and scene order.
Both `Earlier:` proof and all six `First enacted later:` cross-references are
checked, with opposite strict scene-order requirements. Negative controls reject
wrong attempts/versions, same or earlier scenes on a later reference, nonexistent
scenes, and invented quotes.
It preserves the intentionally invalid `examples/review/reviewer-actions.md`
exit 3, checks the existing [relational-review](../relational-review/README.md)
report with its manifest, preserves the already-applied
`unreviewed-confirmation` report’s intentional stale state (and its v01
read-from result), and exercises stale-stamp/read-from controls in scratch copies. It validates specimen integrity, **not semantic sufficiency**.

For one report, the underlying command is:

```sh
sh scripts/validate-review-artifact.sh \
  examples/prior-reader-context/plot/drafts/attempt01/reviewer-actions.md \
  agents/review-grammars.yaml \
  examples/prior-reader-context/plot/drafts/attempt01/draft-manifest.md
```

## Review follow-up — 2026-11-13

The Check 1 templates now show the conditional later-establishment cross-reference,
and the report reconciles earlier omissions after reading the whole chapter.
The fix-step walk-through for attempt02 was repeated with that cross-reference
omitted: the named missing sailing claims still appear in scene02 of the same
draft, so the independent later-scene check reaches the same no-write escalation.
The pre-chapter README also records the dependent-fix boundary: changing scene01
requires regenerating the report before relying on it to delete scene03’s claim.
These are semantic walk-throughs; the mechanical checker does not execute an LLM
fix step or prove its behavior.
