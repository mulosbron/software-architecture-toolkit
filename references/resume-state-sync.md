# Resume State Sync

Use for "continue where you left off" across devices: video position, reading progress, lesson steps. It is a good example of data that tolerates staleness but not annoyance.

## Position

- **Availability first.** Playback starts even when the sync service is down. Eventual consistency is enough.
- **The latest event wins, not the largest position.** Taking the maximum breaks rewinding and rewatching.
- **The client keeps its own copy** and works offline.

## Record

One row per user (or profile) and item:

| Field | Purpose |
|---|---|
| `position_ms`, `duration_ms` | Where the user is; the duration decides "finished" |
| `event_at` | When it happened, corrected for clock skew |
| `session_id`, `seq` | Order inside one playback session, without relying on the clock |
| `device_id` | Shown in a conflict prompt; lets a device ignore its own echo |
| `state` | `in_progress` or `finished`, so a finished item is not offered at the credits |

## Writing

- Send immediately on pause, seek, stop, background and item change. Those are the moments that matter.
- Send a heartbeat while playing: often at the start (about every 10 seconds in the first minute), then about once a minute. Add jitter.
- Offline, keep only the newest event per item and send it on reconnect.
- On the server, apply an event only if it is newer than the stored one. Repeats are then harmless:

```sql
insert into progress (user_id, item_id, position_ms, event_at, session_id, seq)
values ($1, $2, $3, $4, $5, $6)
on conflict (user_id, item_id) do update
set position_ms = excluded.position_ms, event_at = excluded.event_at,
    session_id = excluded.session_id, seq = excluded.seq
where (progress.session_id = excluded.session_id and progress.seq < excluded.seq)
   or (progress.session_id <> excluded.session_id and progress.event_at < excluded.event_at);
```

- Reject or clamp `event_at` values in the future, or one wrong clock blocks all later updates. Estimate skew from the server time in responses.

## Reading

1. Start from the local position at once.
2. Fetch the server position in parallel.
3. If the server event is newer and differs by more than a small threshold (for example 30 seconds), jump when playback has barely begun; otherwise offer the choice. Never move the user mid-scene without asking.
4. Resume a few seconds earlier, so the user regains context.

To refresh other open devices, push a small "progress changed" signal and let them fetch. Do not push the state itself.

## Scale

Start with direct writes to the database and an index for the "continue" list. Add a queue, batching or a cache in front only when measured write volume requires it. Estimate: concurrent viewers divided by the heartbeat interval gives writes per second, so 60,000 viewers at one per minute is about 1,000.

## Boundaries

- Not for money, inventory or collaborative documents. They need transactions or a merge algorithm.
- Viewing history is personal data. Give it a retention period and include it in deletion ([threats and privacy](threats-and-privacy.md)).

## Done when

Tests cover a rewind on the same device, two devices with skewed clocks, a late offline event, a duplicate event and the sync service being down; the finished rule is defined; heartbeat volume is estimated.
