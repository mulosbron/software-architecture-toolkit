# Architecture Styles and Tradeoffs

Goal: a recommendation tied to the user's stage, team shape and the one quality attribute they will not give up, with the sacrifice named.

## Three questions

- **Stage:** unproven idea, growing, or established?
- **Team:** how many people, in how many teams?
- **Non-negotiable:** latency, uptime, consistency, cost or ship date? Only one.

## Defaults

| Situation | Default |
|---|---|
| Unproven idea, or a single team | Modular monolith |
| Growing product, one or two teams | Modular monolith with enforced boundaries |
| Several autonomous teams and a working platform | Services are on the table; run the gate below |
| Mostly CRUD | Flat layers; no hexagonal structure, no DDD |

Conway's law wins: do not propose a structure the organization cannot staff.

## Microservices gate

Microservices solve organizational scaling, not messy code. Ask these before designing anything:

| Question | If the answer is | Then |
|---|---|---|
| How many independent teams will own services? | Fewer than three | Modular monolith |
| Is there a measured load or availability problem today? | No numbers | Modular monolith |
| Is a platform in place (CI, container runtime, tracing, on-call)? | No | Modular monolith |

If the user still wants services, proceed, say once that you recommended against it, and record it: `python scripts/arch_tools.py adr-new "Adopt microservices"`.

**Hard fail: the distributed monolith.** Flag it when services must deploy together, share a database, or need a synchronous chain of calls to answer one request.

A justified split starts with one service whose boundary is already clean inside the monolith, has its own data and has an owner. Move it incrementally ([legacy modernization](legacy-modernization.md)).

## What each choice costs

| Choice | Gains | Gives up |
|---|---|---|
| Modular monolith | One deploy, in-process calls, real transactions | Independent scaling and release per module |
| Services | Independent release, scaling and ownership | Transactions, simple debugging, low operating cost |
| Event-driven | Loose coupling, replay, absorbing bursts | Immediate consistency, easy tracing |
| Serverless functions | No idle cost, little operations work | Long-running work, predictable latency, portability |
| Strong consistency | Simple reasoning about money and stock | Availability during partitions, write latency |

## Done when

The answer names what is sacrificed and an ADR holds the decision. For services, the three gate answers are written down.
