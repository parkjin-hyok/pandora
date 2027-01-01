"""Shared default skill registration.

This list is the single source of truth for which skill classes ship
registered by default. It previously existed only as a hardcoded list
inside Orchestrator._register_default_skills; it is extracted here so
that both the CLI orchestrator and the MCP server (pandora/mcp/server.py)
register the exact same skill set without risk of drift between the
two entry points.
"""

from .ad import AdEnumSkill, BloodhoundCollectSkill, KerberoastSkill
from .cloud import IamEnumSkill, S3AuditSkill
from .network import LdapEnumSkill, SmbEnumSkill
from .recon import DnsEnumSkill, PortScanSkill, ServiceEnumSkill
from .registry import SkillRegistry
from .web import DirBruteforceSkill, HttpProbeSkill, SslAnalyzeSkill

DEFAULT_SKILLS = [
    PortScanSkill,
    ServiceEnumSkill,
    DnsEnumSkill,
    HttpProbeSkill,
    DirBruteforceSkill,
    SslAnalyzeSkill,
    AdEnumSkill,
    KerberoastSkill,
    BloodhoundCollectSkill,
    SmbEnumSkill,
    LdapEnumSkill,
    IamEnumSkill,
    S3AuditSkill,
]


def register_default_skills(registry: SkillRegistry) -> None:
    """Register every skill in DEFAULT_SKILLS onto the given registry."""
    for skill_class in DEFAULT_SKILLS:
        registry.register(skill_class)