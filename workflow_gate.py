#!/usr/bin/env python3
"""Validate a compact enterprise AI workflow definition."""

from __future__ import annotations

import json
import sys
from pathlib import Path

CONSEQUENTIAL_ACTIONS = {"send_email", "issue_refund", "update_record", "delete_record"}
REVIEWED_STEP_TYPES = {"agent", "retrieval"}


def _steps(workflow: dict) -> list[dict]:
    steps = workflow.get("steps", [])
    return steps if isinstance(steps, list) else []


def validate_workflow(workflow: dict) -> list[str]:
    """Return human-readable validation failures; an empty list means pass."""
    errors: list[str] = []

    for field in ("name", "owner", "purpose"):
        if not str(workflow.get(field, "")).strip():
            errors.append(f"missing required metadata: {field}")

    steps = _steps(workflow)
    if not steps:
        errors.append("workflow has no steps")
        return errors

    has_approval = any(step.get("type") == "approval" for step in steps)
    for step in steps:
        label = step.get("name") or step.get("type") or "unnamed step"
        action = step.get("action")
        if action in CONSEQUENTIAL_ACTIONS and not has_approval:
            errors.append(f"consequential action lacks approval: {label}")
        if step.get("type") in REVIEWED_STEP_TYPES and not step.get("context_sources"):
            errors.append(f"agent/retrieval step lacks context sources: {label}")

    evaluations = [step for step in steps if step.get("type") == "evaluation"]
    if not evaluations:
        errors.append("missing evaluation step")
    else:
        for step in evaluations:
            if not step.get("metric"):
                errors.append("evaluation step lacks metric")
            if step.get("threshold") is None:
                errors.append("evaluation step lacks threshold")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python workflow_gate.py <workflow.json>", file=sys.stderr)
        return 2
    workflow = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    errors = validate_workflow(workflow)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
