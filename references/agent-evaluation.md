# Agent Evaluation

The loop: **trace, evaluate, diagnose, gate, ship or fix.**

## Trace

Record each run, from the user's input to the final reply, as one structured event: prompt, session, model, retrievals, tool calls with duration and result, tokens, latency and outcome. `scripts/trace_eval.py` provides `TrajectoryTracer`, which writes JSONL:

```python
from trace_eval import TrajectoryTracer

tracer = TrajectoryTracer(".hermes/logs/trajectories.jsonl")
tracer.start_run("Summarize open tickets", model="your-model")
tracer.log_tool("ticket_search", duration_ms=420, success=True)
tracer.end_run(prompt_tokens=2100, completion_tokens=350, succeeded=True)
```

Traces contain user text. Redact secrets and set a retention period.

## Evaluate

| Question | How |
|---|---|
| Was it healthy? Latency, tokens, tool errors, expected tool called | Deterministic checks in code |
| Was it good? Completed, grounded, right tone | Rubric scored by a model, calibrated against human ratings |

```bash
python scripts/eval_report.py --logs .hermes/logs/trajectories.jsonl --latency-sla-ms 5000 --token-budget 8000
```

Reports health rate, averages, failing runs with reasons, and runs worth turning into a skill. The default limits are examples; set them for your product. It does not use the optional `judge_score`.

## Diagnose

Read the trace before changing anything.

| Symptom | Look at |
|---|---|
| High latency | One slow tool, or a bloated context? |
| High token cost | Retrieval on questions that need none; tool output that is too long |
| Tool not called | Description unclear about when to use it; overlapping tools |
| Wrong answer, right tools | Missing context, or an ambiguous instruction |
| Failure after a prompt change | A regression elsewhere; run the full set |

## Gate

- Small issue: adjust the prompt, model settings or retrieval, rerun the **whole** eval set, then ship.
- Real defect: fix the code, then trace and evaluate again.

Build the set from real failures plus ordinary cases and negative cases that must be refused or escalated. Repeat each case, because results vary between runs. Keep some cases aside that nobody tunes against.
