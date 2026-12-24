# Client API Protection and Cost Control

Use when a mobile, desktop or browser client triggers paid work: model calls, maps, SMS, media processing. The threat is less a breach than a bill. An attacker, or a retry bug, can spend your money without breaking in ("denial of wallet").

## Position

- **A provider key never ships in a client.** Binaries are unpacked and traffic is inspected. Splitting the key, obfuscating it or sending half in a header only delays extraction. Keep the whole key in the secret store of a small proxy that you control.
- **The proxy is not a pass-through.** It chooses the model, limits and prompt shape. A proxy that forwards any body is a free API for strangers.
- **Layer the controls.** Each one below fails alone.

## Request path

Run the checks from cheapest to most expensive, and all of them before the paid call:

| Step | Check | Notes |
|---|---|---|
| Size and shape | Body limit, schema, allowlisted model and options, capped output tokens | Reject unknown fields |
| App integrity | App Attest or DeviceCheck, Play Integrity, reCAPTCHA Enterprise, or Firebase App Check in front of them | Shows that the request comes from your app, not that the user is honest |
| Identity | Verified user ID from a token, including anonymous accounts | Never a client-sent device ID header, which anyone can change |
| Blocklist | Reject known abusers | Before counting, so that they consume no limiter work |
| Quotas | Short burst limit, then day and month limits per user, then a global daily ceiling | All must pass; return `429` with `Retry-After` |
| Paid call | Timeout, bounded retries, cancel when the client disconnects | Record the real usage afterwards |

App Attest is a challenge-response scheme: the server issues a one-time challenge, verifies the attestation once per key, then verifies an assertion and its rising counter on later requests. It is unrelated to purchase receipt validation.

With Firebase callable functions, `enforceAppCheck: true` rejects missing or invalid tokens before your handler runs. Replay protection (consuming the token) adds a round trip, so keep it for the expensive endpoints.

## Counting correctly

Limiter algorithms are covered in [API styles and protection](api-styles-and-protection.md). For paid work, add:

- **Reserve, then settle.** Atomically reserve the maximum cost before the call and correct it with the real usage after. Checking first and writing later lets parallel requests through.
- **Count cost, not only requests.** One request with a huge context can cost more than a hundred small ones.
- **Use a store with atomic updates.** Serverless instances share no memory.

| Store | Suitable for quotas? |
|---|---|
| Redis with an atomic script, a database row with a conditional update, a Durable Object per user | Yes |
| Cloudflare rate limiting binding | Burst protection only. Counts are approximate and kept per location |
| Cloudflare KV and other eventually consistent stores | No. Writes can take a minute or more to appear elsewhere. Fine for a blocklist |

- **When the limiter store is down, fail closed** on paid endpoints.

## Spending limits

- Set the provider's own hard limit where it offers one. It is the only control that survives a bug in your code.
- Use a separate project and key per environment, so that a leaked staging key cannot spend the production budget.
- Budget alerts at several thresholds (for example 50, 90 and 100 percent) notify people. They do not stop spending.
- On Google Cloud a budget message can trigger a function that detaches billing. Treat it as an emergency brake: it stops every service in the project, resources may be lost for good, and notifications arrive late, so spending can still pass the budget. Prefer a flag that disables only the paid feature, and keep detaching billing for sandbox projects.
- Alert on the rate of `429` responses, cost per active user and share of spending by the top users. Totals show abuse too late.

## Lowering the cost of honest use

- Cap output tokens and conversation length; summarize old turns.
- Keep the stable part of a prompt first, so that provider prefix caching can apply.
- Cache results that are identical for many users. Never share a cache entry that holds personal data.
- Stream long answers, and stop the upstream call when the user leaves.

## Boundaries

- Provider prices, default quotas and cache rules change. Read them from current documentation when you size a quota.
- Do not log prompts, tokens or attestation payloads in full.
- If a key has already shipped in a client, rotate it. Moving it to a proxy does not make the old one safe.

## Done when

- A search of the built client finds no provider key.
- Requests without attestation, over quota, oversized or naming a model outside the allowlist fail before the paid call, each with a test.
- A parallel burst from one user cannot exceed the quota.
- The worst-case monthly bill (global ceiling times unit cost) is written down and accepted.
- Someone has rehearsed the kill switch and the key rotation.
