# Idempotent Mutations and Money

Goal: each client intent takes effect at most once, and a partial failure recovers to a known state. Applies to payments, bookings, inventory and any write that crosses a service boundary.

## Idempotency

- The client sends an `Idempotency-Key` (a UUID per intent, reused on retry).
- A unique database constraint enforces it. Check-then-insert without the constraint is a race.
- Store the outcome with the key and return it on retry instead of running again.
- Store a hash of the request body; the same key with a different body is an error.
- Decide what a retry gets while the first attempt is still running (for example `409`), and how long keys are kept.

```sql
CREATE TABLE idempotency_keys (
  account_id   uuid        NOT NULL,
  key          uuid        NOT NULL,
  request_hash text        NOT NULL,
  status       text        NOT NULL CHECK (status IN ('executing', 'success', 'failed')),
  response     jsonb,
  created_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (account_id, key)
);
```

## Concurrency

- Optimistic locking first: a `version` column plus `CHECK` constraints for invariants such as `balance >= 0`.
- `SELECT ... FOR UPDATE` only for short transactions on rows that are contended by measurement.
- Never hold a database transaction open during an external call.

## Money

- Integer minor units or fixed decimals with a currency code. Never floating point.
- Append-only double-entry ledger: every movement has equal debits and credits. Balances are derived.
- Hosted tokenization by the payment provider; raw card numbers never reach your servers.
- Scheduled reconciliation against the provider's settlement report, with an owner for mismatches.

## Across services

- Compensating saga or try-confirm-cancel instead of two-phase commit.
- Retry with exponential backoff and jitter, then dead-letter.
- Track each step (`NOT_STARTED`, `EXECUTING`, `SUCCESS`, `FAILED`). A timeout means unknown, not failed: query the provider before retrying without a key.
- Verify webhook signatures and deduplicate by event ID. Providers deliver more than once and out of order.

## Boundaries

- Disabling the button in the interface does not prevent duplicates.
- A failed ledger or wallet update is never dropped silently; it stays visible until reconciled.

## Done when

The key and its unique constraint exist; the locking approach and money types are fixed; failure, dead-letter and reconciliation paths are specified; an ADR records them.
