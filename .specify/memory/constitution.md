# Lint Lizard Constitution

<!--
Sync Impact Report
Version change: none → 1.0.0
Modified principles: N/A (initial ratification)
Added sections: Core Principles; Additional Constraints & Technical Standards; Development Workflow, Review Process & Quality Gates; Governance
Removed sections: None
Templates requiring updates:
 - .specify/templates/plan-template.md — ✅ updated
 - .specify/templates/spec-template.md — ✅ updated
 - .specify/templates/tasks-template.md — ✅ updated
 - .specify/templates/commands/* — N/A (no such directory present)
Runtime docs:
 - README.md — ⚠ pending (file not found; add quickstart later)
Deferred items:
 - TODO(RATIFICATION_DATE): Original adoption date unknown; set when first approved by maintainers
-->

## Core Principles

### I. Developer Experience First (NON-NEGOTIABLE)

Lint Lizard MUST provide clear, actionable feedback with minimal configuration. Default
behavior favors zero false positives, consistent formatting across outputs (console,
JUnit XML, JSON), and precise line-level diagnostics. Sensible defaults MUST allow
projects to run without a config file, with optional `.lint-lizard.yml` to override.

Rationale: High signal, low noise feedback drives adoption and prevents tool fatigue.

### II. Pipeline Native (GitLab CI/CD Focus)

Lint Lizard MUST be designed as a drop-in GitLab CI/CD job. It MUST run in standard
GitLab Runner environments, via a Docker image by default, and be invokable locally on
Windows or WSL2. CI variables and caching SHOULD be supported to minimize runtime, and
the tool MUST support offline execution (no network calls required).

Rationale: Treating the pipeline as a first-class runtime ensures fast, consistent
automation across teams and environments.

### III. Fail Fast, Fail Clearly

Runs MUST complete quickly and provide immediate, explicit reasons for failure.
Output MUST include file and line references, rule identifiers, and remediation hints.
Exit behavior MUST be configurable to support blocking and non-blocking modes.

Rationale: Early, unambiguous feedback reduces cycle time and avoids confusion.

### IV. Extensible Foundation

The system MUST support adding new linters or rules with minimal effort via a stable
integration contract and configuration-driven enablement. Extensions MUST not degrade
core performance or DX and MUST produce outputs in the same reporting formats.

Rationale: A plug-in friendly design protects the investment and enables future growth.

### V. Non-Breaking by Default

Defaults MUST guide rather than block. Strictness is configurable, and changes to
rules or behaviors MUST follow semantic versioning. The default CI job SHOULD use
non-blocking mode (e.g., `allow_failure: true` or equivalent flag), with clear steps to
enable blocking once projects are ready.

Rationale: Teams adopt faster when guidance precedes enforcement.

## Additional Constraints & Technical Standards

- In scope v1.0: ansible-lint (Ansible), shellcheck (Bash), markdownlint (Markdown).
- Out of scope v1.0: formatting/auto-fix, security scanning, other languages, git hook
  integration, web UI.
- Reporting: MUST support console (human-readable) AND machine-readable (JUnit XML and/or
  JSON). Formats MUST be stable and versioned.
- Configuration: Optional `.lint-lizard.yml` recognized at repo root; defaults MUST be
  sane when configuration is absent.
- Environments: MUST run in standard GitLab Runner images and locally on Windows and
  WSL2. A Docker image is PREFERRED to minimize dependencies.
- Performance: End-to-end pipeline time impact SHOULD be under 2 minutes for typical
  projects; local runs SHOULD provide similar responsiveness.
- Offline capability: MUST run without internet access; any rulesets or binaries used
  MUST be embedded in the container or otherwise vendored.
- Modes: MUST support both blocking (fail pipeline) and non-blocking modes.

## Development Workflow, Review Process & Quality Gates

- Add to pipeline in under 5 minutes using a provided GitLab job template and example.
- PRs/MRs integrating or modifying Lint Lizard MUST include a Constitution Check (see
  templates) verifying: supported linters, output formats, offline readiness, runtime
  budget, and blocking/non-blocking configuration.
- Success metrics tracked:
  - Integration time < 5 minutes
  - Meaningful feedback developers act on (qualitative + sample issue density)
  - Processing adds < 2 minutes to pipeline
  - Zero false positives under default rules
- CI MUST publish machine-readable artifacts (e.g., JUnit XML, JSON) alongside console
  output to support dashboards and trends.

## Governance

- Authority: This Constitution supersedes conflicting guidance for this project.
- Amendments: Proposals MUST be documented in a PR/MR describing rationale, impact,
  migration considerations, and version bump. Approval by maintainers is REQUIRED.
- Versioning: Semantic versioning for this Constitution and for tool behavior.
  - MAJOR: Backward-incompatible governance or principle changes.
  - MINOR: New principle/section or materially expanded guidance.
  - PATCH: Clarifications, typo fixes, non-semantic refinements.
- Compliance Review: Code reviews MUST verify Constitution Check items and flag
  violations or request waivers with justification.

**Version**: 1.0.0 | **Ratified**: 2025-10-25 | **Last Amended**: 2025-10-25
