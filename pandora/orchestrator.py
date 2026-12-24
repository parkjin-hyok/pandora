# Add to imports
from .agents.graph import GraphAgent

# In __init__, add to agents list (before ReportingAgent):
self.agents: list[Agent] = [
    ReconAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    WebAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    DownloaderAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    ActiveDirectoryAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    CloudAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    GraphAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
    ReportingAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
]
