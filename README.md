# Software Architecture Toolkit

A **ten-agent toolkit** for software architecture: choosing a style, drawing module boundaries, data and API decisions, security and privacy, code structure, delivery, decision records, and the design of AI agents and agent-run workflows.

It works in two modes. **Mode A** designs something new from a short brief and confirms the style before the rest follows. **Mode B** audits an existing system: local scripts collect evidence, specialists review in parallel and return JSON findings, and a synthesizer turns them into one ranked report.

The guides take positions instead of explaining concepts a model already knows: a default (PostgreSQL, modular monolith, no broker), the boundaries around it, and a definition of done. You can overrule any default; the agent proceeds and records your reason in an ADR.

## Repository structure

```text
software-architecture-toolkit/
├── SKILL.md
├── README.md
├── agents/       Ten specialist Markdown prompts
├── references/   23 flat guides
├── scripts/      Flat Python and shell utilities, with tests
└── tools/        Flat schemas, templates and example configs
```

There are no nested subdirectories under `agents/`, `references/`, `scripts/` or `tools/`.

## Agent map

| Agent | Focus |
|---|---|
| `agents/architecture-strategist.md` | Style, tradeoffs, the microservices gate |
| `agents/domain-and-module-designer.md` | Modules, DDD, clean architecture, monorepo layout |
| `agents/data-and-integration-architect.md` | Storage, APIs, messaging, CQRS, idempotency, capacity |
| `agents/security-and-privacy-architect.md` | STRIDE, trust boundaries, personal data |
| `agents/code-structure-auditor.md` | SOLID, patterns, metrics, refactoring, modernization |
| `agents/delivery-and-platform-engineer.md` | Containers, Kubernetes, CI/CD, rollback |
| `agents/architecture-documentarian.md` | ADRs and C4 diagrams |
| `agents/agent-systems-architect.md` | Agent harness, memory, loops, delegation, evals |
| `agents/ai-workflow-designer.md` | AI factories, context systems, briefs, handoffs, connectors |
| `agents/architecture-report-synthesizer.md` | One verified, ranked report |

Start at [`SKILL.md`](SKILL.md) for routing, both modes, the table of defaults and shared constraints. Each agent's front matter lists its references, scripts and tools.

## Example prompts

> New project: B2B invoicing SaaS, two developers, a demo in six weeks. Set up the architecture.

> Audit `src/` for architectural problems and rank them.

> We want to move notifications out of the monolith. Evaluate it and, if it makes sense, plan it.

> I know the default is PostgreSQL. Use MongoDB; the schema is per tenant and never joined.

> Can an agent take over our weekly status report? Score it and draft a blueprint.

## References

| Area | Guides |
|---|---|
| Foundations | `architecture-workflow-and-boundaries.md`, `architecture-styles-and-tradeoffs.md`, `adrs-and-c4.md` |
| Structure | `modular-monoliths-and-clean-architecture.md`, `domain-driven-design.md`, `monorepos.md` |
| Data and integration | `data-storage-and-messaging.md`, `api-styles-and-protection.md`, `cqrs-events-and-sagas.md`, `idempotency-and-money.md` |
| Risk and delivery | `threats-and-privacy.md`, `containers-and-delivery.md` |
| Code health | `solid-and-design-patterns.md`, `code-metrics-and-refactoring.md`, `legacy-modernization.md` |
| Agent systems | `agent-harness-design.md`, `agent-memory.md`, `agent-loops-and-delegation.md`, `agent-evaluation.md` |
| AI workflows | `ai-factories.md`, `context-systems.md`, `manager-workflows.md`, `connectors-and-repo-launch.md` |

## Scripts

Run them from the root of your project, for example `python <toolkit>/scripts/arch_tools.py adr-list`.

| Script | Commands |
|---|---|
| `scripts/arch_tools.py` | `adr-new <title>`, `adr-list`, `adr-supersede <id> <title>`, `init-c4 --level context\|container\|component --name X`, `check-god-classes <dir> [--threshold N]`, `check-module-boundaries <src> [--shared NAME]` |
| `scripts/code_metrics.py` | `<path> [--ext .py,.ts] [--exclude dirs] [--top N] [--all-files] [--json] [--max-cc N] [--max-sloc N]`, `--list-languages` |
| `scripts/capacity_calculator.py` | `--dau N --reads N --writes N [--bytes-per-write N] [--bytes-per-read N] [--peak-factor N] [--years N] [--replicas N] [--json]` |
| `scripts/devops_tools.py` | `init-docker [--stack node\|python\|go\|java] [--port N]`, `init-k8s <service> [--replicas N] [--port N]`, `init-pipeline [--provider github\|gitlab]`; all accept `--force` |
| `scripts/harness_init.py` | `[--root DIR]` |
| `scripts/memory_store.py` | `[--root DIR] remember --fact F [--category C]`, `log-episode --session S --content C [--role R]`, `recall --query Q [--top-k N]` |
| `scripts/memory_consolidate.py` | `[--root DIR] [--threshold N] [--force]` |
| `scripts/skill_manager.py` | `[--root DIR] create --name N --description D`, `list`, `check-trigger --tool-calls N --succeeded` |
| `scripts/trace_eval.py` | Importable tracer; running it directly prints a demo |
| `scripts/eval_report.py` | `[--logs FILE] [--latency-sla-ms N] [--token-budget N]` |
| `scripts/job_runner.py` | `--name N --cmd C [--interval S] [--max-runs N] [--log FILE]` |
| `scripts/factory_blueprint.py` | `check --name N [--describe TEXT] [--<trait> yes\|no] [--json]`, `blueprint --name N [--out FILE]` |
| `scripts/manager_tools.py` | `lint-brief <file>`, `handoff <goal>`, `scan-meetings [dir] [--date D]`, `backlog [--add T] [--scaffold NAME]`, `audit-rules [dir]`, `snapshot` |
| `scripts/skill_api_runner.py` | `--skill FILE --prompt P [--model M] [--effort low\|medium\|high] [--dry-run]` |
| `scripts/delegate_claude_cli.sh` | `"<task>"` |
| `scripts/permission_notify_hook.sh` | `"<title>" "<message>"` |
| `scripts/github_claude_launcher.sh` | `<repo-url> [target-dir]` |
| `scripts/validate_toolkit.py` | Layout, front matter, heading and link checks for this repository |
| `scripts/test_toolkit.py` | `python -m unittest scripts/test_toolkit.py -v` |

`check-*`, `lint-brief`, `audit-rules` and the `--max-*` thresholds exit 1 when they find something, so they work in CI. Scaffolds do not overwrite without `--force`.

## Tools

- **Schemas:** `architecture-brief.schema.json` (Mode A), `architecture-finding.schema.json` (Mode B), `agent-tool-schemas.json` and `manager-tool-schemas.json` (function-calling definitions).
- **Templates:** `brief-template.md`, `handoff-template.md`, `meeting-note-template.md`, `backlog-template.md`, `soul-template.md`, `memory-template.md`.
- **Examples:** `factory-blueprint-example.md`, `claude-desktop-config-example.json`, `claude-settings-hooks-example.json`.

## Requirements

- Python 3.9 or later, standard library only.
- Bash for the three shell scripts (Git Bash works on Windows).
- Optional: Claude Code for delegation and repository launch, PlantUML for diagrams, Docker and kubectl for the delivery scaffolds, an Anthropic API key for `skill_api_runner.py`.

## Limitations

- Static checks are leads, not verdicts. Boundary checks read import lines, and code metrics count complexity per file.
- Scaffolds contain placeholders, example limits and base image versions that need review.
- The memory, tracing and consolidation scripts are small local reference implementations, not a production platform.
- `skill_api_runner.py` and headless Claude Code runs send content to Anthropic and are billed.
- Product menus, model names and API parameters change. Check current documentation.

## Credits and sources

This toolkit condenses an earlier collection of 26 architecture and agent skills. The guides are rewritten summaries.

- AI factories and context systems follow Notion's "A New Shape for Work".
- "Unhobbling agent harnesses", Claude blog: https://claude.dev/blog/unhobbling-agent-harnesses/
- C4 model by Simon Brown: https://c4model.com, with C4-PlantUML: https://github.com/plantuml-stdlib/C4-PlantUML
- The agent harness workspace layout follows the conventions of Hermes Agent.
