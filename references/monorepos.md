# Monorepos

Goal: fast, predictable builds across packages and safe sharing with explicit boundaries.

## Layout

```text
apps/        deployables
packages/    shared libraries with a public entry point
tooling/     shared lint, build and test configuration
```

- Extract shared code only when at least two consumers need identical behavior.
- The dependency graph has no cycles. Apps depend on packages, never on other apps.
- Import packages by name through their entry point. No deep relative imports across package roots.

## Tooling

| Situation | Choice |
|---|---|
| A few packages in one language | Native workspaces (pnpm, npm, uv, Cargo, Go) |
| Slow CI, mainly JavaScript or TypeScript | Turborepo or Nx on top of workspaces |
| Several languages, hermetic builds required, a team to maintain it | Bazel |

Do not introduce Bazel when workspaces plus Turborepo or Nx are enough.

## CI

- Run only affected targets, computed from the dependency graph against the merge base. Run everything on a schedule to catch gaps.
- Use a remote cache. Declare task inputs, outputs and environment variables; undeclared inputs cause wrong cache hits.
- Only trusted branches write to the shared cache.

## Ownership and versions

- `CODEOWNERS` covers every package. Boundary tags or lint rules enforce who may depend on whom.
- `python scripts/arch_tools.py check-module-boundaries <src-dir>` helps when packages are sibling folders and import by path. Workspace imports by package name need the workspace tool's own rules.
- Internal packages move together. Packages published outside the repository follow semantic versioning with change files.

## Done when

Layout, entry points and dependency rules are enforced in CI, affected commands and caching work, and an ADR records ownership and versioning.
