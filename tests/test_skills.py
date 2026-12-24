import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pandora.config import ApprovalConfig, PandoraConfig, RuntimeConfig, ScopeConfig
from pandora.core.workspace import WorkspaceManager
from pandora.policy import PolicyEngine
from pandora.skills.base import SkillContext, SkillRisk
from pandora.skills.registry import SkillRegistry
from pandora.skills.recon import DnsEnumSkill, PortScanSkill
from pandora.skills.web import HttpProbeSkill, SslAnalyzeSkill
from pandora.state import PandoraState


class SkillRegistryTests(unittest.TestCase):
    def test_register_and_create(self):
        registry = SkillRegistry()
        registry.register(PortScanSkill)
        skill = registry.create("port_scan")
        self.assertIsNotNone(skill)
        self.assertEqual(skill.name, "port_scan")
        self.assertEqual(skill.risk, SkillRisk.MEDIUM)

    def test_list_skills(self):
        registry = SkillRegistry()
        registry.register(PortScanSkill)
        registry.register(DnsEnumSkill)
        registry.register(HttpProbeSkill)
        skills = registry.list_skills()
        self.assertIn("port_scan", skills)
        self.assertIn("dns_enum", skills)
        self.assertIn("http_probe", skills)

    def test_skills_by_risk(self):
        registry = SkillRegistry()
        registry.register(PortScanSkill)
        registry.register(DnsEnumSkill)
        registry.register(HttpProbeSkill)
        low = registry.skills_by_risk("low")
        self.assertIn("dns_enum", low)
        self.assertIn("http_probe", low)
        self.assertNotIn("port_scan", low)


class SkillExecutionTests(unittest.TestCase):
    def _make_context(self, tmpdir):
        config = PandoraConfig(
            engagement="skill-test",
            scope=ScopeConfig(
                allowed_targets=["127.0.0.1"],
                allowed_agents=["recon"],
            ),
            runtime=RuntimeConfig(
                workspace=tmpdir,
                log_dir=f"{tmpdir}/logs",
            ),
            approvals=ApprovalConfig(mode="disabled"),
        )
        workspace = WorkspaceManager(tmpdir)
        policy = PolicyEngine(config.scope, approval_config=config.approvals)
        state = PandoraState(engagement="skill-test")
        return SkillContext(
            engagement="skill-test",
            agent="recon",
            workspace=workspace,
            policy=policy,
            state=state,
            config=config,
        )

    def test_port_scan_skill_structure(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = self._make_context(td)
            skill = PortScanSkill()
            self.assertEqual(skill.name, "port_scan")
            self.assertTrue(skill.requires_approval)

    def test_dns_enum_skill_structure(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = self._make_context(td)
            skill = DnsEnumSkill()
            self.assertEqual(skill.name, "dns_enum")
            self.assertFalse(skill.requires_approval)

    def test_http_probe_skill_structure(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = self._make_context(td)
            skill = HttpProbeSkill()
            self.assertEqual(skill.name, "http_probe")
            self.assertFalse(skill.requires_approval)

    def test_ssl_analyze_skill_structure(self):
        with tempfile.TemporaryDirectory() as td:
            ctx = self._make_context(td)
            skill = SslAnalyzeSkill()
            self.assertEqual(skill.name, "ssl_analyze")


if __name__ == "__main__":
    unittest.main()
