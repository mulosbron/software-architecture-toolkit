"""Multi-language code metrics CLI: PLOC, SLOC, CLOC, BLOC, LLOC, and Cyclomatic Complexity."""
import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

SKIP_DIRS = {
    "node_modules", ".git", ".hg", ".svn", "vendor", "dist", "build",
    "target", "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache",
    ".pytest_cache", "bin", "obj", "out", "coverage", ".next", ".nuxt",
}

STRUCTURAL_ONLY = frozenset({"{", "}", "};", "},", "(", ")", ");", "]", "];", "end", "fi", "done", "esac", "then", "do", "else:"})

# Standard McCabe branching keywords across language families
C_BRANCHES = ("if", "else if", "for", "while", "case", "catch", "switch")
PY_BRANCHES = ("if", "elif", "for", "while", "except", "case")
SH_BRANCHES = ("if", "elif", "for", "while", "until", "case")
FUNC_BRANCHES = ("if", "then", "case", "match", "when", "with", "unless", "cond", "rescue")


@dataclass(frozen=True)
class LanguageSpec:
    """Lexical specification for a programming or scripting language."""
    name: str
    extensions: Tuple[str, ...]
    line_comments: Tuple[str, ...] = ("//",)
    block_comments: Tuple[Tuple[str, str], ...] = (("/*", "*/"),)
    nested_block: bool = False
    triple_quotes: bool = False
    strings: Tuple[str, ...] = ('"', "'")
    branches: Tuple[str, ...] = C_BRANCHES
    bool_ops: Tuple[str, ...] = ("&&", "||", "?:")
    semicolon_stmts: bool = True
    case_insensitive: bool = False


LANGUAGES: Tuple[LanguageSpec, ...] = (
    LanguageSpec("Python", (".py", ".pyw", ".pyi"), ("#",), (), False, True, ('"', "'"), PY_BRANCHES, ("and", "or"), False),
    LanguageSpec("JavaScript", (".js", ".mjs", ".cjs", ".jsx"), ("//",), (("/*", "*/"),), False, False, ('"', "'", "`"), C_BRANCHES, ("&&", "||", "??", "?"), True),
    LanguageSpec("TypeScript", (".ts", ".mts", ".cts", ".tsx"), ("//",), (("/*", "*/"),), False, False, ('"', "'", "`"), C_BRANCHES, ("&&", "||", "??", "?"), True),
    LanguageSpec("C", (".c", ".h"), ("//",), (("/*", "*/"),), False, False, ('"', "'"), C_BRANCHES, ("&&", "||", "?"), True),
    LanguageSpec("C++", (".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx"), ("//",), (("/*", "*/"),), False, False, ('"', "'"), C_BRANCHES, ("&&", "||", "?"), True),
    LanguageSpec("C#", (".cs",), ("//",), (("/*", "*/"),), False, False, ('"', "'"), C_BRANCHES + ("foreach",), ("&&", "||", "??", "?"), True),
    LanguageSpec("Java", (".java",), ("//",), (("/*", "*/"),), False, True, ('"', "'"), C_BRANCHES, ("&&", "||", "?"), True),
    LanguageSpec("Go", (".go",), ("//",), (("/*", "*/"),), False, False, ('"', "'", "`"), ("if", "for", "case", "select"), ("&&", "||"), False),
    LanguageSpec("Rust", (".rs",), ("//",), (("/*", "*/"),), True, False, ('"',), ("if", "for", "while", "loop", "match"), ("&&", "||"), True),
    LanguageSpec("Swift", (".swift",), ("//",), (("/*", "*/"),), True, True, ('"',), C_BRANCHES + ("guard", "repeat"), ("&&", "||", "??", "?"), False),
    LanguageSpec("Kotlin", (".kt", ".kts"), ("//",), (("/*", "*/"),), True, True, ('"', "'"), ("if", "for", "while", "when", "catch"), ("&&", "||", "?:"), False),
    LanguageSpec("Scala", (".scala", ".sc"), ("//",), (("/*", "*/"),), True, True, ('"', "'"), ("if", "for", "while", "match", "case", "catch"), ("&&", "||"), False),
    LanguageSpec("Dart", (".dart",), ("//",), (("/*", "*/"),), False, True, ('"', "'"), C_BRANCHES, ("&&", "||", "??", "?"), True),
    LanguageSpec("PHP", (".php",), ("//", "#"), (("/*", "*/"),), False, False, ('"', "'"), C_BRANCHES + ("elseif", "foreach"), ("&&", "||", "??", "?"), True),
    LanguageSpec("Ruby", (".rb", ".rake"), ("#",), (("=begin", "=end"),), False, False, ('"', "'"), ("if", "elsif", "unless", "while", "until", "for", "when", "rescue"), ("&&", "||", "and", "or"), False),
    LanguageSpec("GDScript", (".gd",), ("#",), (), False, True, ('"', "'"), ("if", "elif", "for", "while", "match"), ("and", "or", "&&", "||"), False),
    LanguageSpec("Shell", (".sh", ".bash", ".zsh"), ("#",), (), False, False, ('"', "'"), SH_BRANCHES, ("&&", "||"), False),
    LanguageSpec("PowerShell", (".ps1", ".psm1", ".psd1"), ("#",), (("<#", "#>"),), False, False, ('"', "'"), ("if", "elseif", "for", "foreach", "while", "switch", "catch"), ("-and", "-or"), False),
    LanguageSpec("Perl", (".pl", ".pm"), ("#",), (("=pod", "=cut"),), False, False, ('"', "'"), ("if", "elsif", "unless", "for", "foreach", "while", "until"), ("&&", "||", "and", "or"), True),
    LanguageSpec("Lua", (".lua",), ("--",), (("--[[", "]]"),), False, False, ('"', "'"), ("if", "elseif", "for", "while", "repeat"), ("and", "or"), False),
    LanguageSpec("SQL", (".sql",), ("--",), (("/*", "*/"),), False, False, ("'", '"'), ("if", "when", "case", "while", "loop"), ("and", "or"), True, True),
    LanguageSpec("R", (".r", ".R"), ("#",), (), False, False, ('"', "'"), ("if", "else if", "for", "while", "repeat"), ("&&", "||"), False),
    LanguageSpec("Elixir", (".ex", ".exs"), ("#",), (), False, True, ('"', "'"), FUNC_BRANCHES + ("for",), ("&&", "||", "and", "or"), False),
    LanguageSpec("Erlang", (".erl", ".hrl"), ("%",), (), False, False, ('"',), ("if", "case", "receive", "try", "catch", "when"), ("andalso", "orelse"), False),
    LanguageSpec("Haskell", (".hs", ".lhs"), ("--",), (("{-", "-}"),), True, False, ('"', "'"), ("if", "case", "of"), ("&&", "||"), False),
    LanguageSpec("OCaml/F#", (".ml", ".mli", ".fs", ".fsi", ".fsx"), ("//",), (("(*", "*)"),), True, False, ('"',), ("if", "elif", "match", "with", "for", "while", "try"), ("&&", "||"), False),
    LanguageSpec("Julia", (".jl",), ("#",), (("#=", "=#"),), True, True, ('"',), ("if", "elseif", "for", "while", "catch"), ("&&", "||"), False),
    LanguageSpec("Nim", (".nim",), ("#",), (("#[", "]#"),), True, True, ('"',), ("if", "elif", "for", "while", "case", "except"), ("and", "or"), False),
    LanguageSpec("Zig", (".zig",), ("//",), (), False, False, ('"',), ("if", "for", "while", "switch", "catch"), ("and", "or"), True),
    LanguageSpec("Solidity", (".sol",), ("//",), (("/*", "*/"),), False, False, ('"', "'"), ("if", "for", "while"), ("&&", "||", "?"), True),
    LanguageSpec("Clojure", (".clj", ".cljs", ".cljc"), (";",), (), False, False, ('"',), ("if", "when", "cond", "case", "loop", "for"), ("and", "or"), False),
    LanguageSpec("Lisp/Scheme", (".lisp", ".lsp", ".scm", ".rkt"), (";",), (("#|", "|#"),), True, False, ('"',), ("if", "when", "unless", "cond", "case", "loop"), ("and", "or"), False),
    LanguageSpec("Fortran", (".f90", ".f95", ".f03", ".f08", ".f"), ("!",), (), False, False, ('"', "'"), ("if", "elseif", "do", "select", "case"), (".and.", ".or."), False, True),
    LanguageSpec("Pascal", (".pas", ".dpr"), ("//",), (("{", "}"), ("(*", "*)")), False, False, ("'",), ("if", "for", "while", "repeat", "case"), ("and", "or"), True, True),
    LanguageSpec("VB", (".vb", ".vbs"), ("'",), (), False, False, ('"',), ("if", "elseif", "for", "while", "select", "case", "catch"), ("and", "or", "andalso", "orelse"), False, True),
    LanguageSpec("Groovy", (".groovy",), ("//",), (("/*", "*/"),), False, True, ('"', "'"), C_BRANCHES, ("&&", "||", "?:"), True),
    LanguageSpec("Objective-C", (".m", ".mm"), ("//",), (("/*", "*/"),), False, False, ('"', "'"), C_BRANCHES, ("&&", "||", "?"), True),
    LanguageSpec("Shader", (".glsl", ".vert", ".frag", ".hlsl", ".wgsl"), ("//",), (("/*", "*/"),), False, False, ('"',), ("if", "for", "while", "switch", "case"), ("&&", "||", "?"), True),
    LanguageSpec("HTML/XML", (".html", ".htm", ".xml", ".svg", ".vue", ".svelte", ".astro"), (), (("<!--", "-->"),), False, False, ('"', "'"), (), (), False),
    LanguageSpec("CSS/SCSS", (".css", ".scss", ".less"), ("//",), (("/*", "*/"),), False, False, ('"', "'"), ("@if", "@else", "@for", "@each", "@while"), (), True),
)

EXT_MAP: Dict[str, LanguageSpec] = {}
for _spec in LANGUAGES:
    for _ext in _spec.extensions:
        EXT_MAP[_ext.lower()] = _spec


def _strip_comments_and_strings(text: str, spec: LanguageSpec) -> List[Tuple[str, bool]]:
    """Return list of (code_without_comments_or_strings, had_comment) per physical line."""
    lines = text.splitlines()
    out: List[Tuple[str, bool]] = []
    block_stack: List[str] = []  # stores expected closing delimiter
    in_triple: Optional[str] = None

    for raw in lines:
        n = len(raw)
        i = 0
        buf: List[str] = []
        had_comment = False

        while i < n:
            if in_triple:
                if raw.startswith(in_triple, i):
                    in_triple = None
                    buf.append(" ")
                    i += 3
                elif raw[i] == "\\" and i + 1 < n:
                    i += 2
                else:
                    i += 1
                continue

            if block_stack:
                end_tok = block_stack[-1]
                had_comment = True
                if spec.nested_block:
                    matched_open = False
                    for b_start, b_end in spec.block_comments:
                        if raw.startswith(b_start, i):
                            block_stack.append(b_end)
                            i += len(b_start)
                            matched_open = True
                            break
                    if matched_open:
                        continue
                if raw.startswith(end_tok, i):
                    block_stack.pop()
                    i += len(end_tok)
                else:
                    i += 1
                continue

            # Check triple quotes (Python, Swift, Kotlin, Dart, etc.)
            if spec.triple_quotes and (raw.startswith('"""', i) or raw.startswith("'''", i)):
                in_triple = raw[i:i + 3]
                buf.append('""')
                i += 3
                continue

            # Check block comment start
            matched_block = False
            for b_start, b_end in spec.block_comments:
                if raw.startswith(b_start, i):
                    block_stack.append(b_end)
                    had_comment = True
                    i += len(b_start)
                    matched_block = True
                    break
            if matched_block:
                continue

            # Check line comment start
            matched_line = False
            for lc in spec.line_comments:
                if raw.startswith(lc, i):
                    had_comment = True
                    i = n
                    matched_line = True
                    break
            if matched_line:
                break

            # Check single-line string literals (replace contents with space so branches inside strings are ignored)
            ch = raw[i]
            if ch in spec.strings:
                quote = ch
                buf.append(quote)
                i += 1
                while i < n:
                    if raw[i] == "\\" and i + 1 < n:
                        i += 2
                    elif raw[i] == quote:
                        buf.append(quote)
                        i += 1
                        break
                    else:
                        i += 1
                continue

            buf.append(ch)
            i += 1

        out.append(("".join(buf).strip(), had_comment))
    return out


def _compile_branch_regex(spec: LanguageSpec) -> Optional[re.Pattern]:
    parts: List[str] = []
    for kw in spec.branches:
        if kw.startswith("@"):
            parts.append(re.escape(kw) + r"\b")
        else:
            parts.append(r"\b" + re.escape(kw) + r"\b")
    for op in spec.bool_ops:
        if op.isalpha() or op.startswith("-"):
            parts.append(r"(?<!\w)" + re.escape(op) + r"(?!\w)")
        elif op == "?":
            parts.append(r"\?(?![.?])")
        else:
            parts.append(re.escape(op))
    if not parts:
        return None
    flags = re.IGNORECASE if spec.case_insensitive else 0
    return re.compile("|".join(parts), flags)


BRANCH_REGEX_CACHE: Dict[str, Optional[re.Pattern]] = {}


def analyze_file(path: str, spec: LanguageSpec) -> Dict[str, object]:
    """Compute PLOC, BLOC, CLOC, SLOC, LLOC, and Cyclomatic Complexity for one file."""
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        text = fh.read()

    raw_lines = text.splitlines()
    ploc = len(raw_lines)
    bloc = sum(1 for ln in raw_lines if not ln.strip())

    stripped = _strip_comments_and_strings(text, spec)
    sloc = sum(1 for code, _ in stripped if code)
    cloc = sum(1 for idx, (code, had_c) in enumerate(stripped) if not code and had_c and raw_lines[idx].strip())

    logical_lines: List[str] = []
    for code, _ in stripped:
        if not code or code in STRUCTURAL_ONLY:
            continue
        if spec.semicolon_stmts and ";" in code and not re.match(r"^(?:for|while)\b", code):
            parts = [p.strip() for p in code.split(";") if p.strip() and p.strip() not in STRUCTURAL_ONLY]
            logical_lines.extend(parts)
        else:
            logical_lines.append(code)

    lloc = len(logical_lines)

    if spec.name not in BRANCH_REGEX_CACHE:
        BRANCH_REGEX_CACHE[spec.name] = _compile_branch_regex(spec)
    bre = BRANCH_REGEX_CACHE[spec.name]

    decisions = 0
    if bre is not None:
        for stmt in logical_lines:
            decisions += len(bre.findall(stmt))
    cc = decisions + 1

    return {
        "path": path,
        "language": spec.name,
        "ploc": ploc,
        "bloc": bloc,
        "cloc": cloc,
        "sloc": sloc,
        "lloc": lloc,
        "cc": cc,
    }


def _collect_files(target: str, include_exts: Optional[set], exclude_dirs: set) -> List[Tuple[str, LanguageSpec]]:
    if os.path.isfile(target):
        ext = os.path.splitext(target)[1].lower()
        spec = EXT_MAP.get(ext)
        if not spec:
            return []
        return [(target, spec)]

    found: List[Tuple[str, LanguageSpec]] = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith(".")]
        for fname in sorted(files):
            lower = fname.lower()
            if lower.endswith((".min.js", ".min.css", ".min.mjs", ".min.cjs")):
                continue
            ext = os.path.splitext(fname)[1].lower()
            if include_exts and ext not in include_exts:
                continue
            spec = EXT_MAP.get(ext)
            if spec:
                found.append((os.path.join(root, fname), spec))
    return found


def _print_table(results: List[Dict[str, object]], top: int, show_all: bool) -> None:
    by_lang: Dict[str, Dict[str, int]] = {}
    for r in results:
        lang = str(r["language"])
        agg = by_lang.setdefault(lang, {"files": 0, "ploc": 0, "sloc": 0, "cloc": 0, "bloc": 0, "lloc": 0, "cc_sum": 0, "cc_max": 0})
        agg["files"] += 1
        agg["ploc"] += int(r["ploc"])
        agg["sloc"] += int(r["sloc"])
        agg["cloc"] += int(r["cloc"])
        agg["bloc"] += int(r["bloc"])
        agg["lloc"] += int(r["lloc"])
        cc = int(r["cc"])
        agg["cc_sum"] += cc
        if cc > agg["cc_max"]:
            agg["cc_max"] = cc

    print(f"{'Language':<14} {'Files':>6} {'PLOC':>8} {'SLOC':>8} {'LLOC':>8} {'CLOC':>7} {'BLOC':>7} {'MaxCC':>6}")
    print("-" * 70)
    totals = {"files": 0, "ploc": 0, "sloc": 0, "lloc": 0, "cloc": 0, "bloc": 0, "cc_max": 0}
    for lang, agg in sorted(by_lang.items(), key=lambda kv: kv[1]["sloc"], reverse=True):
        print(
            f"{lang:<14} {agg['files']:>6d} {agg['ploc']:>8d} {agg['sloc']:>8d} "
            f"{agg['lloc']:>8d} {agg['cloc']:>7d} {agg['bloc']:>7d} {agg['cc_max']:>6d}"
        )
        for k in ("files", "ploc", "sloc", "lloc", "cloc", "bloc"):
            totals[k] += agg[k]
        totals["cc_max"] = max(totals["cc_max"], agg["cc_max"])

    print("-" * 70)
    print(
        f"{'TOTAL':<14} {totals['files']:>6d} {totals['ploc']:>8d} {totals['sloc']:>8d} "
        f"{totals['lloc']:>8d} {totals['cloc']:>7d} {totals['bloc']:>7d} {totals['cc_max']:>6d}"
    )

    ranked = sorted(results, key=lambda r: (int(r["cc"]), int(r["sloc"])), reverse=True)
    subset = ranked if show_all else ranked[:top]
    if subset:
        label = "All files" if show_all else f"Top {len(subset)} complexity hotspots"
        print(f"\n{label}:")
        print(f"{'CC':>5} {'SLOC':>7} {'LLOC':>7}  {'Lang':<12} Path")
        for r in subset:
            print(f"{int(r['cc']):>5d} {int(r['sloc']):>7d} {int(r['lloc']):>7d}  {str(r['language']):<12} {r['path']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-language code metrics analyzer (PLOC, SLOC, LLOC, CLOC, BLOC, CC)")
    parser.add_argument("target", nargs="?", default=".", help="File or directory to analyze (default: .)")
    parser.add_argument("--ext", help="Comma-separated extensions to include, e.g. .py,.ts")
    parser.add_argument("--exclude", help="Comma-separated directory names to exclude")
    parser.add_argument("--top", type=int, default=10, help="Number of complexity hotspots to display (default: 10)")
    parser.add_argument("--all-files", action="store_true", help="Show metrics for every analyzed file")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--max-cc", type=int, default=0, help="Exit 1 if any file exceeds this Cyclomatic Complexity")
    parser.add_argument("--max-sloc", type=int, default=0, help="Exit 1 if any file exceeds this SLOC")
    parser.add_argument("--list-languages", action="store_true", help="List supported languages and extensions")
    args = parser.parse_args()

    if args.list_languages:
        for spec in LANGUAGES:
            print(f"{spec.name:<14} {', '.join(spec.extensions)}")
        return

    if not os.path.exists(args.target):
        sys.exit(f"[ERR] Target not found: {args.target}")

    include_exts = {e.strip().lower() if e.strip().startswith(".") else "." + e.strip().lower() for e in args.ext.split(",") if e.strip()} if args.ext else None
    exclude_dirs = set(SKIP_DIRS)
    if args.exclude:
        exclude_dirs.update(d.strip() for d in args.exclude.split(",") if d.strip())

    files = _collect_files(args.target, include_exts, exclude_dirs)
    if not files:
        sys.exit(f"[ERR] No supported source files found under {args.target}")

    results = [analyze_file(path, spec) for path, spec in files]

    violations = []
    if args.max_cc > 0:
        violations.extend(r for r in results if int(r["cc"]) > args.max_cc)
    if args.max_sloc > 0:
        violations.extend(r for r in results if int(r["sloc"]) > args.max_sloc)

    if args.json:
        print(json.dumps({"files": results, "violations": len(violations)}, indent=2))
    else:
        _print_table(results, args.top, args.all_files)
        if violations:
            print(f"\n[WARN] {len(violations)} threshold violation(s) found.")

    if violations:
        sys.exit(1)


if __name__ == "__main__":
    main()
