# AI Factory Blueprint: Sales Deck Pack

## Triad Criteria Check

- **Specific:** [which exact task class this factory handles, and what is out of scope]
- **Shared:** [who on the team uses it and how access is provisioned]
- **Scrutinized:** [named owner(s), review cadence, and error-triage loop]

## Task Definition

[Describe in 3 sentences how the task is performed today and what artifact the factory produces.]

## Triggers

- **Scheduled:** [e.g. every Monday at 09:00]
- **Event-driven:** new card with status todo

## Inputs, Stages & Outputs

- **Inputs:** [databases, files, external synced sources]
- **Stages:** research, drafting, formatting
- **Outputs:** [where final artifacts are written and which card/status updates]

## Tools & Permissions

- **Required access:** context system read and write, slide template
- **Explicitly forbidden:** [sensitive data, production mutations, financial actions]

## Shadow-Run Rollout Plan

1. First 5 runs operate strictly in draft/shadow mode: zero external side effects, log proposed actions only.
2. Human review: [reviewer and acceptance criteria]
3. Promotion rule: [consecutive passing shadow runs required before ramping live volume]

## Volume Control Plan

- **Initial volume:** [e.g. 5 cards/day or 5% of incoming volume]
- **Ramp / rollback rule:** [error-rate threshold for increasing or pausing volume]

## Eval Suite

| Task | Grading Criteria | Judge (code / AI / human) |
|---|---|---|
| [test task 1] | [required properties] | [code / AI / human] |
| [negative / out-of-scope test] | [factory rejects or escalates cleanly] | [code] |

## Prompt Versioning

- **Storage:** [Prompt Versions database or repository]
- **States:** `testing`, `production`, `retired`
- **Rollback rule:** [condition that reverts to previous production prompt]

## Context System Integration

- **Core databases used:** [Projects, Tasks, Documents, People, Teams, Customers]
- **Factory database:** [Sales Deck Pack task cards + run history]
- **Context-rot hygiene:** [scan cadence, staleness flags, and owner]
