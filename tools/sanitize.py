#!/usr/bin/env python3
"""Deterministic publication gate for this repo.

Scans every file that would be committed (git tracked + untracked-not-ignored; or a walk of the tree when git is
not available) and every file path, for:
  ipv4, hostname/domain, private absolute paths, tokens/keys (GitHub, OpenAI/Anthropic-style, AWS, JWT, PEM,
  key=value secrets, long hex, long base64), email addresses, phone numbers, Hebrew text, and a PRIVATE denylist
  of project/company/product words.

The denylist is never part of the repo (it would publish the words it hides). Default location:
<repo>/.private/denylist.txt (git-ignored), or --denylist PATH / env SANITIZE_DENYLIST.
Denylist line formats:   word        case-insensitive; substring if len >= 4, whole token otherwise
                         re:<regex>  Python regex, case-sensitive (add (?i) yourself)
                         # comment
Fails closed: a missing or empty denylist is an error (exit 2).

Output: one line per hit "file:line:col: rule: <masked excerpt>"; the matched text itself is never printed.
Exit: 0 clean, 1 hits found, 2 configuration error.
usage: sanitize.py [--root DIR] [--denylist PATH] [--stdin-name NAME] [FILE ...]
"""
import argparse, os, re, subprocess, sys

TLDS = ("com|net|org|io|dev|co|il|us|uk|de|fr|eu|info|biz|app|ai|cloud|local|lan|internal|corp|home|site|xyz|"
        "me|tv|online|tech|gov|edu")
PATTERNS = [
    ("ipv4", re.compile(r"(?<![\w.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\w.])")),
    ("hostname", re.compile(r"(?i)(?<![\w@/-])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:" + TLDS + r")(?![\w-])")),
    ("url", re.compile(r"(?i)\b(?:https?|ssh|ftp|wss?)://\S+")),
    ("private-path", re.compile(r"(?<![\w.])/(?:home|ppa|root|Users|srv|opt|mnt|var/www)/")),
    ("windows-path", re.compile(r"\b[A-Za-z]:\\(?:Users|home)\\")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("api-key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")),
    ("aws-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("pem", re.compile(r"-----BEGIN [A-Z ]*(?:PRIVATE KEY|CERTIFICATE)-----")),
    ("secret-assign", re.compile(r"(?i)\b(?:password|passwd|pwd|secret|token|api[_-]?key|auth)\s*[:=]\s*['\"]?[^\s'\"<>]{6,}")),
    ("long-hex", re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{20,}(?![0-9A-Za-z])")),
    ("long-base64", re.compile(r"(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/_-]{40,}={0,2}")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    ("phone", re.compile(r"(?<![\w+])\+\d{1,3}[\s.-]?\(?\d{1,4}\)?(?:[\s.-]?\d{2,4}){2,4}(?![\w-])")),
    ("phone", re.compile(r"(?<![\w.-])0\d{1,2}[\s-]?\d{3}[\s-]?\d{4}(?![\w-])")),
    ("phone", re.compile(r"(?<![\w.-])(?:\(\d{3}\)\s?|\d{3}[-.\s])\d{3}[-.\s]\d{4}(?![\w-])")),
    ("hebrew", re.compile(r"[\u0590-\u05FF\uFB1D-\uFB4F]")),
]
LONG_OK = re.compile(r"^[A-Za-z]+$")  # a 40+ run of letters only is a word-ish token, not base64


def load_denylist(path):
    if not path or not os.path.isfile(path):
        print("sanitize: denylist missing: %s (fail closed)" % path, file=sys.stderr)
        sys.exit(2)
    rules = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("re:"):
            try:
                rules.append(("deny:re%d" % n, re.compile(s[3:])))
            except re.error as e:
                print("sanitize: bad regex at denylist line %d: %s" % (n, e), file=sys.stderr)
                sys.exit(2)
        elif len(s) >= 4:
            rules.append(("deny:%d" % n, re.compile(re.escape(s), re.I)))
        else:
            rules.append(("deny:%d" % n, re.compile(r"(?<![A-Za-z0-9])" + re.escape(s) + r"(?![A-Za-z0-9])", re.I)))
    if not rules:
        print("sanitize: denylist empty (fail closed)", file=sys.stderr)
        sys.exit(2)
    return rules


def repo_files(root):
    try:
        out = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True).stdout.decode()
        files = [f for f in out.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for d, dirs, fs in os.walk(root):
            dirs[:] = [x for x in dirs if x not in (".git", ".private", "__pycache__")]
            files += [os.path.relpath(os.path.join(d, f), root) for f in fs]
    return sorted(f for f in files if not f.startswith(".private/") and os.path.isfile(os.path.join(root, f)))


def mask(line, a, b):
    lo, hi = max(0, a - 20), min(len(line), b + 20)
    return (line[lo:a] + "<" + "*" * min(8, b - a) + ">" + line[b:hi]).strip()


def scan_text(name, text, rules, hits):
    for ln, line in enumerate(text.splitlines(), 1):
        seen = set()
        for rule, rx in rules:
            for m in rx.finditer(line):
                if (rule, m.start()) in seen:
                    continue
                seen.add((rule, m.start()))
                if rule == "long-base64" and LONG_OK.match(m.group(0)):
                    continue
                hits.append("%s:%d:%d: %s: %s" % (name, ln, m.start() + 1, rule, mask(line, m.start(), m.end())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--denylist", default=os.environ.get("SANITIZE_DENYLIST"))
    ap.add_argument("--stdin-name", help="scan stdin instead of the repo, report it under this name")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    rules = PATTERNS + load_denylist(a.denylist or os.path.join(root, ".private", "denylist.txt"))
    hits = []
    if a.stdin_name:
        scan_text(a.stdin_name, sys.stdin.read(), rules, hits)
        files = []
    else:
        files = a.files or repo_files(root)
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(root, f)
        scan_text(f + " (file name)", f, rules, hits)  # file names leak too
        try:
            data = open(p, "rb").read()
        except OSError as e:
            hits.append("%s:0:0: unreadable: %s" % (f, e.strerror))
            continue
        if b"\0" in data:
            hits.append("%s:0:0: binary file (not allowed in this repo)" % f)
            continue
        scan_text(f, data.decode("utf-8", "replace"), rules, hits)
    for h in hits:
        print(h)
    print("sanitize: %d file(s), %d hit(s)" % (len(files), len(hits)), file=sys.stderr)
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
