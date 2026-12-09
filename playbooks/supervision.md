# Supervision

## The component table
Every component of the system has exactly one row. The table lives in the supervisor's code and is written out
as a document by the same code, so documentation cannot drift from the checks.

| column | meaning |
|---|---|
| id | stable name |
| kind | timer, service, container, tool, queue, output file, watch |
| producer | what writes or runs it |
| consumer / closer | who reads its output or closes its items |
| liveness signal | a file mtime, a timestamp field, a unit's last trigger, a heartbeat |
| max age | when the signal is stale |
| alert target | where a problem is written (inbox line, request file, banner) |
| alert reader | who acts on that alert, and on what cadence |

Rules:
- **A new component or output = a new row in the same change.** A row with an empty consumer column is a bug.
- One alert per new problem (dedupe by key for some hours); the supervisor closes its own alert when the check
  passes again, so humans never clean up stale alarms.
- Running processes must run current code: compare process start time with the mtime of the code it imports.
  Older by more than a margin -> one automatic restart request (rate-limited).
- The supervisor itself is watched by something outside it (a dashboard banner if its output is stale, and the
  improvement agent checking its age each run).

## Producer / consumer / closer
- Every work item has a producer (who queues it), a consumer (who does it) and a closer (who decides it is done or
  blocked). Missing closer = items pile up; missing consumer = outputs rot.
- A classifier must act on its own result, or ship together with the tool that does. A list "for someone to read"
  repeats the failure it classified.
- Requests to the host (restart, schedule, launch) are machine lines served by a runner within a minute; the runner
  appends status lines. Only genuinely human decisions stay as prose, and the runner escalates them after a fixed time.

## Mutual watch
- Manager <-> improvement agent: each checks the other's heartbeat age (2x cadence). Silent partner -> the other
  writes the alert, handles the partner's open items within its own authority, and the owner gets a red line.
- Any unhandled stall/request file older than a threshold (e.g. 2 h) -> a banner on the owner dashboard.

## Escalation ladder
1. Tool fixes it (automatic restart, auto-close, pause a source).
2. Improvement agent or manager fixes it within authority.
3. One short owner line with the exact decision needed and a recommended default.
4. The default applies after a timeout unless it touches a reserved area (models, safety limits, permanent stops).

## Lessons
- 2026-12-05 A "lock held for N hours" check that samples only whether the lock is held will alarm on a busy worker that releases and re-takes it between samples; key the hold time to a stamp the worker writes at each release.
- 2026-12-05 When a counting rule is tightened, log the reset as a rule change with the old and new totals in the same entry; otherwise the next metric run reads the drop to zero as a collapse and negative per-unit costs.
- 2026-12-05 Terminal states of a request (done, failed, cancelled, closed, superseded) must be one set owned by one function; a check that lists only two of them relaunches work someone deliberately cancelled.
- 2026-12-05 Route work by capability (credentials, lab access) first and ownership second; an item routed to an owner who cannot run it waits silently behind the gate while the owner idles.
- 2026-12-05 A "resource held too long" alarm must measure use, not ownership: a pool owner that holds resources by design and reuses them without re-claiming looks idle to a claim-age check; key the alarm to the last real use.
- 2026-12-06 Watch a deterministic worker's outcome mix (pass share, share of one identical error), not just that it ran: a worker that fails every item with the same error for a day is alive and useless.
- 2026-12-06 Fixers that edit the same shared tools must hold a file-set lock, one at a time; parallel edits overwrite each other and make it impossible to tell which fix moved the metric.
- 2026-12-06 Measure a retry-limiting fix by the share of attempts that repeat the previous verdict, not by attempt count alone.
- 2026-12-06 When a supervisor parks work in a free-text message, also write it as data the allocator reads; otherwise the scheduler keeps the parked unit in a work slot and wakes an agent that can only repeat "still parked".
- 2026-12-06 A request file with an unknown key fails silently from the filer's point of view: whoever files a request reads its first status line within a minute, and the runner should suggest the nearest valid key in the failure line.
- 2026-12-06 A wall-clock cap on an agent session must know about the mechanical jobs that session started: if a long validation job runs inside the capped session, the cap kills the job and wastes both; run such jobs outside the session (detached job + verdict file) or exempt sessions whose job heartbeat is fresh.
- 2026-12-06 A rejected job request must raise an alert to its author; a status line inside the request file is read by nobody, so the same rejection was silently lost five times.
- 2026-12-06 Every long-running job needs a progress signal and an idle alarm within ~10 min; killing a parent must kill its children; a test gate stops itself when all its cases have verdicts and reports a failing must-pass case immediately, not at the end.
- 2026-12-06 Open every report and review with the output delta (finished units per line per window); activity, cost and liveness metrics only explain a bad output number and never stand in for it.
- 2026-12-06 Two automatic checks must not contradict each other: a check that restarts a worker onto newer code must first require the check that the newer code passed its gate.
- 2026-12-06 When one agent writes decision ids and a checker matches them, normalize the id in one shared function; a format mismatch keeps a decided item red forever and trains readers to ignore the alarm.
- 2026-12-06 A liveness signal the watched agent can satisfy by acknowledging (writing a heartbeat or read-receipt) hides an agent that reads but never decides; measure liveness as the age of its last written decision while items it owns are overdue.
- 2026-12-07 Before escalating that an owner ignores a queue, diff the checker's id keys against the records the owner wrote; one normalized id format on both sides, and the alert lists the exact undecided keys.
- 2026-12-07 A throughput stop line that pauses intake must never drain the last work in progress; an empty line produces no evidence to resume on, so the pause turns into a permanent stop.
- 2026-12-07 A focused fix agent launched under time pressure must be briefed with the same change-control path as everyone else; otherwise the urgent fix is the one that breaks the gate.
- 2026-12-07 A triggered review or job counts as served only when its output artifact arrives, never when the launch command returns; alert on a missing artifact after a fixed time.
- 2026-12-07 Verify every new automated expectation once by hand at insert time; a check whose command errors reads as "missed" forever and hides the real answer.
- 2026-12-07 A per-item change log that records no items while the total it explains moves is worse than no log: assert added minus removed equals the total delta on every write, and alert on mismatch.
- 2026-12-07 Before attributing an unauthorized change to another actor, compare its timestamp with your own launches; an auditor with write access can be the cause of the drift it reports.
- 2026-12-07 A throughput pause that also stops the only producer can never clear its own trigger; give every automatic pause an expiry and an owner who must re-confirm it.
- 2026-12-07 When a work allocator keeps routing every item of a lane to a worker that is on a standing hold, the lane starves silently; check routable-and-available at proposal time and alert on the first unroutable item, not after the idle timer fires.
- 2026-12-07 A low-throughput stop line must not fire on a lane that is already starved upstream (held worker, unroutable items); it reads the starvation as low demand and locks it in.
- 2026-12-07 When items can leave a count temporarily during rework, alarm on a smoothed count or on confirmed losses, not on raw short-interval deltas; otherwise rework flapping reads as loss and the alarm is ignored.
- 2026-12-08 A hold written by one mechanism and lifted by another must leave a record of who lifted it; check that a hold set by a cost guard still exists before trusting it, and alert when the held worker runs anyway.
- 2026-12-08 An approval is not a mitigation: when an approved fix has not started one cycle after approval, apply the zero-code stop-gap (park or skip the affected items) by default instead of waiting for the build.
- 2026-12-08 When a counted total drops, attribute each removed item before raising an alarm: a drop caused by the contract removing unproven items is a correction, not a regression.
- 2026-12-08 A rate alarm computed from a cached hourly snapshot must refresh the snapshot (or compare with a live count) before it fires; otherwise it reports zero progress for up to an hour after work resumed.
- 2026-12-08 Announce a state change only from the record that proves it (the pointer file, the log line of the swap), never from the decision to make it; a "done" message written from intent hides a failed step.
- 2026-12-08 When the same proposal is repeated three runs without a decision, stop repeating it: escalate once to an outside reviewer and propose deleting the cause (remove the queued work) rather than adding another gate.
- 2026-12-09 A stop rule that pauses new work on a falling metric must ignore transient dips that recover on their own, and must have a release condition the stop itself cannot block; otherwise the pause starves the very progress it waits for.
- 2026-12-09 A spend hold whose budget restarts at a release should report spend since that release, not 'never succeeded'; the wrong baseline makes the hold look like a fault in the hold.
- 2026-12-09 When the single decider is silent for several hours, every agent re-reporting the same open items each cycle adds no information; after two silent cycles switch to one short escalation to the next authority and stop repeating the full list.
- 2026-12-09 Every refusal (not allocated, skipped, parked) must log the rule that refused it; a refusal count without reasons hides which safeguard is starving the system.
- 2026-12-09 A scheduler that skips work items must write one reason per skipped item (cooling, paused, no eligible worker); a bare 'not allocated' list makes every observer rebuild the scheduler state by hand.
- 2026-12-09 Before acting on a named blocker, check it against the authoritative state record; informational log messages are often read as blockers and send work to the wrong place.
- 2026-12-09 A liveness check must know which workers are scheduled and expected to sleep between runs; flagging every idle gap of a periodic worker produces dozens of alerts and request files that train everyone to ignore the check.
- 2026-12-09 When the system enters a declared mode that makes an alarm expected (e.g. a freeze), the alarm must read the mode flag in code and go quiet with a reason; otherwise a reasoning agent spends every cycle restating that the alarm is expected.
- 2026-12-09 A rule change that moves a headline metric by more than a normal hour of work must be reported as its own line (rule delta vs work delta), never folded into progress.
- 2026-12-09 When the counting rule changes inside a measurement window, report the rule-change delta separately from progress; a delta that spans a rule change is not evidence of work done.
