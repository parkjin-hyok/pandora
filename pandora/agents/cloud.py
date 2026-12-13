from ..state import Finding
from .base import Agent


class CloudAgent(Agent):
    name = "cloud"

    def run(self) -> None:
        self.enforce_policy("run_cloud_assessment")
        self.logger.info("[cloud] starting cloud assessment")

        cloud_config = self.config.raw.get("cloud", {}) or {}
        providers = cloud_config.get("providers", []) or []

        for provider in providers:
            self.enforce_policy("cloud_provider_review", provider)
            self.state.add_target(provider)
            self.state.add_finding(Finding(
                title=f"Cloud provider reviewed: {provider}",
                severity="info",
                target=provider,
                description="Cloud provider was reviewed for assessment context.",
                evidence={
                    "provider": provider,
                },
                remediation="Review IAM policies, public exposure, logging, and privilege escalation paths."
            ))

        self.logger.info("[cloud] cloud assessment complete")
