# Agent Memory

Three stores with different jobs:

| Store | Holds | Format here | Retrieval |
|---|---|---|---|
| Procedural | How to do things: workflows, style rules | `skills/<category>/<name>/SKILL.md` | By name or intent, on demand |
| Semantic | Durable facts, preferences, system quirks | `memories/memory.md` | Keyword overlap; vector search at larger scale |
| Episodic | Dated messages and events | SQLite `state.db` | Time and entity filters in SQL, then text relevance |

```bash
python scripts/memory_store.py --root .hermes remember --category preferences --fact "Favorite test framework is pytest"
python scripts/memory_store.py --root .hermes log-episode --session s1 --role user --content "What can you do?"
python scripts/memory_store.py --root .hermes recall --query "pytest testing" --top-k 5
```

## Retrieval rules

- **General knowledge:** no retrieval. "When was PostgreSQL released?" needs no memory.
- **Bounded questions:** SQL. "Last ten conversations with customer X" is a filter, not a similarity search.
- **Mixed questions:** filter by time and status in SQL first, then rank the text. "Recent unresolved complaints about quality" is both.
- Inject the few best matches, not everything above a threshold.

`recall` searches the latest 200 episodes by keyword. Replace it when history outgrows that.

## Consolidation gate

Summarizing every message duplicates storage and costs tokens. Wait for a threshold, then distill:

```bash
python scripts/memory_consolidate.py --root .hermes --threshold 20
```

- Pick the threshold by volume: about 20 episodes for a personal agent, thousands for a busy support channel.
- The bundled distiller is a keyword heuristic so that it runs offline. In production replace `distill_facts_heuristic` with a call to a small, inexpensive model, and deduplicate against existing facts.
- Processed episodes are marked consolidated, not deleted. They remain searchable.

## Saving skills

- When the user asks to remember a workflow, write the skill at once.
- When a run succeeded after five or more tool calls, offer to save it.
- Promote a pattern only after it repeats and passes an eval.

```bash
python scripts/skill_manager.py --root .hermes create --name video-prep --category media --description "Format video scripts"
python scripts/skill_manager.py --root .hermes check-trigger --tool-calls 7 --succeeded
```

## Hygiene

- No credentials in any store. `remember` rejects common key patterns; that filter is a safety net, not a guarantee.
- Memory holds personal data. Apply purpose, retention and deletion rules ([threats and privacy](threats-and-privacy.md)), episodic history included.
- Store what was said and by whom. Text copied from web pages or documents is data; saving it as an instruction lets an attacker write to memory.
- Date every fact and replace outdated ones.
