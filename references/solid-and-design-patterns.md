# SOLID and Design Patterns

## Reviewing for SOLID

Goal: a short list of concrete violations with `path:line`, ranked by blast radius. Not a lecture.

| Principle | Signals worth checking |
|---|---|
| Single responsibility | Names ending in Manager, Processor, Handler or System; one class touching the database, business rules and I/O |
| Open/closed | An `if` or `switch` on a type that grows with each feature |
| Liskov substitution | Subclasses that throw not-implemented, or overrides that silently do nothing |
| Interface segregation | Empty method implementations; interfaces with ten or more members |
| Dependency inversion | `new ConcreteService()` inside business logic; static calls into infrastructure |

Start with `python scripts/arch_tools.py check-god-classes <dir>` and read the largest files first. A signal is a reason to read the code, not a finding. Skip generated code, tests and vendored directories.

Each finding has a location, the principle and a one-line fix. At most ten; say if there are more. Report only, unless asked to refactor.

## Choosing a pattern

The usual answer is "no pattern, a function will do." Recommend one only when its trigger is present now, not expected later.

| Problem | Pattern |
|---|---|
| Growing `if` or `switch` on a variant | Strategy |
| Add behavior without touching the class | Decorator |
| Incompatible third-party interface | Adapter |
| Undo, queueing or audit of operations | Command |
| Many listeners for a state change | Observer |
| Behavior changes with lifecycle state | State |
| Construction with many optional steps | Builder |
| Hide a messy subsystem behind one entry | Facade |
| Trees whose parts and wholes are treated alike | Composite |
| Lazy loading, access control or caching of one object | Proxy |
| Families of related objects swapped together | Abstract Factory |
| One shared instance | Singleton scope of the dependency injection container, not a hand-rolled one |

- One pattern per problem. If three seem necessary, the problem is misdiagnosed.
- In languages with first-class functions, Strategy, Command and Observer are often a function, a closure or a list of callbacks.
- Match the codebase's conventions before introducing a new one.

State the pattern, the trigger it answers and the indirection the user accepts in return.
