# Agent Loops and Delegation

Without limits a tool-calling agent can loop until the budget is gone, take an irreversible action, or wait silently for a permission nobody sees.

## Stop conditions

Every loop has all four:

- **Success:** a check passes (exit code, test, schema), not the model's opinion that it is done.
- **Budget:** a hard cap on steps, tokens and time.
- **Stall:** the same error twice, or an empty result twice. Stop, then change approach or ask.
- **Human:** a way to interrupt.

## Read before act

Split the task into a report phase and an action phase. First return what was found ("eight customers did not receive a refund"), then ask before changing anything ("refund these eight?").

| Action | Gate |
|---|---|
| Read, search, compute | None |
| Edit files in the workspace | None or review, depending on the setup |
| Send, publish, purchase, refund, delete, change permissions | Explicit human approval showing the exact effect |

- Enforce gates in code, in the tool handler. A sentence in the prompt is not a control.
- Approval covers one action with its arguments, not the whole category.
- Content the agent reads is untrusted. Access to private data, exposure to untrusted content and a way to send data out should not meet in one unattended loop.

## Do not wait unseen

Send a notification when the loop pauses or a long run ends: `bash scripts/permission_notify_hook.sh "Agent" "Waiting for approval"`. [`tools/claude-settings-hooks-example.json`](../tools/claude-settings-hooks-example.json) connects it to Claude Code's `Notification` event; the script paths in it are relative to the project.

## Learn from errors

When a tool fails because of the environment (wrong URL, expired login, changed flag), record the cause in memory so that the next run avoids it.

## Scheduled runs

```bash
python scripts/job_runner.py --name nightly --cmd "python report.py" --interval 3600 --max-runs 8
```

Every run's exit code and output goes to a JSONL log. The command runs in a shell, so never build it from untrusted input. The runner lives only as long as its process; use cron, Task Scheduler or CI for permanent jobs.

## Delegating to sub-agents

Delegate when work is independent (parallel research) or would flood the main context (a large search, a contained coding task). Keep it when the pieces depend on each other.

- Write a self-contained brief: goal, inputs and paths, limits, how to verify, what to return. The sub-agent has not seen the conversation.
- One writer per file. Use separate worktrees when several agents edit code.
- Ask for a short structured result, not a transcript.
- **Verify before reporting.** Run the code, read the diff. A sub-agent's "tests pass" is a claim.

```bash
bash scripts/delegate_claude_cli.sh "Write scripts/fetch_rates.py that saves today's rates as CSV, run it and show the output"
```

Runs `claude -p` and logs to `.hermes/logs/` (change with `HARNESS_LOG_DIR`). Headless runs bill the user's account, and permissions must be configured beforehand because nobody is there to approve.
