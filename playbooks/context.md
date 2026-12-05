# Context hygiene

- **Fresh sessions** for every scheduled check and every work item. Resumed threads re-read the whole
  conversation on every wake; this was the single largest waste early on (hundreds of millions of tokens).
- **Cap long runs**: e.g. ~8M input or ~40 tool calls, then write state and stop; a new thread past ~30M.
- **Small briefs**: the brief states goal, consumer contract, budget, acceptance number, and nothing historical.
  Shared rules live in one file kept under a size cap (e.g. 25 lines / 3.4 KB); a new rule names the line it
  replaces. History goes to a separate file nobody loads at boot.
- **No unused skills/commands loaded** in automated sessions (disable slash commands / skills you do not need);
  measure first-turn input tokens before and after.
- **Tools over big files**: a lookup tool that answers "where is X, what does Y need" in one call beats reading
  catalogs, logs or code maps. Track "orientation share" (commands spent finding things) and build lookups when
  it rises.
- **Tails, not whole logs**; grep archives, never read them whole.
- **Stable prompt prefix** for repeated sessions so prompt caching works; put volatile state at the end.
- Never print whole config or env files: secrets land in run logs.

## Lessons
- 2026-12-05 For "who calls X / what does changing X affect", give agents a local code-graph lookup (explain = callers with their enclosing function, affected = transitive impact) behind a one-file wrapper: AST-only, no network, graph rebuilt only when a source file is newer than it, built from a copied corpus (some graph tools write into the source dir). Tell agents to use it before grep and never for catalogs/JSON or free-text graph queries (those return truncated noise).
