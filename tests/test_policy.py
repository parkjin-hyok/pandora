import unittest

from pandora.config import ScopeConfig
from pandora.exceptions import PolicyViolation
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


if __name__ == "__main__":
    unittest.main()
