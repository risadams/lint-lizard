# Feature Specification: Lint Lizard Core

**Feature Branch**: `001-lint-lizard-core`  
**Created**: 2025-10-25  
**Status**: Draft  
**Input**: User description: "Core Lint Lizard implementation with GitLab CI/CD integration, Docker container, and multi-linter orchestration"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - CI/CD Integration (Priority: P1)

A DevOps engineer wants to add automated code quality checks to an existing GitLab pipeline. They need to integrate Lint Lizard as a new job that runs on every merge request, validating Ansible playbooks, Bash scripts, and Markdown documentation. The integration should be quick, require minimal configuration, and provide clear feedback directly in the pipeline logs and GitLab UI.

**Why this priority**: This is the core value proposition - enabling teams to automate quality gates in their existing CI/CD workflows. Without this, Lint Lizard has no delivery mechanism for automated enforcement.

**Independent Test**: Can be fully tested by adding a single job definition to a GitLab CI YAML file, triggering a pipeline, and verifying that linting results appear in pipeline logs with proper exit codes (pass/fail).

**Acceptance Scenarios**:

1. **Given** a Git repository with Ansible, Bash, and Markdown files, **When** a DevOps engineer adds a Lint Lizard job to `.gitlab-ci.yml` and commits the change, **Then** the pipeline runs successfully and produces a linting report with file/line-level issues.

2. **Given** a Lint Lizard job configured in non-blocking mode, **When** the linter detects issues, **Then** the pipeline continues to subsequent stages and marks the job as "passed with warnings" or similar.

3. **Given** a Lint Lizard job configured in blocking mode, **When** the linter detects issues, **Then** the pipeline fails with a non-zero exit code and prevents merge.

4. **Given** a repository with no configuration file, **When** Lint Lizard runs, **Then** it uses sensible defaults and successfully lints all supported file types without requiring any setup.

5. **Given** a slow pipeline, **When** Lint Lizard runs on a typical repository (50-100 files), **Then** execution completes in under 2 minutes.

---

### User Story 2 - Local Development Validation (Priority: P2)

A developer working on infrastructure code wants to validate their changes locally before committing. They run Lint Lizard on their Windows machine or WSL2 environment, receiving immediate feedback on Ansible playbooks, Bash scripts, and Markdown files. The tool highlights specific issues with line numbers and actionable recommendations.

**Why this priority**: Enables shift-left quality practices by catching issues before they reach CI/CD. This reduces pipeline load and accelerates feedback loops for individual contributors.

**Independent Test**: Can be fully tested by running a single command (e.g., `lint-lizard .`) in a local repository and verifying that results appear in the console with clear formatting and exit codes.

**Acceptance Scenarios**:

1. **Given** a developer on Windows with Docker installed, **When** they run Lint Lizard via a Docker container, **Then** they receive formatted console output showing all linting issues with file paths and line numbers.

2. **Given** a developer on WSL2, **When** they run Lint Lizard on a specific directory, **Then** only files in that directory are scanned and results are displayed.

3. **Given** a developer with no network connection, **When** they run Lint Lizard, **Then** it operates entirely offline without attempting any network calls.

4. **Given** a developer wanting to test specific file types, **When** they run Lint Lizard with a filter (e.g., `--type ansible`), **Then** only Ansible files are linted.

5. **Given** a repository with a `.lint-lizard.yml` configuration file, **When** a developer runs Lint Lizard locally, **Then** the tool respects the project-specific rules and severity levels.

---

### User Story 3 - Custom Rule Configuration (Priority: P3)

A team lead wants to enforce project-specific coding standards that go beyond default linting rules. They create a `.lint-lizard.yml` configuration file at the repository root, specifying which linters to enable, custom rule sets, and severity thresholds. The configuration is versioned with the codebase and automatically picked up by both CI/CD and local runs.

**Why this priority**: Allows teams to tailor Lint Lizard to their specific needs without forking or patching the tool. This is lower priority than basic integration but essential for broader adoption.

**Independent Test**: Can be fully tested by creating a `.lint-lizard.yml` file with specific overrides, running Lint Lizard, and verifying that custom rules are applied and default behavior is modified as expected.

**Acceptance Scenarios**:

1. **Given** a team lead creates a `.lint-lizard.yml` with `strict_mode: true`, **When** Lint Lizard runs, **Then** all warnings are treated as errors and cause pipeline failure.

2. **Given** a configuration file that disables markdownlint, **When** Lint Lizard runs, **Then** only ansible-lint and shellcheck execute, and Markdown files are ignored.

3. **Given** a configuration file with custom ansible-lint rule exclusions, **When** Lint Lizard runs on Ansible files, **Then** excluded rules do not appear in the results.

4. **Given** an invalid `.lint-lizard.yml` file (malformed YAML), **When** Lint Lizard starts, **Then** it exits with a clear error message pointing to the syntax issue and line number.

5. **Given** a configuration file specifying output format as JSON, **When** Lint Lizard runs, **Then** results are emitted in valid JSON format suitable for machine parsing.

---

### User Story 4 - CI/CD Result Consumption (Priority: P3)

A platform team wants to aggregate linting metrics across multiple repositories and display trends in a dashboard. They configure Lint Lizard to output JUnit XML and JSON artifacts, which are published by GitLab CI and consumed by external monitoring tools.

**Why this priority**: Enables advanced observability and quality tracking at the organization level. This is lower priority than core functionality but critical for enterprise adoption.

**Independent Test**: Can be fully tested by configuring Lint Lizard to output JUnit XML, running it in CI, and verifying that the artifact is published and can be parsed by a third-party tool (e.g., test report visualizer).

**Acceptance Scenarios**:

1. **Given** Lint Lizard configured to output JUnit XML, **When** the CI job completes, **Then** a valid JUnit XML file is created in the specified output directory.

2. **Given** Lint Lizard configured to output JSON, **When** the CI job completes, **Then** a valid JSON file is created containing all linting results with file paths, line numbers, rule IDs, and severity levels.

3. **Given** GitLab CI configured to publish artifacts, **When** Lint Lizard completes, **Then** the JUnit XML artifact is visible in the GitLab UI under "Tests" tab.

4. **Given** a dashboard tool polling for JUnit XML files, **When** it processes Lint Lizard output, **Then** it correctly displays the number of passed/failed checks and file-level details.

---

### Edge Cases

- **What happens when no files match supported types?** Lint Lizard exits successfully (exit code 0) with a message indicating "No files to lint" rather than failing.

- **What happens when a linter binary is missing or incompatible?** Lint Lizard exits with a clear error message identifying the missing linter and suggesting installation steps.

- **How does the system handle extremely large repositories (1000+ files)?** Lint Lizard processes files in batches or parallel streams to stay within the 2-minute performance budget, potentially allowing configuration of concurrency limits.

- **What happens if `.lint-lizard.yml` and command-line arguments conflict?** Command-line arguments take precedence over configuration file settings, with a warning logged to indicate the override.

- **What happens when the system is run from a subdirectory?** Configuration file search traverses upward from the target directory to the repository root (identified by .git directory), stopping at the first `.lint-lizard.yml` found. If --config is specified, auto-discovery is skipped.

- **How does the system handle linter crashes or hangs?** Lint Lizard enforces a timeout per linter (configurable, default 60 seconds) and reports a timeout error rather than hanging indefinitely.

- **What happens when running in a directory without write permissions?** Lint Lizard operates in read-only mode, avoiding any file writes except to the configured output directory (which defaults to current directory but can be overridden).

- **How does the system handle non-UTF-8 file encodings?** Lint Lizard attempts to detect encoding and converts to UTF-8 for linter input, logging a warning if encoding detection fails and falling back to best-effort processing.

## Clarifications

### Session 2025-10-25

- Q: How should the system distinguish Ansible YAML files from other YAML files (e.g., GitLab CI, Docker Compose, generic config)? → A: Content-based detection (scan for ansible keywords like 'hosts:', 'tasks:', etc.)
- Q: How should color output be controlled in different environments? → A: Auto-detect TTY; disable colors in non-interactive environments (with --color/--no-color override)
- Q: Where should the system search for configuration files? → A: Search upward from target directory to repository root (stop at first found)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST run ansible-lint for Ansible playbooks and roles, shellcheck for Bash scripts, and markdownlint for Markdown files, aggregating results from all three linters.

- **FR-002**: System MUST produce output in three formats: human-readable console output with color-coded severity (auto-detected based on TTY; colors disabled in non-interactive/CI environments unless --color flag provided), JUnit XML for CI/CD integration, and JSON for programmatic consumption.

- **FR-003**: System MUST support blocking mode (exit code non-zero on any issue) and non-blocking mode (exit code zero regardless of issues, or warnings only).

- **FR-004**: System MUST be runnable in standard GitLab Runner Docker executors without requiring custom runner configuration or privileged access.

- **FR-005**: System MUST be runnable locally on Windows (via Docker Desktop) and WSL2 environments using the same Docker image as CI/CD.

- **FR-006**: System MUST operate entirely offline, with all linter binaries, rulesets, and dependencies bundled in the Docker image or otherwise vendored.

- **FR-007**: Configuration MUST be optional; when `.lint-lizard.yml` is absent, the system uses sensible defaults that work for most projects without customization. The system searches for `.lint-lizard.yml` by traversing upward from the target directory to the repository root (stopping at the first file found or .git directory).

- **FR-008**: When `.lint-lizard.yml` is present, the system MUST validate the file on startup and exit with a clear error message if the configuration is invalid (malformed YAML, unsupported options, etc.).

- **FR-009**: System MUST support configuration of which linters to enable/disable, custom rule exclusions, severity thresholds, and output format preferences via `.lint-lizard.yml`.

- **FR-010**: System MUST report file path, line number, column number (when available), rule ID, severity level, and a human-readable description for each linting issue.

- **FR-011**: System MUST complete execution in under 2 minutes for typical repositories (up to 100 files across all supported types).

- **FR-012**: System MUST provide a CLI interface accepting arguments for target directory, output format, execution mode (blocking/non-blocking), explicit configuration file path (--config, overrides auto-discovery), and color output control (--color/--no-color to override auto-detection).

- **FR-013**: System MUST auto-detect supported file types: Ansible files by scanning .yml/.yaml content for Ansible-specific keywords (e.g., 'hosts:', 'tasks:', 'roles:', 'playbook'), shell scripts by extension (.sh/.bash), and Markdown by extension (.md). Non-Ansible YAML files (e.g., GitLab CI, Docker Compose) MUST be ignored.

- **FR-014**: System MUST return appropriate exit codes: 0 for success (no issues or non-blocking mode), 1 for linting failures, 2 for configuration errors, 3 for system errors (missing linter, permission denied, etc.).

- **FR-015**: System MUST log execution summary including number of files scanned, issues found by severity, and total execution time.

- **FR-016**: System MUST handle linter timeouts gracefully by killing hung processes after a configurable timeout (default 60 seconds per linter) and reporting timeout as a system error.

- **FR-017**: System MUST provide clear installation instructions via a single Docker image pull command (e.g., `docker pull lint-lizard:latest`).

- **FR-018**: System MUST support GitLab CI/CD artifact publication by writing output files to a configurable directory (default: `./lint-results/`).

### Key Entities

- **Linting Issue**: Represents a single problem detected by a linter. Attributes: file path, line number, column number (optional), rule ID, severity (error/warning/info), message, linter source (ansible-lint/shellcheck/markdownlint).

- **Configuration**: Represents user-specified settings. Attributes: enabled linters, disabled rules per linter, severity mappings (treat warnings as errors, etc.), output format preferences, timeout values, file inclusion/exclusion patterns.

- **Execution Result**: Aggregated outcome of a linting run. Attributes: total files scanned, issues by severity, issues by linter, overall pass/fail status, execution duration, exit code.

- **Linter Adapter**: Abstraction for each individual linter. Attributes: linter name, binary path, version, supported file extensions, rule schema, execution command template.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Integration into a GitLab pipeline takes less than 5 minutes (measured from reading documentation to first successful pipeline run with Lint Lizard job).

- **SC-002**: Typical pipeline execution adds less than 2 minutes of wall-clock time for repositories with up to 100 files across all supported types.

- **SC-003**: Zero false positives under default configuration when run against a sample repository containing intentionally clean Ansible, Bash, and Markdown files.

- **SC-004**: 90% of linting issues include actionable recommendations or links to rule documentation in the output message.

- **SC-005**: Local runs on Windows and WSL2 complete successfully without requiring environment-specific workarounds or additional dependencies beyond Docker.

- **SC-006**: JUnit XML and JSON output artifacts are valid and parse correctly in at least two popular CI/CD dashboard tools (e.g., GitLab Test Reports, Jenkins).

- **SC-007**: Configuration validation catches 100% of common YAML errors (syntax mistakes, unsupported keys, type mismatches) and reports them with helpful error messages.

- **SC-008**: Developer survey shows 80% report the console output is "clear and actionable" without requiring external documentation to understand issues.

## Assumptions *(optional - included for transparency)*

- **Linter Stability**: ansible-lint, shellcheck, and markdownlint maintain backward-compatible command-line interfaces and rule schemas across minor version updates.

- **Docker Availability**: Target users have Docker installed and running in their local and CI/CD environments (standard for modern DevOps teams).

- **GitLab Runner Standard**: GitLab Runners use the default Docker executor configuration without security restrictions that would prevent running third-party containers.

- **File Type Detection**: YAML file extensions (.yml/.yaml) require content inspection to distinguish Ansible files from other YAML formats. Ansible files are identified by the presence of keywords like 'hosts:', 'tasks:', 'roles:', or 'playbook' in the file content. Shell script and Markdown file types are reliably identified by extension alone (.sh/.bash for shell, .md for Markdown).

- **Performance Budget**: Repositories with up to 100 files are representative of typical use cases; larger repositories may require additional optimization or configuration.

- **Offline Requirements**: "Offline" means no internet access required during execution; initial Docker image pull requires network access (acceptable one-time setup).

## Architecture Decisions Needed *(to be resolved during planning)*

### Decision 1: Orchestration Implementation Language

**Context**: The orchestration layer coordinates linter execution, aggregates results, and formats output.

**Options**:

| Option | Pros | Cons |
| ------ | ---- | ---- |
| Python | Rich ecosystem for CLI and file I/O; easy to package with dependencies; good Docker integration | Slower startup time; requires Python runtime in container |
| Go | Fast execution; single static binary; excellent concurrency; small container size | Less familiar to DevOps teams; more verbose for file I/O |
| Bash | Minimal dependencies; native to Unix environments; familiar to target users | Limited error handling; harder to test; not cross-platform for Windows without WSL |

**Recommendation**: Python for balance of developer productivity, ecosystem support, and maintainability.

### Decision 2: Linter Version Pinning Strategy

**Context**: Linters evolve with new rules and bug fixes; version changes can introduce breaking changes.

**Options**:

| Option | Pros | Cons |
| ------ | ---- | ---- |
| Pin exact versions | Predictable behavior; reproducible results across environments | Requires manual updates; may miss important bug fixes |
| Pin major versions | Allows minor/patch updates; benefits from fixes without breaking changes | Risk of unexpected behavior changes in minor updates |
| Use latest versions | Always current with latest rules and fixes | Unpredictable CI/CD behavior; risk of breaking changes |

**Recommendation**: Pin exact versions with a documented upgrade policy (quarterly review) to balance stability and currency.

### Decision 3: Configuration Inheritance and Defaults

**Context**: Users may want project-specific config, organization-wide defaults, and per-developer overrides.

**Options**:

| Option | Pros | Cons |
| ------ | ---- | ---- |
| Single config file | Simple mental model; one source of truth | No flexibility for layered configuration |
| Hierarchical merge | Supports org defaults + project overrides + CLI args | Complex merge semantics; harder to debug |
| Explicit inheritance | Config file can reference parent configs with clear merge rules | Requires additional tooling for managing shared configs |

**Recommendation**: Single `.lint-lizard.yml` file with CLI argument overrides for v1.0; consider hierarchical merge in future versions based on user feedback.

### Decision 4: Linter Distribution Strategy

**Context**: Linters can be bundled in the Docker image or installed from system package managers.

**Options**:

| Option | Pros | Cons |
| ------ | ---- | ---- |
| Bundle in Docker image | Guaranteed availability; version control; offline operation | Larger image size; harder to update individual linters |
| System-installed (apt/yum) | Smaller base image; easier to update | Requires network access; version drift across environments |
| Hybrid (bundle + override) | Flexibility for advanced users; defaults work offline | Complex logic; higher maintenance burden |

**Recommendation**: Bundle all linters in Docker image to ensure offline operation and version consistency (constitutional requirement).

## Out of Scope for v1.0 *(explicit exclusions)*

- Auto-fixing or auto-formatting capabilities (read-only analysis only)
- Custom rule creation or rule DSL (rely on linter-native rule mechanisms)
- Integration with CI systems other than GitLab (GitHub Actions, Jenkins, etc.)
- Git hook integration (pre-commit, pre-push hooks)
- Web-based dashboard or UI (console and file output only)
- Security vulnerability scanning (focus on code quality, not CVE detection)
- Support for languages beyond Ansible, Bash, and Markdown
- Real-time linting in IDE/editor (batch execution only)
- Parallel execution across multiple machines (single-node only)
- Incremental linting (delta/changed files only; always scan full scope)
