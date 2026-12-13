import json
import tempfile
import unittest
from pathlib import Path

from pandora.config import ScopeConfig
from pandora.policy import PolicyEngine


class ApprovalPolicyTests(unittest.TestCase):
    def test_high_risk_action_fails_closed_without_manager(self):
        policy = PolicyEngine(ScopeConfig(high_risk_actions=["web_probe"]))
        with self.assertRaises(PermissionError):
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


if __name__ == "__main__":
    unittest.main()
