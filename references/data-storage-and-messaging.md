# Data Storage and Messaging

## Database

**Default: PostgreSQL.** Deviate only for a measured reason.

| Measured reason | Choice |
|---|---|
| Hot lookups beyond what PostgreSQL serves | Redis in front; PostgreSQL stays the source of truth |
| Append-only, high-volume time series | Time-series store or extension |
| Traversals of three or more hops that are slow in SQL | Graph database |
| Schema varies per record and is never joined | Document store |
| Full-text search beyond PostgreSQL's own | Search engine as a derived index |

Rules:

- One service owns one database. No shared tables across services.
- Money, orders and auth are relational and ACID.
- Read-after-write paths (balances, bookings, payments) read from the primary or a consensus store. Replicas serve failover and reads that tolerate staleness.
- Every extra engine adds backups, upgrades, monitoring and failure modes. Say so in the ADR.

When write volume or storage math forces sharding:

- Choose a key that spreads evenly and matches the main query path.
- Use consistent hashing with virtual nodes so that adding a shard moves little data.
- Isolate hot keys.
- Avoid cross-shard joins and transactions; if you need them often, the key is wrong.

For schema design, indexing and query tuning, use a database-focused toolkit.

## Caching

- Cache-aside is the default. State the TTL, the invalidation trigger and the acceptable staleness for each cached item.
- Prevent stampedes on hot keys (single-flight, jittered TTL).
- The system must work, more slowly, when the cache is empty.

## Message broker

**Default: no broker** until a synchronous call is shown to be the bottleneck or a consumer must survive the producer's downtime.

One question decides: do consumers need to re-read history (replay, audit, late joiners)? Yes: Kafka. No: RabbitMQ, or a PostgreSQL-backed job queue when volume is modest.

- Commit every message schema next to its producer and version it.
- Every consumer is idempotent; document the dedupe key.
- Design retries, dead-letter handling and alerting before go-live.
- Publish through a transactional outbox when a database write and a message must agree.

## Done when

The engine and owner are named; for messaging, the first topic or queue has a schema, retention and dead-letter policy; an ADR records each choice.
