from __future__ import annotations

import urllib.request
import urllib.error
from pathlib import Path

from ..base import Skill, SkillContext, SkillResult, SkillRisk


class DirBruteforceSkill(Skill):
    name = "dir_bruteforce"
    description = "Directory and file discovery via HTTP probing"
    risk = SkillRisk.MEDIUM
    requires_approval = True

    DEFAULT_WORDLIST = [
        "admin", "login", "dashboard", "api", "config", "backup",
        "test", "dev", "staging", "uploads", "images", "assets",
        "robots.txt", "sitemap.xml", ".git", ".env", "wp-admin",
    ]

    def execute(
        self,
        target: str,
        context: SkillContext,
        wordlist: list[str] | None = None,
        extensions: list[str] | None = None,
        **kwargs,
    ) -> SkillResult:
        action = "skill_dir_bruteforce"
        context.policy.require_approval(
            action,
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )

        words = wordlist or self.DEFAULT_WORDLIST
        exts = extensions or [""]
        base = target.rstrip("/")

        findings = []
        errors = []

        for word in words:
            for ext in exts:
                path = f"{word}{ext}"
                url = f"{base}/{path}"
                try:
                    req = urllib.request.Request(
                        url,
                        headers={"User-Agent": "Pandora/0.1"},
                    )
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        if resp.status < 400:
                            findings.append({
                                "type": "discovered_path",
                                "url": url,
                                "status": resp.status,
                                "size": len(resp.read()),
                            })
                except urllib.error.HTTPError:
                    pass
                except Exception as exc:
                    errors.append(f"Probe failed for {url} - {exc}")

        return SkillResult(
            success=True,
            skill_name=self.name,
            target=target,
            data={"paths_tested": len(words) * len(exts)},
            findings=findings,
            errors=errors,
        )