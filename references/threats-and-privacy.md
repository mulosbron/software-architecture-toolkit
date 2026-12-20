# Threats and Privacy

Use before shipping auth, payments, external APIs or anything that stores personal data.

## Threat model

Map assets, data flows and trust boundaries (browser to server, service to service, server to third party, admin to production). Then walk each boundary with STRIDE:

| Threat | Question | Typical controls |
|---|---|---|
| Spoofing | Can someone pretend to be another user or service? | Strong auth, short-lived tokens, service identity |
| Tampering | Can data change in transit or at rest? | TLS, signatures, database constraints, server-side validation |
| Repudiation | Can someone deny an action? | Append-only audit log with actor and time |
| Information disclosure | What leaks through responses, logs, errors or backups? | Object-level authorization, redaction, encryption |
| Denial of service | What is expensive and unauthenticated? | Rate limits, quotas, timeouts, payload limits |
| Elevation of privilege | Can a user reach admin functions or another tenant? | Deny by default, checks on the server for every object, tenant isolation |

Each threat gets a concrete control, an accepted risk with an owner, or a follow-up task. "Use best practices" is not a control.

For systems with LLM agents, add: untrusted content steering the agent, tools with more permission than the task needs, and secrets reaching prompts or logs ([agent loops and delegation](agent-loops-and-delegation.md)).

## Privacy by design

- Every stored personal field has a `purpose`. No purpose, no field.
- Optional analytics and marketing are off until the user opts in.
- Encrypt in transit and at rest; limit access by role.
- Every category has a retention period and an automated purge or anonymization job. "Indefinitely" is not a period.
- No raw emails, tokens, secrets or personal identifiers in logs, traces or error reports.
- Third-party SDKs receive personal data only with explicit consent and a reason.

| Field | Purpose | Retention | Access | On erasure |
|---|---|---|---|---|
| `email` | Login, receipts | Account life plus 30 days | Support, system | Delete |
| `invoice_address` | Legal invoicing | Statutory period | Finance | Keep until the period ends |

## User rights

Access, correction, export and deletion work end to end. Deletion reaches the primary store, caches, search indexes, analytics, third parties and, through a stated expiry, backups.

## Boundaries

- This is engineering guidance, not legal advice. Retention periods and lawful bases come from the user's counsel.
- Do not test attacks against systems the user does not own or have permission to test.

## Done when

Assets, boundaries, threats and mitigations are documented; schemas state purpose, access and retention; the four user rights are verified; an ADR records trust-boundary decisions.
