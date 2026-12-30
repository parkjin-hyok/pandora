import unittest

from pandora.config import ScopeConfig
from pandora.exceptions import ApprovalDenied, PolicyViolation
from pandora.policy import PolicyEngine


class PolicyEngineTests(unittest.TestCase):
    def test_agent_allowlist(self):
        policy = PolicyEngine(ScopeConfig(allowed_agents=["recon"]))
        self.assertTrue(policy.is_agent_allowed("recon").allowed)
        self.assertFalse(policy.is_agent_allowed("web").allowed)

    def test_target_allow_and_block(self):
        policy = PolicyEngine(ScopeConfig(
            allowed_targets=["127.0.0.1", "10.0.0.0/8"],
            blocked_targets=["10.1.1.1"]
        ))
        self.assertTrue(policy.is_target_allowed("127.0.0.1").allowed)
        self.assertTrue(policy.is_target_allowed("10.2.3.4").allowed)
        self.assertFalse(policy.is_target_allowed("10.1.1.1").allowed)
        self.assertFalse(policy.is_target_allowed("8.8.8.8").allowed)

    def test_forbidden_action(self):
        policy = PolicyEngine(ScopeConfig(forbidden_actions=["exploit"]))
        self.assertFalse(policy.is_action_allowed("exploit").allowed)
        self.assertTrue(policy.is_action_allowed("scan").allowed)

    def test_skill_declared_risk_requires_approval_even_if_not_in_high_risk_actions(self):
        # Regression test: a skill's own `requires_approval = True` (e.g.
        # KerberoastSkill, risk=HIGH) must gate execution on its own,
        # independent of whether the engagement's `high_risk_actions`
        # list happens to also name it. Before this fix, forgetting to
        # list the action in `high_risk_actions` silently skipped
        # approval entirely - fail-open instead of fail-closed.
        policy = PolicyEngine(ScopeConfig())  # high_risk_actions is empty
        with self.assertRaises(ApprovalDenied):
            policy.require_approval(
                "skill_kerberoast",
                "DOMAIN.LOCAL",
                skill_requires_approval=True,
            )

    def test_low_risk_skill_not_in_high_risk_actions_does_not_require_approval(self):
        policy = PolicyEngine(ScopeConfig())
        # Should not raise: neither the config list nor the skill's own
        # declaration calls for approval here.
        policy.require_approval(
            "skill_dns_enum",
            "example.com",
            skill_requires_approval=False,
        )


if __name__ == "__main__":
    unittest.main()