# Anti-patterns (real failures, generalized)

Ranked roughly by cost observed on one project with ~10 agents over two weeks. Each: what happened -> fix that held.

## 1. Wakes and waits that produce nothing (largest cost)
- Workers woken on timers or any signal, not on claimable work: hundreds of runs under two minutes each.
  -> Wake only on a signal that names the agent and an actionable item; debounce; `not-before` on items.
- Items queued whose blocker a tool could already see (no resolved action, lab VM busy, wrong platform, missing
  key): 100% closed "blocked", repeatedly. -> Feasibility gate before queueing; route by who holds the resource,
  not by module ownership.
- Waiting on manager/owner/another agent for an in-scope decision. -> Every blocked item carries a default
  ("no answer in 30 min -> do X"); after 10 min waiting, take another item.
- Polling `wait` loops inside runs. -> Event signals injected into the next prompt.

## 2. Context bloat
- Resumed threads re-reading the whole conversation per wake; "whole module" briefs with no cap.
  -> Fresh sessions, run caps, small briefs (playbooks/context.md).

## 3. Process instead of product
- New runners, dashboards, observers and reports nobody consumed; restore tooling built inside the system under
  test. -> A consumer for every output; disposable lab with snapshot revert; outputs with no reader paused after 24 h.

## 4. Duplicated work and re-review loops
- Several agents verifying the same unit; three different payloads with the same version label; rebuild before
  the failure was classified. -> One ledger keyed by unit + build hash with atomic claims; a new payload gets a new
  version; classify before rebuilding.

## 5. False success
- Builder-verified results counted; verification on a hand-patched copy; exit code 0 reported as done.
  -> One counting script; a pass needs an independent row against the normally installed build hash; status lines
  carry the outcome count.

## 6. Environment drift
- Briefs naming tools or paths nobody tested in that container; relative paths; wrong lab port prefix.
  -> Launcher preflight runs the brief's first commands and `command -v` for each named tool, refuses with a list.

## 7. Launch and kill operations
- Builders drained the manager's model pool -> manager down for hours (a 429 loop with a growing prompt).
  -> Separate pools; on 429 fall back and wait for the reset time.
- Launch onto a lab that was down, then hours of polling. -> Readiness probe before spawning; "lab down -> stop in
  5 min".
- Kill-and-relaunch threw away paid work three times in two hours. -> Soft stop file, grace period, then terminate.
- A run kept a background waiter alive for 2 h after its result, blocking chained launches (twice).
  -> The launcher soft-stops any run idle 10 min after its result.

## 8. Measurement errors that hid the rest
- Cumulative per-session cost summed per line (17x overestimate); duplicate result rows per sub-check; a guard
  flag stuck "stopped" for a day. -> One measurement script; semantics checked before a number becomes a bar.

## 9. Rule churn
- Rules rewritten repeatedly; a rule added that blocked 6 of 7 items it was meant to help; approvals with no change
  request (nothing ran for 14 h, twice). -> A new rule names the line it replaces; decision ledger diffed against
  live config every run; grep generators after a rule change.

## Lessons
- 2026-12-05 Generated ids defeat dedupe: key re-issue guards to the stable subject.
- 2026-12-05 Tool builders edit shared libraries all day; long-running consumers silently run old code -> start-time vs mtime check + automatic restart request.
- 2026-12-05 A classifier that writes a list nobody reads repeats the failure it classified (6 repeats): classification and its consumer ship together.
