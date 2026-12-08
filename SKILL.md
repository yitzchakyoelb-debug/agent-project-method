---
name: agent-project-method
description: Operating method for running a large, long-lived multi-agent software project (many LLM workers, deterministic tools, a test lab, a manager and an improvement loop) efficiently. Use when designing, supervising, auditing or cutting the cost of such a system.
---
# Running a large multi-agent project

## Core principle
Deterministic code for anything fixed or repeated; an LLM only where the input varies or no working tool
exists yet. Every kind of LLM work is a candidate for a tool. Tool mistakes are caught by the same test runs
that check the product. Measure the LLM share of work and push it down run over run.

## Roles
- **Workers**: LLM agents that build the product, one work queue each.
- **Tools**: deterministic code (pipelines, triage, schedulers, gates). Built by short, budgeted tool-builder runs.
- **Manager**: a scheduled session that unblocks, decides within its authority, and launches.
- **Improvement agent**: a timer-driven session that runs the loop below. It never builds product features.
- **Owner**: the human. Sees one banner and a short periodic report; decides only what the rules reserve for them.

## The improvement loop (each run, in this order)
1. **Numbers first, from one script.** Counted units of output, tokens and minutes per counted unit, pass
   share per pipeline stage, blocked share of closed items, LLM share of work. Never recompute by hand.
   Compare with the last run; a rise in cost per unit is an alert. (playbooks/cost.md)
2. **Channels in.** Read only what is new since the last run: inbox, alert log, supervisor output, newest run
   tails. Tails, never whole logs. (playbooks/context.md)
3. **Supervision check.** Supervisor alive? Every component row green? Mutual watch partner alive? Act on red
   rows within your authority; escalate the rest. (playbooks/supervision.md)
4. **Mechanization audit.** List every kind of LLM work in the window. For each: "should this be a tool? which
   one?" Every yes gets a budgeted build brief this run; the biggest one you launch yourself.
   (playbooks/mechanization.md)
5. **Waste and repeats.** Tokens without a counted unit, idle wakes, duplicated work, unread outputs, the same
   error across runs. A repeat of a known mistake goes to the top of the log with a stronger fix.
   (playbooks/anti-patterns.md, rituals.md "mistake book")
6. **Fix ladder**, per finding, the first step that works:
   1. redesign so it cannot happen;
   2. delete the path, item or rule that causes it;
   3. accept the risk in one line;
   4. only then add a mechanism (rule, check, tool, hold), and say why 1-2 fail.
   One fix per finding per run; measure it next run before a second one.
7. **Decision ledger.** Diff every approved decision against live config. Unapplied = "NOT DONE" in the report.
   An approval without a change request is not a decision.
8. **Write the log and the short report** (max ~10 lines to the manager), even when the run fails early.
   A run without its report is a failed run.
9. **Export generic lessons** to this method (lessons/incoming.md -> tools/export_daily.sh).

## Standing rituals
| ritual | trigger | where |
|---|---|---|
| Mechanization audit | every improvement run | playbooks/mechanization.md |
| Failure triage before any wake | every failure, from any source | playbooks/mechanization.md |
| Pre-wake feasibility gate | every scheduler tick | playbooks/mechanization.md |
| Decision ledger diff | every run | step 7 above |
| Grill | a design with many open choices, or the owner keeps finding gaps | playbooks/rituals.md |
| Debloat | weekly, or when copies/tools/reports/prompts grew | playbooks/rituals.md |
| Mistake book | every run | playbooks/rituals.md |
| Big picture | once a day | rank structural waste by replay cost over 24 h of runs |
| Model allocation | once a day | per agent x task type: tokens per result vs redone work |

## Non-negotiables
- Done = the measured number moved. An exit code is not an outcome.
- Every new output (file, report, list, alert) ships with its consumer in the same change; name the reader.
- Every component has a row: producer, consumer/closer, liveness signal, max age, alert target, alert reader.
- Wake a model only for work it can do now; triage every failure deterministically first.
- Budgets per run and per agent; check a metric's semantics before it becomes a bar.
- After a rule change, grep every generator of work text for the old form in the same change.
- Never kill to relaunch: soft stop (request file, grace period, then terminate).

## Autonomy split
The improvement agent acts alone on reversible, small changes (queue priority, holds with expiry, generator
fixes, tool briefs) with a backup and a log line. Reserved for the owner: model/effort changes, stopping an
agent permanently, safety limits (quota stops, lab safety, secrets).
Before filing any OWNER DECISION / owner question (manager channel, improvement log, inbox): run
`python3 bin/owner_decided.py <topic words>`. Exit 0 = already decided in logs/board-intake-decisions.txt -> do not
ask again; cite the decision line and report only whether it was carried out. Exit 1 = file the question.
