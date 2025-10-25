# Tasks: Lint Lizard Core

**Feature Branch**: `001-lint-lizard-core`  
**Input**: Design documents from `/specs/001-lint-lizard-core/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli-contract.md

**Tests**: Not explicitly requested in specification - TDD approach not required for MVP

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic Docker/Python structure

- [X] T001 Create project directory structure: src/lint_lizard/, tests/unit/, tests/integration/, tests/fixtures/
- [X] T002 Initialize Python project with pyproject.toml (Python 3.11, Click 8.1.7+, PyYAML 6.0.1+, colorama 0.4.6+, junitparser 3.1.0+)
- [X] T003 [P] Create Dockerfile with Alpine Linux base and linter installations (ansible-lint 6.22.1, shellcheck 0.9.0, markdownlint-cli 0.37.0)
- [X] T004 [P] Configure pytest with pytest-docker for integration tests in pyproject.toml
- [X] T005 [P] Create .gitlab-ci.yml example showing Lint Lizard job integration with GitLab CI/CD
- [X] T005a [P] Create .github-ci.yml example showing Lint Lizard job integration with GitHub Actions
- [X] T006 [P] Create README.md with installation, usage, and GitLab CI integration examples
- [X] T007 [P] Create test fixtures: tests/fixtures/sample-playbook.yml (valid Ansible), tests/fixtures/sample-script.sh (valid Bash), tests/fixtures/sample-doc.md (valid Markdown)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data models, configuration, and detection infrastructure that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T008 [P] Create LintingIssue dataclass in src/lint_lizard/models.py with validation (**post_init** for line >= 1)
- [X] T009 [P] Create Severity enum (ERROR, WARNING, INFO) in src/lint_lizard/models.py
- [X] T010 [P] Create ExecutionMode enum (BLOCKING, NON_BLOCKING) in src/lint_lizard/models.py
- [X] T011 [P] Create ExitCode enum (SUCCESS=0, LINT_FAILURE=1, CONFIG_ERROR=2, SYSTEM_ERROR=3) in src/lint_lizard/models.py
- [X] T012 [P] Create LinterStatus enum (SUCCESS, FAILED, TIMEOUT, SKIPPED) in src/lint_lizard/models.py
- [X] T013 Create Configuration dataclass in src/lint_lizard/models.py with defaults per data-model.md
- [X] T014 Create ExecutionResult dataclass in src/lint_lizard/models.py
- [X] T015 Create LinterResult dataclass in src/lint_lizard/models.py
- [X] T016 Implement YAML config loader in src/lint_lizard/config.py with validation (malformed YAML detection, exit code 2)
- [X] T017 Implement upward config search in src/lint_lizard/config.py (traverse from target dir to .git or filesystem root)
- [X] T018 [P] Implement Ansible file detector in src/lint_lizard/detectors/ansible.py (content-based keyword scan: hosts:, tasks:, roles:, playbook:)
- [X] T019 [P] Implement shell script detector in src/lint_lizard/detectors/shell.py (extension-based: .sh, .bash)
- [X] T020 [P] Implement Markdown detector in src/lint_lizard/detectors/markdown.py (extension-based: .md)
- [X] T021 Create LinterAdapter abstract base class in src/lint_lizard/linters/base.py

**Constitution-aligned foundational checks**:

- [ ] T022 Verify no network calls in detector/config modules (offline requirement)
- [ ] T023 Add timeout support to LinterAdapter base class (default 60 seconds per research.md)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - GitLab CI/CD Integration (Priority: P1) 🎯 MVP

**Goal**: Enable DevOps engineers to add Lint Lizard to GitLab pipelines, or github actions with minimal configuration, producing clear results in pipeline logs and proper exit codes

**Independent Test**: Add Lint Lizard job to `.gitlab-ci.yml`, trigger pipeline, verify linting results in logs with correct exit codes (0=pass, 1=fail)

### Implementation for User Story 1

- [X] T024 [P] [US1] Implement ansible-lint adapter in src/lint_lizard/linters/ansible_lint.py (subprocess.run with timeout, parse JSON output)
- [X] T025 [P] [US1] Implement shellcheck adapter in src/lint_lizard/linters/shellcheck.py (subprocess.run with timeout, parse JSON output)
- [X] T026 [P] [US1] Implement markdownlint adapter in src/lint_lizard/linters/markdownlint.py (subprocess.run with timeout, parse JSON output)
- [X] T027 [US1] Implement orchestrator in src/lint_lizard/orchestrator.py (file discovery, linter execution, result aggregation)
- [X] T028 [US1] Implement console formatter in src/lint_lizard/formatters/console.py with color support (colorama, TTY auto-detection)
- [X] T029 [US1] Implement Click-based CLI in src/lint_lizard/cli.py with TARGET_DIR argument and --mode option
- [X] T030 [US1] Add exit code logic to CLI (0=success or non-blocking, 1=lint failures in blocking mode, 2=config error, 3=system error)
- [X] T031 [US1] Add execution summary logging (files scanned, issues by severity, execution time) to orchestrator
- [X] T032 [US1] Add linter timeout handling in orchestrator (kill hung processes, report as system error per FR-016)
- [X] T033 [US1] Create integration test in tests/integration/test_cli.py (run CLI on fixtures, verify exit codes)
- [ ] T034 [US1] Verify GitLab CI example in .gitlab-ci.yml works with Docker image (manual validation or Docker-based test)
- [X] T034a [US1] Ensure linter adapters preserve original remediation hints in LintingIssue.message field
- [ ] T035 [US1] Verify Github Actions example in .github-ci.yml works with Docker image (manual validation or Docker-based test)
- [X] T035a [US1] Ensure linter adapters preserve original remediation hints in LintingIssue.message field

Or enhance existing T024-T026 descriptions to explicitly mention "preserve linter recommendations/hints in output"

**Checkpoint**: User Story 1 complete - CI/CD integration functional with blocking/non-blocking modes

---

## Phase 4: User Story 2 - Local Development Validation (Priority: P2)

**Goal**: Enable developers to run Lint Lizard on Windows/WSL2 locally and receive immediate console feedback with file paths and line numbers

**Independent Test**: Run `lint-lizard .` in local repository on Windows Docker Desktop or WSL2, verify formatted console output and correct exit codes

### Implementation for User Story 2

- [X] T035 [US2] Add --type filter option to CLI in src/lint_lizard/cli.py (limit to ansible/shell/markdown)
- [X] T036 [US2] Add --color/--no-color flags to CLI in src/lint_lizard/cli.py (override auto-detection)
- [X] T037 [US2] Implement color auto-detection in console formatter (check sys.stdout.isatty(), disable in non-TTY)
- [X] T038 [US2] Add directory-specific scanning to orchestrator (respect TARGET_DIR argument, only scan specified directory)
- [X] T039 [US2] Add offline verification to orchestrator (ensure no network calls during execution per FR-006)
- [X] T040 [US2] Enhance console formatter with file grouping and severity color-coding (ERROR=red, WARNING=yellow, INFO=blue)
- [X] T041 [US2] Create integration test in tests/integration/test_local_run.py (simulate Windows/WSL2 scenarios with fixtures)
- [X] T042 [US2] Update README.md with local development instructions (Docker Desktop on Windows, WSL2 setup, example commands)

**Checkpoint**: User Story 2 complete - Local development workflow functional on Windows and WSL2

---

## Phase 5: User Story 3 - Custom Rule Configuration (Priority: P3)

**Goal**: Allow team leads to create `.lint-lizard.yml` configuration files with project-specific rules, versioned with codebase and respected by both CI and local runs

**Independent Test**: Create `.lint-lizard.yml` with custom overrides (e.g., disable markdownlint), run Lint Lizard, verify custom rules applied

### Implementation for User Story 3

- [X] T043 [US3] Add enabled_linters configuration support to config.py (enable/disable specific linters)
- [X] T044 [US3] Add disabled_rules configuration support to config.py (per-linter rule exclusions)
- [X] T045 [US3] Add strict_mode configuration support to config.py (treat warnings as errors)
- [X] T046 [US3] Add --config CLI option in src/lint_lizard/cli.py (explicit config file path, bypass auto-discovery)
- [X] T047 [US3] Implement CLI argument override logic in config.py (CLI args take precedence over config file per edge cases)
- [X] T048 [US3] Add linter-specific rule passing in adapters (pass disabled_rules to ansible-lint, shellcheck, markdownlint)
- [X] T049 [US3] Add configuration validation error messages (point to YAML syntax issues, line numbers per SC-007)
- [X] T050 [US3] Create integration test in tests/integration/test_config.py (valid config, invalid config, CLI override scenarios)
- [X] T051 [US3] Create example .lint-lizard.yml in README.md and quickstart.md

**Checkpoint**: User Story 3 complete - Configuration system functional with validation and override logic

---

## Phase 6: User Story 4 - CI/CD Result Consumption (Priority: P3)

**Goal**: Enable platform teams to aggregate linting metrics by outputting JUnit XML and JSON artifacts for external monitoring tools

**Independent Test**: Configure Lint Lizard to output JUnit XML, run in CI, verify artifact is published and parseable by GitLab Test Reports

### Implementation for User Story 4

- [X] T052 [P] [US4] Implement JUnit XML formatter in src/lint_lizard/formatters/junit.py using junitparser library
- [X] T053 [P] [US4] Implement JSON formatter in src/lint_lizard/formatters/json.py with structured schema (file paths, line numbers, rule IDs, severity)
- [X] T054 [US4] Add --format CLI option in src/lint_lizard/cli.py (support multiple: console, junit, json)
- [X] T055 [US4] Add --output-dir CLI option in src/lint_lizard/cli.py (default: ./lint-results, create if missing)
- [X] T056 [US4] Implement output directory creation logic in orchestrator (mkdir if not exists, exit code 3 if fails per contracts)
- [X] T057 [US4] Wire multiple formatters to orchestrator (execute all requested formats in parallel)
- [X] T058 [US4] Write JUnit XML to {output-dir}/junit.xml and JSON to {output-dir}/results.json
- [X] T059 [US4] Create integration test in tests/integration/test_formatters.py (validate JUnit XML schema, JSON schema)
- [X] T060 [US4] Update .gitlab-ci.yml example with artifacts configuration (publish junit.xml to GitLab Test Reports)

**Checkpoint**: User Story 4 complete - JUnit XML and JSON output functional for CI/CD consumption

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories, documentation, and final validation

- [X] T061 [P] Add --version flag to CLI in src/lint_lizard/cli.py (show Lint Lizard version and bundled linter versions)
- [X] T062 [P] Add --help auto-generation via Click decorators (ensure all options documented)
- [X] T063 [P] Implement comprehensive error messages for edge cases (no files found, missing linter binary, permission denied)
- [X] T064 [P] Add performance logging to orchestrator (track per-linter execution time, total runtime)
- [ ] T065 Validate Docker image size < 500MB per constitution constraint
- [ ] T066 Validate Docker image RAM usage < 200MB per constitution constraint
- [ ] T067 Validate typical execution < 2 minutes for 100 files per FR-011
- [ ] T068 Run quickstart.md validation (execute all examples, verify they work)
- [X] T069 [P] Code cleanup and linting (run ruff on codebase, fix issues)
- [X] T070 [P] Update documentation with version pinning policy (quarterly review per research.md Decision 2)
- [X] T071 Final integration test: Run full pipeline on sample repository with all file types, all formats, both modes
- [X] T072 [P] Create clean sample repository in tests/fixtures/clean/ with valid Ansible/Bash/Markdown files
- [X] T073 Validate zero false positives: run Lint Lizard on clean samples, assert exit code 0 and zero issues

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-6)**: All depend on Foundational phase completion
  - User Story 1 (US1) → User Story 2 (US2) builds on US1 console output
  - User Story 2 (US2) → User Story 3 (US3) uses config system
  - User Story 3 (US3) and User Story 4 (US4) can run in parallel (independent features)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P2)**: Depends on US1 (extends CLI and console formatter from US1)
- **User Story 3 (P3)**: Depends on US1 and US2 (adds config to existing CLI)
- **User Story 4 (P3)**: Can start after Foundational - Independent of US2/US3 (parallel opportunity)

### Within Each User Story

- **US1**: Linter adapters [P] → Orchestrator → Console formatter + CLI → Integration tests
- **US2**: CLI extensions + formatter enhancements → Tests
- **US3**: Config system extensions → Adapter updates → Tests
- **US4**: Formatters [P] → CLI extensions → Output logic → Tests

### Parallel Opportunities

**Setup Phase**:

- T003 (Dockerfile), T004 (pytest config), T005 (.gitlab-ci.yml), T006 (README), T007 (fixtures) can all run in parallel

**Foundational Phase**:

- T008-T015 (all dataclasses/enums) can run in parallel [P]
- T018-T020 (all detectors) can run in parallel [P]

**User Story 1**:

- T024-T026 (all linter adapters) can run in parallel [P]

**User Story 4**:

- T052-T053 (JUnit and JSON formatters) can run in parallel [P]

**Polish Phase**:

- T061-T064, T069-T070 (CLI additions, docs, cleanup) can run in parallel [P]

---

## Parallel Example: Foundational Phase

```bash
# Launch all dataclass definitions together:
T008: "Create LintingIssue dataclass in src/lint_lizard/models.py"
T009: "Create Severity enum in src/lint_lizard/models.py"
T010: "Create ExecutionMode enum in src/lint_lizard/models.py"
T011: "Create ExitCode enum in src/lint_lizard/models.py"
T012: "Create LinterStatus enum in src/lint_lizard/models.py"

# Launch all file detectors together:
T018: "Implement Ansible detector in src/lint_lizard/detectors/ansible.py"
T019: "Implement shell detector in src/lint_lizard/detectors/shell.py"
T020: "Implement Markdown detector in src/lint_lizard/detectors/markdown.py"
```

---

## Parallel Example: User Story 1

```bash
# Launch all linter adapters together:
T024: "Implement ansible-lint adapter in src/lint_lizard/linters/ansible_lint.py"
T025: "Implement shellcheck adapter in src/lint_lizard/linters/shellcheck.py"
T026: "Implement markdownlint adapter in src/lint_lizard/linters/markdownlint.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T007)
2. Complete Phase 2: Foundational (T008-T023) - **CRITICAL BLOCKER**
3. Complete Phase 3: User Story 1 (T024-T034)
4. **STOP and VALIDATE**: Test GitLab CI integration independently
5. Deploy MVP Docker image

**MVP Scope**: CI/CD integration with blocking/non-blocking modes and console output

### Incremental Delivery

1. **Foundation**: Setup + Foundational → Docker image with core infrastructure ready
2. **MVP**: Add User Story 1 → Test GitLab CI independently → Deploy v1.0.0-mvp
3. **Local Dev**: Add User Story 2 → Test Windows/WSL2 independently → Deploy v1.0.0-beta
4. **Config**: Add User Story 3 → Test custom rules independently → Deploy v1.0.0-rc1
5. **Metrics**: Add User Story 4 → Test JUnit/JSON output independently → Deploy v1.0.0

Each increment adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers (after Foundational Phase completes):

1. **Team completes Setup + Foundational together** (T001-T023)
2. Once Foundational is done:
   - **Developer A**: User Story 1 (T024-T034) - GitLab CI integration
   - **Developer B**: User Story 4 (T052-T060) - JUnit/JSON output (can start early, independent)
   - **Developer C**: Begin work on detectors/formatters for US2/US3
3. After US1 completes:
   - **Developer A**: User Story 2 (T035-T042) - Local dev features
   - **Developer B**: Continue US4
4. After US2 completes:
   - **Developer A**: User Story 3 (T043-T051) - Configuration system
5. Reconverge for Phase 7: Polish

---

## Notes

- **[P] tasks**: Different files, no dependencies - safe to parallelize
- **[Story] labels**: Map tasks to user stories for traceability and independent testing
- **Checkpoint validation**: Each user story should be fully functional before moving to next
- **Constitution compliance**: Validated in T022 (offline), T023 (timeout), T065-T067 (performance/resource limits)
- **No TDD**: Tests not requested in spec, focus on implementation and integration tests per acceptance scenarios
- **Exit codes**: Strictly follow ExitCode enum (0=success, 1=lint failure, 2=config error, 3=system error)
- **Commit strategy**: Commit after each task or logical group of parallel tasks
