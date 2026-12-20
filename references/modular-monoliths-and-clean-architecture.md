# Modular Monoliths and Clean Architecture

## Modular monolith

Goal: one deployable whose module boundaries are strict enough that any module could be extracted later without a rewrite.

- One top-level directory per business capability (`orders/`, `catalog/`, `billing/`), not per technical layer.
- Each module has one public entry point: an `api` or `public` package, `contracts`, `index` or `__init__`. Everything else is internal.
- Modules never read each other's tables. Cross-module data goes through the public entry point or an in-process event.
- Shared code lives in a small `shared/` kernel without business logic.
- No network calls between modules. That would be a distributed monolith.

```text
src/
├── orders/
│   ├── api/          public entry point
│   └── internal/     domain, persistence, handlers
├── billing/
│   ├── api/
│   └── internal/
└── shared/           money, ids, clock
```

Check it: `python scripts/arch_tools.py check-module-boundaries <src-dir>` lists imports that reach into another module's internals and exits 1 when it finds any. Use `--shared <name>` when the kernel has another name. It understands Python, JavaScript, TypeScript, Java, Kotlin, C# and GDScript imports line by line; Go import blocks and dynamic imports built from variables are not covered.

## Clean or hexagonal structure inside a module

Use ports and adapters only in modules with non-trivial business rules. Keep CRUD modules flat.

- **Dependencies point inward.** Domain and application code define the port interfaces. HTTP handlers, ORMs, queues and SDK clients implement or call them.
- **The domain imports nothing technical:** no web framework, ORM, queue or cloud SDK.
- **No pass-through layers.** A service or repository interface that only forwards a single-table call is noise.
- **Crash safety belongs to infrastructure:** durable execution or a transactional outbox, not ad-hoc retries in the domain.

| Layer | Contains | May depend on |
|---|---|---|
| Domain | Entities, value objects, invariants | Nothing outside itself |
| Application | Use cases, port interfaces, transactions | Domain |
| Adapters | HTTP, persistence, queues, SDK clients | Application and domain |
| Composition root | Wiring and configuration | Everything |

## Done when

- Every module has a named public entry point and the boundary check passes.
- Port and adapter ownership is explicit in each module that uses them.
- Core domain tests run in memory, without a database or HTTP server.
