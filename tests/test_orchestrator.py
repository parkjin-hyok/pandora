import tempfile
import unittest
from pathlib import Path

from pandora.config import ApprovalConfig, DownloadConfig, PandoraConfig, RuntimeConfig, ScopeConfig
from pandora.orchestrator import Orchestrator


class OrchestratorTests(unittest.TestCase):
    def test_orchestrator_runs_and_writes_state(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config = PandoraConfig(
                engagement="test-engagement",
                scope=ScopeConfig(
                    allowed_targets=["127.0.0.1"],
                    allowed_agents=["reporting"],
                ),
                runtime=RuntimeConfig(
                    workspace=tmpdir,
                    log_dir=f"{tmpdir}/logs",
                    state_backend="json",
                ),
                downloads=DownloadConfig(enabled=False),
                approvals=ApprovalConfig(mode="interactive"),
            )

            orchestrator = Orchestrator(config)
            orchestrator.run()

            state_path = Path(tmpdir) / "state" / "state.json"
            self.assertTrue(state_path.exists())


if __name__ == "__main__":
    unittest.main()
