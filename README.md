# agent-project-method

How to run a large, long-lived, multi-agent software project (several LLM coding agents, one or more
manager sessions, deterministic tools, a test lab) **efficiently**: supervision, mechanization, waste
hunting and standing rituals.

Everything here was learned the expensive way on a real project with ~10 concurrent agents, billions of
tokens per week and a shared test lab. The lessons are written project-agnostic: no product details, only
the method and the failure patterns behind it.

## Why
Multi-agent projects fail less from bad code than from bad operations:
- agents woken with nothing to do, or waiting on a human who could have been a default;
- the same mechanical procedure done by an LLM hundreds of times instead of a 50-line tool;
- outputs (reports, lists, dashboards) that nobody reads, so the failure they describe repeats;
- "done" meaning exit code 0 instead of "the number moved";
- cost metrics misread (cumulative counters summed), budgets never enforced.

This repo is the operating loop that removes those, run by an "improvement agent" on a timer.

## Layout
| file | content |
|---|---|
| `SKILL.md` | the method as an operating loop (Claude Code skill entry point) |
| `playbooks/supervision.md` | component table, producer/consumer/closer, mutual watch, escalation |
| `playbooks/mechanization.md` | LLM-work audit -> tool builds, feasibility gate, triage before wake, outcome-not-rc |
| `playbooks/cost.md` | budgets, per-run/per-agent flags, cumulative-metric pitfalls, tokens per counted unit |
| `playbooks/context.md` | fresh sessions, small briefs, no unused skills, tools over big files |
| `playbooks/rituals.md` | grill (design-tree rounds), debloat, mistake book |
| `playbooks/pipelines.md` | counted-stage-first scheduling, retries keyed to tool versions, a consumer for every output |
| `playbooks/anti-patterns.md` | real failures, generalized, with the fix that held |
| `CHANGELOG.md` | dated lessons as they were added |
| `tools/sanitize.py` | deterministic publication gate (secrets, hosts, paths, private words) |
| `tools/export_daily.sh` | appends new lessons, sanitizes, commits only if clean |

## Use as a Claude Code skill
Copy (or submodule) this directory into `.claude/skills/agent-project-method/` of your project, or into
`~/.claude/skills/agent-project-method/` for all projects. Claude loads `SKILL.md` when a task matches its
description (designing, supervising or auditing a multi-agent system); the playbooks are read on demand.

Typical uses:
- give it to the improvement agent's brief: "each run, follow SKILL.md's loop";
- ask a session "audit our agent system against agent-project-method";
- before building a new pipeline stage, read `playbooks/pipelines.md` and `playbooks/supervision.md`.

## How it is maintained
An improvement agent appends generic lessons to `lessons/incoming.md` each run. `tools/export_daily.sh`
moves them into the playbooks and `CHANGELOG.md`, runs `tools/sanitize.py` (exit non-zero on any hit:
IPs, hostnames, private paths, keys, emails, phone numbers, non-Latin project text, a private denylist),
and commits only when clean. A human or a manager agent pushes.

## License
MIT.
