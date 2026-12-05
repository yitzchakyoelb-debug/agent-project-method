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
