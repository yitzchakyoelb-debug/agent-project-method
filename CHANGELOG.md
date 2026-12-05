# Changelog
New entries are appended by tools/export_daily.sh from lessons/incoming.md.

## 2026-12-05
- Initial method: SKILL.md operating loop; playbooks supervision, mechanization, cost, context, rituals,
  pipelines, anti-patterns; sanitize gate and daily export.
- Generated ids defeat dedupe: key re-issue guards to the stable subject.
- Long-running consumers silently run old code after shared-library edits: start-time vs mtime check + automatic restart.
- A classifier that writes a list nobody reads repeats the failure it classified: classification and consumer ship together.
- [rituals] A publication gate's denylist must live outside the published tree (git-ignored) and the gate must fail closed without it: a published denylist leaks the very words it hides.
- [pipelines] An ordering dependency ("run B after A") must not become a success gate: launch B when A ends, whatever its exit code, plus one alert line.
- [pipelines] A producer that generates names, ids or files for another component must apply that component's validation rule itself (length, charset); otherwise retries silently grow until the consumer refuses them, and dependent jobs chained on the refused one fail too.
- [anti-patterns] A work generator with a fallback "if nobody owns it, give it to whoever has room" manufactures refusals: the worker wakes, sees it is not its job, and closes blocked. No owner should mean no item plus one visible list for a human decision.
- [mechanization] When a mechanical runner already re-checks every new artifact, do not also tell the model worker to run that check on a shared, rate-limited resource: it waits, reports blocked, and inflates the blocked share. Let the worker hand off the artifact and the runner own the check.
- [context] For "who calls X / what does changing X affect", give agents a local code-graph lookup (explain = callers with their enclosing function, affected = transitive impact) behind a one-file wrapper: AST-only, no network, graph rebuilt only when a source file is newer than it, built from a copied corpus (some graph tools write into the source dir). Tell agents to use it before grep and never for catalogs/JSON or free-text graph queries (those return truncated noise).
- [anti-patterns] Do not paste a "minimal code / YAGNI" behaviour-rule block into every brief on its vendor's claims: measure it first. On 3 real tool tasks a 450-word block changed output -11%, code -10%, cost +1% (noise), because ~95% of input was cached system prompt and the briefs already said "smallest change that passes the acceptance check". One line in the brief is enough; adopt a block only if a side-by-side trial beats noise.
- [anti-patterns] When a queue closes items only on an exact id the agent must copy, agents will write the short name and the item is re-offered forever; match the close by a normalized id when exactly one open item fits, instead of adding a rule about the format.
- [supervision] A "lock held for N hours" check that samples only whether the lock is held will alarm on a busy worker that releases and re-takes it between samples; key the hold time to a stamp the worker writes at each release.
- [rituals] If a launch request can carry its own instructions, let the runner materialize the missing instruction file from it rather than wait on a "file missing" state that only a human notices.
- [rituals] An independent auditor from another model provider, given read-only access and no shared context, finds false-success loopholes the manager and the improvement agent miss; run it daily and verify its top findings before fixing.
- [anti-patterns] A shared tool that starts importing a module available only on the host breaks silently for every sandboxed worker that calls it; give each host-only import an explicit failure path that says where to read the tool's last output instead of a traceback, or workers spend runs debugging the import.
- [mechanization] A timer that releases a gated work class to the LLM workers "after N hours without a fix" must exclude classes waiting on a human decision; otherwise the workers pre-empt the decision with many identical guesses.
- [supervision] When a counting rule is tightened, log the reset as a rule change with the old and new totals in the same entry; otherwise the next metric run reads the drop to zero as a collapse and negative per-unit costs.
- [anti-patterns] Give tool commands to agents in a form that does not depend on file mode (`python3 tool.py`, not `./tool.py`): atomic rewrites (temp file + rename) silently drop the executable bit, and every agent then fails the same way.
- [supervision] Terminal states of a request (done, failed, cancelled, closed, superseded) must be one set owned by one function; a check that lists only two of them relaunches work someone deliberately cancelled.
- [pipelines] A hand-off that needs an exact machine keyword will be missed by humans and agents alike; when the payload itself is unambiguous (e.g. it carries a budget line), infer the action from it instead of waiting and alerting.
- [pipelines] A scheduler or control-loop script must reject unknown flags and drop to dry-run when it cannot see the environment it acts on; asking such a script for "--help" must never execute a live tick.
- [mechanization] When a fix's trigger depends on state that the fix itself changes (e.g. "act if artifact X is missing" while acting creates X), verify the tick after it acts, not only the first one.
- [supervision] Route work by capability (credentials, lab access) first and ownership second; an item routed to an owner who cannot run it waits silently behind the gate while the owner idles.
