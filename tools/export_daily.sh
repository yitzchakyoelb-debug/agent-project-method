#!/usr/bin/env bash
# Daily (or per-run) export of new generic lessons into the method, gated by tools/sanitize.py.
#  1. sanitize lessons/incoming.md alone; any hit -> stop, nothing changes (the writer must rephrase).
#  2. move each "- <playbook> | <lesson>" line to playbooks/<playbook>.md "## Lessons" and CHANGELOG.md (dated).
#  3. sanitize the whole tree; any hit -> no commit (working tree left for the writer to fix), exit 1.
#  4. commit locally if anything changed. Never pushes.
# Status line for the supervisor: .private/export-last.txt "<epoch> <iso> status=<s> lessons=<n> commit=<sha>".
# Exit: 0 committed or nothing to do, 1 sanitize hits / bad lesson line, 2 configuration error.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 2
mkdir -p .private
STAMP_FILE=.private/export-last.txt
status() {  # status <name> <lessons> <commit> <exit>
  printf '%s %s status=%s lessons=%s commit=%s\n' "$(date +%s)" "$(date -Iseconds)" "$1" "$2" "$3" > "$STAMP_FILE.tmp" \
    && mv "$STAMP_FILE.tmp" "$STAMP_FILE"
  echo "export_daily: status=$1 lessons=$2 commit=$3"
  exit "$4"
}
[ -d .git ] || status no-git 0 - 2

python3 tools/sanitize.py lessons/incoming.md || status incoming-dirty 0 - 1

N=$(python3 - <<'PY'
import os, re, sys, time
day = time.strftime("%Y-%m-%d")
inc = "lessons/incoming.md"
lines = open(inc, encoding="utf-8").read().splitlines()
head = [l for l in lines if l.startswith("#") or not l.strip()]
items = [l for l in lines if l.strip() and not l.startswith("#")]
books = {os.path.splitext(f)[0] for f in os.listdir("playbooks") if f.endswith(".md")}
parsed = []
for l in items:
    m = re.match(r"^-\s*([a-z-]+)\s*\|\s*(.+)$", l.strip())
    if not m or m.group(1) not in books:
        print("export_daily: bad lesson line (want '- <playbook> | <lesson>', playbook in %s): %s"
              % (sorted(books), l), file=sys.stderr)
        sys.exit(1)
    parsed.append((m.group(1), m.group(2).strip()))
def write(path, text):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".tmp", path)
for book, lesson in parsed:
    p = "playbooks/%s.md" % book
    t = open(p, encoding="utf-8").read().rstrip("\n")
    if "\n## Lessons" not in t:
        t += "\n\n## Lessons"
    if lesson not in t:  # idempotent
        write(p, t + "\n- %s %s\n" % (day, lesson))
if parsed:
    c = open("CHANGELOG.md", encoding="utf-8").read().rstrip("\n")
    if "\n## %s" % day not in c:
        c += "\n\n## %s" % day
    for book, lesson in parsed:
        if lesson not in c:
            c += "\n- [%s] %s" % (book, lesson)
    write("CHANGELOG.md", c + "\n")
    write(inc, "\n".join(head).rstrip("\n") + "\n")
print(len(parsed))
PY
) || status bad-lesson 0 - 1

python3 tools/sanitize.py || status tree-dirty "$N" - 1

git add -A
if git diff --cached --quiet; then
  status nochange "$N" "$(git rev-parse --short HEAD 2>/dev/null || echo -)" 0
fi
git commit -q -m "method export $(date +%F): $N new lesson(s)" || status commit-failed "$N" - 2
status committed "$N" "$(git rev-parse --short HEAD)" 0
