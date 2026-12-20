#!/usr/bin/env python3
"""
Helpers for delegating work to coding agents.

  lint-brief     check a task brief for goal, purpose, boundaries and a definition of done
  handoff        write a HANDOFF.md with git state before switching session or model
  scan-meetings  pull decisions and open tasks out of dated meeting notes
  backlog        list, add, or scaffold a SKILL.md from a postponed task
  audit-rules    report size, shouting and duplicated rules in agent instruction files
  snapshot       copy agent instruction files to a dated folder before pruning them

Briefs and meeting notes may be in English or Turkish. Standard library only.
"""
import argparse
import datetime
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

RULE_FILES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "SKILL.md")
SNAPSHOT_ITEMS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "skills", "hooks", ".claude")
# Only plain instruction and script files are copied, so credentials never end up in a snapshot.
SNAPSHOT_SUFFIXES = {".md", ".json", ".toml", ".yaml", ".yml", ".py", ".sh", ".ps1", ".js", ".ts"}
SNAPSHOT_SKIP = {"settings.local.json"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", "backups", ".venv", "venv"}
MAX_RULE_LINES = 150

PURPOSE_RE = re.compile(r"\b(because|purpose|why|so that|in order to|çünkü|amaç|amacı\w*|neden\w*)\b", re.I)
BOUNDARY_RE = re.compile(
    r"\b(boundar(?:y|ies)|only|do not|don't|out of scope|constraints?|sınır\w*|dokunma|sadece|yalnız\w*|kapsam\w*)\b", re.I)
DONE_RE = re.compile(
    r"\b(done when|definition of done|verif\w+|tests? pass\w*|before finishing|bitti\w*|doğrula\w*|kontrol et)\b", re.I)
SHOUT_RE = re.compile(r"\b(?:CRITICAL|IMPORTANT|MUST|NEVER|ALWAYS|DO NOT|KESİNLİKLE|ASLA|MUTLAKA|ÇOK ÖNEMLİ)\b")
PART_HELP = {
    "goal": "describe the final output in a full sentence",
    "purpose": "say which decision or problem it serves",
    "boundaries": "name what stays out of scope, with the reason",
    "definition of done": "name the check the agent runs before stopping",
}


def lint_brief(text: str) -> dict:
    parts = {
        "goal": len(text.strip()) >= 40,
        "purpose": bool(PURPOSE_RE.search(text)),
        "boundaries": bool(BOUNDARY_RE.search(text)),
        "definition of done": bool(DONE_RE.search(text)),
    }
    return {"parts": parts, "score": sum(parts.values()), "shouting": sorted(set(SHOUT_RE.findall(text)))}


def cmd_lint(args) -> int:
    if args.file == "-":
        text = sys.stdin.read()
    else:
        path = Path(args.file)
        if not path.is_file():
            sys.exit(f"[ERR] File not found: {path}")
        text = path.read_text(encoding="utf-8")
    res = lint_brief(text)
    for part, ok in res["parts"].items():
        print(f"[OK] {part}" if ok else f"[MISSING] {part}: {PART_HELP[part]}")
    if res["shouting"]:
        print(f"[WARN] Shouting: {', '.join(res['shouting'])}. Say it calmly and give the reason.")
    print(f"Score: {res['score']}/4")
    return 0 if res["score"] == 4 else 1


def _git(*cmd: str) -> str:
    try:
        out = subprocess.run(["git", *cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""
    return out.stdout.rstrip() if out.returncode == 0 else ""


def cmd_handoff(args) -> int:
    out = Path(args.out)
    if out.exists() and not args.force:
        sys.exit(f"[ERR] {out} exists. Use --force to overwrite.")
    in_repo = _git("rev-parse", "--is-inside-work-tree") == "true"
    branch = _git("branch", "--show-current") or "detached HEAD" if in_repo else "not a git repository"
    status = _git("status", "--short") or "working tree clean" if in_repo else "unknown"
    commits = _git("log", "-n", "5", "--oneline") or "none"
    body = f"""# Session Handoff

- **Created:** {datetime.datetime.now():%Y-%m-%d %H:%M}
- **Branch:** {branch}

## Goal and purpose
- **Goal:** {args.goal}
- **Purpose:** [which decision or problem this serves]

## Decisions made
- [decision and reason]

## Tried and rejected
- [approach and why it failed]

## Current state
```text
{status}
```

Recent commits:
```text
{commits}
```

## Next step and definition of done
- **Next step:** [first action for the new session]
- **Done when:** [test or check that proves it]
"""
    out.write_text(body, encoding="utf-8")
    print(f"[OK] {out}  (fill the bracketed lines)")
    return 0


def scan_meeting(text: str) -> tuple:
    decisions, in_decisions = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            in_decisions = bool(re.match(r"^#+\s*(Decisions|Kararlar)\b", line, re.I))
            continue
        item = re.match(r"^\s*[-*]\s+(\S.*)$", line) if in_decisions else None
        if item:
            decisions.append(item.group(1).strip())
    tasks = [t.strip() for t in re.findall(r"^\s*[-*]\s*\[ \]\s*(.+)$", text, re.M)]
    return decisions, tasks


def cmd_meetings(args) -> int:
    folder = Path(args.dir)
    if not folder.is_dir():
        sys.exit(f"[ERR] Folder not found: {folder}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        sys.exit("[ERR] --date must be YYYY-MM-DD")
    files = sorted(folder.rglob(f"*{args.date}*.md"))
    if not files:
        print(f"[INFO] No meeting notes dated {args.date} in {folder}")
        return 0
    total = 0
    for f in files:
        decisions, tasks = scan_meeting(f.read_text(encoding="utf-8"))
        total += len(tasks)
        print(f"## {f.as_posix()}\nDecisions:")
        print("\n".join(f"- {d}" for d in decisions) or "- none marked")
        print("Open tasks:")
        print("\n".join(f"- {t}" for t in tasks) or "- none")
        print()
    print(f"{total} open task(s). Draft what an agent can draft; send nothing without approval.")
    return 0


SKILL_SCAFFOLD = """---
name: {slug}
description: "[what this skill does and which requests should trigger it]"
---

# {title}

## Goal
[the final output]

## Purpose
[which problem it solves and for whom]

## Boundaries
- [boundary], because [reason]

## Done when
- [what the agent verifies before stopping]
"""


def cmd_backlog(args) -> int:
    path = Path(args.file)
    if args.scaffold:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", args.scaffold):
            sys.exit("[ERR] Skill name must start with a lowercase letter and use only lowercase letters, digits and hyphens")
        target = Path(args.skills_dir) / args.scaffold / "SKILL.md"
        if target.exists():
            sys.exit(f"[ERR] {target} exists")
        target.parent.mkdir(parents=True, exist_ok=True)
        title = args.scaffold.replace("-", " ").title()
        target.write_text(SKILL_SCAFFOLD.format(slug=args.scaffold, title=title), encoding="utf-8")
        print(f"[OK] {target}")
        return 0
    if args.add:
        text = path.read_text(encoding="utf-8").rstrip("\n") if path.exists() else "# Backlog\n"
        path.write_text(f"{text}\n- [ ] {args.add}\n", encoding="utf-8")
        print(f"[OK] Added to {path}")
        return 0
    if not path.exists():
        sys.exit(f'[ERR] {path} not found. Create it with --add "task"')
    items = re.findall(r"^\s*[-*]\s*\[ \]\s*(.+)$", path.read_text(encoding="utf-8"), re.M)
    print("\n".join(f"- {i}" for i in items) or "[INFO] Nothing open")
    return 0


def rule_files(root: Path):
    for f in sorted(root.rglob("*.md")):
        if f.name in RULE_FILES and not SKIP_DIRS & set(f.relative_to(root).parts[:-1]):
            yield f


def cmd_audit(args) -> int:
    root = Path(args.dir)
    if not root.is_dir():
        sys.exit(f"[ERR] Folder not found: {root}")
    files = list(rule_files(root))
    if not files:
        print(f"[INFO] No {', '.join(RULE_FILES)} under {root}")
        return 0
    bullets, shouting, over = Counter(), [], 0
    print(f"{'Lines':>6} {'~Tokens':>8}  File")
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        rel = f.relative_to(root).as_posix()
        too_long = len(lines) > args.max_lines
        over += too_long
        print(f"{len(lines):>6} {len(text.encode('utf-8')) // 4:>8}  {rel}{'  <- over limit' if too_long else ''}")
        for n, line in enumerate(lines, 1):
            if SHOUT_RE.search(line):
                shouting.append(f"{rel}:{n}  {line.strip()[:100]}")
            if re.match(r"^\s*[-*]\s+\S", line) and len(line.strip()) > 20:
                bullets[line.strip()] += 1
    dupes = sorted(((c, b) for b, c in bullets.items() if c > 1), reverse=True)
    print(f"\nShouted rules: {len(shouting)}")
    for s in shouting[:args.top]:
        print(f"  {s}")
    print(f"Repeated rules: {len(dupes)}")
    for count, bullet in dupes[:args.top]:
        print(f"  x{count}  {bullet[:100]}")
    print(f"\n{len(files)} file(s), {over} over {args.max_lines} lines. Propose removals; delete nothing without approval.")
    return 1 if over else 0


def cmd_snapshot(args) -> int:
    sources = []
    for item in (Path(i) for i in SNAPSHOT_ITEMS):
        if item.is_file():
            sources.append(item)
        elif item.is_dir():
            sources += [f for f in sorted(item.rglob("*"))
                        if f.is_file() and f.suffix in SNAPSHOT_SUFFIXES and f.name not in SNAPSHOT_SKIP]
    if not sources:
        sys.exit("[ERR] No agent instruction files in this folder")
    dest = Path(args.out) / f"rules-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    for f in sources:
        (dest / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest / f)
    print(f"[OK] {len(sources)} file(s) copied to {dest}")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stdin):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Helpers for delegating work to coding agents")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("lint-brief", help="Check a task brief (exit 1 if a part is missing)")
    s.add_argument("file", nargs="?", default="-", help="Brief file, or - for stdin")
    s.set_defaults(func=cmd_lint)
    s = sub.add_parser("handoff", help="Write a session handoff file")
    s.add_argument("goal")
    s.add_argument("--out", default="HANDOFF.md")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_handoff)
    s = sub.add_parser("scan-meetings", help="List decisions and open tasks from dated notes")
    s.add_argument("dir", nargs="?", default="meetings")
    s.add_argument("--date", default=datetime.date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    s.set_defaults(func=cmd_meetings)
    s = sub.add_parser("backlog", help="List, add to, or scaffold from a backlog")
    s.add_argument("--file", default="backlog.md")
    s.add_argument("--add", metavar="TASK")
    s.add_argument("--scaffold", metavar="SKILL_NAME")
    s.add_argument("--skills-dir", default="skills")
    s.set_defaults(func=cmd_backlog)
    s = sub.add_parser("audit-rules", help="Report bloat in agent instruction files (exit 1 if any is too long)")
    s.add_argument("dir", nargs="?", default=".")
    s.add_argument("--max-lines", type=int, default=MAX_RULE_LINES)
    s.add_argument("--top", type=int, default=20)
    s.set_defaults(func=cmd_audit)
    s = sub.add_parser("snapshot", help="Copy agent instruction files to a dated folder")
    s.add_argument("--out", default="backups")
    s.set_defaults(func=cmd_snapshot)
    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
