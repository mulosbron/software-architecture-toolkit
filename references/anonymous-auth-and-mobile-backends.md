# Anonymous Auth and Mobile Backends

Use when a mobile app needs a backend and you must decide when to ask for an account, or choose between a relational backend service such as Supabase and a document one such as Firestore.

## Ask for an account late

Default: let people reach the first useful result before any sign-up form. Ask when the account gives them something: sync, sharing, purchases on several devices, recovery.

An anonymous account is a real user record with a real ID, created silently on first launch. It is not the same as an unauthenticated request with a public key.

| | Unauthenticated | Anonymous account | Permanent account |
|---|---|---|---|
| Stable user ID | No | Yes, until the session is lost | Yes |
| Own rows and quotas | No | Yes | Yes |
| Available on a new device | No | No | Yes |

Say plainly in the interface that unsaved guest data can disappear with the app, and offer the upgrade before the user has much to lose.

## Upgrading without losing data

- **Link, do not copy.** Attach the email or OAuth identity to the existing user so that the ID and every row stay the same. In Supabase this is `updateUser` for email and `linkIdentity` for OAuth (manual linking must be enabled). Firebase has `linkWithCredential`.
- **Plan for the conflict.** The identity may already belong to another account. Choose one policy and write it down: merge the guest data into the existing account, keep the existing account and discard the guest data after asking, or let the user pick. Never overwrite silently.
- **Make a merge idempotent** and run it on the server in one transaction. Delete the guest user only after it succeeds.

## Authorization

- Anonymous users usually hold the same database role as permanent ones. In Supabase both are `authenticated`, so every existing policy applies to guests as soon as the feature is on. Review the policies before enabling it.
- Restrict guests with the `is_anonymous` claim. Policies are permissive by default and combined with OR, so a guest restriction must be a **restrictive** policy or it restricts nothing.
- Isolate every row by user ID, guest or not.

```sql
create policy "guests cannot publish" on posts
  as restrictive for insert to authenticated
  with check ((select (auth.jwt() ->> 'is_anonymous')::boolean) is false);
```

## Abuse and cleanup

- Guest creation is an open endpoint that writes to your database. Add a CAPTCHA or app attestation and an IP rate limit.
- Give guests lower quotas for anything that costs money ([client API protection and cost control](client-api-protection-and-cost-control.md)).
- Delete idle guests on a schedule. Judge by last activity, not creation date, and cascade to files and rows.
- Check whether guests count toward the plan's active users before you enable the feature.

## Relational or document backend

| Question | Points to relational (Supabase, PostgreSQL) | Points to document (Firestore) |
|---|---|---|
| Data shape | Many relations, reports, joins | Self-contained documents with known read paths |
| Offline first | Needs a sync layer you add and operate | Built into the mobile SDKs |
| Cost driver | Compute, storage, egress | Every document read, write and delete, so lists and listeners matter |
| Integrity | Constraints and transactions in SQL | Security rules and application code |
| Leaving | Standard dump, can be self-hosted | Export plus remodelling |

Default: relational, unless offline use is central to the product and the access patterns are simple. Decide from three real screens: write their queries for both options and estimate the operations per session.

## Boundaries

- Deferring sign-up is a product decision. Regulated products may have to identify people first.
- Store rules on login and account deletion belong to the release review, not to this guide.

## Done when

A new user reaches the first result without a form; upgrading keeps the same ID and data; the conflict policy has a test; a guest token cannot read another user's rows or reach restricted actions; the cleanup job has run once in staging.
