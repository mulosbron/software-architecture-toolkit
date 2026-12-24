# Agent-Friendly Codebases

Use when coding agents do a meaningful share of the changes in a repository. The aim is that a task can be understood and verified from a small, predictable part of the code. The same properties help people.

## Position

Good modularity matters more than special files for agents. Fix boundaries and feedback loops first, then write instructions.

## Structure

- **Group by feature, not by technical layer.** A change to checkout should touch `checkout/`, not five distant folders. Inside a feature, keep the dependency rules from [modular monoliths and clean architecture](modular-monoliths-and-clean-architecture.md).
- **Keep the shared core small.** Everything in it is context for every task and a conflict point for parallel work.
- **One obvious way per job.** Two HTTP clients or three date helpers make an agent copy whichever it finds first. Delete the old way or mark it as deprecated.
- **Searchable names.** Distinct, literal names beat `utils`, `manager` and `handle`. Avoid building identifiers from strings at run time.
- **Types and schemas at boundaries.** They are documentation that cannot go stale unnoticed.
- **Mark generated code** and state the command that regenerates it.

Do not split files to reach a line count. Split when a file holds several reasons to change.

## Requirements an agent can finish

| Weak | Testable |
|---|---|
| "Improve login security" | "After five failed attempts in 15 minutes for one account, return `429` until the window passes" |
| "Handle errors properly" | "If the payment provider times out, the order stays `pending` and a retry is queued" |

State the goal and reason, the observable behavior, what is out of scope, the files or feature concerned, and the command that proves it. Keep the decision record next to the code ([ADRs and C4 diagrams](adrs-and-c4.md)).

## Instruction file

A root `AGENTS.md`, or the file your tools read, holds only what the code cannot show:

- Build, test, lint and run commands that work from a clean checkout.
- Architecture rules with their reason, preferably enforced by a check.
- Things never to do: edit generated files, touch production, add dependencies without asking.
- Links to deeper documents, by topic.

Keep it short, since it is loaded for every task. When a rule can become a lint rule, a type or a test, move it there. When an agent repeats a mistake, first ask whether a check could have caught it.

## Feedback loop

- One command verifies a feature in seconds or a few minutes. Slow suites get skipped.
- Tests fail with a message that names the expected behavior.
- The agent can start the application with seed data and without real credentials.

## Parallel agents

- One owner per feature folder at a time, each in its own worktree or branch.
- Agree on contracts (types, schemas, API files) and merge them before splitting the work.
- Serialize changes to the core, migrations and lock files.

Delegation and stopping rules are in [agent loops and delegation](agent-loops-and-delegation.md).

## Review stays human

Read generated changes for domain rules, edge cases, authorization, data loss and new dependencies. Passing tests written by the same agent are weak evidence, because they share its misunderstanding.

## Boundaries

- Do not restructure a working codebase only for agents. Improve the areas where tasks repeatedly fail or spread.
- Claims about productivity gains need your own measurements: rework, review time, escaped defects.

## Done when

A typical feature change stays in one folder plus its contract; a fresh agent can build, test and run from the instruction file alone; the main architecture rules fail a check when broken.
