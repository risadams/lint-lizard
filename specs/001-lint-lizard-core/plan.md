# Implementation Plan: Lint Lizard Core

**Branch**: `001-lint-lizard-core` | **Date**: 2025-10-25 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-lint-lizard-core/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Lint Lizard provides automated code quality checks for Ansible playbooks, Bash scripts, and Markdown documentation through GitLab CI/CD pipelines and local development environments. The system orchestrates three linters (ansible-lint, shellcheck, markdownlint) and aggregates results into multiple output formats (console, JUnit XML, JSON). Delivered as a Docker container for offline operation with optional `.lint-lizard.yml` configuration supporting both blocking and non-blocking execution modes.

## Technical Context

**Language/Version**: Python 3.11 (selected for rich CLI/file I/O ecosystem, Docker integration, and DevOps familiarity)  
**Primary Dependencies**: Click (CLI framework), PyYAML (config parsing), colorama (cross-platform color), junitparser (JUnit XML generation)  
**Storage**: N/A (stateless execution; outputs written to filesystem)  
**Testing**: pytest with pytest-docker for container integration tests  
**Target Platform**: Docker container (Alpine Linux base); runs on GitLab Runner Docker executors, Windows Docker Desktop, WSL2  
**Project Type**: Single CLI application (Docker-packaged)  
**Performance Goals**: < 2 minutes execution for 100 files; < 5 second startup overhead  
**Constraints**: Offline-capable (no network calls); < 500MB Docker image size; < 200MB RAM usage  
**Scale/Scope**: Single repository execution (up to 1000 files); no multi-repo aggregation in v1.0

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The implementation MUST satisfy the Lint Lizard Constitution. Verify at minimum:

- Supported linters only: ansible-lint, shellcheck, markdownlint (v1.0 scope)
- Reporting outputs: console + JUnit XML and/or JSON (stable schema)
- Offline readiness: no network calls; dependencies vendored/containerized
- Runtime budget: typical run adds < 2 minutes to pipeline
- Modes: blocking and non-blocking execution supported and documented
- Local dev: runnable on Windows and WSL2
- CI: runnable on standard GitLab Runner via Docker image

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
lint-lizard/
├── src/
│   ├── lint_lizard/
│   │   ├── __init__.py
│   │   ├── cli.py              # Click-based CLI entry point
│   │   ├── config.py           # .lint-lizard.yml loading and validation
│   │   ├── orchestrator.py     # Linter coordination and execution
│   │   ├── detectors/
│   │   │   ├── __init__.py
│   │   │   ├── ansible.py      # Ansible file content detection
│   │   │   ├── shell.py        # Shell script detection
│   │   │   └── markdown.py     # Markdown detection
│   │   ├── linters/
│   │   │   ├── __init__.py
│   │   │   ├── base.py         # Abstract linter adapter
│   │   │   ├── ansible_lint.py # ansible-lint wrapper
│   │   │   ├── shellcheck.py   # shellcheck wrapper
│   │   │   └── markdownlint.py # markdownlint-cli wrapper
│   │   ├── formatters/
│   │   │   ├── __init__.py
│   │   │   ├── console.py      # Colored console output
│   │   │   ├── junit.py        # JUnit XML formatter
│   │   │   └── json.py         # JSON formatter
│   │   └── models.py           # Data classes (Issue, Result, Config)
│   └── setup.py
├── tests/
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_detectors.py
│   │   ├── test_linters.py
│   │   └── test_formatters.py
│   ├── integration/
│   │   ├── test_cli.py
│   │   └── test_orchestrator.py
│   └── fixtures/
│       ├── sample-playbook.yml
│       ├── sample-script.sh
│       └── sample-doc.md
├── Dockerfile
├── .gitlab-ci.yml              # Example CI integration
├── pyproject.toml              # Python project config
└── README.md
```

**Structure Decision**: Single project layout selected. Lint Lizard is a CLI orchestration tool packaged as a Docker container, not a web/mobile application. Source structure:

```text
lint-lizard/
├── src/
│   ├── lint_lizard/
│   │   ├── __init__.py
│   │   ├── cli.py              # Click-based CLI entry point
│   │   ├── config.py           # .lint-lizard.yml loading and validation
│   │   ├── orchestrator.py     # Linter coordination and execution
│   │   ├── detectors/
│   │   │   ├── __init__.py
│   │   │   ├── ansible.py      # Ansible file content detection
│   │   │   ├── shell.py        # Shell script detection
│   │   │   └── markdown.py     # Markdown detection
│   │   ├── linters/
│   │   │   ├── __init__.py
│   │   │   ├── base.py         # Abstract linter adapter
│   │   │   ├── ansible_lint.py # ansible-lint wrapper
│   │   │   ├── shellcheck.py   # shellcheck wrapper
│   │   │   └── markdownlint.py # markdownlint-cli wrapper
│   │   ├── formatters/
│   │   │   ├── __init__.py
│   │   │   ├── console.py      # Colored console output
│   │   │   ├── junit.py        # JUnit XML formatter
│   │   │   └── json.py         # JSON formatter
│   │   └── models.py           # Data classes (Issue, Result, Config)
│   └── setup.py
├── tests/
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_detectors.py
│   │   ├── test_linters.py
│   │   └── test_formatters.py
│   ├── integration/
│   │   ├── test_cli.py
│   │   └── test_orchestrator.py
│   └── fixtures/
│       ├── sample-playbook.yml
│       ├── sample-script.sh
│       └── sample-doc.md
├── Dockerfile
├── .gitlab-ci.yml              # Example CI integration
├── pyproject.toml              # Python project config
└── README.md
```

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
