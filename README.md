# Pandora

Pandora is a modular, multi-agent penetration testing framework designed for authorized security assessments, red team operations, and adversary emulation workflows.

It provides a CLI-driven orchestration layer for coordinating specialized agents, enforcing assessment policy, auditing actions, and aggregating results into structured findings.

## Core capabilities

- Multi-agent orchestration for reconnaissance, web testing, and reporting
- Policy-based authorization and scope enforcement
- CLI-first workflow for operators
- Structured JSON state tracking
- Audit logging for commands, agent decisions, and task execution
- Pluggable tool integrations and extensible agent architecture

## Philosophy

Pandora is built to support controlled, auditable security testing. It is not an autonomous exploit engine. Every action is expected to operate within an explicitly defined scope and rules of engagement.

## Current status

This repository contains a working MVP scaffold with:
- CLI
- configuration loading
- policy enforcement
- orchestrator
- recon agent
- web agent
- reporting agent
- Nmap tool wrapper
- audit logging
- basic tests

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pandora --help
