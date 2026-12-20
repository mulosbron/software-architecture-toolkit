# Legacy Modernization

Goal: replace or clean up a brittle system in thin vertical slices, without stopping delivery or breaking behavior people rely on.

**Default: Strangler Fig, never a big-bang rewrite.**

## Rank the debt first

Score hotspots by change frequency, complexity and business impact. Ignore cosmetic cleanup. Evidence comes from `check-god-classes`, `check-module-boundaries`, `code_metrics.py`, git history and the incident log. Each item needs a file and line, and an exit criterion that can be measured.

## Migrate one slice

| Phase | Work | Exit criterion |
|---|---|---|
| Understand | Find the seam; list callers, jobs, reports and integrations that use it | The list has an owner |
| Lock | Characterization tests on current behavior, including its quirks | Tests pass on the old path |
| Wrap | Put a facade or shim in front of the old code | No caller changed |
| Build | Implement the slice behind a feature flag | The same tests pass on the new path |
| Compare | Shadow traffic, log differences | Differences explained or fixed |
| Shift | Route a small share, then ramp up | Error rate and latency hold |
| Retire | Announce, wait, delete the old path and flag | No traffic for the agreed period |

Choose a first slice that is small, valuable and low risk. It proves the routing, not the architecture.

## Data

- Expand, migrate, contract: add the new shape, write both, backfill, switch reads, then remove the old one.
- One system owns each record at any time. Two-way sync is a last resort and needs a conflict rule.
- Verify backfills with counts and checksums.

## Framework upgrades

Go one supported major version at a time, with tests green at each step. Read the official migration guide for each version, and separate codemod commits from manual edits.

## Boundaries

- Never mix behavior change and structural refactoring in one pull request.
- Never retire a path without a shim, a deprecation date and a rollback step.
- Cutovers and decommissions get an ADR.

## Done when

Hotspots are ranked with evidence, characterization tests cover the slice before code moves, and rollback has been tried, not just described.
