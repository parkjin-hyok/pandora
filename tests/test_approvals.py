import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pandora.config import ScopeConfig
from pandora.core.approvals import ApprovalManager
from pandora.exceptions import ApprovalDenied
from pandora.policy import PolicyEngine


class ApprovalPolicyTests(unittest.TestCase):
    def test_high_risk_action_fails_closed_without_manager(self):
        policy = PolicyEngine(ScopeConfig(high_risk_actions=["web_probe"]))
        with self.assertRaises(ApprovalDenied):
            policy.require_approval("web_probe", "http://localhost")

    def test_low_risk_action_does_not_require_manager(self):
        policy = PolicyEngine(ScopeConfig(high_risk_actions=["web_probe"]))
        policy.require_approval("generate_report", None)

    def test_forbidden_action_remains_forbidden_even_if_high_risk(self):
        policy = PolicyEngine(ScopeConfig(
            forbidden_actions=["exploit"],
            high_risk_actions=["exploit"],
        ))
        decision = policy.is_action_allowed("exploit")
        self.assertFalse(decision.allowed)

    def test_exact_challenge_approves_and_writes_audit(self):
        with tempfile.TemporaryDirectory() as td:
            audit_path = Path(td) / "approvals.jsonl"
            manager = ApprovalManager(audit_path)

            with patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value="APPROVE web_probe http://localhost"):
                manager.request(
                    "web_probe",
                    "http://localhost",
                    agent="web",
                    engagement="test-engagement",
                )

            lines = audit_path.read_text().strip().splitlines()
            self.assertEqual(len(lines), 1)
            event = json.loads(lines[0])
            self.assertTrue(event["approved"])
            self.assertEqual(event["action"], "web_probe")
            self.assertEqual(event["target"], "http://localhost")
            self.assertEqual(event["agent"], "web")
            self.assertEqual(event["engagement"], "test-engagement")

    def test_mismatched_challenge_denies_and_writes_audit(self):
        with tempfile.TemporaryDirectory() as td:
            audit_path = Path(td) / "approvals.jsonl"
            manager = ApprovalManager(audit_path)

            with patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value="wrong"):
                with self.assertRaises(ApprovalDenied):
                    manager.request("web_probe", "http://localhost")

            event = json.loads(audit_path.read_text().strip().splitlines()[0])
            self.assertFalse(event["approved"])
            self.assertEqual(event["reason"], "denied_or_mismatched_confirmation")

    def test_non_interactive_denies_and_writes_audit(self):
        with tempfile.TemporaryDirectory() as td:
            audit_path = Path(td) / "approvals.jsonl"
            manager = ApprovalManager(audit_path)

            with patch("sys.stdin.isatty", return_value=False):
                with self.assertRaises(ApprovalDenied):
                    manager.request("scan_target", "127.0.0.1")

            event = json.loads(audit_path.read_text().strip().splitlines()[0])
            self.assertFalse(event["approved"])
            self.assertEqual(event["reason"], "denied_non_interactive")


if __name__ == "__main__":
    unittest.main()
