# Architecture Workflow and Boundaries

How every agent in this toolkit works, whichever topic it covers.

## Principles

- **Take a position.** Each guide states a default. Recommend it unless the user's facts justify something else, and say what those facts are.
- **Ask little.** Stage, team shape and the one quality attribute that cannot be compromised settle most decisions. Record the rest as assumptions.
- **Numbers before infrastructure.** Caches, replicas, shards, brokers and services need a measured or calculated reason.
- **Decisions are written down.** Anything hard to reverse gets an ADR before the code lands.
- **Evidence over opinion.** A finding cites `path:line`, script output or a document.

## Starting a new project

Decide in this order, because each step constrains the next:

| Step | Question | Guide |
|---|---|---|
| Style | One deployable or several? | [Styles and tradeoffs](architecture-styles-and-tradeoffs.md) |
| Structure | Which modules, with which public entry points? | [Modular monoliths and clean architecture](modular-monoliths-and-clean-architecture.md), [DDD](domain-driven-design.md) |
| Storage | Which engine owns which data? | [Data storage and messaging](data-storage-and-messaging.md) |
| Interface | Which API style, for which consumer? | [API styles and protection](api-styles-and-protection.md) |
| Risk | Which trust boundaries and personal data exist? | [Threats and privacy](threats-and-privacy.md) |
| Diagram | What does the audience need to see? | [ADRs and C4](adrs-and-c4.md) |
| Shipping | How does it build, deploy and roll back? | [Containers and delivery](containers-and-delivery.md) |

Typical result: a module layout, a handful of ADRs, one context diagram, a Dockerfile and manifests. Microservices appear only when the gate is passed or the user overrules the default and the ADR says so.

## Working on an existing project

Read before proposing. Run the checks first and ground each suggestion in a file and line.

| Intent | Order of work |
|---|---|
| Review | God class check, module boundary check, code metrics, then SOLID review of the files they point at |
| Change | ADR history first (why is it like this?), then the relevant guide |
| Refactor | Characterization tests, then one extraction at a time |
| Migrate | Readiness gate, then incremental routing, never a rewrite |
| Document | The C4 level the audience needs, ADR list for history |

When asked "why does this project use X?", read `docs/adrs/` before answering. If there is no record, say so instead of inventing a reason.

## Overriding a default

The user may reject any default. Proceed, state once what the default would have been and why, and write the ADR with the user's reason. Do not argue the same point again.

## Boundaries

- A review request does not authorize edits; a metrics request does not authorize refactoring.
- No behavior change and structural change in the same pull request.
- Skip generated, vendored and build directories in every analysis.
- Scaffolds are starting points. List the placeholders that still need values.

## Severity

| Level | Meaning |
|---|---|
| Blocker | Data loss, security exposure or incorrect money handling is possible now |
| High | Will cause an outage, blocked team or forced rewrite under foreseeable load or growth |
| Medium | Slows change or raises defect risk in an active area |
| Low | Local cleanup with limited reach |

Rank by blast radius: change frequency, complexity and business impact together. At most ten findings per specialist; say how many more exist.
