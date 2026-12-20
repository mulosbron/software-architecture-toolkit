# Working with Agents as a Manager

Six habits for delegating well: brief clearly, correct early, read quickly, automate the backlog, turn meetings into drafts, and prune the rules.

## Brief the outcome

Four parts, in a calm tone:

- **Goal:** the final output, not the steps.
- **Purpose:** the decision it serves. The agent makes many small choices and needs to know why.
- **Boundaries:** one or two that matter, each with its reason.
- **Definition of done:** a check the agent can run itself.

If a part is missing, ask up to three short questions rather than guessing. Capital letters and "absolutely never" can cause overreaction; a reason works better.

```bash
python scripts/manager_tools.py lint-brief brief.md
```

Template: [`tools/brief-template.md`](../tools/brief-template.md). The check looks for keywords in English and Turkish, so it finds missing parts, not weak ones.

## Correct without arguing

- Ask first: "Why did you do it this way? What did you assume?" The answer shows what the brief lacked.
- **Far off:** rewind or edit the original message and run it again with the missing context. Long correction threads pollute the context.
- **Slightly off:** one message with what is wrong, why, and what right looks like. Ask for two or three alternatives when taste is involved.
- Not aligned after two rounds: stop and write a handoff.
- Weak result from a good brief: raise the thinking effort before changing model. Switching model mid-conversation usually means the whole history is processed again without cache.

```bash
python scripts/manager_tools.py handoff "Simplify error handling in the payment flow"
```

Writes `HANDOFF.md` with branch, status and recent commits. Fill in decisions, rejected approaches and the next step; those are what a new session cannot find out by itself. Blank version: [`tools/handoff-template.md`](../tools/handoff-template.md).

## Make output easy to scan

For long or multi-step work, open with:

- **Needs your decision:** items to approve, or "none".
- **Finished?** Yes, partly or no, and how it was verified.
- **How:** two to four points.
- **What went wrong:** skipped steps, unreadable files, risks. Never buried in the text.

Use a table for comparisons, a page or dashboard for metrics, a diagram for flows, and plain prose for simple answers.

## Turn the backlog into skills

Score postponed work from one to five on frequency, how much the agent's tools can finish, and impact. Take **one** item. Choose a skill if a person triggers it, or a scheduled job that prepares drafts if it runs on its own.

```bash
python scripts/manager_tools.py backlog --add "Report the five most common support blockers"
python scripts/manager_tools.py backlog --scaffold support-blockers
```

Starter list: [`tools/backlog-template.md`](../tools/backlog-template.md).

## Turn meetings into drafts

```bash
python scripts/manager_tools.py scan-meetings meetings --date 2026-01-15
```

Reads notes whose file name contains the date and lists decisions and open tasks ([`tools/meeting-note-template.md`](../tools/meeting-note-template.md)). Sort the tasks into: the agent can draft it, a person must decide, or it is context to remember. Prepare the drafts and present them for approval. Nothing is sent without a yes.

## Prune the rules

Every two weeks:

```bash
python scripts/manager_tools.py audit-rules .
```

Lists length, approximate tokens, shouted rules and repeated lines in `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and `SKILL.md`. Then check by reading: contradictions, rules the model already follows without being told, skills unused for a month, scheduled jobs that fail silently. Present a one-page table (item, problem, proposed action) and wait for approval.

Twice a year, try a clean slate: `python scripts/manager_tools.py snapshot` copies the current files to `backups/`; then work for a while with a minimal rule file and restore only the rules you miss. The snapshot covers instruction, configuration and script files, and skips local settings.

[`tools/manager-tool-schemas.json`](../tools/manager-tool-schemas.json) describes these commands for a function-calling agent.
