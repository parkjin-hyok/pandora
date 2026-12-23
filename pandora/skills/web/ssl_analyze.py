from __future__ import annotations

import ssl
import socket
from datetime import datetime

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class SslAnalyzeSkill(Skill):
    name = "ssl_analyze"
    description = "TLS/SSL configuration and certificate analysis"
    risk = SkillRisk.LOW
    requires_approval = False

    def execute(
        self,
        target: str,
        context: SkillContext,
        port: int = 443,
        **kwargs,
    ) -> SkillResult:
        findings = []
        errors = []

        hostname = target.replace("https://", "").replace("http://", "").split("/")[0]

        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    cipher = ssock.cipher()
                    version = ssock.version()

                    findings.append({
                        "type": "ssl_info",
                        "host": hostname,
                        "port": port,
                        "tls_version": version,
                        "cipher": cipher[0] if cipher else None,
                        "cipher_bits": cipher[2] if cipher else None,
                        "certificate": {
                            "subject": dict(x[0] for x in cert.get("subject", [])),
                            "issuer": dict(x[0] for x in cert.get("issuer", [])),
                            "not_before": cert.get("notBefore"),
                            "not_after": cert.get("notAfter"),
                            "san": cert.get("subjectAltName", []),
                        },
                    })

                    # Check for weak protocols
                    if version in ("TLSv1", "TLSv1.1", "SSLv3"):
                        findings.append({
                            "type": "ssl_weak_protocol",
                            "host": hostname,
                            "protocol": version,
                            "severity": "high",
                        })

                    # Check expiry
                    not_after = cert.get("notAfter")
                    if not_after:
                        expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
                        days_left = (expiry - datetime.utcnow()).days
                        if days_left < 30:
                            findings.append({
                                "type": "ssl_expiring",
                                "host": hostname,
                                "days_remaining": days_left,
                                "severity": "medium",
                            })

        except Exception as exc:
            errors.append(f"SSL analysis failed for {hostname}:{port} - {exc}")

        return SkillResult(
            success=len(errors) == 0,
            skill_name=self.name,
            target=hostname,
            data={"port": port},
            findings=findings,
            errors=errors,
        )
