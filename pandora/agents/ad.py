from ..state import Finding
from .base import Agent


class ActiveDirectoryAgent(Agent):
    name = "ad"

    def run(self) -> None:
        self.enforce_policy("run_ad_assessment")
        self.logger.info("[ad] starting AD assessment")

        ad_config = self.config.raw.get("ad", {}) or {}
        domains = ad_config.get("domains", []) or []

        for domain in domains:
            self.enforce_policy("ad_domain_review", domain)
            self.state.add_target(domain)
            self.state.add_finding(Finding(
                title=f"AD domain reviewed: {domain}",
                severity="info",
                target=domain,
                description="Active Directory domain was reviewed for assessment context.",
                evidence={
                    "domain": domain,
                },
                remediation="Review domain trust, privileged groups, and attack paths with dedicated AD tooling."
            ))

        self.logger.info("[ad] AD assessment complete")
