# Agent Harness Design

A model predicts text. The harness is the deterministic layer around it that supplies context, runs tools, limits loops, stores memory and records what happened. Most reliability problems are harness problems.

## Layers

| Layer | Responsibility | Decide |
|---|---|---|
| Gateway | CLI, desktop, chat apps, scheduled triggers | Who may start a run, and where unattended output goes |
| Working memory | What enters the context for this run | Budget per source |
| Tool loop | Call tools, check results, stop | Step budget, approval gates |
| Persistent memory | Skills, facts, history | What is stored, for how long |
| Observability | Traces, evals, cost | What counts as a healthy run |

## Working memory

Assemble it per run, from most to least stable so that prompt caching works:

- System prompt (`soul.md`): identity, rules, limits.
- Skills relevant to the task, loaded on demand.
- Top matching facts from semantic memory.
- Dated events from episodic memory, when the request refers to the past.
- The conversation and the current request.

Skip retrieval entirely for general knowledge.

## Start a local workspace

```bash
python scripts/harness_init.py --root .hermes
```

Creates `soul.md` and `memories/memory.md` from [`tools/soul-template.md`](../tools/soul-template.md) and [`tools/memory-template.md`](../tools/memory-template.md), plus `skills/`, `logs/trajectories.jsonl` and `state.db`. Existing files are kept. These are reference implementations in plain files and SQLite; keep the interfaces if you move to a framework.

Tool definitions to start from: [`tools/agent-tool-schemas.json`](../tools/agent-tool-schemas.json). They describe interfaces; the handlers are yours to write, with permission checks.

## Tools

- Few tools with clear names and non-overlapping purposes. The description says when to use the tool and when not to.
- Validate arguments in code. Return errors the model can act on.
- Separate read-only tools from tools that change something.
- Return only what the next step needs; offer a way to fetch more.
- Give each agent the narrowest permissions that still complete the task.

## Do not hold the model back

Structure added for an older model can hurt a stronger one. When the model improves, recheck:

- **Rituals:** are forced verification steps and review layers still catching errors?
- **Guidance:** goals and constraints usually age better than fixed step lists.
- **Tools:** do narrow tools and fixed workflows still beat a general one on representative tasks?
- **Resources:** can the agent see the remaining time and budget when they affect its decisions?

Run the same representative tasks with and without each structure. Compare quality, failure modes and cost, then keep or remove it. Background: [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/).

## Done when

Each layer has an owner and a stated limit, unattended output is persisted, and an eval set exists before the first change to prompts or tools.
