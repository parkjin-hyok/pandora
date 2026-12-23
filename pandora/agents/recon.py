from .base import Agent


class ReconAgent(Agent):
    name = "recon"

    def run(self) -> None:
        self.enforce_policy("run_recon")
        self.logger.info("[recon] starting reconnaissance via skills")

        for target in self.config.scope.allowed_targets:
            self.state.add_target(target)

            # Port scan via skill
            try:
                result = self.run_skill("port_scan", target)
                self.logger.info(
                    "[recon] port_scan on %s: %d findings",
                    target,
                    len(result.findings),
                )
            except Exception as exc:
                self.logger.warning("[recon] port_scan failed for %s: %s", target, exc)

            # DNS enum for domain-like targets
            if not target.replace(".", "").isdigit():
                try:
                    result = self.run_skill("dns_enum", target)
                    self.logger.info(
                        "[recon] dns_enum on %s: %d findings",
                        target,
                        len(result.findings),
                    )
                except Exception as exc:
                    self.logger.warning("[recon] dns_enum failed for %s: %s", target, exc)

        self.logger.info("[recon] reconnaissance complete")
