# ADRs and C4 Diagrams

## Architecture Decision Records

Every decision that is hard to reverse gets a record in `docs/adrs/` before the code lands.

```bash
python scripts/arch_tools.py adr-new "Use PostgreSQL for orders"
python scripts/arch_tools.py adr-list
python scripts/arch_tools.py adr-supersede 3 "Move orders to CockroachDB"
```

Run these from the project root. The file has four sections: Status, Context, Decision, Consequences. Fill them in; do not add more.

- **Context** states the constraint that forces the choice (team size, SLA, budget, deadline), not general background.
- **Decision** is one or two sentences in the active voice.
- **Consequences** include at least one negative. A record with only advantages is incomplete.
- Never edit an accepted ADR. Supersede it, so the history stays readable.
- The implementing pull request links to the ADR.

The four-digit prefix in ADR file names is the record's identifier; the commands depend on it.

Worth an ADR: architecture style, database, API style, auth model, broker, module or service split, deployment target, rejected toolkit default. Not worth one: library patch versions, formatting, anything undone in an afternoon.

## C4 diagrams

One diagram at the level the audience needs, not all four.

| Audience | Level |
|---|---|
| Business, product | Context |
| Operations, tech leads | Container |
| Developers of one container | Component |
| Anyone else | Skip the code level unless asked |

```bash
python scripts/arch_tools.py init-c4 --level context --name Shop
```

Output is PlantUML with the C4-PlantUML library in `docs/c4/`. Keep the `!include` line and replace the placeholders. Rendering fetches the library from GitHub; use a local copy where that is not allowed.

- In C4 a container is a deployable unit or data store, not a Docker container.
- One level per diagram. No classes in a Context diagram.
- Every box at Container level and below has a technology label; every arrow says what it does and over which protocol.
- Draw what exists. Mark planned parts clearly.

## Done when

The ADR exists with status Proposed or Accepted and is linked from the change. The diagram renders and has no leftover `TECH` labels.
