import unittest

from workflow_gate import validate_workflow


def valid_workflow():
    return {
        "name": "Customer refund agent",
        "owner": "Support operations",
        "purpose": "Resolve reviewed refund requests",
        "steps": [
            {"name": "retrieve", "type": "retrieval", "context_sources": ["orders"]},
            {"name": "approve", "type": "approval"},
            {"name": "refund", "type": "tool", "action": "issue_refund"},
            {"name": "evaluate", "type": "evaluation", "metric": "accuracy", "threshold": 0.98},
        ],
    }


class WorkflowGateTests(unittest.TestCase):
    def test_valid_workflow_passes(self):
        self.assertEqual(validate_workflow(valid_workflow()), [])

    def test_missing_owner_fails(self):
        workflow = valid_workflow()
        workflow["owner"] = ""
        self.assertIn("missing required metadata: owner", validate_workflow(workflow))

    def test_consequential_action_requires_approval(self):
        workflow = valid_workflow()
        workflow["steps"] = [step for step in workflow["steps"] if step["type"] != "approval"]
        self.assertIn(
            "consequential action lacks approval: refund",
            validate_workflow(workflow),
        )

    def test_retrieval_requires_context(self):
        workflow = valid_workflow()
        workflow["steps"][0]["context_sources"] = []
        self.assertIn(
            "agent/retrieval step lacks context sources: retrieve",
            validate_workflow(workflow),
        )

    def test_missing_evaluation_fails(self):
        workflow = valid_workflow()
        workflow["steps"] = [step for step in workflow["steps"] if step["type"] != "evaluation"]
        self.assertIn("missing evaluation step", validate_workflow(workflow))

    def test_evaluation_requires_threshold(self):
        workflow = valid_workflow()
        workflow["steps"][-1].pop("threshold")
        self.assertIn("evaluation step lacks threshold", validate_workflow(workflow))


if __name__ == "__main__":
    unittest.main()
