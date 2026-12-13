PANDORA

Modular Multi-Agent Security Assessment & Orchestration Framework

⸻

01. Overview

Pandora is a modular, multi-agent security assessment and orchestration framework designed to coordinate specialized security capabilities within a controlled execution environment.

Rather than treating security assessment as a collection of independent scripts, Pandora provides a common operational layer for configuration management, scope validation, policy enforcement, agent execution, task coordination, workspace management, state persistence, and reporting.

The framework is designed around a central orchestrator that coordinates purpose-specific agents through a shared execution model. Each agent operates within the constraints established by the assessment configuration and the framework’s policy engine.

The objective is not simply to execute tools. It is to establish a reproducible and inspectable assessment process in which operations have defined inputs, authorization boundaries, execution contexts, and outputs.

Pandora brings together four engineering concerns:

* Agent orchestration: Coordinating specialized components through a consistent execution lifecycle.
* Policy and authorization: Restricting operations according to declared targets, permitted agents, and prohibited actions.
* Execution infrastructure: Managing tasks, workspaces, downloaded artifacts, plugins, and persistent state.
* Assessment intelligence: Consolidating operational output into structured findings and human-readable reports.

Pandora is intended for authorized penetration testing, internal security validation, controlled red-team exercises, infrastructure assessment, and security research conducted under explicit permission.

It is not designed to function as an unrestricted autonomous exploitation platform.

02. Engineering Objectives

Pandora is developed around a set of architectural objectives that influence how new capabilities should be introduced.

Objective	Engineering requirement
Modularity	Agents and supporting services should remain independently maintainable.
Scope integrity	Operations must be constrained by explicitly declared assessment boundaries.
Policy enforcement	Authorization decisions must occur before protected operations.
Observability	Execution results and relevant operational decisions should be inspectable.
Reproducibility	Assessment configuration and execution state should be retained.
Extensibility	New agents and integrations should not require rewriting the orchestrator.
Persistence	Important assessment state should survive process termination.
Separation of concerns	Policy, execution, reporting, and infrastructure should remain distinct.
Operational clarity	Failures and blocked operations should be distinguishable from successful execution.
Controlled autonomy	Automation should remain subordinate to authorization and assessment policy.

These objectives are intended to prevent the framework from becoming a tightly coupled collection of tool wrappers.

03. Architecture

Pandora follows a layered architecture.

                         PANDORA
                            |
                 Configuration Layer
                            |
                   Policy Enforcement
                            |
                  Central Orchestrator
                            |
          +-----------------+-----------------+
          |                 |                 |
      Agent Layer       Task Queue       Plugin Loader
          |                 |                 |
    +-----+------+          |           External Extensions
    |     |      |          |
   Recon  Web  Downloader   |
    |     |      |          |
    +-----+------+----------+
                            |
                  Execution Workspace
                            |
                State & Persistence Layer
                            |
                   Reporting Engine
                            |
              JSON / Markdown / HTML

3.1 Configuration Layer

The configuration layer defines the assessment environment and runtime parameters.

It is responsible for loading structured YAML configuration and exposing normalized configuration objects to the rest of the application.

Configuration concerns include:

* Target definitions.
* Allowed and prohibited operations.
* Agent availability.
* Runtime behavior.
* Workspace configuration.
* Download settings.
* Persistence backend.
* Infrastructure context.
* Plugin declarations.
* High-risk action classifications where configured.

Configuration is intended to be explicit rather than inferred from environmental assumptions.

3.2 Policy Enforcement Layer

The policy engine provides the framework’s authorization boundary.

Its responsibility is to evaluate whether an operation is permitted before the corresponding agent proceeds.

Policy decisions may involve:

* Agent allowlists.
* Forbidden action definitions.
* Exact target matching.
* CIDR-based network scope.
* Wildcard scope rules.
* High-risk action classification.
* Operator approval requirements where enabled.

Policy enforcement should be treated as an execution prerequisite, not a reporting feature.

An operation that fails authorization must not proceed merely because an agent or external tool is technically capable of performing it.

3.3 Orchestration Layer

The orchestrator coordinates the assessment lifecycle.

It is responsible for:

1. Loading configuration.
2. Initializing shared services.
3. Establishing the policy engine.
4. Initializing the workspace and state backend.
5. Loading available plugins.
6. Constructing configured agents.
7. Coordinating task execution.
8. Collecting agent output.
9. Persisting assessment state.
10. Invoking reporting components.

The orchestrator provides a common operational entry point without requiring every agent to implement its own independent lifecycle.

3.4 Agent Layer

Agents are specialized execution components.

Each agent should have a narrow responsibility and should use shared framework services rather than duplicating configuration, authorization, persistence, or workspace logic.

The current agent architecture includes:

Agent	Responsibility
Reconnaissance	Coordinates configured reconnaissance operations.
Web Assessment	Handles configured web assessment operations.
Downloader	Retrieves configured remote resources into the local workspace.
Active Directory Context	Processes configured directory-environment context.
Cloud Context	Processes configured cloud-environment context.
Reporting	Consolidates assessment information into reports.

The Active Directory and Cloud agents should be understood as context-oriented components in the current implementation, not as complete native collection integrations.

3.5 Task Queue

The task queue provides an execution coordination abstraction.

It separates task submission from task consumption and creates a foundation for more advanced scheduling and execution management.

The current implementation uses an in-memory queue. It should not be interpreted as a durable distributed job broker.

Future development may introduce persistent queues, scheduling policies, concurrency controls, retries, and worker isolation.

3.6 Plugin System

The plugin loader provides a mechanism for discovering and loading external extensions.

The intention is to keep integrations independent from the core orchestration implementation.

A plugin should have a clearly defined responsibility, predictable initialization behavior, explicit dependencies, and documented interaction with the framework.

Loading a plugin does not automatically grant it authorization to execute arbitrary operations. Plugin behavior must remain subject to the framework’s operational constraints.

3.7 Workspace

The workspace provides a consistent location for assessment artifacts.

The current workspace structure separates downloads, exports, and reports.

workspace/
├── downloads/
├── exports/
└── reports/

The workspace abstraction provides a common interface for storing and inspecting locally managed assessment artifacts.

Downloaded files and generated reports should be treated as potentially sensitive assessment data.

3.8 State and Persistence

Pandora maintains structured assessment state through its state layer.

The persistence implementation supports local state storage, including SQLite-backed persistence.

The state model is intended to provide a consistent representation of findings and execution information across framework components.

SQLite provides local persistence; it does not provide distributed coordination or multi-operator transactional workflows by itself.

3.9 Reporting

The reporting subsystem converts collected assessment information into consumable output.

Current report formats include:

* JSON for machine-readable output.
* Markdown for technical documentation.
* HTML for browser-readable presentation.

The reporting layer should remain independent of individual agent implementations.

This allows future reporting enhancements without requiring every agent to maintain its own output format.

04. Current Capability Matrix

The following matrix distinguishes existing framework functionality from future development.

Capability	Current status
CLI entry point	Implemented
YAML configuration loading	Implemented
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
AD context agent	Implemented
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

A listed integration should not be considered operational until its implementation, configuration, authorization behavior, and tests are present in the repository.

05. Repository Structure

The repository is organized around functional boundaries.

pandora/
├── configs/
│   └── example.yml
│
├── pandora/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── config.py
│   ├── orchestrator.py
│   ├── policy.py
│   ├── state.py
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── recon.py
│   │   ├── web.py
│   │   ├── downloader.py
│   │   ├── ad.py
│   │   ├── cloud.py
│   │   └── reporting.py
│   │
│   ├── core/
│   │   ├── plugins.py
│   │   ├── queue.py
│   │   └── workspace.py
│   │
│   ├── reporting/
│   │   └── renderers.py
│   │
│   └── tools/
│       └── nmap.py
│
├── tests/
│   ├── test_policy.py
│   └── test_orchestrator.py
│
├── requirements.txt
└── README.md

The tree above describes the core project layout. Additional modules and tests may be introduced as development progresses.

06. Requirements

Runtime

* Python 3.10 or later.
* A supported operating system with a working Python installation.
* Network connectivity for operations that require remote resources.
* Appropriate system permissions for any external assessment tools being invoked.

Python dependencies

The current dependency set is intentionally small.

pyyaml>=6.0.1
rich>=13.7.0
pytest>=8.0.0

Nmap is an external system dependency for workflows that use the Nmap wrapper. It must be installed and available on the system path independently of Python package installation.

Pandora does not assume that every external security utility is installed.

07. Installation

Clone the repository:

git clone https://github.com/parkjin-hyok/pandora.git
cd pandora

Create a virtual environment:

Linux / macOS

python3 -m venv .venv
source .venv/bin/activate

Windows PowerShell

py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

Install dependencies:

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Verify the CLI:

python -m pandora --help

Verify the test suite:

python -m pytest -q

08. Configuration

Pandora uses YAML configuration to define assessment scope and runtime behavior.

The example configuration is located at:

configs/example.yml

A simplified configuration structure:

scope:
  allowed_targets:
    - "127.0.0.1"
    - "localhost"
    - "http://localhost"
  blocked_targets:
    - "192.168.0.0/16"
  allowed_agents:
    - recon
    - web
    - downloader
    - ad
    - cloud
    - reporting
  forbidden_actions:
    - exploit
    - bruteforce
runtime:
  workspace: workspace
  state_backend: sqlite
downloads:
  urls: []
ad:
  domains: []
cloud:
  providers: []
plugins: []

The exact accepted configuration fields and defaults are defined by the configuration dataclasses and loader in the source code. Consult those definitions when introducing new configuration options.

8.1 Target Scope

Target definitions determine which systems or resources an assessment may interact with.

Scope declarations should be specific, deliberate, and reviewed before execution.

Examples include:

* Exact hostnames.
* Explicit IP addresses.
* Authorized CIDR ranges.
* Explicitly permitted local development targets.

Do not use broad scope definitions simply to avoid authorization failures.

8.2 Allowed Agents

The agent allowlist controls which agent classes may participate in an assessment.

An agent being present in the repository does not automatically mean that it should be enabled for every assessment.

8.3 Forbidden Actions

Forbidden actions provide an explicit mechanism for excluding operations that are outside the approved rules of engagement.

These restrictions should be treated as policy constraints rather than optional operator preferences.

8.4 Configuration Validation

Validate configuration before initiating an assessment:

python -m pandora validate --config configs/example.yml

Configuration validation should be part of the normal assessment preparation process.

09. Operational Workflow

A typical Pandora execution follows a controlled sequence.

Configuration
     |
     v
Configuration Validation
     |
     v
Policy Initialization
     |
     v
Workspace Initialization
     |
     v
Agent Registration
     |
     v
Task Coordination
     |
     v
Policy Evaluation
     |
     v
Agent Execution
     |
     v
State Persistence
     |
     v
Report Generation

Step 1 — Define the assessment

Prepare a configuration that reflects the authorized environment.

Define:

* Assessment targets.
* Permitted agents.
* Prohibited actions.
* Runtime settings.
* Artifact handling requirements.

Step 2 — Validate configuration

Run the validation command and resolve any configuration errors before execution.

Step 3 — Inspect the workspace

Use the workspace CLI functionality to inspect available workspace information and existing artifacts.

Step 4 — Execute

Run the assessment through the CLI:

python -m pandora run --config configs/example.yml

Only use targets explicitly authorized for the assessment.

Step 5 — Inspect results

Review the execution state, findings, downloaded artifacts, and generated reports.

Step 6 — Preserve evidence

Retain relevant reports and assessment artifacts according to the organization’s evidence-handling and retention requirements.

10. CLI Reference

Pandora provides a CLI-oriented operational interface.

The primary command groups include:

python -m pandora --help

Run an assessment:

python -m pandora run --config configs/example.yml

Validate configuration:

python -m pandora validate --config configs/example.yml

Inspect workspace information:

python -m pandora workspace --help

For exact command options, use the CLI help output from the installed version. This README does not assume flags that are not defined by the implementation.

11. Policy and Authorization Model

Security automation requires a clear separation between technical capability and authorization.

Pandora’s policy model is intended to ensure that an agent cannot treat the presence of a target, tool, or plugin as sufficient permission to operate.

The policy engine evaluates the applicable constraints before protected actions are executed.

A conceptual decision sequence is:

Operation Requested
        |
        v
Is the agent permitted?
        |
     +--+--+
     |     |
    No    Yes
     |     |
  Deny     v
       Is the action forbidden?
             |
          +--+--+
          |     |
         Yes    No
          |     |
         Deny   v
             Is the target in scope?
                    |
                 +--+--+
                 |     |
                No    Yes
                 |     |
                Deny   v
                 Approval Required?
                       |
                    +--+--+
                    |     |
                   Yes    No
                    |     |
             Operator Review
                    |
              Authorized?
                    |
                 Execute

The diagram represents the intended authorization sequence. Exact behavior depends on the active policy configuration and the installed implementation.

Security invariants

New components should preserve the following principles:

1. Scope validation must precede protected target operations.
2. An agent must not bypass the central policy layer.
3. Forbidden actions must remain prohibited regardless of agent configuration.
4. Missing authorization infrastructure must not silently authorize a protected operation.
5. Plugin execution must not be treated as inherently trusted.
6. Policy failures should be observable.
7. Assessment state must not be represented as successful when execution was blocked or failed.

12. Phase 3: Operator Approval Workflow

Operator approval is an additional authorization control intended for operations classified as high risk.

The design introduces an explicit human decision between policy evaluation and execution.

The intended sequence is:

1. An agent requests a protected operation.
2. The policy engine evaluates the agent, action, and target.
3. If the action is classified as requiring approval, the approval manager requests operator confirmation.
4. The operator receives a specific action-and-target challenge.
5. The decision is recorded in the approval audit log.
6. Execution proceeds only when approval is granted.

The approval mechanism is intended to make authorization decisions explicit and auditable.

It is not a replacement for target scope enforcement, forbidden action checks, or organizational rules of engagement.

Approval requirements

A robust approval workflow should:

* Fail closed when required approval infrastructure is unavailable.
* Bind approval to the specific requested action and target.
* Distinguish approval from denial.
* Record the operator decision.
* Avoid treating a generic confirmation as authorization for unrelated operations.
* Preserve an auditable decision history.

Integration status: The operator approval implementation is being developed as a separate Phase 3 change. Its behavior should be considered provisional until merged into the project and validated against the complete test suite.

13. Agent Development

New agents should follow the shared base-agent abstraction.

The objective is to maintain a predictable interface between agent execution and framework infrastructure.

An agent should:

* Have a defined operational responsibility.
* Receive its dependencies through the framework’s established interfaces.
* Use shared configuration.
* Respect policy enforcement.
* Return structured output.
* Handle expected execution failures.
* Avoid maintaining duplicate global state.
* Avoid embedding credentials or sensitive configuration in source code.

Agent design principles

Single responsibility

An agent should solve a specific operational problem. Large agents with unrelated responsibilities become difficult to test and authorize.

Explicit inputs

Agent inputs should be traceable to configuration or approved runtime data.

Structured output

Findings should use consistent fields and predictable data types.

Controlled side effects

Operations that interact with external systems, download artifacts, or modify resources should have clearly defined boundaries.

Failure transparency

An agent should distinguish between:

* Successful execution.
* Partial execution.
* Policy denial.
* External dependency failure.
* Invalid configuration.
* Unexpected internal errors.

14. Plugin Development

The plugin system provides an extension point for additional functionality.

Potential plugin categories include:

* Security tool adapters.
* Infrastructure integrations.
* Assessment data processors.
* Reporting extensions.
* Internal enterprise connectors.
* Specialized validation components.

A plugin should be independently maintainable and should not require changes to unrelated framework components.

Before introducing a plugin, document:

1. Its purpose.
2. Required dependencies.
3. Initialization behavior.
4. Configuration requirements.
5. Input and output contracts.
6. External side effects.
7. Authorization requirements.
8. Failure behavior.
9. Test coverage.

Plugins should never be granted implicit trust simply because they are loadable.

15. State, Findings, and Evidence

Assessment output should be structured rather than scattered across unassociated log messages.

The state layer provides a common representation for findings and associated assessment information.

A useful finding model should support:

Field	Purpose
Identifier	Stable reference for a finding.
Title	Short technical description.
Severity	Assessment priority.
Description	Explanation of the observation.
Target	Affected in-scope asset.
Evidence	Supporting material.
Source	Agent or component responsible for the observation.
Timestamp	Time associated with the observation.
Status	Processing or verification state.
Metadata	Additional structured context.

The precise fields supported by the current state model are defined in the source implementation.

Evidence handling

Evidence should be:

* Relevant to the finding.
* Traceable to its originating operation.
* Stored in an appropriate workspace location.
* Protected against accidental disclosure.
* Handled according to the engagement’s retention requirements.

Reports should avoid exposing credentials, session tokens, private keys, or other secrets.

16. Reporting and Export

Pandora supports three reporting formats.

JSON

Designed for machine processing, downstream analysis, and integration with other systems.

Markdown

Designed for technical documentation, review, and version-controlled assessment records.

HTML

Designed for browser-based presentation of assessment output.

Reporting components should preserve consistent finding semantics across formats.

A report renderer should not silently transform missing evidence into fabricated evidence or represent an unsuccessful operation as a verified finding.

17. Testing and Quality Assurance

Testing is essential to the reliability of a security orchestration framework.

Pandora uses pytest for automated tests.

Run the complete test suite:

python -m pytest -q

Run a specific test module:

python -m pytest tests/test_policy.py -v

Recommended test coverage

Area	Important test cases
Configuration	Valid input, missing fields, invalid types, malformed YAML.
Policy	Allowed target, denied target, blocked CIDR, forbidden action.
Agents	Initialization, input validation, execution failures.
Orchestrator	Agent registration, task handling, state updates.
Workspace	Directory creation, artifact storage, inspection.
Downloader	Invalid URLs, failed requests, file handling, size restrictions.
Persistence	Save, reload, state integrity, malformed state.
Plugins	Missing modules, initialization failures, invalid extensions.
Reporting	Format validity, missing fields, sensitive-data handling.
Approvals	Positive decision, negative decision, invalid challenge, unavailable approval manager.

Quality expectations

New features should not be considered complete merely because their source files exist.

Implementation should be accompanied by:

* Functional tests.
* Failure-path tests.
* Configuration documentation.
* Security review where relevant.
* Integration verification.
* Clear implementation status.

18. Security Considerations

Pandora interacts with security-sensitive environments. Its operational controls must therefore be treated as part of the product architecture.

Authorized use

Use Pandora only on systems and resources for which you have explicit authorization.

Credential management

Do not commit credentials, API keys, access tokens, private keys, or sensitive assessment data to source control.

Use an appropriate secrets-management mechanism for any future integrations that require authentication.

Network boundaries

A declared target is not automatically authorized. Scope must reflect the actual engagement agreement.

External tools

External tools may introduce their own execution behavior, privileges, and risks. Their use should be documented and constrained.

Downloaded artifacts

Downloaded files must be treated as untrusted input. Avoid executing downloaded content automatically.

Audit integrity

Operational logs and approval records should be protected against unauthorized modification and accidental disclosure.

Local storage

SQLite databases, logs, reports, and workspace artifacts may contain sensitive information. Apply appropriate filesystem permissions and retention controls.

Production readiness

Pandora is under active development. The existence of policy enforcement and audit components should not be interpreted as a certification, guarantee of security, or substitute for an independent security review.

19. Development Roadmap

Pandora is being developed incrementally.

The roadmap separates foundational infrastructure from integrations that depend on a stable authorization and execution model.

Phase 1 — Framework Foundation

* CLI architecture.
* Configuration loading.
* Initial agent abstractions.
* Central orchestration.
* Basic policy enforcement.
* Initial reporting.
* Initial testing infrastructure.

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

Planned areas:

* BloodHound integration.
* NetExec integration.
* Impacket integration.
* AWS CLI-based collection.
* Azure CLI-based collection.
* GCP CLI-based collection.
* Cloud asset and identity context.

Phase 5 — Assessment Intelligence

Planned areas:

* Attack-path graph.
* Web crawling and endpoint extraction.
* Secrets and log analysis.
* Improved evidence correlation.
* Cross-agent finding relationships.

Phase 6 — Operational Expansion

Planned areas:

* Desktop synchronization.
* Export improvements.
* Daemon mode.
* REST API.
* Persistent task execution.
* Advanced scheduling and worker management.

Roadmap items are targets for future development, not claims of current functionality.

20. Contributing

Contributions should improve the framework without compromising its architectural boundaries.

Before proposing a change:

1. Identify the specific capability being added or corrected.
2. Determine which architectural layer owns the responsibility.
3. Review existing abstractions before introducing new ones.
4. Avoid duplicating functionality already provided by shared services.
5. Preserve authorization and scope enforcement.
6. Add tests for normal and failure paths.
7. Update relevant documentation.
8. Provide a technically descriptive commit message.

Contribution expectations

* No placeholder implementations presented as completed features.
* No hardcoded credentials.
* No silent policy bypasses.
* No unnecessary dependencies.
* No unrelated changes bundled into a feature.
* No undocumented external side effects.
* No claims of functionality unsupported by executable code and tests.

21. Version Control and Development Workflow

Feature development should be isolated from the primary branch.

Example:

git switch main
git pull --ff-only origin main
git switch -c phase-3/operator-approval

After implementing and testing a change:

git status
git diff --check
python -m pytest -q

Commit the work:

git add .
git commit -m "Implement operator approval workflow"

Publish the feature branch:

git push -u origin phase-3/operator-approval

Review the changes before merging them into the primary branch.

This workflow keeps experimental and incomplete functionality separate from the stable project baseline.

22. Design Philosophy

Pandora is built around the principle that security automation should be controlled, observable, and extensible.

A framework that can execute operations but cannot explain why they were authorized, how they were executed, or what evidence they produced is operationally incomplete.

The architecture therefore prioritizes:

* Explicit authorization over implicit trust.
* Reusable services over duplicated implementations.
* Structured state over unassociated output.
* Observable execution over opaque automation.
* Extensible architecture over monolithic tooling.
* Human oversight where operational risk requires it.

The long-term objective is to develop a coherent security assessment platform in which specialized agents operate through a common policy, execution, and evidence model.

23. Disclaimer

Pandora is intended for legitimate security engineering, authorized penetration testing, defensive validation, internal security assessments, and controlled adversary emulation.

Users are responsible for obtaining the necessary authorization before conducting assessments.

The maintainers do not authorize unauthorized access, disruption, data extraction, credential theft, or other unlawful activity.

The software is provided for development and research purposes. No guarantee is made that the framework is suitable for production deployment or any particular security engagement.

⸻

Project

Pandora — Modular Multi-Agent Security Assessment & Orchestration Framework

Repository: https://github.com/parkjin-hyok/pandora

Development status: Active development.
