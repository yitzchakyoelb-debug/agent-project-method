# Standing rituals

## Grill (design-tree interview)
When: a plan with many open choices, before building; or when the owner keeps finding gaps.
1. Write the design tree: root goal -> decisions -> sub-decisions. The frontier = undecided nodes whose parents
   are decided.
2. Each round asks only frontier questions, each with a **recommended answer and its reason**, so the owner can
   reply "ok" to most.
3. Record answers in a decision ledger: id, decision, how to verify it in live config.
4. The next round expands the new frontier. Stop when every leaf is decided or deferred with an explicit default.
5. From then on the ledger is diffed against live config every run; unapplied decisions are reported "NOT DONE".

## Debloat
When: weekly; or when a run finds duplicated code families, copies of trees, unread reports, or prompt headers
that grew.
1. Inventory: tools, copies/trees, output files and their readers, prompt headers and their size.
2. For each: keep / merge / delete, keeping behaviour exactly (same outputs on a recorded input).
3. Back up first (archive), change, rerun the recorded input, measure the saving (lines, bytes, tokens per run).
4. Log what was removed and where the backup is. Never remove a guard you did not write or do not understand.

## Mistake book
One entry per **pattern** (not per incident), grouped by category, ranked by cost:
occurrences (date, who, evidence) · cost · root cause · avoid / focus instead · systemic fix · status.
- A new incident of a known pattern = "REPEAT: <pattern>, Nth time, last fix did not hold" at the top of the run
  log, and the next fix must be stronger (rule -> code; code in one place -> code at the generator).
- Nobody is exempt: owner, manager and the improvement agent's own rules get entries too.
- Avoid lines are phrased as the action to take instead, not just the thing to avoid.

## Big picture (daily)
Rank structural waste across 24 h of runs by replay cost (output tokens x tool calls left in the run): boot reads,
whole-file reads, mechanical LLM work, duplicated code, unread outputs, decisions waiting on a human that could be
a default, model/effort mismatches. Keep the ranking and mark prior items fixed/open with new numbers.

## Lessons
- 2026-12-05 A publication gate's denylist must live outside the published tree (git-ignored) and the gate must fail closed without it: a published denylist leaks the very words it hides.
- 2026-12-05 If a launch request can carry its own instructions, let the runner materialize the missing instruction file from it rather than wait on a "file missing" state that only a human notices.
- 2026-12-05 An independent auditor from another model provider, given read-only access and no shared context, finds false-success loopholes the manager and the improvement agent miss; run it daily and verify its top findings before fixing.
- 2026-12-06 External review is a standing ritual: a model from another provider, read-only and with no shared context, audits results (false success, mis-blamed failures, silent stalls) and process structure (ownership, work unit, definition of done, concurrency, churn loops) daily and on triggers (flat output while activity continues, a stall repeating 3x, after a big process change). Verify its top findings before acting; every verified finding gets a decision and a live change.
- 2026-12-06 Re-measure yesterday's waste ranking with the same parse each day and mark items fixed with the new number, so the ranking shows current waste.
- 2026-12-06 Before quoting any duration, ask whether it can be shortened (parallelism, smaller scope, skipping a wait, reusing evidence) and apply that first; quote the shortened estimate.
- 2026-12-06 A request queue that marks a file handled by its last status line must not accept in-place edits: an appended fix under a terminal status is silently ignored, so terminal requests should be moved out of the queue and resubmission must create a new file.
- 2026-12-06 Report a launch only after checking that the process exists and wrote its first log line; a launch claim based on intent alone hides failures like a missing binary.
- 2026-12-06 A request lifecycle needs an explicit closing state for 'investigated, no change needed'; if only a change record can close it, valid no-op outcomes wait forever and look like stalls.
- 2026-12-07 Re-measure a revert recommendation at the next check before it is acted on; a slow lane can meet the goal an hour after the first after-check said not better.
- 2026-12-07 Before relying on an external review, run one trivial read through the same sandbox; a reviewer that cannot open its sandbox returns a polite empty report that looks like a completed review.
