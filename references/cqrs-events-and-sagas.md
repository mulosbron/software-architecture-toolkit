# CQRS, Event Sourcing and Sagas

**Default: one relational model.** Challenge both patterns first. They are separate decisions; CQRS does not require event sourcing.

| Pattern | Adopt only when |
|---|---|
| CQRS | Read and write load or shape differ by measurement, or the read model needs another store |
| Event sourcing | Audit or "state as of date X" is a hard requirement |
| Saga | One business process spans several services or external systems |

A read replica, a materialized view or an audit table often meets the need at a fraction of the cost.

## Event streams

- Events are facts in the past tense (`OrderPlaced`), immutable and append-only.
- Each carries a schema version, event ID, correlation ID and causation ID.
- Never edit or delete production events. Correct them with compensating events and read old versions through upcasters.
- Personal data in an append-only log conflicts with erasure requests. Keep it outside the event and reference it, or encrypt it with a per-person key that can be destroyed.
- Take snapshots when replay time hurts, not before.

## Projections

- Built asynchronously by idempotent handlers that store their position.
- Must be rebuildable from the stream. Build into a new table, verify, then switch; never rebuild over the live table.
- Tell the interface team how stale a projection can be and how the screen handles it.

## Sagas

- Prefer an explicit orchestrator (state machine) once a process has more than three steps. Choreography hides the flow.
- Define a compensation for every step before implementing it. If a step cannot be undone, put it last.
- Persist saga state. Steps and compensations are retried, so they must be idempotent ([idempotency and money](idempotency-and-money.md)).
- Set a timeout per step and decide who is told when compensation itself fails.

## Done when

The justification is in an ADR, and schemas, snapshots, idempotent handlers, projection rebuilds, saga transitions and compensations are defined.
