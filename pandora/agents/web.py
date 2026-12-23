from .base import Agent


class WebAgent(Agent):
    name = "web"

    def run(self) -> None:
        self.enforce_policy("run_web_checks")
        self.logger.info("[web] starting web checks via skills")

        for target in self.config.scope.allowed_targets:
            if not target.startswith("http://") and not target.startswith("https://"):
                continue

            self.state.add_target(target)

            try:
                result = self.run_skill("http_probe", target)
                self.logger.info(
                    "[web] http_probe on %s: %d findings",
                    target,
                    len(result.findings),
                )
            except Exception as exc:
                self.logger.warning("[web] http_probe failed for %s: %s", target, exc)

            if target.startswith("https://"):
                try:
                    result = self.run_skill("ssl_analyze", target)
                    self.logger.info(
                        "[web] ssl_analyze on %s: %d findings",
                        target,
                        len(result.findings),
                    )
                except Exception as exc:
                    self.logger.warning("[web] ssl_analyze failed for %s: %s", target, exc)

        self.logger.info("[web] web checks complete")
