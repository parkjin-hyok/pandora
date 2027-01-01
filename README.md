# Pandora

<div align="center">

<img src="https://i.imgur.com/76jz8Fq.png" alt="Pandora logo" width="160"/>

# **PANDORA**

*Modular, Multi-agent Penetration Testing Framework*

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
[![Roadmap](https://img.shields.io/badge/Roadmap-Phase%206-blue?style=for-the-badge)]()
[![Use Case](https://img.shields.io/badge/Use%20Case-Authorized%20Assessments-critical?style=for-the-badge)]()
[![OpSec](https://img.shields.io/badge/OpSec-Aware-333333?style=for-the-badge)]()
[![Engineering](https://img.shields.io/badge/Engineering-First--Principles-555555?style=for-the-badge)]()
[![Research](https://img.shields.io/badge/Mode-Research%20%26%20Build-111111?style=for-the-badge)]()
[![Skills](https://img.shields.io/badge/Core-Skill%20Registry-d81b60?style=for-the-badge)]()
[![Graph](https://img.shields.io/badge/Core-Attack%20Path%20Graph-7b1fa2?style=for-the-badge)]()
[![Approvals](https://img.shields.io/badge/Operator-Approval%20Gated-c62828?style=for-the-badge)]()
[![Intelligence](https://img.shields.io/badge/Subsystem-AI%20Assisted%20Analysis-0d9488?style=for-the-badge)]()
[![Discord](https://img.shields.io/badge/Discord-Join%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/4R2ksGCNSj)

</div>

## Overview

**Pandora** is a modular, multi-agent penetration testing framework engineered for scalable, autonomous security operations, featuring fail closed authorization and policy enforcement, operator controlled approval gates, a pluggable skill registry, graph driven attack-surface intelligence and attack path analysis, a SQLite-backed intent orchestration engine with atomic compare-and-swap (CAS) state transitions, goal decomposition, budget aware planning and execution, structured agent coordination, extensible reconnaissance and exploitation capabilities, and an MCP server interface enabling model agnostic LLM integration and interoperability across supported AI ecosystems.

It is built as a CLI-first orchestration system that coordinates specialized agents, enforces assessment policy, gates high-risk actions behind operator approval, maintains structured operational state, and transforms raw tool output into correlated findings, attack paths, and reports.

Pandora is not a toy scanner and not a monolithic exploit suite. It is designed as an extensible offensive-security operations framework: part orchestrator, part assessment copilot, part attack-path correlation engine, part reporting engine, and part integration layer for external security tooling.

The current implementation is a working MVP with a production-oriented architecture, real module separation, a pluggable skill system, centralized policy and approval enforcement, an attack-path graph engine, persistent state support, audit logging, task queuing, and multi-format reporting.

> **A note on this README:** sections below (Skills, Repository layout, Roadmap) are written to describe *categories and systems* rather than enumerate every file, specifically so new skills, agents, or graph correlators can be added without this document going stale. If you add a new capability, it almost always belongs under an existing section rather than needing a new one.

---

## Design Philosophy

Pandora is built around a few core principles:

### 1. Multi-agent decomposition

Instead of treating an assessment as a single linear script, Pandora decomposes work into specialized agents:

- **Recon Agent** for discovery and service enumeration
- **Web Agent** for HTTP-level probing and web surface validation
- **Downloader Agent** for controlled, scope-checked retrieval of remote artifacts into the local workspace
- **Active Directory Agent** for AD-focused assessment context
- **Cloud Agent** for cloud-provider review workflows
- **Graph Agent** for correlating every other agent's findings into an attack-path graph
- **Reporting Agent** for synthesis and export

This allows the framework to evolve into a more advanced autonomous assessment system without collapsing into spaghetti orchestration logic.

### 2. Policy-first operation

Pandora is designed for real offensive-security workflows, which means it must remain controllable, auditable, and scope-aware.

Every agent and skill invocation passes through a policy layer that evaluates:

- whether the agent is allowed to run
- whether the requested action is forbidden
- whether the target is inside the authorized scope
- whether the action requires explicit operator approval before it runs

High-risk skills (e.g. Kerberoasting, directory brute-forcing, BloodHound collection) declare their own risk level and approval requirement; the policy engine enforces it centrally rather than relying on each skill to remember to ask. Approval challenges and decisions are written to an append-only, fsync'd audit log.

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

A Rich-based terminal UI layer (`pandora/ui/`) is also under development for operators who want a live dashboard view of an engagement in progress, without changing how the CLI itself is invoked.

### 4. Structured state and auditability

Security tooling is only useful if it can explain what happened, why it happened, and what evidence supports the conclusion.

Pandora maintains:

- structured engagement state
- findings
- notes
- targets
- correlated attack paths
- report outputs
- audit logs
- execution logs

State can be persisted in:

- JSON
- SQLite

### 5. Extensibility by design

The framework is intentionally modular so it can grow into a more advanced system with:

- plugin-based agents
- a pluggable skill system per agent
- external tool adapters
- richer task scheduling
- graph-based correlation across all collected data
- an optional AI-assisted analysis layer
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

### Skill system

Each agent dispatches work to one or more **skills** — small, self-contained units of capability registered in a shared `SkillRegistry`. Every skill declares a `risk` level and whether it `requires_approval`; the orchestrator's policy layer enforces both centrally for every skill invocation, so a skill can't accidentally run ungated. Skill categories currently implemented:

- **Recon**: port scanning, service enumeration, DNS enumeration
- **Web**: HTTP probing, directory brute-forcing, TLS/SSL analysis
- **Active Directory**: domain enumeration, Kerberoasting, BloodHound collection
- **Network**: SMB enumeration, LDAP enumeration
- **Cloud**: IAM enumeration, S3 bucket auditing

### Policy enforcement

The policy engine supports:

- agent allowlists
- forbidden action lists (matched against both agent-level and skill-level action names)
- allowed target definitions
- blocked target definitions, including exclusion of blocked hosts from within an otherwise-allowed CIDR range
- CIDR target matching
- hostname matching
- wildcard domain matching
- centralized, fail-closed operator approval for any action a skill marks as high-risk

### Attack path graph engine

A dedicated graph subsystem (`pandora/graph/`) correlates findings produced by every agent and skill — open ports, weak TLS, kerberoastable accounts, exposed S3 buckets, SMB shares, IAM users, zone transfers, discovered web paths, and more — into a single attack-path graph for the engagement. This generalizes the idea BloodHound applies to Active Directory (collect → graph → shortest path to a high-value target) across all data Pandora gathers: network, web, AD, and cloud.

The graph subsystem provides:

- typed entity extraction per finding type, with a registry so new finding types can be mapped to graph entities without touching the core engine
- BFS-based attack path discovery between entry points (hosts, domains, users) and high-value targets (credentials, sessions, shares, buckets, roles, services)
- multi-factor path scoring (entity severity, edge exploitability, path depth, uniqueness) with severity classification and suggested mitigations
- chokepoint identification — nodes that appear across many attack paths, prioritized for remediation
- export to JSON, Graphviz DOT, and Markdown for both the full graph and the ranked attack paths

### Reconnaissance

The recon agent integrates with Nmap and parses XML output into structured findings. It captures:

- host addresses
- open ports
- service names
- product metadata
- version metadata
- protocol information

### Web probing

The web agent performs HTTP-level probing and directory/TLS analysis, recording:

- reachability
- response status
- server headers
- response body previews
- discovered paths
- TLS/certificate posture

### Download management

The downloader agent retrieves files from configured URLs and stores them in the local workspace under `downloads/`. Every redirect hop is re-checked against policy scope, and downloads are size-capped, so a server can't silently redirect the agent to an out-of-scope host or exhaust workspace disk space.

This is useful for:

- retrieving assessment artifacts
- pulling remote files during analysis
- staging evidence
- collecting files for offline inspection

### AD and cloud assessment

The AD agent integrates domain enumeration, Kerberoasting, and BloodHound collection skills. The cloud agent integrates IAM and S3 auditing skills. Both remain extension points for deeper integration with tools such as:

- NetExec
- Impacket (beyond the current Kerberoast integration)
- PowerView-style collectors
- AWS CLI (beyond the current IAM/S3 integration)
- Azure CLI
- GCP SDK

### Optional AI-assisted analysis

An intelligence subsystem (`pandora/intelligence/`) defines a provider-agnostic interface (`IntelligenceProvider`) for routing supplied evidence to a local or self-hosted LLM (e.g. via Ollama or an OpenAI-compatible endpoint) for correlation assistance and narrative analysis. It is explicitly scoped: the system prompt instructs the provider to treat supplied evidence as untrusted, never fabricate findings or claim unexecuted actions, and never authorize actions or expand scope — execution authorization stays with Pandora's policy layer. This subsystem is currently a standalone module and not yet wired into the orchestrator's default run path.

### Reporting

The reporting subsystem emits:

- JSON
- Markdown
- HTML

Reports include:

- engagement metadata
- targets
- findings
- correlated attack paths and chokepoints (when the graph agent has run)
- remediation notes
- operational notes

### Workspace management

The workspace manager creates and maintains a structured working directory with dedicated subdirectories for:

- downloads
- exports (including attack graph JSON/DOT exports)
- reports
- state

### SQLite persistence

Pandora supports SQLite-backed state persistence, enabling:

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

Agents are specialized execution units that inherit from a common base class and implement their own `run()` behavior, dispatching to skills where applicable.

Current agents include:

- `ReconAgent`
- `WebAgent`
- `DownloaderAgent`
- `ActiveDirectoryAgent`
- `CloudAgent`
- `GraphAgent`
- `ReportingAgent`

### Skill layer

Skills are the unit of capability within an agent — e.g. `PortScanSkill`, `KerberoastSkill`, `S3AuditSkill`. Each declares its own risk level and approval requirement, and is resolved at runtime through a shared `SkillRegistry`.

### Policy layer

The policy engine is responsible for enforcing engagement boundaries, gating high-risk skill and agent actions behind operator approval, and reducing the risk of out-of-scope or unauthorized activity.

### Graph layer

The graph layer (`pandora/graph/`) extracts typed entities and relationships from findings, builds the attack-path graph, finds and scores paths, and exports the result.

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

### Intelligence layer

An optional, provider-agnostic layer for routing supplied evidence to a local/self-hosted LLM for analysis assistance, separate from and never authoritative over the policy/approval control plane.

### Reporting layer

The reporting layer transforms internal state — including correlated attack paths — into operator-consumable outputs.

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
│   ├── graph.py
│   └── reporting.py
├── skills/
│   ├── base.py
│   ├── registry.py
│   ├── recon/        # port scanning, service enum, DNS enum
│   ├── web/           # HTTP probing, dir bruteforce, SSL analysis
│   ├── ad/            # AD enum, Kerberoast, BloodHound collection
│   ├── network/       # SMB enum, LDAP enum
│   └── cloud/         # IAM enum, S3 audit
├── graph/
│   ├── models.py
│   ├── extractor.py
│   ├── builder.py
│   ├── pathfinder.py
│   ├── scorer.py
│   └── exporter.py
├── intelligence/
│   ├── base.py
│   ├── manager.py
│   ├── prompts.py
│   ├── schemas.py
│   └── providers/     # ollama, OpenAI-compatible
├── ui/
│   ├── terminal.py
│   ├── dashboard.py
│   ├── panels.py
│   └── theme.py
├── core/
│   ├── queue.py
│   ├── plugins.py
│   ├── approvals.py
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
- approval mode
- plugin definitions
- domain-specific sections for AD and cloud workflows

### Example

```yaml
engagement: "pandora-assessment"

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
    - "graph"
    - "reporting"
  forbidden_actions:
    - "exploit"
    - "dir_bruteforce"
  high_risk_actions:
    # Agent-level actions requiring operator approval.
    # Skill-level actions don't need to be listed here - approval is
    # forced by each skill's own requires_approval flag.
    - "scan_target"
    - "web_probe"
    - "download_file"
    - "ad_domain_review"
    - "cloud_provider_review"
    - "build_attack_graph"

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

approvals:
  mode: "interactive"
  operator_name: null
  prompt_timeout_seconds: null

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
- which actions require explicit operator approval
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
- invokes Nmap via the `port_scan` and `service_enum` skills
- parses XML output
- records open services as findings

### WebAgent

Purpose:
- basic web surface validation
- HTTP reachability checks
- header and body capture
- directory discovery and TLS posture review

### DownloaderAgent

Purpose:
- retrieve remote files, with scope re-checked on every redirect hop
- store artifacts locally
- support evidence collection and analysis workflows

### ActiveDirectoryAgent

Purpose:
- AD assessment via the `ad_enum`, `kerberoast`, and `bloodhound_collect` skills
- domain context tracking
- future integration point for NetExec, PowerView-style collectors, and deeper Impacket usage

### CloudAgent

Purpose:
- cloud assessment via the `iam_enum` and `s3_audit` skills
- provider-level context tracking
- future integration point for broader AWS, Azure, and GCP tooling

### GraphAgent

Purpose:
- correlate every other agent's findings into a single attack-path graph
- identify and score attack paths toward high-value targets
- surface chokepoints for prioritized remediation
- export the graph and ranked paths to JSON, DOT, and Markdown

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
- operator approval challenges and outcomes (append-only, fsync'd JSONL)
- agent and skill execution events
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

### Adding a new skill

Create a new file under the appropriate `pandora/skills/<category>/` directory, inherit from `Skill`, declare `name`, `risk`, and `requires_approval`, and implement `execute()`. Register the skill class with the orchestrator's `SkillRegistry`. Scope and approval enforcement is handled centrally by `Agent.run_skill` - a skill does not need to call the policy layer itself.

### Adding a new graph correlator

If a new skill introduces a finding `type` the graph engine doesn't already recognize, add an extractor method in `pandora/graph/extractor.py` and map it in `extractor_map`. Everything else (building, path-finding, scoring, export) works against the resulting typed entities without further changes.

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

Pandora includes policy enforcement, centralized approval gating, and audit logging to support disciplined operation, but none of this is a substitute for authorization, judgment, or operational oversight.

---

## Roadmap

Planned future enhancements include:

- wiring the intelligence subsystem into the orchestrator's default run path
- deeper AD tooling integration (NetExec, PowerView-style collectors)
- broader cloud CLI collectors (Azure, GCP)
- richer graph correlators for additional finding types
- REST API control plane
- daemon mode
- scheduled task execution
- secrets and log analysis agents
- enhanced HTML reporting, including embedded attack-path visualization
- Docker packaging
- more robust plugin ecosystem

---

## Development status

Pandora is in active development.

The current codebase is a working MVP with real architectural structure and functional components, including a centralized policy/approval control plane and an attack-path graph engine. It is designed to scale into a more advanced multi-agent offensive-security platform over time.

---

## Contributing

Contributions are welcome.

Recommended areas for contribution:

- new skill implementations
- new graph correlators
- external tool integrations
- reporting improvements
- state backend enhancements
- test coverage
- documentation
- CLI UX improvements

Join the community and discuss development on [Discord](https://discord.gg/4R2ksGCNSj).

---

## Disclaimer

Pandora is provided for lawful, authorized security testing and research purposes only.

Do not use this project against systems you do not own or do not have explicit permission to assess.