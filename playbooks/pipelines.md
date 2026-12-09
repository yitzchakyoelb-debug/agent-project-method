# Pipelines

- **Counted stage first.** Schedule the stage whose output is counted before stages that only prepare. A pipeline
  that spends its lab time on preparation shows activity and no units.
- **Every stage writes one row per attempt** (unit, stage, verdict, reason, tool version). Pass share per stage is
  the health number; a falling share three runs in a row is an alert.
- **Verdict classes**: PASS, FAIL <stage>, SKIP-<infra> (lab not available: never a model wake), BLOCKED <reason>
  (capability missing: backlog, not a model), ERROR (tool bug: the tool builder, not the worker).
- **Auto-retry keyed to tool versions.** Store each verdict with the hash of the tools that produced it. When a tool
  changes, its failed verdicts become eligible for retry automatically; nobody files "please re-run".
- **Baseline carry-over**: a unit whose inputs and tool hash did not change keeps its verdict.
- **A consumer for every output** (row in the supervision table). Classifier lists without a reader repeated the
  failure they classified six times in one day.
- **Rule changes reach generators.** When a rule changes, grep everything that generates work text (queue fillers,
  wake prompts, briefs) for the old form in the same change; twice a rule changed and the generator kept issuing
  the old instruction for a day.
- **Re-issue guards** are keyed to the stable subject (unit, module), never to a generated id: new ids defeat the
  guard (seen twice).
- **Ordering is not success.** "Run B after A" must launch B when A ends, whatever A's exit code; one alert line if
  A failed. A success gate silently dropped three dependent runs.
- Long-running pipeline processes import shared libraries that tool builders edit all day: start-time vs mtime
  check + automatic restart request.
- The lab is disposable: hypervisor snapshot revert by a host script, never restore logic inside the system under
  test.

## Lessons
- 2026-12-05 An ordering dependency ("run B after A") must not become a success gate: launch B when A ends, whatever its exit code, plus one alert line.
- 2026-12-05 A producer that generates names, ids or files for another component must apply that component's validation rule itself (length, charset); otherwise retries silently grow until the consumer refuses them, and dependent jobs chained on the refused one fail too.
- 2026-12-05 A hand-off that needs an exact machine keyword will be missed by humans and agents alike; when the payload itself is unambiguous (e.g. it carries a budget line), infer the action from it instead of waiting and alerting.
- 2026-12-05 A scheduler or control-loop script must reject unknown flags and drop to dry-run when it cannot see the environment it acts on; asking such a script for "--help" must never execute a live tick.
- 2026-12-05 Work-item ids that embed the failure timestamp re-issue the same root cause as a new item on every new failure; dedupe new items by the subject (one open item per subject), not by item id, for every source, not just the one where it was first seen.
- 2026-12-06 A background worker started by a scheduler runs in the scheduler's environment, not the one its tools were tested in: check the worker's hard dependencies at start and refuse to run, instead of recording environment errors as item failures that become model work.
- 2026-12-06 Auto-retry keyed to tool versions needs causality and a rate limit: retry a failed unit only when the changed tool can alter its verdict (re-check saved evidence offline first), at most once per few hours, and never while a real defect is open on it.
- 2026-12-06 Auto-retry keyed to "any tool changed" becomes a retry storm while tools are edited all day; key the retry to the files that card's verdict actually depends on, and rate-limit retries per item.
- 2026-12-06 When many builders may edit the tools a long-running worker loads, every edit forces a restart that interrupts in-flight work; funnel tool changes through one owner and one promotion point so the worker restarts once per accepted batch.
- 2026-12-06 Any automatic re-request of a failed fix class needs an attempt cap, then a "parked" state with a named reader. Without one, a catch-all class whose residue is environment data keeps buying paid runs.
- 2026-12-06 A mechanical acceptance gate must not run inside the single serialized LLM slot: start it as a background job that writes a verdict file and end the session; otherwise one slow shadow run holds every queued change for hours.
- 2026-12-06 When several tasks share one execution slot, ordering dependencies must name the task's own request record, not the slot's run log; otherwise every 'after X' waits forever once X ran in the shared slot.
- 2026-12-06 When two routing rules (who owns the work, who holds the resource) are enforced in separate places, a fallback in one sends work to someone the other forbids; route with one function that requires both, and when none qualifies emit one decision instead of an item.
- 2026-12-06 A failure class that recurs after every retry is not infrastructure; after the third identical retry failure, reclassify it as a missing precondition and fix the environment or the test setup.
- 2026-12-06 A gate that requires the live tree to equal the frozen baseline deadlocks every candidate as soon as anyone edits the live tree; make the live tree unwritable except by the promote step instead of only detecting drift.
- 2026-12-07 A job runner must judge success from the run's own result record, not from a side index that short runs may never reach; otherwise a successful no-op reports as a failure.
- 2026-12-07 A failure classifier must be called on every path that creates work items, not only the main one; audit entry points whenever a classified failure still produces a wake.
- 2026-12-07 A manual re-run list must not reset proof state of items that already count; re-running an unchanged item should add a proof, never erase the existing one.
- 2026-12-07 A re-run that clears an accepted proof before the new attempt proves it turns every well-meant retry into a measured regression; keep the old proof until the replacement passes.
- 2026-12-07 A quality gate that can be waived needs a written waiver rule per failing row and an automatic after-check against the previous version; otherwise the gate silently becomes advisory.
- 2026-12-07 When several dependent checks fail on the same shared setup step with the same error, treat it as one fault: stop retrying all dependents after the first identical failure and raise one item against the setup step.
- 2026-12-07 A gate test that already fails on the unchanged baseline carries no signal; fix or remove it before trusting any verdict that includes it.
- 2026-12-07 A retry gate keyed on 'the tool changed' must first check whether the failure reason is outside that tool (item routed to another path, known manual item); otherwise every tool change re-runs the whole known-dead set.
- 2026-12-07 Before a gate calls a regression, re-run the same check with the baseline on the same environment; a difference that reproduces on the baseline is environment noise, and gates that fail on noise get waived until they mean nothing.
- 2026-12-07 Rows written while a worker is being stopped must carry a stop status, not a failure status, or every restart lowers the pass rate.
- 2026-12-07 A pre-stage that cannot even start on an item must log a skip, never write a pass/fail row into the results ledger; otherwise success-rate metrics drop for reasons no pipeline run caused.
- 2026-12-07 When a fix is verified but waits on a release, park the item until the release that contains it ships; otherwise every failed check on the old release reopens the same work.
- 2026-12-07 A retry of a failing item must name the change (tool revision or product release) that could make it pass; a retry without a named newer change is refused, because identical inputs reproduce identical failures and the re-run can also cost the item its previous good result.
- 2026-12-07 Count a work-in-progress slot only while the worker it is routed to is active and able to run it; slots held by items routed to a paused or unqualified worker look full and starve the lane silently.
- 2026-12-08 A drafting or pre-check step must never write rows into the run-result table of the real pipeline; its failures belong in its own log, or every pass-rate reader is skewed.
- 2026-12-08 A request that ships a fix must close only on evidence that names that exact fix going live; closing on any neighbouring release lets the defect keep recurring under a done label.
- 2026-12-08 Before blaming a candidate for a regression on a fixed evaluation set, check that each known-good row still passes on the current production line; an unstable row turns every gate into a waiver.
- 2026-12-08 A proof bound to a hash of the whole source tree is invalidated by every unrelated edit; key each proof on the inputs that item actually reads, or the count flaps with edit frequency instead of with real regressions.
- 2026-12-08 A fixed evaluation row that fails on the baseline itself blocks every candidate; validate eval rows against the current baseline before each gate run and replace failing rows instead of waiving them repeatedly.
- 2026-12-08 A runner should refuse to re-run an artifact whose last run failed a pure format check and whose content hash is unchanged; the author runs the offline checker first, so format errors never cost a full run or a retry slot.
- 2026-12-08 A test copy of a pipeline that can write into the live evidence store will poison the live count on every test run; isolate test outputs by construction and have the counter reject evidence whose provenance points outside the live tree.
- 2026-12-08 A drain that pauses several lanes before a swap must confirm each lane actually honours the pause signal; if one lane keeps starting work, the obedient lane idles for the whole timeout and the swap still fails.
- 2026-12-09 A retry list must hold one entry per item and stop when the last two results have the same failure signature; an append-only retry list re-runs the same failure without end.
- 2026-12-09 A measurement redone by hand in a scratch area each cycle will be lost and rebuilt; after the second rebuild, move it into the standard metrics command.
- 2026-12-09 Failures classified as deterministic (product error, not flaky) must stop automatic retries after the second identical result; rerunning them only consumes shared capacity.
- 2026-12-09 When a proved item is edited, keep the proved version counted until the edited version passes the same proof; swapping first turns every edit into a possible loss.
- 2026-12-09 When one artifact serves several targets, key its proof per target; a single hash makes work on one target silently revoke proofs on the others and turns progress metrics negative.
- 2026-12-09 A WIP limit without an age release lets a few stuck items hold every slot and starve the lane silently; release or park items whose stage age exceeds a fixed bound.
- 2026-12-09 A work board row's owner and next step must come from the last actual outcome of that step (spec failure, auth needed, infra error), not from which step is missing; rows routed by the missing step sit for days under an owner who sees nothing to run.
- 2026-12-09 When a counting rule changes, change the written contract, the counter and every checker of the count in the same step; otherwise the monitors turn red on correct numbers and stop being read.
- 2026-12-09 A second run that ends with the same error text for the same input and the same code is a deterministic defect: stop retrying it and route it to the fix owner instead of spending more test environments.
- 2026-12-09 Allocation and admission must read the same fact: a scheduler that assigns work to a worker whose admission gate refuses every start on a shared resource produces silent starvation; release or re-route work after a bounded number of refusals.
- 2026-12-09 Validate everything that can be checked statically (spec parse, fixture arguments) before claiming a scarce test resource; a static error retried on a fresh resource fails identically and burns the slot.
- 2026-12-09 A rerun triggered by an input change must first compare the input fingerprint with the one the last verdict was made on; equal fingerprints mean skip, and a result counter must treat an in-flight rerun as not counted, never as passed.
