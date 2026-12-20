# AI Factories

Turning a recurring team workflow into a dependable agent pipeline. The approach follows Notion's "A New Shape for Work".

A setup counts as a factory only when it is:

- **Specific:** one defined class of task, not a general assistant.
- **Shared:** used by several people, not built on one person's prompts or memory.
- **Scrutinized:** named owners watch the output, triage failures and improve it.

Report the status of all three in every proposal. Missing one means it is still a personal workflow, which may be fine.

## Spot

| Trait | Test |
|---|---|
| Recurring | Arrives repeatedly in the same form |
| Verifiable | Quality can be checked against written criteria; without this there are no evals |
| Stable | Process and requirements change rarely |
| Standard quality is enough | Reliable execution matters more than originality |
| Digital | No physical work |
| Known information | Sources are bounded and listed |
| Cheap mistakes | Errors are caught early or cost little |

```bash
python scripts/factory_blueprint.py check --name "Weekly Project Report" --recurring yes --verifiable yes \
  --stable yes --standard yes --digital yes --known-universe yes --low-cost-mistakes yes
```

Six or seven points: plan it. Four or five: discuss how to make up for the missing traits. Three or fewer: leave it manual and write down why. `--describe "<text>"` guesses traits from keywords and marks them as inferred; confirm those. The score supports the decision, it does not make it.

Good candidates: routine support replies, standard decks, small well-scoped bug fixes, recurring data questions, customer or employee onboarding, newsletter checks, dependency updates, invoice processing, feedback triage.

## Plan

Start lean. Nobody predicts how a pipeline will fail, so observe real failures instead of building guards for imagined ones. Decide:

- What it does, and what it does not do.
- Trigger, inputs, stages, outputs and where they live.
- Tools and permissions, and what is forbidden.
- Where a person reviews, approves or steps in.

Keep tasks, status, outputs, logs and prompts in a shared system the team can see; run the agent wherever it runs best.

```bash
python scripts/factory_blueprint.py blueprint --name "Sales Deck Pack" --trigger "new card with status todo" \
  --stages "research,drafting,formatting" --out deck-factory-plan.md
```

Sample output: [`tools/factory-blueprint-example.md`](../tools/factory-blueprint-example.md).

The smallest version: one database per task type, a status of `todo`, `in_progress` or `done`, an agent that picks up new cards, does the work, attaches the result and updates the status.

## Run

- **Shadow runs first.** No outside effects: drafts instead of sent email, proposed changes instead of writes.
- **Control the volume.** Start with a couple of dozen cases. For example, review 20 percent of drafts, then go live at 5, 25 and 100 percent as the error rate holds.
- Sensitive data, production changes and money never skip the shadow stage without the user's explicit confirmation.

## Improve

Version prompts (`testing`, `production`, `retired`). Test every change on the full eval set, because a fix for the latest failure often breaks something else.

| Task | Criteria | Judge |
|---|---|---|
| 20-slide sales deck | Titles up to six words, pricing table present, brand tone | Code, and a person for tone |
| Three-slide summary | One takeaway, current numbers | Code and a person |
| Request outside the template | Declined or sent to a person | Code |

## Deliver

Every proposal contains the criteria report with the trait score, the blueprint, and the improvement kit: eval tasks, judges and prompt versioning. The aim is to move people from the assembly line to ownership and judgment, not to remove them.
