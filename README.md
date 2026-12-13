PANDORA

Modular Multi-Agent Security Assessment & Orchestration Framework

⸻

System Architecture

Pandora uses a central orchestrator to coordinate policy-controlled agents and shared execution services. The architecture below reflects the implemented framework boundaries; it does not imply that planned integrations are already available.

flowchart TB
    CFG["Configuration & Scope<br/>YAML · targets · permitted agents"]
    POL["Policy Enforcement<br/>scope · allowlists · forbidden actions"]
    ORCH["Central Orchestrator<br/>initialization · registration · task coordination"]
    subgraph AGENTS["Specialized Agents"]
      RECON["Reconnaissance"]
      WEB["Web Assessment"]
      DOWN["Downloader"]
      CONTEXT["AD / Cloud Context"]
    end
    subgraph INFRA["Execution Infrastructure"]
      QUEUE["In-memory Task Queue"]
      PLUG["Plugin Loader"]
      WORK["Workspace & Downloads"]
    end
    subgraph DATA["State & Evidence"]
      SQLITE["SQLite Local Persistence"]
      FIND["Findings & Evidence"]
      AUDIT["Operational Records"]
    end
    REPORT["Reporting<br/>JSON · Markdown · HTML"]
    CFG --> POL --> ORCH
    ORCH --> AGENTS
    ORCH --> INFRA
    AGENTS --> DATA
    INFRA --> DATA
    DATA --> REPORT

01. Overview

Pandora is a modular security assessment framework designed to coordinate specialized agents through centralized orchestration, policy enforcement, execution infrastructure, and assessment intelligence.

The framework is organized around four engineering domains:

* Agent orchestration — coordinates specialized assessment components through a shared execution lifecycle.
* Policy and authorization — applies target scope, permitted-agent controls, and restrictions on prohibited operations.
* Execution infrastructure — provides task coordination, workspace management, artifact handling, plugin loading, and local persistence.
* Assessment intelligence — structures operational records and consolidates results into reports.

Pandora is intended for authorized penetration testing, internal security validation, controlled red-team exercises, infrastructure assessment, and security research.

It is not an unrestricted autonomous exploitation platform.

02. Engineering Objectives

Objective	Engineering requirement
Modularity	Independent, maintainable components
Scope integrity	Explicit assessment boundaries
Policy enforcement	Authorization before protected operations
Observability	Inspectable execution and decisions
Reproducibility	Persistent assessment state
Extensibility	Integrations without rewriting core orchestration
Separation of concerns	Independent policy, execution, and reporting layers
Controlled autonomy	Automation remains subordinate to authorization
Operational clarity	Distinguishable success, failure, and policy denial

These objectives prevent Pandora from becoming a tightly coupled collection of tool wrappers.

03. Architectural Components

Configuration

Loads structured YAML configuration and exposes normalized runtime parameters.

Configuration concerns include assessment targets, permitted agents, prohibited actions, workspace settings, downloads, persistence, infrastructure context, and plugin declarations.

Policy Enforcement

Provides the framework’s authorization boundary.

Policy evaluation includes agent allowlists, forbidden actions, target matching, network scope, and approval requirements where implemented.

Orchestration

Coordinates initialization, agent registration, task execution, state updates, and reporting.

It provides a common execution lifecycle without requiring each agent to implement an independent orchestration system.

Agents

Specialized components perform defined assessment functions and return structured results through shared framework interfaces.

Execution Infrastructure

Provides task coordination, plugin loading, workspace management, artifact handling, and state persistence.

Reporting

Consolidates assessment information into JSON, Markdown, and HTML output.

04. Agent Architecture

Agent / component	Responsibility	Implementation boundary
Reconnaissance	Configured reconnaissance operations	Uses the framework’s configured assessment scope
Web Assessment	Configured web assessment operations	Does not imply a full crawler or endpoint-discovery engine
Downloader	Retrieves configured remote resources	Stores downloaded artifacts in the managed workspace
Active Directory Context	Processes directory-environment context	Context-oriented; not a complete native collection integration
Cloud Context	Processes cloud-environment context	Context-oriented; not a complete AWS, Azure, or GCP collector
Reporting	Consolidates and renders assessment results	JSON, Markdown, and HTML

The Active Directory and Cloud agents currently provide context-oriented functionality. They must not be represented as complete native collection integrations.

05. Execution Infrastructure

Task Queue

Pandora includes an in-memory task queue that separates task submission from task consumption.

It provides an execution-coordination abstraction for future scheduling, concurrency management, and worker expansion.

It is not a durable distributed job broker.

Plugin System

The plugin loader provides an extension mechanism for integrating additional functionality without tightly coupling external integrations to the core orchestrator.

Plugin loadability does not grant permission to perform an operation.

Workspace Management

The workspace provides a consistent location for locally managed assessment artifacts, including downloads, exports, and reports.

Workspace inspection functionality provides visibility into managed artifacts.

Downloaded files are untrusted input and must not be executed automatically.

State and Persistence

Pandora includes a SQLite-backed state persistence implementation for local assessment information.

SQLite provides local persistence; it is not a distributed coordination system.

06. Reporting and Output

Format	Purpose
JSON	Machine-readable output and downstream processing
Markdown	Technical documentation and review
HTML	Browser-readable reporting

The reporting subsystem is independent of individual agent implementations, allowing output formats to evolve without requiring each agent to maintain separate reporting logic.

07. Capability Matrix

The following status reflects the documented implementation state of the project. Planned items are not presented as completed functionality.

Capability	Status
CLI entry point	Implemented
YAML configuration	Implemented
Target scope enforcement	Implemented
Agent allowlist	Implemented
Forbidden-action policy	Implemented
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
Operator approval workflow	Phase 3 integration; validate before treating as complete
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

08. Repository Layout

The repository is organized around functional boundaries:

Path	Purpose
configs/	Example configuration
pandora/	Core application package
pandora/agents/	Specialized agent implementations
pandora/core/	Shared infrastructure, including plugins, queue, and workspace
pandora/reporting/	Reporting renderers
pandora/tools/	External tool wrappers
tests/	Automated tests
requirements.txt	Python dependencies
README.md	Project documentation

The repository layout may evolve as components are introduced.

09. Requirements

* Python 3.10 or later.
* A supported operating system.
* Network connectivity for operations requiring remote resources.
* Appropriate permissions for external assessment tools.

The documented Python dependency set includes PyYAML, Rich, and Pytest.

Nmap is an external system dependency for workflows using the Nmap wrapper. Install it independently and ensure it is available on the system path.

10. Installation

Clone the repository and enter the project directory:

git clone https://github.com/parkjin-hyok/pandora.git
cd pandora

Create and activate a virtual environment.

Windows PowerShell:

py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

Linux / macOS:

python3 -m venv .venv
source .venv/bin/activate

Install the project dependencies and inspect the CLI:

python -m pip install -r requirements.txt
python -m pandora --help

Run the automated test suite:

python -m pytest -q

11. Configuration

The example configuration is located at configs/example.yml.

Configuration concerns include:

* Authorized targets and blocked targets.
* Permitted agents and forbidden actions.
* Workspace location and state backend.
* Download resources.
* Active Directory and cloud context.
* Plugin declarations.

The exact accepted fields and defaults are defined by the configuration loader and its associated data structures.

Review the configuration and confirm its accepted values before beginning an assessment.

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

Authorization, execution, and reporting are intended to remain within a consistent operational lifecycle.

13. CLI

The primary entry point is:

python -m pandora

Use the top-level help and command-specific help to inspect the exact supported commands and arguments:

python -m pandora --help

The CLI includes assessment operations and project utilities such as configuration validation and workspace inspection where exposed by the installed version.

The command help is the authoritative reference for the current argument surface.

14. Policy and Authorization

Technical capability is not authorization.

The presence of a target, tool, or plugin does not independently grant permission to operate.

The policy model considers:

* Agent permissions.
* Forbidden actions.
* Target scope.
* Network boundaries.
* Additional approval requirements where enabled.

Security Invariants

1. Scope validation must precede protected target operations.
2. Agents must not bypass the central policy layer.
3. Forbidden actions must remain prohibited.
4. Missing authorization infrastructure must not silently authorize protected operations.
5. Plugins must not receive implicit trust.
6. Policy failures must remain observable.
7. Blocked or failed execution must not be represented as successful.

15. Phase 3 — Operator Approval

Operator approval adds a human authorization control for operations classified as high risk.

The intended workflow places an explicit operator decision between policy evaluation and execution.

A complete implementation should bind approval to the specific requested action and target, record the operator’s decision, distinguish approval from denial, and fail closed when required approval infrastructure is unavailable.

Operator approval does not replace scope enforcement or forbidden-action controls.

The workflow remains a separate Phase 3 integration until it has been merged and validated against the complete project.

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

A useful finding record should support identifiers, titles, severity, descriptions, affected targets, evidence, originating agents, timestamps, status, and additional metadata.

Evidence should be relevant, traceable, appropriately stored, and protected against accidental disclosure.

Reports must not expose credentials, session tokens, private keys, or other sensitive information.

19. Testing and Quality Assurance

Pandora uses Pytest for automated testing.

Testing should cover:

* Configuration validation.
* Policy decisions.
* Agent behavior.
* Orchestration.
* Workspace handling.
* Downloads.
* Persistence.
* Plugin loading.
* Reporting.
* Approval workflows.

A feature is not complete merely because its source files exist.

Completion requires appropriate functional tests, failure-path tests, configuration documentation, and integration verification.

20. Security Considerations

Pandora interacts with security-sensitive environments. Its operational controls are part of the framework’s core architecture.

* Authorized use: Assess only systems and resources for which explicit authorization exists.
* Credential management: Never commit credentials, API keys, tokens, or private keys.
* Network boundaries: Declared targets must reflect the actual engagement agreement.
* External tools: Document and constrain external tool behavior and permissions.
* Downloaded artifacts: Treat downloaded content as untrusted input.
* Audit integrity: Protect operational logs and approval records against unauthorized modification.
* Local storage: Apply appropriate filesystem permissions and retention controls to databases, reports, and workspace artifacts.

Pandora remains under active development. Its current controls are not a certification or a substitute for independent security review.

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

Placeholders, mocks, and unverified implementations must not be represented as completed capabilities.

23. Development Workflow

Feature development should remain isolated from the primary branch.

Changes should be reviewed, tested, and validated before integration into the main development line.

The project prioritizes focused changes, reproducible development, clear implementation status, and maintainable architectural boundaries.

24. Design Philosophy

Security automation should be controlled, observable, and extensible.

A framework that can execute operations but cannot explain why they were authorized, how they were executed, or what evidence they produced is operationally incomplete.

The long-term objective is a coherent security assessment platform in which specialized agents operate through a common policy, execution, and evidence model.

25. Disclaimer

Pandora is intended for legitimate security engineering, authorized penetration testing, defensive validation, internal security assessments, and controlled adversary emulation.

Users are responsible for obtaining the necessary authorization before conducting assessments.

The software is provided for development and research purposes. No guarantee is made that the framework is suitable for production deployment or any particular security engagement.

⸻

Pandora — Modular Multi-Agent Security Assessment & Orchestration Framework

Repository: https://github.com/parkjin-hyok/pandora

Development status: Active development.
Repository: https://github.com/parkjin-hyok/pandora

Development Status: Active Development
Repository: https://github.com/parkjin-hyok/pandora

Development status: Active development.
