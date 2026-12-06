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
