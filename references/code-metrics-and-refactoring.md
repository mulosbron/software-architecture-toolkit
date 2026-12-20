# Code Metrics and Refactoring

## Measure

```bash
python scripts/code_metrics.py <dir>                              # language summary and hotspots
python scripts/code_metrics.py <dir> --max-cc 25 --max-sloc 500   # exit 1 above a threshold, for CI
python scripts/code_metrics.py <dir> --ext .py,.ts --json         # scoped, machine-readable
python scripts/code_metrics.py --list-languages
```

| Metric | Meaning |
|---|---|
| PLOC | All physical lines |
| SLOC | Lines containing code |
| LLOC | Logical statements, without lone braces |
| CLOC, BLOC | Comment-only lines, blank lines |
| CC | Decision points plus one |

Reading the numbers:

- **CC is counted per file, not per function.** A file with many small functions scores high without being complex. Compare files of similar size, then open the file.
- Counting is lexical, so treat values as approximate. `switch` and `case` both count.
- Metrics rank where to look. They do not prove a problem.
- Dependency, build and hidden directories are excluded by default; add more with `--exclude`.

Combine complexity with change frequency. A complex file nobody edits can wait:

```bash
git log --since="6 months ago" --name-only --pretty=format: | sort | uniq -c | sort -rn | head -20
```

## Find oversized classes

`python scripts/arch_tools.py check-god-classes <dir> --threshold 400` exits 1 and lists candidates. Class length is the span from one declaration to the next, so nested and trailing code is included.

## Split a class safely

Goal: the class becomes a thin coordinator and each extracted concern can be tested alone. Behavior does not change.

- Write characterization tests first. No tests, no refactor.
- Extract one responsibility at a time and run the tests after each.
- Use Strategy for a conditional only where the list of variants is really growing.
- Inject the extracted units through the constructor; remove `new` from the coordinator.
- No feature changes in the same pull request.
- Stop and ask if an extraction would change a public API.

## Done when

Every size or complexity claim cites a path and a measured number. After a split, the file is under the threshold, existing tests pass unchanged and each new unit has at least one direct test.
