# Pandora

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Build](https://img.shields.io/badge/Build-MVP-orange?style=for-the-badge)]()
[![CLI](https://img.shields.io/badge/Interface-CLI-black?style=for-the-badge)]()
[![Agents](https://img.shields.io/badge/Architecture-Multi--Agent-purple?style=for-the-badge)]()
[![Security](https://img.shields.io/badge/Domain-Offensive%20Security-red?style=for-the-badge)]()
[![Audit](https://img.shields.io/badge/Audit-Enabled-success?style=for-the-badge)]()
[![Policy](https://img.shields.io/badge/Policy-Enforced-blue?style=for-the-badge)]()
[![SQLite](https://img.shields.io/badge/State-SQLite-lightgrey?style=for-the-badge&logo=sqlite)]()
[![YAML](https://img.shields.io/badge/Config-YAML-000000?style=for-the-badge)]()
[![Rich](https://img.shields.io/badge/TUI-Rich-ff69b4?style=for-the-badge)]()
[![Modular](https://img.shields.io/badge/Design-Modular-0aa6c0?style=for-the-badge)]()
[![Extensible](https://img.shields.io/badge/Design-Extensible-2ea043?style=for-the-badge)]()
[![Automation](https://img.shields.io/badge/Core-Automation-8a2be2?style=for-the-badge)]()
[![Orchestration](https://img.shields.io/badge/Core-Orchestration-0052cc?style=for-the-badge)]()
[![Recon](https://img.shields.io/badge/Agents-Recon-informational?style=for-the-badge)]()
[![Web](https://img.shields.io/badge/Agents-Web-blueviolet?style=for-the-badge)]()
[![AD](https://img.shields.io/badge/Agents-Active%20Directory-darkblue?style=for-the-badge)]()
[![Cloud](https://img.shields.io/badge/Agents-Cloud-00bfff?style=for-the-badge)]()
[![Downloader](https://img.shields.io/badge/Agents-Downloader-6f42c1?style=for-the-badge)]()
[![Reporting](https://img.shields.io/badge/Agents-Reporting-22863a?style=for-the-badge)]()
[![Queue](https://img.shields.io/badge/Core-Task%20Queue-yellow?style=for-the-badge)]()
[![Plugins](https://img.shields.io/badge/Core-Plugin%20Loader-ff9800?style=for-the-badge)]()
[![Workspace](https://img.shields.io/badge/Core-Workspace%20Manager-444444?style=for-the-badge)]()
[![Nmap](https://img.shields.io/badge/Integration-Nmap-0040ff?style=for-the-badge)]()
[![Testing](https://img.shields.io/badge/Tests-Pytest-brightgreen?style=for-the-badge)]()
[![Status](https://img.shields.io/badge/Status-Active%20Development-success?style=for-the-badge)]()
[![Roadmap](https://img.shields.io/badge/Roadmap-Phase%203-blue?style=for-the-badge)]()
[![Use Case](https://img.shields.io/badge/Use%20Case-Authorized%20Assessments-critical?style=for-the-badge)]()
[![OpSec](https://img.shields.io/badge/OpSec-Aware-333333?style=for-the-badge)]()
[![Engineering](https://img.shields.io/badge/Engineering-First--Principles-555555?style=for-the-badge)]()
[![Research](https://img.shields.io/badge/Mode-Research%20%26%20Build-111111?style=for-the-badge)]()

</div>

## Overview

**Pandora** is a modular, multi-agent penetration testing framework designed for authorized security assessments, adversary emulation, red team operations, and security research workflows.

It is built as a CLI-first orchestration system that coordinates specialized agents, enforces assessment policy, maintains structured operational state, and transforms raw tool output into actionable findings and reports.

Pandora is not a toy scanner and not a monolithic exploit suite. It is designed as an extensible offensive-security operations framework: part orchestrator, part assessment copilot, part reporting engine, and part integration layer for external security tooling.

The current implementation is a working MVP with a production-oriented architecture, real module separation, persistent state support, audit logging, policy enforcement, plugin loading, task queuing, and multi-format reporting.

---

## Design Philosophy

Pandora is built around a few core principles:

### 1. Multi-agent decomposition

Instead of treating an assessment as a single linear script, Pandora decomposes work into specialized agents:

- **Recon Agent** for discovery and service enumeration
- **Web Agent** for HTTP-level probing and web surface validation
- **Downloader Agent** for controlled retrieval of remote artifacts into the local workspace
- **Active Directory Agent** for AD-focused assessment context
- **Cloud Agent** for cloud-provider review workflows
- **Reporting Agent** for synthesis and export

This allows the framework to evolve into a more advanced autonomous assessment system without collapsing into spaghetti orchestration logic.

### 2. Policy-first operation

Pandora is designed for real offensive-security workflows, which means it must remain controllable, auditable, and scope-aware.

Every agent operation passes through a policy layer that evaluates:

- whether the agent is allowed to run
- whether the requested action is forbidden
- whether the target is inside the authorized scope

This makes Pandora suitable for controlled engagements and disciplined lab work.

### 3. CLI-native control plane

Pandora is intentionally CLI-first. The command line remains the most practical interface for operators who want:

- fast iteration
- scriptability
- transparent execution
- easy automation
- direct integration into shell workflows

The CLI currently supports:

- `run`
- `validate`
- `workspace`

### 4. Structured state and auditability

Security tooling is only useful if it can explain what happened, why it happened, and what evidence supports the conclusion.

Pandora maintains:

- structured engagement state
- findings
- notes
- targets
- report outputs
- audit logs
- execution logs

State can be persisted in:

- JSON
- SQLite

### 5. Extensibility by design

The framework is intentionally modular so it can grow into a more advanced system with:

- plugin-based agents
- external tool adapters
- richer task scheduling
- more sophisticated state graphs
- future REST or daemon modes

---

## Current capabilities

### Multi-agent orchestration

Pandora uses a central orchestrator to coordinate agents through a task queue. The orchestrator:

- loads configuration
- initializes workspace and logging
- evaluates policy
- queues agent execution
- handles failures gracefully
- persists final state
- emits structured reports

### Policy enforcement

The policy engine supports:

- agent allowlists
- forbidden action lists
- allowed target definitions
- blocked target definitions
- CIDR target matching
- hostname matching
- wildcard domain matching

### Reconnaissance

The recon agent currently integrates with Nmap and parses XML output into structured findings.

It captures:

- host addresses
- open ports
- service names
- product metadata
- version metadata
- protocol information

### Web probing

The web agent performs lightweight HTTP probing and records:

- reachability
- response status
- server headers
- response body previews

### Download management

The downloader agent retrieves files from configured URLs and stores them in the local workspace under `downloads/`.

This is useful for:

- retrieving assessment artifacts
- pulling remote files during analysis
- staging evidence
- collecting files for offline inspection

### AD and cloud assessment scaffolding

The AD and cloud agents currently provide structured assessment context and can be extended into deeper integrations with tools such as:

- BloodHound
- NetExec
- Impacket
- PowerView-style collectors
- AWS CLI
- Azure CLI
- GCP SDK

### Reporting

The reporting subsystem currently emits:

- JSON
- Markdown
- HTML

Reports include:

- engagement metadata
- targets
- findings
- remediation notes
- operational notes

### Workspace management

The workspace manager creates and maintains a structured working directory with dedicated subdirectories for:

- downloads
- exports
- reports
- state

### SQLite persistence

Pandora now supports SQLite-backed state persistence, enabling:

- durable state retention
- easier downstream analytics
- better long-running engagement support
- future querying and reporting extensions

### Plugin loading

A plugin loader is included so additional capabilities can be added dynamically without rewriting the orchestrator.

### Task queue

A lightweight in-process task queue is included for agent scheduling and execution flow control.

---

## Architecture

At a high level, Pandora is organized into these layers:

### CLI layer

The CLI layer exposes operator-facing commands and acts as the entrypoint for:

- validation
- execution
- workspace inspection

### Orchestration layer

The orchestrator coordinates:

- agent lifecycle
- task queue processing
- state persistence
- plugin loading
- error containment

### Agent layer

Agents are specialized execution units that inherit from a common base class and implement their own `run()` behavior.

Current agents include:

- `ReconAgent`
- `WebAgent`
- `DownloaderAgent`
- `ActiveDirectoryAgent`
- `CloudAgent`
- `ReportingAgent`

### Policy layer

The policy engine is responsible for enforcing engagement boundaries and reducing the risk of out-of-scope or unauthorized activity.

### State layer

The state layer tracks engagement artifacts including:

- targets
- findings
- notes
- metadata

### Storage layer

The storage layer abstracts persistence and currently supports:

- JSON file state
- SQLite state

### Tool layer

The tool layer wraps external utilities and normalizes their outputs.

Current integration:

- Nmap

### Reporting layer

The reporting layer transforms internal state into operator-consumable outputs.

---

## Repository layout

```text
pandora/
├── agents/
│   ├── base.py
│   ├── recon.py
│   ├── web.py
│   ├── downloader.py
│   ├── ad.py
│   ├── cloud.py
│   └── reporting.py
├── core/
│   ├── queue.py
│   ├── plugins.py
│   └── workspace.py
├── storage/
│   ├── base.py
│   └── sqlite.py
├── reporting/
│   └── renderers.py
├── tools/
│   ├── base.py
│   ├── command.py
│   └── nmap.py
├── utils/
│   └── validators.py
├── cli.py
├── config.py
├── logging_setup.py
├── orchestrator.py
├── policy.py
└── state.py
```

---

## Installation

### Requirements

- Python 3.10+
- pip
- optional: `nmap` installed locally if using the recon agent

### Setup

```bash
git clone <your-repo-url>
cd pandora
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Optional editable install

```bash
pip install -e .
```

---

## Quick start

### Validate configuration

```bash
python -m pandora validate --config configs/example.yml
```

### Run an engagement

```bash
python -m pandora run --config configs/example.yml
```

### Inspect workspace files

```bash
python -m pandora workspace --config configs/example.yml
```

### Inspect a workspace subdirectory

```bash
python -m pandora workspace --config configs/example.yml --subdirectory downloads
```

### Run tests

```bash
pytest -q
```

---

## Configuration model

Pandora uses YAML for configuration.

A typical config includes:

- engagement metadata
- scope definitions
- runtime settings
- download settings
- plugin definitions
- domain-specific sections for AD and cloud workflows

### Example

```yaml
engagement: "pandora-phase2-assessment"

scope:
  allowed_targets:
    - "127.0.0.1"
    - "localhost"
    - "http://localhost"
  blocked_targets:
    - "192.168.0.0/16"
  allowed_agents:
    - "recon"
    - "web"
    - "downloader"
    - "ad"
    - "cloud"
    - "reporting"
  forbidden_actions:
    - "exploit"
    - "bruteforce"

runtime:
  workspace: "workspace"
  log_dir: "logs"
  verbose: true
  state_backend: "sqlite"
  sqlite_path: "workspace/pandora.db"

downloads:
  enabled: true
  destination: "downloads"
  urls:
    - "https://example.com/"

ad:
  domains:
    - "example.local"

cloud:
  providers:
    - "aws"
    - "azure"

plugins: []
```

---

## Operational model

Pandora is designed around explicit engagement definition.

A valid engagement should define:

- what targets are in scope
- what targets are out of scope
- which agents are allowed to run
- which actions are forbidden
- where outputs should be stored
- how state should be persisted

This model keeps the framework suitable for:

- lab testing
- internal assessments
- controlled red team workflows
- research and development

---

## Current agents

### ReconAgent

Purpose:
- target enumeration
- service discovery
- port analysis

Current implementation:
- invokes Nmap
- parses XML output
- records open services as findings

### WebAgent

Purpose:
- basic web surface validation
- HTTP reachability checks
- header and body capture

### DownloaderAgent

Purpose:
- retrieve remote files
- store artifacts locally
- support evidence collection and analysis workflows

### ActiveDirectoryAgent

Purpose:
- AD assessment scaffolding
- domain context tracking
- future integration point for BloodHound, NetExec, Impacket, and related tooling

### CloudAgent

Purpose:
- cloud assessment scaffolding
- provider-level context tracking
- future integration point for AWS, Azure, and GCP tooling

### ReportingAgent

Purpose:
- synthesize state into operator-ready reports
- export JSON, Markdown, and HTML outputs

---

## State management

Pandora supports two state backends:

### JSON

Useful for:
- simple engagements
- easy inspection
- portable output

### SQLite

Useful for:
- persistent state
- larger assessments
- future query workflows
- downstream analytics

The backend can be selected in the runtime configuration.

---

## Audit and logging

Pandora maintains separate operational and audit logs.

### Operational logs

Used for:
- debugging
- execution tracing
- agent status
- orchestration events

### Audit logs

Used for:
- policy decisions
- agent execution events
- action authorization checks

This separation is important for both operator visibility and assessment traceability.

---

## Extensibility

### Adding a new agent

Create a new file in `pandora/agents/`, inherit from `Agent`, and implement `run()`.

Example skeleton:

```python
from .base import Agent

class ExampleAgent(Agent):
    name = "example"

    def run(self) -> None:
        self.enforce_policy("run_example")
        self.logger.info("[example] running")
```

Then register it in the orchestrator.

### Adding a new tool wrapper

Create a new file in `pandora/tools/`, inherit from `Tool`, and implement `run()`.

### Adding plugins

Use the plugin loader to dynamically import additional modules.

---

## Security considerations

Pandora is intended for authorized security testing only.

Operators are responsible for:

- obtaining proper authorization
- defining scope accurately
- respecting legal and contractual boundaries
- handling collected data responsibly
- protecting logs, reports, and artifacts

Pandora includes policy enforcement to support disciplined operation, but policy enforcement is not a substitute for authorization, judgment, or operational oversight.

---

## Roadmap

Planned future enhancements include:

- deeper AD tooling integration
- cloud CLI collectors
- richer attack-path modeling
- graph-based state representation
- operator approval workflows
- REST API control plane
- daemon mode
- scheduled task execution
- secrets and log analysis agents
- enhanced HTML reporting
- Docker packaging
- more robust plugin ecosystem

---

## Development status

Pandora is in active development.

The current codebase is a working MVP with real architectural structure and functional components. It is designed to scale into a more advanced multi-agent offensive-security platform over time.

---

## Contributing

Contributions are welcome.

Recommended areas for contribution:

- new agent implementations
- external tool integrations
- reporting improvements
- state backend enhancements
- test coverage
- documentation
- CLI UX improvements

---

## Disclaimer

Pandora is provided for lawful, authorized security testing and research purposes only.

Do not use this project against systems you do not own or do not have explicit permission to assess.
```
