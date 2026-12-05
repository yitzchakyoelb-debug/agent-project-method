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
