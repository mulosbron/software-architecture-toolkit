# API Styles and Protection

## Choosing a style

| Consumer | Default |
|---|---|
| Public or third-party | REST with a committed OpenAPI file |
| Service to service | gRPC with the `.proto` committed |
| Client team that owns the schema, with measured over-fetching | GraphQL |
| Server push (chat, live prices, presence) | WebSockets, or server-sent events when traffic is one-way |

Ask who consumes it, whether HTTP caching of reads is a real gain, and whether anything needs server push. Do not mix styles on one surface without an ADR, and do not use WebSockets as a general transport.

## Capacity math first

Work out daily users, average QPS, peak QPS (two to three times average) and five-year storage before adding caches, replicas or shards:

```bash
python scripts/capacity_calculator.py --dau 200000 --reads 20 --writes 2 --bytes-per-write 1500
```

The inputs are assumptions, so copy them into the ADR with the result. Example: 200,000 daily users with 20 reads each is about 46 reads per second on average and 139 at a threefold peak, which a single well-indexed PostgreSQL instance can usually serve.

## Rate limiting

- Enforce it at the gateway or in server middleware. Client-side limits are only courtesy.
- Token bucket by default, because it tolerates bursts. Use a sliding window when the limit must be exact.
- With several instances, keep counters in Redis and update them atomically (Lua script or sorted set).
- Return `429` with `Retry-After`. Choose the key deliberately: API key or user first, IP only for anonymous traffic.
- Decide what happens when the limiter store is down: fail open for reads, fail closed for login and payment endpoints.

## Identifiers

- UUIDv7 by default: time-sortable and needs no coordination.
- A 64-bit Snowflake layout (timestamp, node, sequence) when the ID must fit a `bigint`; handle clock skew explicitly.
- Do not expose sequential database IDs, and do not add a central ticket server that becomes a single point of failure.

## Before scaling out

Keep the web tier stateless: sessions and limiter state live in Redis or the database. Do not add Redis or shards by intuition; cite the QPS, latency budget or storage threshold.

## Done when

The style, consumer and contract file location are decided; the QPS and storage assumptions, limiter algorithm and placement, and ID strategy are in an ADR.
