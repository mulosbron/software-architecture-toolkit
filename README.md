# Software Architecture Toolkit

Helps you make architecture decisions and check the ones already made: style, module boundaries, data, APIs, security, delivery and AI agent systems.

It takes positions instead of listing options. The defaults are a modular monolith, PostgreSQL and no message broker. You can overrule any of them, and your reason is recorded.

## Try asking

- "New project: B2B invoicing SaaS, two developers, a demo in six weeks. Set up the architecture."
- "Audit `src/` for architectural problems and rank them."
- "We want to move notifications out of the monolith. Evaluate it and, if it makes sense, plan it."
- "I know the default is PostgreSQL. Use MongoDB; the schema is per tenant and never joined."
- "Can an agent take over our weekly status report? Score it and draft a blueprint."

## Install

```bash
git clone https://github.com/mulosbron/software-architecture-toolkit ~/.claude/skills/software-architecture-toolkit
```

This is the Claude Code skills folder. For another agent that reads `SKILL.md`, clone into its skills folder instead. Then describe your task in plain language: [SKILL.md](SKILL.md) picks the mode and the agents.

## Modes

| Mode | Use it when | You get |
|---|---|---|
| **A: Design** | You are starting a system or a large change | A confirmed style first, then modules, data, APIs, security and delivery |
| **B: Audit** | You have a system to review | Evidence from scripts, parallel reviews and one ranked report |

## Agents

| Agent | Use it for |
|---|---|
| [architecture-strategist](agents/architecture-strategist.md) | Style, tradeoffs and whether microservices are justified |
| [domain-and-module-designer](agents/domain-and-module-designer.md) | Modules, domain-driven design, clean architecture and monorepos |
| [data-and-integration-architect](agents/data-and-integration-architect.md) | Storage, APIs, messaging, idempotency and capacity |
| [security-and-privacy-architect](agents/security-and-privacy-architect.md) | Threat models, trust boundaries and personal data |
| [code-structure-auditor](agents/code-structure-auditor.md) | Code structure, patterns, metrics, refactoring and modernization |
| [delivery-and-platform-engineer](agents/delivery-and-platform-engineer.md) | Containers, Kubernetes, CI/CD and rollback |
| [architecture-documentarian](agents/architecture-documentarian.md) | Decision records and C4 diagrams |
| [agent-systems-architect](agents/agent-systems-architect.md) | Agent harness, memory, loops, delegation and evaluation |
| [ai-workflow-designer](agents/ai-workflow-designer.md) | AI workflows, context systems, briefs, handoffs and connectors |
| [architecture-report-synthesizer](agents/architecture-report-synthesizer.md) | Merging audit findings into one report |

## What's inside

| Folder | Contents |
|---|---|
| `agents/` | Ten specialist prompts |
| `references/` | Guides with a default, its boundaries and a definition of done |
| `scripts/` | Decision records, metrics, scaffolds, agent memory and evaluation |
| `tools/` | Brief and finding schemas, document templates and example configurations |

## References

| Topic | Guides |
|---|---|
| Foundations | [architecture-workflow-and-boundaries](references/architecture-workflow-and-boundaries.md), [architecture-styles-and-tradeoffs](references/architecture-styles-and-tradeoffs.md), [adrs-and-c4](references/adrs-and-c4.md) |
| Structure | [modular-monoliths-and-clean-architecture](references/modular-monoliths-and-clean-architecture.md), [domain-driven-design](references/domain-driven-design.md), [monorepos](references/monorepos.md) |
| Data and integration | [data-storage-and-messaging](references/data-storage-and-messaging.md), [api-styles-and-protection](references/api-styles-and-protection.md), [cqrs-events-and-sagas](references/cqrs-events-and-sagas.md), [idempotency-and-money](references/idempotency-and-money.md), [anonymous-auth-and-mobile-backends](references/anonymous-auth-and-mobile-backends.md), [resume-state-sync](references/resume-state-sync.md) |
| Risk and delivery | [threats-and-privacy](references/threats-and-privacy.md), [containers-and-delivery](references/containers-and-delivery.md), [client-api-protection-and-cost-control](references/client-api-protection-and-cost-control.md), [reverse-proxy-hardening](references/reverse-proxy-hardening.md) |
| Code health | [solid-and-design-patterns](references/solid-and-design-patterns.md), [code-metrics-and-refactoring](references/code-metrics-and-refactoring.md), [legacy-modernization](references/legacy-modernization.md), [agent-friendly-codebases](references/agent-friendly-codebases.md) |
| Agent systems | [agent-harness-design](references/agent-harness-design.md), [agent-memory](references/agent-memory.md), [agent-loops-and-delegation](references/agent-loops-and-delegation.md), [agent-evaluation](references/agent-evaluation.md) |
| AI workflows | [ai-factories](references/ai-factories.md), [context-systems](references/context-systems.md), [manager-workflows](references/manager-workflows.md), [connectors-and-repo-launch](references/connectors-and-repo-launch.md) |

## Templates and data

- **Schemas:** `architecture-brief.schema.json` (Mode A), `architecture-finding.schema.json` (Mode B), `agent-tool-schemas.json` and `manager-tool-schemas.json` (function-calling definitions).
- **Templates:** `brief-template.md`, `handoff-template.md`, `meeting-note-template.md`, `backlog-template.md`, `soul-template.md`, `memory-template.md`.
- **Examples:** `factory-blueprint-example.md`, `claude-desktop-config-example.json`, `claude-settings-hooks-example.json`.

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

## Requirements

- Python 3.9 or later, standard library only.
- Bash for the three shell scripts (Git Bash works on Windows).
- Optional: Claude Code for delegation and repository launch, PlantUML for diagrams, Docker and kubectl for the delivery scaffolds, an Anthropic API key for `skill_api_runner.py`.

## Limits

- Static checks are leads, not verdicts. Boundary checks read import lines, and code metrics count complexity per file.
- Scaffolds contain placeholders, example limits and base image versions that need review.
- The memory, tracing and consolidation scripts are small local reference implementations, not a production platform.
- `skill_api_runner.py` and headless Claude Code runs send content to Anthropic and are billed.
- Product menus, model names and API parameters change. Check current documentation.

## Related toolkits

- [database-engineering-toolkit](https://github.com/mulosbron/database-engineering-toolkit): schemas, queries and migrations
- [quality-engineering-toolkit](https://github.com/mulosbron/quality-engineering-toolkit): test strategy, code review and quality audits
- [design-engineering-toolkit](https://github.com/mulosbron/design-engineering-toolkit): UI, UX, design systems and motion

## Credits

This toolkit condenses an earlier collection of 26 architecture and agent skills. The guides are rewritten summaries.

- AI factories and context systems follow Notion's "A New Shape for Work".
- "Unhobbling agent harnesses", Claude blog: https://claude.dev/blog/unhobbling-agent-harnesses/
- C4 model by Simon Brown: https://c4model.com, with C4-PlantUML: https://github.com/plantuml-stdlib/C4-PlantUML
- The agent harness workspace layout follows the conventions of Hermes Agent.
