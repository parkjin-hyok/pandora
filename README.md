PANDORA

Modular Multi-Agent Security Assessment & Orchestration Framework

Pandora is a modular security assessment framework built to coordinate specialized agents through a centralized orchestration, policy enforcement, execution, and intelligence layer.

⸻

01. Overview

Pandora is designed to transform security assessment from a collection of independent scripts into a coordinated operational framework.

At its core is a central orchestrator responsible for initializing shared services, coordinating specialized agents, enforcing assessment policy, managing execution infrastructure, maintaining persistent state, and consolidating results.

The framework brings together four primary engineering domains:

* Agent Orchestration — Coordination of specialized assessment components through a common execution lifecycle.
* Policy & Authorization — Scope validation, permitted-agent controls, and restrictions on prohibited operations.
* Execution Infrastructure — Task coordination, workspace management, artifact handling, plugins, and persistence.
* Assessment Intelligence — Structured findings, operational records, and multi-format reporting.

Pandora is intended for authorized penetration testing, internal security validation, controlled red-team exercises, infrastructure assessment, and security research.

It is not intended to operate as an unrestricted autonomous exploitation platform.

02. Engineering Objectives

Pandora is developed around the following architectural requirements:

Objective	Engineering Requirement
Modularity	Independent and maintainable components
Scope Integrity	Explicit assessment boundaries
Policy Enforcement	Authorization before protected operations
Observability	Inspectable execution and decisions
Reproducibility	Persistent assessment state
Extensibility	Integration without rewriting core orchestration
Separation of Concerns	Independent policy, execution, and reporting layers
Controlled Autonomy	Automation subordinate to authorization
Operational Clarity	Distinguishable success, failure, and policy denial

These objectives guide implementation decisions and prevent the framework from becoming a tightly coupled collection of tool wrappers.

03. System Architecture

Pandora follows a layered architecture built around a central orchestration service.

The configuration layer defines the assessment environment. The policy layer evaluates operational permissions. The orchestrator coordinates agents and shared services. The execution infrastructure manages tasks, plugins, workspaces, and persistent state. The reporting layer consolidates results into usable outputs.

Architectural Components

Configuration Layer

Responsible for loading structured YAML configuration and exposing normalized runtime parameters.

Configuration concerns include assessment targets, permitted agents, prohibited actions, workspace settings, downloads, persistence, infrastructure context, and plugin declarations.

Policy Enforcement Layer

Provides the framework’s authorization boundary.

Policy evaluation includes agent allowlists, forbidden actions, target matching, network scope, and approval requirements where implemented.

Orchestration Layer

Coordinates initialization, agent registration, task execution, state updates, and reporting.

It provides a common execution lifecycle without requiring individual agents to implement independent orchestration systems.

Agent Layer

Contains specialized components responsible for defined assessment functions.

Execution Infrastructure

Provides task coordination, plugin loading, workspace management, artifact handling, and state persistence.

Reporting Layer

Consolidates assessment information into JSON, Markdown, and HTML output.

04. Current Agent Architecture

Agent	Responsibility
Reconnaissance	Configured reconnaissance operations
Web Assessment	Configured web assessment operations
Downloader	Retrieval of configured remote resources
Active Directory Context	Directory-environment context processing
Cloud Context	Cloud-environment context processing
Reporting	Consolidation and rendering of assessment results

The Active Directory and Cloud agents currently provide context-oriented functionality. They should not be interpreted as complete native collection integrations.

05. Execution Infrastructure

Task Queue

Pandora includes an in-memory task queue that separates task submission from task consumption.

It provides an execution coordination abstraction for future scheduling, concurrency management, and worker expansion.

It is not currently a durable distributed job broker.

Plugin System

The plugin loader provides an extension mechanism for integrating additional functionality without tightly coupling external integrations to the core orchestrator.

Plugins remain subject to the framework’s operational constraints.

Workspace Management

The workspace provides a consistent location for locally managed assessment artifacts.

Its primary areas include:

* Downloads
* Exports
* Reports

Workspace inspection functionality provides visibility into managed artifacts.

Downloaded files must be treated as untrusted input and should not be executed automatically.

State and Persistence

Pandora includes a SQLite-backed state persistence implementation.

The state layer provides local persistence for assessment information and supports a more consistent representation of execution data across framework components.

SQLite provides local persistence, not distributed coordination.

06. Reporting and Output

Pandora supports three reporting formats:

Format	Purpose
JSON	Machine-readable output and downstream processing
Markdown	Technical documentation and review
HTML	Browser-readable reporting

The reporting subsystem is designed to remain independent of individual agent implementations.

This allows output formats to evolve without requiring every agent to maintain separate reporting logic.

07. Current Capability Matrix

The following table distinguishes existing functionality from planned development.

Capability	Status
CLI entry point	Implemented
YAML configuration	Implemented
Target scope enforcement	Implemented
Agent allowlist	Implemented
Forbidden action policy	Implemented
Central orchestration	Implemented
Reconnaissance agent	Implemented
Web assessment agent	Implemented
Downloader agent	Implemented
Local download handling	Implemented
Workspace inspection	Implemented
SQLite state backend	Implemented
Plugin loader	Implemented
In-memory task queue	Implemented
Active Directory context agent	Implemented
Cloud context agent	Implemented
JSON reporting	Implemented
Markdown reporting	Implemented
HTML reporting	Implemented
Nmap wrapper	Implemented
Operator approval workflow	Phase 3 integration
BloodHound integration	Planned
NetExec integration	Planned
Impacket integration	Planned
AWS CLI collectors	Planned
Azure CLI collectors	Planned
GCP CLI collectors	Planned
Attack-path graph	Planned
Web crawling and endpoint extraction	Planned
Secrets and log analysis	Planned
Desktop synchronization	Planned
Daemon mode	Planned
REST API	Planned

A capability is not considered operational merely because a module or directory exists. Implementation, integration, authorization behavior, and appropriate testing determine its status.

08. Repository Structure

The project is organized around functional boundaries:

* configs/ — Example configuration.
* pandora/ — Core application package.
* pandora/agents/ — Specialized agent implementations.
* pandora/core/ — Shared infrastructure, including plugins, queue, and workspace.
* pandora/reporting/ — Reporting renderers.
* pandora/tools/ — External tool wrappers.
* tests/ — Automated tests.
* requirements.txt — Python dependencies.
* README.md — Project documentation.

The repository structure may evolve as new components are introduced.

09. Requirements

Runtime

* Python 3.10 or later.
* Supported operating system.
* Network connectivity for operations requiring remote resources.
* Appropriate permissions for external assessment tools.

Dependencies

The current Python dependency set includes:

* PyYAML
* Rich
* Pytest

Nmap is an external system dependency for workflows using the Nmap wrapper. It must be installed independently and available on the system path.

10. Installation

Clone the repository from GitHub and enter the project directory.

Create a Python virtual environment using py -3 -m venv .venv on Windows or python3 -m venv .venv on Linux and macOS.

Activate the environment, install dependencies using python -m pip install -r requirements.txt, and verify the CLI with python -m pandora --help.

Run the automated test suite using python -m pytest -q.

11. Configuration

Pandora uses YAML configuration to define assessment scope and runtime behavior.

The example configuration is located in configs/example.yml.

Configuration concerns include:

* Authorized targets.
* Blocked targets.
* Permitted agents.
* Forbidden actions.
* Workspace location.
* State backend.
* Download resources.
* Active Directory context.
* Cloud context.
* Plugin declarations.

The exact accepted fields and defaults are defined by the configuration loader and its associated data structures.

Configuration should be reviewed and validated before an assessment begins.

12. Operational Workflow

A typical assessment follows this sequence:

1. Define the authorized assessment environment.
2. Configure permitted targets and agents.
3. Validate configuration.
4. Initialize policy and shared services.
5. Initialize the workspace and persistence backend.
6. Register available agents.
7. Coordinate assessment tasks.
8. Evaluate policy before protected operations.
9. Execute permitted operations.
10. Persist assessment state.
11. Generate and inspect reports.

The workflow is designed to keep authorization, execution, and reporting within a consistent operational lifecycle.

13. CLI Interface

Pandora provides a command-line operational interface.

The primary entry point is python -m pandora.

The CLI exposes assessment execution, configuration validation, workspace inspection, and help functionality.

Use python -m pandora --help and the relevant command-specific help output to inspect the exact supported arguments.

14. Policy and Authorization

Security automation requires a clear distinction between technical capability and authorization.

Pandora’s policy engine is intended to ensure that the presence of a target, tool, or plugin does not independently grant permission to operate.

The authorization model considers:

* Agent permissions.
* Forbidden actions.
* Target scope.
* Network boundaries.
* Additional approval requirements where enabled.

Security Invariants

New components should preserve these principles:

1. Scope validation must precede protected target operations.
2. Agents must not bypass the central policy layer.
3. Forbidden actions must remain prohibited.
4. Missing authorization infrastructure must not silently authorize protected operations.
5. Plugins must not receive implicit trust.
6. Policy failures must remain observable.
7. Blocked or failed execution must not be represented as successful.

15. Phase 3 — Operator Approval

Operator approval introduces an additional human authorization control for operations classified as high risk.

The intended workflow places an explicit operator decision between policy evaluation and execution.

A robust implementation should bind approval to the specific requested action and target, record the operator’s decision, distinguish approval from denial, and fail closed when required approval infrastructure is unavailable.

Operator approval does not replace scope enforcement or forbidden-action controls.

The Phase 3 implementation is maintained as a separate integration until merged and validated against the complete project.

16. Agent Development

New agents should follow the shared base-agent abstraction.

Each agent should:

* Have a defined operational responsibility.
* Use shared configuration and framework services.
* Respect policy enforcement.
* Return structured output.
* Handle expected execution failures.
* Avoid duplicating global state.
* Avoid embedding credentials in source code.

Agents should distinguish successful execution, partial execution, policy denial, external dependency failure, invalid configuration, and unexpected internal errors.

17. Plugin Development

Plugins extend Pandora without requiring unrelated modifications to the core framework.

Each plugin should document its purpose, dependencies, initialization behavior, configuration requirements, input and output contracts, external side effects, authorization requirements, and failure behavior.

Loadability must never be treated as implicit authorization.

18. State, Findings, and Evidence

Assessment information should be structured and traceable.

A useful finding model should support identifiers, titles, severity, descriptions, affected targets, evidence, originating agents, timestamps, status, and additional metadata.

Evidence should be relevant, traceable, appropriately stored, and protected against accidental disclosure.

Reports should not expose credentials, session tokens, private keys, or other sensitive information.

19. Testing and Quality Assurance

Pandora uses Pytest for automated testing.

Testing should cover configuration validation, policy decisions, agent behavior, orchestration, workspace handling, downloads, persistence, plugin loading, reporting, and approval workflows.

New features should not be considered complete merely because their source files exist.

Completion requires appropriate functional tests, failure-path tests, configuration documentation, and integration verification.

20. Security Considerations

Pandora interacts with security-sensitive environments. Its operational controls are therefore part of the framework’s core architecture.

Authorized use: Only assess systems and resources for which explicit authorization exists.

Credential management: Never commit credentials, API keys, tokens, or private keys.

Network boundaries: Declared targets must reflect the actual engagement agreement.

External tools: Document and constrain external tool behavior and permissions.

Downloaded artifacts: Treat downloaded content as untrusted input.

Audit integrity: Protect operational logs and approval records against unauthorized modification.

Local storage: Apply appropriate filesystem permissions and retention controls to databases, reports, and workspace artifacts.

Pandora remains under active development. Its current controls are not a certification or substitute for independent security review.

21. Development Roadmap

Phase 1 — Framework Foundation

* CLI architecture.
* Configuration loading.
* Initial agent abstractions.
* Central orchestration.
* Basic policy enforcement.
* Initial reporting.
* Testing infrastructure.

Phase 2 — Execution Infrastructure

* Downloader agent.
* Local artifact handling.
* Workspace inspection.
* SQLite state backend.
* Plugin loader.
* Task queue.
* Active Directory context agent.
* Cloud context agent.
* JSON, Markdown, and HTML reporting.
* Orchestration refinements.

Phase 3 — Authorization and Assessment Intelligence

* Operator approval workflow.
* Expanded policy controls.
* Improved auditability.
* Additional agent integrations.
* More comprehensive execution-state handling.

Phase 4 — Enterprise Integrations

* BloodHound.
* NetExec.
* Impacket.
* AWS CLI-based collection.
* Azure CLI-based collection.
* GCP CLI-based collection.
* Cloud asset and identity context.

Phase 5 — Assessment Intelligence

* Attack-path graph.
* Web crawling and endpoint extraction.
* Secrets and log analysis.
* Evidence correlation.
* Cross-agent finding relationships.

Phase 6 — Operational Expansion

* Desktop synchronization.
* Export improvements.
* Daemon mode.
* REST API.
* Persistent task execution.
* Advanced scheduling and worker management.

Roadmap items represent planned development, not existing functionality.

22. Contribution Guidelines

Contributions should improve the framework without compromising its architectural boundaries.

Before introducing a change:

1. Identify the capability being added or corrected.
2. Determine which architectural layer owns it.
3. Review existing abstractions.
4. Avoid unnecessary duplication.
5. Preserve scope and authorization enforcement.
6. Add functional and failure-path tests.
7. Update relevant documentation.
8. Use technically descriptive commit messages.

Pandora does not treat placeholders, mocks, or unverified implementations as completed capabilities.

23. Development Workflow

Feature development should remain isolated from the primary branch.

Changes should be reviewed, tested, and validated before integration into the main development line.

The project prioritizes focused changes, reproducible development, clear implementation status, and maintainable architectural boundaries.

24. Design Philosophy

Pandora is built around a simple engineering principle:

Security automation should be controlled, observable, and extensible.

A framework that can execute operations but cannot explain why they were authorized, how they were executed, or what evidence they produced is operationally incomplete.

The long-term objective is to develop a coherent security assessment platform in which specialized agents operate through a common policy, execution, and evidence model.

25. Disclaimer

Pandora is intended for legitimate security engineering, authorized penetration testing, defensive validation, internal security assessments, and controlled adversary emulation.

Users are responsible for obtaining the necessary authorization before conducting assessments.

The software is provided for development and research purposes. No guarantee is made that the framework is suitable for production deployment or any particular security engagement.

⸻

Pandora — Modular Multi-Agent Security Assessment & Orchestration Framework

Repository: https://github.com/parkjin-hyok/pandora

Development Status: Active Development
Repository: https://github.com/parkjin-hyok/pandora

Development status: Active development.
