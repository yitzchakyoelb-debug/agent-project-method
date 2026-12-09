# Mechanization

## The LLM-work audit (every improvement run)
1. List every kind of LLM work in the window: worker items by type/prefix, tool-builder runs, manager sessions,
   the improvement agent itself.
2. For each kind: "should be mechanical: yes/no + which tool". Signals for yes: the same command sequence or the
   same discovery in 3+ runs in a day; an item closed "blocked" for a reason a tool could see; a fixed lookup done
   by reading big files.
3. Every yes -> a build brief with a budget, the consumer's input fields, and a measurable acceptance number.
   Launch the biggest one yourself; do not wait for the manager.
4. Next run: did the number move? If not, the tool is not done, whatever its exit code said.

## Tool builds
- Built by short, budgeted, fresh sessions from a brief file; never by product workers in their spare time.
- The brief states the consumer contract first (which fields, which reader, which first row it will consume).
  Tools built before their consumer contract was fixed went unused repeatedly.
- Bulk generators run on a sample of ~20 first, then all. A bulk run with no sample produced a class bug at scale.
- Back up every file you change; compile/lint check; changes to long-running processes need a restart request.

## Feasibility gate (before any wake)
A scheduler tick wakes a worker only for items whose prerequisites hold now: lab VM free and reachable, access
key mounted, target platform supported, dependency finished. Items failing the gate stay queued with the reason;
the same reason for N hours pauses the source and says so once.

## Triage before wake
Every failure, from any source, passes deterministic classification first:
infrastructure (VM down, rate limit) -> retry/skip mechanically; known tool bug class -> the class fixer;
missing fixture or capability -> backlog row, not a model; only "real bug in the unit" reaches a model.
The classifier output has a reader in the same change.

## Outcome, not return code
- Done = the measured number moved (cards written, pass share, blocked share), reported in the status line.
- In one large log, 1,063 of 1,066 runs exited 0: the exit code carried no information.
- "rc=0, done" with 0 or 5 of 380 items converted happened twice in one night before the status line had to
  carry the outcome count.

## Lessons
- 2026-12-05 When a mechanical runner already re-checks every new artifact, do not also tell the model worker to run that check on a shared, rate-limited resource: it waits, reports blocked, and inflates the blocked share. Let the worker hand off the artifact and the runner own the check.
- 2026-12-05 A timer that releases a gated work class to the LLM workers "after N hours without a fix" must exclude classes waiting on a human decision; otherwise the workers pre-empt the decision with many identical guesses.
- 2026-12-05 When a fix's trigger depends on state that the fix itself changes (e.g. "act if artifact X is missing" while acting creates X), verify the tick after it acts, not only the first one.
- 2026-12-07 A deterministic failure classifier only helps if every path that can wake a paid worker calls it; audit wake sources, not classifiers.
- 2026-12-08 Key retries of a deterministic generator by the input's content hash; re-running it on unchanged input only reproduces the same failure.
- 2026-12-08 When several generated items fail with the same error, stop fixing them one by one: park the batch and send one class fix to the generator owner after the third identical failure.
- 2026-12-09 A measurement you rebuild by hand every review cycle is a missing feature of the measuring tool; add it there once instead of re-deriving it each time.
