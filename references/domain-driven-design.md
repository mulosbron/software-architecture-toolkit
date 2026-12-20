# Domain-Driven Design

## Check that it is worth it

Use full DDD only when at least two of these apply. Otherwise a modular monolith with clear names is enough.

- Business rules change often.
- Teams use the same word for different things.
- Contracts between teams or systems are unstable.
- Strict invariants must be auditable.

## Strategic design first

- **Classify subdomains.** Core (why customers choose you: build it, best people), supporting (needed, not special: keep it simple), generic (auth, invoicing, email: buy or reuse).
- **Map bounded contexts.** Each context owns its model and vocabulary. Draw the direction: who is upstream, who is downstream.
- **Protect the model.** Put an Anti-Corruption Layer at every boundary where an upstream model would leak into yours.
- **Write the glossary.** One term, one meaning per context, used in code and conversation.

| Relationship | Use when |
|---|---|
| Anti-Corruption Layer | Upstream is legacy, external or modeled differently |
| Customer and supplier | Upstream will plan around downstream needs |
| Conformist | Upstream will not change and its model is acceptable |
| Published language | Several consumers read the same contract |
| Shared kernel | Two contexts, one team, small stable overlap |

## Tactical design second

- **The aggregate is the transaction boundary.** It enforces its invariants inside its own methods.
- **One aggregate per transaction.** Cross-aggregate effects travel as domain events.
- **Keep aggregates small.** Reference other aggregates by ID.
- **Value objects are immutable:** money, email, date range.
- **Repositories load and save aggregate roots only.**
- ORM models stay out of domain entities; domain rules stay out of controllers.

## Done when

- Subdomain classification, a context map with directions and ACLs, and a glossary exist.
- Aggregates, value objects, domain events and repository boundaries are explicit.
- Every context split or ACL decision has an ADR.
