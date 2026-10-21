# Parallel Loop Workflow Gate Check

A small, dependency-free Python utility for reviewing enterprise AI workflow definitions before they move into production.

Parallel Loop positions its stack around governed execution: connecting interfaces, organizational context, models, workflows and evaluation. This checker models a narrow part of that problem: a workflow should not pass review merely because it has an agent step. It should also name an owner, keep source context, declare approval for consequential actions, and carry an evaluation path.

## What it checks

- Required workflow metadata: name, owner and purpose.
- At least one human or policy approval before a consequential action.
- Source/context attachment for retrieval or agent steps.
- An evaluation step with a metric and threshold.
- Deterministic output for stable audit reviews.

## Run

```bash
python3 workflow_gate.py examples/customer_refund_agent.json
```

Expected result: `PASS` for the example workflow.

## Test

```bash
python3 -m unittest -v
```

The tests cover valid workflows, missing owner, consequential actions without approval, retrieval without context, and missing evaluation.
