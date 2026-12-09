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
- 2026-12-05 A work generator with a fallback "if nobody owns it, give it to whoever has room" manufactures refusals: the worker wakes, sees it is not its job, and closes blocked. No owner should mean no item plus one visible list for a human decision.
- 2026-12-05 Do not paste a "minimal code / YAGNI" behaviour-rule block into every brief on its vendor's claims: measure it first. On 3 real tool tasks a 450-word block changed output -11%, code -10%, cost +1% (noise), because ~95% of input was cached system prompt and the briefs already said "smallest change that passes the acceptance check". One line in the brief is enough; adopt a block only if a side-by-side trial beats noise.
- 2026-12-05 When a queue closes items only on an exact id the agent must copy, agents will write the short name and the item is re-offered forever; match the close by a normalized id when exactly one open item fits, instead of adding a rule about the format.
- 2026-12-05 A shared tool that starts importing a module available only on the host breaks silently for every sandboxed worker that calls it; give each host-only import an explicit failure path that says where to read the tool's last output instead of a traceback, or workers spend runs debugging the import.
- 2026-12-05 Give tool commands to agents in a form that does not depend on file mode (`python3 tool.py`, not `./tool.py`): atomic rewrites (temp file + rename) silently drop the executable bit, and every agent then fails the same way.
- 2026-12-06 A scheduled CLI that does real work when called with no arguments must reject unknown flags (including --help) before doing anything; otherwise a curious "--help" fires a full run with side effects.
- 2026-12-06 An offset-based reader of an append-only file must handle the file shrinking (rewrite or rotation): if size < offset, re-read from the start and rely on idempotent matching. Otherwise every later record is skipped and nothing errors.
- 2026-12-06 A queue that rejects a request for a missing flag the slot always implies creates silent dead work; infer the implied flag instead of rejecting, and make every rejection visible to the requester's next check.
- 2026-12-06 A budget or hold rule must state its token unit in code (uncached plus output, or cost); summing cached input inflates usage about 50x and trips the rule after a handful of runs instead of the intended dozens.
- 2026-12-07 A gate that runs its eval somewhere the runtime is missing must refuse to start, and a run whose failures are all infrastructure must report 'infra', never 'fail' against the change under test.
- 2026-12-07 Do not retry a candidate result on every tool change; retry only when an input that result depends on changed, and never redo an earlier passed phase just to retry a later one.
- 2026-12-07 A lesson recorded twice in prose is still a repeat: when the same missing-runtime failure recurs, turn it into a preflight check that refuses before any shared resource is reserved.
- 2026-12-07 A "review" prompt that asks the reviewer to fix things turns the reviewer into an unsupervised executor; keep reviews read-only and report-only.
- 2026-12-07 A throughput stop rule that pauses intake when the pace is low drives the pace to zero and can never clear itself; give every automatic pause an expiry and never let it apply when the producer has nothing else to run.
- 2026-12-08 A test sandbox that links its log directory to the live one is not a sandbox: any reader that takes the newest result per item will adopt the sandbox result. Isolate outputs by construction (own directory) and make readers reject results whose provenance points outside the live tree.
- 2026-12-08 Approving a fix for a running failure loop is not stopping the loop: stop the named items in the same minute (park/skip), then build the general fix; an approval with no start within 15 minutes is itself a missed expectation.
- 2026-12-08 When a parked item keeps coming back, find which writer re-adds it before adding another park or gate; a reused variable name in a requeue script can silently disable its once-only ledger.
- 2026-12-08 When a retry storm is fixed, expect the work queue to look empty: the churn was hiding rows whose next step lacks an input nobody owns. Check owners of waiting rows right after the fix.
- 2026-12-08 A fix for a closing rule that accepts the wrong event will itself be closed by that same wrong event if it travels through the broken path; deliver it by a route the bug does not control and verify it by its own effect.
- 2026-12-08 A backfill that re-runs items whose inputs cannot have changed fails identically every cycle and silently drags the pass-rate metric; key every retry on a hash of its inputs and skip unchanged ones.
- 2026-12-08 An evaluation row that is waived twice is no longer measuring anything; demote or replace it before the next candidate instead of waiving a third time.
- 2026-12-08 A test copy that writes into the shared live result store will eventually change the live score; isolate its outputs before the first run, not after the third leak.
- 2026-12-08 A finding proposed four times without a decision is not a finding but a broken channel: after the second unanswered repeat, escalate the channel (who decides, by when), not the finding text.
- 2026-12-09 Disabling a threshold rule by setting its limit to the neutral value (0) leaves it firing on negative noise; disable by removing the branch or an explicit off flag, and verify the decision against observed behaviour.
- 2026-12-09 A single revision hash for an artifact used by several targets lets an edit for one target silently invalidate proofs for the others; key revisions per target, from only the parts that target executes.
- 2026-12-09 A missing-file check must print the full path it tested; a wrong path read as 'absent' hides queued work.
- 2026-12-09 An impact warning shown to an agent before an edit is not a control: if the edit is allowed anyway, the warning only documents the damage. Make the check refuse the write, or narrow the proof key so the edit cannot void unrelated proofs.
- 2026-12-09 When a counting rule keeps items whose re-check failed (disputed), publish the disputed number next to the headline and subtract it from progress; a headline that silently includes them reports regressions as stable.
