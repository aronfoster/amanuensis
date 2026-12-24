# Orchestrator

The orchestrator is how a project runs Amanuensis pipeline steps, one step per invocation. It is not an agent. It is a workflow definition plus a dispatcher convention. Any LLM agent host (Claude Code, OpenCode, etc.) can run it.

## Components

The orchestrator has three pieces:

1. **Step workflow files** — one markdown file per step, defining what that step does, what files it reads, what files it writes, and whether it requires human review. These live under `amanuensis/agents/steps/`, with one file per step. The file path for a step is derived from its `step_id` by replacing underscores with dashes: `step_id: metaphor_identify` resolves to `amanuensis/agents/steps/metaphor-identify.md`.
2. **State file** — `pipeline-state.md` at the project root. The project's recipe (the recommended step order) and status record (which steps have completed at least once). Format defined below.
3. **Dispatcher** — a host-specific entry point (a Claude Code slash command, an OpenCode agent, or equivalent) that resolves the requested step — or the recommended next step — verifies its required preconditions resolve to existing files, and follows that step workflow's body in the same session. The step body records its own completion as its final action; the dispatcher then exits.

## Execution model

Correctness is governed by artifact preconditions, not by sequence position. The recipe order in `pipeline-state.md` is the recommended path, not the only legal one: any listed step whose required preconditions resolve to existing files may be invoked. The dispatcher validates invocation arguments and required-file existence as specified under Dispatcher behavior; judgment lives with the human and with the step bodies.

The terms this contract uses:

- **runnable** — every `required: true` precondition of the step resolves to at least one existing file.
- **blocked** — not runnable; at least one required precondition is missing. The dispatcher reports what's missing and stops without loading the step body.
- **stale** — a side artifact whose `Reviewed-draft:` stamp names a draft other than the current `<latest-draft>` (which resolves via the active head, so a stamp naming an abandoned draft is stale); the derived complement of `fresh`. Detected by the consuming step body at step start, not by the dispatcher (dispatcher-level staleness detection is a deliberate non-goal — the dispatcher stays thin by design).
- **fresh** — a side artifact whose `Reviewed-draft:` stamp equals the current `<latest-draft>` (the active head); the derived complement of `stale`.
- **superseded** — a draft carrying a `superseded_by:` stamp in the manifest, and any side artifact stamped against one.
- **active** — the draft named by the attempt manifest's `Active-head:` pointer — what `<latest-draft>` resolves to — and the side artifacts stamped against it.
- **active_head** — the manifest's top-of-file `Active-head: draft-vNN.md` pointer, the single source of "which draft is active"; full definition in `agents/project-layouts.md`.
- **lineage** — the `read_from` chain from a draft back to `draft-v01.md`; full definition in `agents/project-layouts.md`.
- **abandoned** — a draft that carries a `superseded_by` stamp and is not the active head, a derived predicate; full definition in `agents/project-layouts.md`.
- **review_pending** — a review-sensitive artifact with no review evidence (an unannotated report, or any review-required output the human has not confirmed); surfaced as a notice, blocking only on the unannotated-report path. Resolved by the human adding review evidence (annotations, a valid bulk header, a selected variant), **not** by an override: an override waives a *state* problem, whereas `review_pending` is an absence of editorial intent, so there would be nothing for the consuming step to apply.
- **reviewed** — a review-sensitive artifact carrying evidence (annotations, for the four reports), asserted by the human; **not** a stored positive stamp.
- **discarded** — the prior run's findings against a superseded draft, dropped when a report-emitting step overwrites its artifact on regeneration (because their prose anchors no longer apply). Names existing behavior, not new.
- **regenerated** — a report re-emitted against the current active head (the stale-blocker recovery path), overwriting the stale artifact with a fresh stamp. Names existing behavior, not new.
- **recommended next** — the first non-`[x]` step in the recipe list.
- **override** — a recorded, source-specific, human-visible decision to proceed against a `stale` artifact despite the staleness, delivered by this milestone; it names the specific artifact and the draft mismatch and is written into the consuming step's apply log. An override authorizes consuming an artifact despite a known *state* problem; it does **not** supply missing editorial intent, so it does not apply to `review_pending` (which is resolved by adding review evidence, see that term). Absent a recorded override, the step blocks to `open-questions.md` and the human resolves it there. Dispatcher-level override lifting is a deliberate non-goal — the dispatcher stays thin by design.

## Step workflow contract

Every step workflow file has frontmatter that declares the step's contract:

```yaml
---
step_id: metaphor_identify
review_required: true
inputs:
  - <chapter-folder>/drafts/<latest-attempt>/<latest-draft>
outputs:
  - <chapter-folder>/drafts/<latest-attempt>/metaphors.md
---
```

**`step_id`** is the canonical name of the step. Must match the corresponding entry in `pipeline-state.md` exactly. snake_case.

**`review_required`** indicates whether the human is expected to review the step's output before a consuming step runs. Nothing enforces this — on successful completion the step body records its own completion regardless. `review_required: true` is a signal to the human reading the state file that a later dispatcher invocation consuming this output will assume the artifact has been reviewed. If the human invokes the dispatcher without reviewing, the consuming step runs against unreviewed output and the consequences are the human's problem.

**`inputs`** lists the files the step reads. Path conventions use the placeholders defined in `agents/project-layouts.md` (including `<chapter-folder>`, `<prior-scene-storyboards>`, and `<latest-attempt>`), which the step body resolves based on project type and current state. The list is descriptive; nothing enforces it. Its purpose is documentation and review.

**`outputs`** lists the files the step writes. Same conventions as inputs.

**`preconditions`** is the machine-readable block the dispatcher parses before loading the step body. It is additive: `inputs`/`outputs` remain descriptive lists. One entry per input, all keys explicit (no defaults — the block exists to be machine-read, so explicitness beats brevity):

```yaml
preconditions:
  - path: <chapter-folder>/drafts/<latest-attempt>/reviewer-actions.md
    kind: side_artifact        # source | prose_draft | side_artifact
    required: true
    review_sensitive: true
```

- `kind: prose_draft` — a versioned draft resolved via `<latest-draft>`. `kind: side_artifact` — a report/annotation artifact produced by another step (carries or inherits a `Reviewed-draft:` stamp). `kind: source` — everything else the step reads (plans, scene lists, storyboards, canon, voice, config).
- `required: true` means the step cannot start safely without it. `required: false` marks conditional-use inputs (canonical example: `metaphor_fix` needs `voice.md` only when a `WORKSHOP` entry exists).
- `review_sensitive: true` marks inputs expected to carry human annotations/review before consumption.
- Existence semantics: a glob pattern resolves if at least one file matches; a `<latest-draft>` path must resolve to an existing draft in the selected attempt (the numeric latest attempt if none was named). Resolve the draft via that attempt's active head or the read-from override, with the legacy fallback defined in `agents/project-layouts.md`. All attempt-scoped preconditions use that same attempt, per Dispatcher behavior below.

The body of a step workflow file describes what the step does. Existing step workflows in `agents/steps/` (storyboarding, drafting, compliance-report, etc.) are the model. Step bodies should:

- read only the declared inputs
- write only to the declared outputs
- treat the file system as the only state
- produce no notes or logs about what was done — the artifacts themselves are the record
- if blocked, write to the project's `open-questions.md` and exit without recording completion in `pipeline-state.md`. A missing detail is not automatically a block: under Rule 1 (`agents/update-rules.md`) a drafter may invent the permitted case — a non-load-bearing, non-conflicting, register-appropriate detail — rather than halting. Only when the missing fact is load-bearing for reveal timing or character knowledge, or would conflict with existing canon, does the step record an open question and exit instead of inventing.

## State file format

`pipeline-state.md` lives at the project root. The canonical example of both the file format and the default step recipe is `templates/pipeline-state.md` — see that file for a full, working specimen.

The frontmatter carries `project_type` (read by step workflows that need to resolve folder layout) and `last_updated` (updated by the step body as part of its completion action). No other fields are required at MVP. `project_type` is set in `amanuensis-project.yaml` at the project root; the template lives at `templates/amanuensis-project.yaml`.

The body contains a `## Steps` section listing each step on its own line with a checkbox: `[x]` means the step has completed at least once, `[ ]` means it has not. There is no cursor and no stored pointer. A `[>]` marker encountered in a pre-M7 state file is a deprecated legacy marker and is read as `[ ]`. The recommended next step is the first non-`[x]` step in the list, resolved at invocation time.

The step list is the project's recipe. It may differ between project types, or be customized per project. The dispatcher does not assume a fixed sequence — it reads whatever list is in the file.

## Dispatcher behavior

The dispatcher runs in the same host session as the step body. It is not a supervisor that spawns a subagent and then records state on the subagent's behalf; it is a thin prompt that locates the right step workflow file and then becomes that step body for the rest of the session.

The core operation is `run_step <step_id>`, with optional `in <attemptNN>` and `from <draft-vNN>` arguments in either order (host command: `run-step <step_id> in attempt04 from draft-v01.md`). The attempt argument selects an existing attempt for this invocation only; without it `<latest-attempt>` remains the highest-numbered directory. It applies to **all** attempt-scoped inputs and outputs, not just the prose precondition. The read-from draft, when supplied, overrides `<latest-draft>` only within that selected attempt. Neither argument persists or changes another attempt. On invocation, the dispatcher:

1. Reads `pipeline-state.md`. Confirms the requested `step_id` appears in the recipe list.
2. Resolves the step workflow file path from `step_id` by replacing underscores with dashes: `amanuensis/agents/steps/<step-id-with-dashes>.md`. Example: `metaphor_identify` → `amanuensis/agents/steps/metaphor-identify.md`.
3. If an attempt was given: confirms the workflow declares an attempt-scoped input or output (an `inputs:` or `outputs:` frontmatter path containing `<latest-attempt>`, not a mention in the body), is not `drafting`, and the named `attemptNN` directory exists under this chapter's `drafts/`. If not, it stops. For `continuity_update` and `scene_knowledge_update`, also require that the selected attempt is the numerically highest existing attempt under this chapter's `drafts/`, computed independently of the override; reject an older attempt before loading the step body or writing any project file. These sole-writer steps update shared maintained state whose freshness remains tied to the numeric latest attempt. Explicit selection of that latest attempt remains valid. If a read-from draft was given (with or without an attempt argument): confirms a `prose_draft` precondition and that the named draft exists within the selected attempt (or the numeric latest attempt when no attempt was given).
4. Parses the step file's `preconditions:` frontmatter block and verifies that every `required: true` entry resolves to at least one existing file. If any is missing, the dispatcher names the missing file(s) and stops without loading the step body. Resolve every `<latest-attempt>` placeholder to the selected attempt when supplied; otherwise use the numeric default. Resolve `<latest-draft>` to the selected attempt's active head, with the read-from draft substituted for that invocation when supplied (per `agents/project-layouts.md`).
5. Loads the step workflow file. Treats its body as the agent's instructions for the remainder of the session. Passes the selected attempt and read-from draft, if any, to the step body as the path context for its inputs and outputs. The step body must preserve that selected attempt for all attempt-scoped paths rather than recompute the highest-numbered directory; shared maintained-state freshness still uses the numeric latest attempt as defined in `agents/project-layouts.md`.
6. Follows the step body in the same session. The step body reads `pipeline-state.md` frontmatter for `project_type` if it needs path resolution. Otherwise the step ignores the state file until its completion action.
7. Exits when the step body exits.

`next_recommended_step` accepts no attempt or read-from argument and uses the numeric latest attempt. It is a convenience layer over the same machinery: it resolves the first non-`[x]` step in the recipe list, reports which step it selected, and then proceeds identically to `run_step` for that step_id — same precondition checks, same failure modes, one step per invocation. It never accepts a read-from argument: it is the linear convenience layer and always advances from the active head.

Recording completion is the step body's responsibility, not the dispatcher's. On successful completion, the step body's final action is to edit `pipeline-state.md`: set its own step line to `[x]` — a no-op if the line is already `[x]`; reruns don't move anything — and update `last_updated` to the current ISO 8601 datetime with timezone offset. For a prose-advancing step, the final action also repoints the manifest's `Active-head` to the draft it just wrote and, on a branch — when the draft it read is not the current active head — stamps the displaced drafts `superseded_by`, per the lineage and supersession algorithm in `agents/project-layouts.md`. On a blocked exit — blocked, error, or otherwise incomplete — the step body touches `pipeline-state.md` not at all.

The dispatcher does not:

- run multiple steps per invocation
- enforce `review_required` (the human's responsibility)
- track per-step notes or logs
- record completion on the step body's behalf
- handle errors beyond surfacing them and exiting cleanly

The fresh-invocation guarantee is honored by the human invoking the dispatcher in a fresh host session, not by host-side context isolation. A single dispatcher invocation — `run-step` or `next-step` — corresponds to a single step body run.

A blocked step writes its question to the project-root `open-questions.md` and exits without recording completion. A later invocation of `run_step` for that step_id re-runs it. The human resolves the blocker by editing files (including `open-questions.md`) before invoking the dispatcher again.

### Failure modes

The dispatcher stops and asks the human, in plain text, when any of the following hold. It does not guess, does not invent state, does not touch `pipeline-state.md`, and does not attempt automatic recovery.

- `pipeline-state.md` is missing at the project root.
- `pipeline-state.md` is malformed: unparseable frontmatter, no step list, or a step list the dispatcher cannot read as a sequence of checkbox entries per the state file format above.
- The requested `step_id` does not appear in the recipe list. The dispatcher does not guess and does not run unlisted steps: the human either mistyped or needs to add the step line to the recipe first.
- The resolved step workflow file does not exist on disk at `amanuensis/agents/steps/<step-id-with-dashes>.md`.
- A `required: true` precondition does not resolve to any existing file. The dispatcher names the missing file(s) and stops without loading the step body.
- A named `attemptNN` is absent, or attempt selection was passed to `drafting` or a step with no attempt-scoped input/output. The dispatcher names the invalid selection and stops without loading the step body.
- `continuity_update` or `scene_knowledge_update` selects an attempt other than the numerically highest existing attempt in the source chapter. The dispatcher names both attempts, explains that shared maintained state requires the numeric latest attempt, and stops before loading the step body or writing any project file.
- A read-from draft does not resolve to an existing `draft-vNN.md` in the selected attempt (or numeric latest attempt by default). The dispatcher names the missing draft and stops without loading the step body.
- A read-from argument is passed to a step that declares no `prose_draft` precondition. This is a usage error — the step reads no draft, so the override is meaningless. The dispatcher names the problem and stops without loading the step body.
- The recipe is complete: `next_recommended_step` finds every step `[x]`. The dispatcher reports the recipe complete and stops.

In each case the dispatcher describes the problem to the human and exits. Recovery is the human's job: edit `pipeline-state.md`, restore the missing step file, produce the missing input (typically by running the step that emits it), or otherwise repair the state, then re-invoke the dispatcher.

## Re-running a step

To rerun any step — completed or not — invoke `run_step` with its step_id. Completed steps stay `[x]`: the completion action is a no-op on an already-checked line, and downstream checkboxes are never rewound. Checkbox state records history (completed at least once), not validity; artifact freshness stamps (`Reviewed-draft:`, per the invariant below) are what protect downstream consumers from consuming superseded output. Any existing output files from the rerun step are overwritten — except versioned drafts: a prose-advancing rerun writes `<next-draft>` (a new file) rather than overwriting.

Replacing existing storyboards requires explicit author approval for all project types (see `agents/steps/storyboarding.md`); for books and series, `storyboarding` and `scene_generation` reruns must also follow the blocked-chapter and refresh warning rules in `agents/reader-state.md`.

Before invoking `drafting` for a book or series, the human must check `open-questions.md` for unresolved reader-state refresh warnings and defer drafting any covered chapter. If the chapter or a later one already has storyboards, then after hand-editing its plans or storyboards the human must ask an agent to run the snapshot-only refresh in `agents/reader-state.md` for that chapter; it has no command of its own. The `run-step` and `next-step` prompts repeat both reminders. The dispatcher enforces neither.

A rerun is a branch exactly when the draft the step reads is not the current active head — that is, when a read-from draft (`run_step <step_id> from <draft-vNN>`) names an earlier draft. On a branch, the prose-advancing step's completion action repoints `Active-head` to the new draft and stamps the displaced drafts `superseded_by`, per the algorithm in `agents/project-layouts.md`. A rerun from the active head (or with no read-from argument) is a linear advance and supersedes nothing.

## Path resolution by project type

See `agents/project-layouts.md`.

How a step knows which chapter is "the current chapter" for book and series projects is an open question deferred to the book/series rollout phase. For short_story projects there is only one chapter and the question doesn't arise.

TODO: this doesn't feel ideal but I should see it in practice before proposing a new solution

## Artifact state

Amanuensis models the state of a prose-derived side artifact — a report or annotation one step emits and another consumes — with three properties, none of them stored fields: freshness (derived), review (a surfaced signal), and override (a recorded human decision). The report→fix freshness invariant below is the canonical worked instance of this general contract.

**Freshness is a derived predicate.** A prose-derived side artifact carries a top-of-file `Reviewed-draft: draft-vNN.md` stamp; it is `fresh` iff that stamp equals the current `<latest-draft>` (the manifest's active head, per `agents/project-layouts.md`), and `stale` otherwise. This is computed by the consuming step at step start, over two facts already on disk (the stamp and the manifest's `Active-head:`); it is never stored as a field and no step ever walks other artifacts to maintain it. The rationale: a derived predicate keeps an update O(1) in artifacts instead of forcing an O(artifacts)-per-update sweep, and removes the drift class entirely.

**Review is surfaced, not enforced.** The expectation is declared by `review_sensitive` (a frontmatter precondition key) and `review_gate` (a manifest field); evidence, where it exists, is the human's annotation on the four reports; a consuming step surfaces a non-blocking notice for a review-sensitive input and hard-blocks only via the pre-existing unannotated-report path. No positive "reviewed" field is added. For a family migrated to the structured review contract, the annotation that constitutes review evidence takes the form defined in `agents/review-grammars.yaml`: filled `- Decision:` fields on the artifact's review units.

**Override.** A human may authorize consuming a `stale` artifact — one whose editorial content is intact but stamped against an older draft — by recording an override; the override names the specific artifact and the draft mismatch and is written into the consuming step's apply log (the same place fix steps already record `Applied:` blocks). An override authorizes consuming despite a known *state* problem; it does not supply missing editorial intent, so it does **not** apply to a `review_pending` artifact — an unannotated report (or unselected variant set) has nothing to apply, and is resolved by adding review evidence, not by override. Overriding staleness waives the freshness block, not the requirement that each edit still land on a real anchor in `<latest-draft>`: an annotation whose anchor cannot be located is handled as it would be without the override, never guessed. No stale apply happens silently; absent a recorded override, the step blocks as today.

### Report→fix freshness invariant

The report→fix freshness invariant is the canonical worked instance of the general freshness contract above.

(Formerly the report→fix adjacency invariant.)

A fix/apply step may consume its paired report only when that report was produced against the current `<latest-draft>`, human override excepted. Each prose-advancing fix/apply step verifies this at step start by comparing the paired side artifact's `Reviewed-draft:` stamp against the current `<latest-draft>`. On mismatch the fix/apply step appends a stale-report blocker to the project-root `open-questions.md` and exits without recording completion in `pipeline-state.md`.

`<latest-draft>` now resolves via the manifest's active head (`agents/project-layouts.md`), so a report stamped against an abandoned draft fails the filename comparison and is correctly detected as stale; the invariant's mechanics are otherwise unchanged. A stale artifact's lineage is identifiable from its `Reviewed-draft:` filename plus the manifest's `read_from` chain.

The pairs governed by this invariant in the current pipeline:

- `compliance_report` → `compliance_fix`, stamped in `reviewer-actions.md`.
- `prose_pass` → `prose_fix`, stamped in `prose-pass.md`.
- `metaphor_identify` / `metaphor_fix` → `metaphor_apply`, stamped in `metaphors.md`.
- `anti_ai_report` → `anti_ai_fix`, stamped in `anti-ai.md`.

The stamp is written by the report-emitting step the first time it creates its side artifact (`compliance_report`, `prose_pass`, `metaphor_identify`, `anti_ai_report`). On a rerun against an unchanged `<latest-draft>` the stamp is preserved and the step continues normally. On a rerun against a different `<latest-draft>` — the recovery path for a stale-report blocker — the report-emitting step **overwrites** its side artifact and writes a fresh top-of-file stamp matching the new `<latest-draft>`; the previous run's findings against the superseded draft are discarded, because their prose anchors no longer apply. `metaphor_fix` is not a report-emitting step: it preserves whatever stamp it inherits from `metaphor_identify` and never refreshes it. The paired fix/apply step reads the top-of-file stamp at step start.

`prose_pass` records a `Reviewed-draft:` stamp in `prose-pass.md`, and `prose_fix` is its paired prose-advancing consumer, so the stamp is load-bearing (`prose_fix` checks it at step start to detect stale annotations). `line_pass` is a prose-advancing step with no upstream report, so the invariant does not apply to it.

The stale-report exit is a human decision point, not an automatic recovery. The fix/apply step appends a blocker to `open-questions.md` recording the stamped draft, the current `<latest-draft>`, and which step produced the newer draft. The human then decides between rerunning the report-emitting step (which overwrites the side artifact as described above), rolling the draft back to the stamped version, or accepting a stale apply with an explicit override. The fix/apply step does not silently apply old annotations to a newer draft.

## What the orchestrator does not do

- It validates the state file, recipe membership, workflow-file existence, invocation arguments, and required-file existence per **Dispatcher behavior** and **Failure modes** above. Every `required: true` precondition resolves using the selected attempt (numeric latest if none was named). An attempt argument must name an existing `attemptNN` under the source chapter's `drafts/`; it is invalid for `drafting` or a step without an attempt-scoped frontmatter input/output. `continuity_update` and `scene_knowledge_update` accept only the numeric latest attempt. A read-from draft must exist in that same resolved attempt, and the step must declare a `prose_draft` precondition.
- It does not validate that human review has occurred.
- It does not detect staleness at the dispatcher level, and the dispatcher records no overrides. Upstream changes that should invalidate downstream artifacts are detected by the consuming step bodies via `Reviewed-draft:` stamps; override definition and recording in the step bodies and their apply logs is delivered by this milestone, while lifting machine-checkable staleness detection and override handling into the dispatcher is a deliberate non-goal: the dispatcher stays thin by design and enforcement lives in the step bodies (ROADMAP M9.6). It would be taken up only as part of a broader dispatcher-enforcement milestone (with M16's deferred scope/precedence lift), never on its own.
- It does not enforce the recipe as the only order — the recipe is the recommended path, and any listed step whose required preconditions exist may be invoked.
- It does not coordinate concurrent work across multiple chapters or works.
- It does not produce reports or summaries of what it did.

These are intentional omissions. The orchestrator is mechanical. Judgment lives with the human and with the step bodies.
