# CLI Contract: Lint Lizard

**Version**: 1.0.0  
**Date**: 2025-10-25  
**Type**: Command-Line Interface

## Overview

This document defines the command-line interface contract for Lint Lizard. The CLI is the primary interaction method for users (both human developers and CI/CD pipelines).

---

## Command Structure

```bash
lint-lizard [OPTIONS] [TARGET_DIR]
```

**Entry Point**: `lint-lizard` (installed as console script or Docker entrypoint)

---

## Arguments

### TARGET_DIR

**Type**: Path (string)  
**Required**: No  
**Default**: Current working directory (`.`)  
**Description**: Directory to scan for files to lint

**Examples**:

```bash
# Lint current directory
lint-lizard

# Lint specific directory
lint-lizard ./playbooks

# Lint absolute path
lint-lizard /home/user/infrastructure
```

**Validation**:

- Must be an existing directory
- Must be readable
- If not found, exit with code 3 (system error) and message: `Error: Directory not found: {path}`

---

## Options

### --config PATH

**Type**: Path (string)  
**Required**: No  
**Default**: Auto-discover `.lint-lizard.yml` by traversing upward from TARGET_DIR  
**Description**: Explicit path to configuration file (bypasses auto-discovery)

**Examples**:

```bash
lint-lizard --config ./custom-config.yml
lint-lizard --config /etc/lint-lizard/global.yml
```

**Validation**:

- Must be an existing file
- Must be valid YAML
- If not found, exit with code 2 (config error)

---

### --format [console|junit|json]

**Type**: Choice (enum)  
**Required**: No  
**Default**: `console`  
**Multiple**: Yes (can specify multiple times)  
**Description**: Output format(s) to generate

**Examples**:

```bash
# Console only (default)
lint-lizard

# JUnit XML only
lint-lizard --format junit

# Multiple formats
lint-lizard --format console --format junit --format json
```

**Validation**:

- Must be one of: `console`, `junit`, `json`
- Invalid value exits with code 2 and message: `Invalid format: {value}`

---

### --output-dir PATH

**Type**: Path (string)  
**Required**: No  
**Default**: `./lint-results`  
**Description**: Directory where JUnit XML and JSON files are written

**Examples**:

```bash
lint-lizard --format junit --output-dir ./reports
```

**Validation**:

- Directory is created if it doesn't exist
- Must be writable
- If creation fails, exit with code 3

**Output Files**:

- **JUnit XML**: `{output-dir}/junit.xml`
- **JSON**: `{output-dir}/results.json`

---

### --mode [blocking|non-blocking]

**Type**: Choice (enum)  
**Required**: No  
**Default**: `blocking`  
**Description**: Exit code behavior when issues are found

**Examples**:

```bash
# Blocking mode (fail pipeline on issues)
lint-lizard --mode blocking

# Non-blocking mode (always exit 0)
lint-lizard --mode non-blocking
```

**Behavior**:

- **blocking**: Exit code 1 if any issues found
- **non-blocking**: Exit code 0 even if issues found (useful for CI warning-only jobs)

---

### --type [ansible|shell|markdown]

**Type**: Choice (enum)  
**Required**: No  
**Default**: All types enabled  
**Multiple**: Yes  
**Description**: Limit scanning to specific file type(s)

**Examples**:

```bash
# Only lint Ansible files
lint-lizard --type ansible

# Lint Ansible and shell scripts only
lint-lizard --type ansible --type shell
```

**Validation**:

- Must be one of: `ansible`, `shell`, `markdown`
- Invalid value exits with code 2

---

### --color / --no-color

**Type**: Flag (boolean)  
**Required**: No  
**Default**: Auto-detect (based on TTY)  
**Description**: Force color output on or off

**Examples**:

```bash
# Force color (even in CI)
lint-lizard --color

# Disable color (even in terminal)
lint-lizard --no-color

# Auto-detect (default)
lint-lizard
```

**Auto-Detection Logic**:

- If stdout is a TTY: Enable color
- If stdout is redirected/piped: Disable color
- Explicit flag overrides auto-detection

---

### --timeout INTEGER

**Type**: Integer  
**Required**: No  
**Default**: `60` (seconds)  
**Description**: Maximum time (in seconds) to wait for each linter

**Examples**:

```bash
# 2-minute timeout per linter
lint-lizard --timeout 120

# 30-second timeout
lint-lizard --timeout 30
```

**Validation**:

- Must be >= 1
- If invalid, exit with code 2 and message: `Timeout must be at least 1 second`

**Behavior**:

- If linter exceeds timeout, process is killed
- Timeout is logged as system error (exit code 3)

---

### --version

**Type**: Flag  
**Required**: No  
**Description**: Show version information and exit

**Output**:

```
lint-lizard version 1.0.0
```

**Exit Code**: 0

---

### --help

**Type**: Flag  
**Required**: No  
**Description**: Show help message and exit

**Output**:

```
Usage: lint-lizard [OPTIONS] [TARGET_DIR]

  Automated code quality checks for Ansible, Bash, and Markdown.

Options:
  --config PATH                   Path to configuration file
  --format [console|junit|json]   Output format (repeatable)
  --output-dir PATH               Directory for JUnit/JSON files
                                  [default: ./lint-results]
  --mode [blocking|non-blocking]  Exit code behavior [default: blocking]
  --type [ansible|shell|markdown] File type filter (repeatable)
  --color / --no-color            Force color output
  --timeout INTEGER               Per-linter timeout in seconds [default: 60]
  --version                       Show version and exit
  --help                          Show this message and exit

Examples:
  lint-lizard                     # Lint current directory
  lint-lizard ./playbooks         # Lint specific directory
  lint-lizard --format junit      # Output JUnit XML
  lint-lizard --mode non-blocking # Warning-only mode
```

**Exit Code**: 0

---

## Exit Codes

| Code | Name | Description | Example Scenario |
|------|------|-------------|------------------|
| 0 | SUCCESS | No issues found, or non-blocking mode | Clean repository |
| 1 | LINT_FAILURES | Issues found in blocking mode | ansible-lint found errors |
| 2 | CONFIG_ERROR | Invalid configuration or CLI arguments | Malformed `.lint-lizard.yml` |
| 3 | SYSTEM_ERROR | Missing linter, timeout, or permission denied | shellcheck not installed |

---

## Output Format Specifications

### Console Output

**Format**: Human-readable text with optional color

**Example**:

```
Linting 42 files...

playbooks/deploy.yml
  15:3  error    Trailing spaces found                 yaml[trailing-spaces]
  28:1  warning  Tasks should be named                 name[missing]

scripts/backup.sh
  10:1  info     Quote variables to prevent splitting  SC2086

README.md
  5:1   error    No trailing spaces                    MD009

Summary:
  Files scanned: 42
  Issues found:  4 (2 errors, 1 warning, 1 info)
  Duration:      12.3s

Exit code: 1 (linting failures)
```

**Color Codes** (when enabled):

- **Error**: Red
- **Warning**: Yellow
- **Info**: Blue
- **Success message**: Green

---

### JUnit XML Output

**Format**: Standard JUnit XML schema

**Example**:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<testsuites name="lint-lizard" tests="42" failures="4" time="12.3">
  <testsuite name="ansible-lint" tests="20" failures="2" time="5.1">
    <testcase name="playbooks/deploy.yml" classname="ansible-lint">
      <failure message="Linting errors found">
15:3 [yaml[trailing-spaces]] Trailing spaces found
28:1 [name[missing]] Tasks should be named
      </failure>
    </testcase>
    <testcase name="playbooks/setup.yml" classname="ansible-lint"/>
  </testsuite>
  <testsuite name="shellcheck" tests="15" failures="1" time="3.2">
    <testcase name="scripts/backup.sh" classname="shellcheck">
      <failure message="Linting errors found">
10:1 [SC2086] Quote variables to prevent splitting
      </failure>
    </testcase>
  </testsuite>
  <testsuite name="markdownlint" tests="7" failures="1" time="4.0">
    <testcase name="README.md" classname="markdownlint">
      <failure message="Linting errors found">
5:1 [MD009] No trailing spaces
      </failure>
    </testcase>
  </testsuite>
</testsuites>
```

**File Location**: `{output-dir}/junit.xml`

---

### JSON Output

**Format**: JSON with schema version

**Example**:

```json
{
  "schema_version": "1.0.0",
  "lint_lizard_version": "1.0.0",
  "timestamp": "2025-10-25T16:49:00Z",
  "execution_time_seconds": 12.3,
  "summary": {
    "files_scanned": 42,
    "issues_found": 4,
    "by_severity": {
      "error": 2,
      "warning": 1,
      "info": 1
    },
    "by_linter": {
      "ansible-lint": 2,
      "shellcheck": 1,
      "markdownlint": 1
    }
  },
  "issues": [
    {
      "file": "playbooks/deploy.yml",
      "line": 15,
      "column": 3,
      "severity": "error",
      "rule_id": "yaml[trailing-spaces]",
      "message": "Trailing spaces found",
      "linter": "ansible-lint"
    },
    {
      "file": "playbooks/deploy.yml",
      "line": 28,
      "column": 1,
      "severity": "warning",
      "rule_id": "name[missing]",
      "message": "Tasks should be named",
      "linter": "ansible-lint"
    },
    {
      "file": "scripts/backup.sh",
      "line": 10,
      "column": 1,
      "severity": "info",
      "rule_id": "SC2086",
      "message": "Quote variables to prevent splitting",
      "linter": "shellcheck"
    },
    {
      "file": "README.md",
      "line": 5,
      "column": 1,
      "severity": "error",
      "rule_id": "MD009",
      "message": "No trailing spaces",
      "linter": "markdownlint"
    }
  ],
  "exit_code": 1
}
```

**File Location**: `{output-dir}/results.json`

---

## Environment Variables

### NO_COLOR

**Type**: Boolean (presence check)  
**Description**: Disable color output (overridden by `--color` flag)

**Example**:

```bash
NO_COLOR=1 lint-lizard
```

**Precedence**: CLI flags > NO_COLOR > TTY auto-detection

---

## Configuration File Override

CLI arguments take precedence over `.lint-lizard.yml` settings. When both are specified, the CLI value wins and a warning is logged.

**Example**:

```bash
# config.yml has: mode: non-blocking
# CLI specifies: --mode blocking

lint-lizard --config config.yml --mode blocking

# Output:
# Warning: CLI argument '--mode blocking' overrides config file setting
```

---

## Error Messages

### Config Errors (Exit Code 2)

```
Error: Configuration file not found: /path/to/config.yml
Error: Invalid YAML in configuration file (line 5): unexpected token
Error: Unknown linter in config: 'pylint' (supported: ansible-lint, shellcheck, markdownlint)
Error: Invalid format: 'xml' (supported: console, junit, json)
Error: Timeout must be at least 1 second (got: 0)
```

### System Errors (Exit Code 3)

```
Error: Directory not found: /path/to/target
Error: Permission denied: /path/to/directory
Error: Linter not found: ansible-lint (install with: pip install ansible-lint==6.22.1)
Error: Linter timeout: shellcheck exceeded 60 seconds
Error: Cannot create output directory: /path/to/output
```

---

## Docker Invocation

### Docker Run Command

```bash
docker run --rm \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest \
  [OPTIONS] [TARGET_DIR]
```

**Example**:

```bash
# Lint current directory
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest

# Lint with custom config
docker run --rm \
  -v $(pwd):/workspace \
  -v $(pwd)/config:/config \
  -w /workspace \
  lint-lizard:latest \
  --config /config/lint-lizard.yml

# Output artifacts to host
docker run --rm \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest \
  --format junit --output-dir /workspace/reports
```

---

## GitLab CI Integration Example

```yaml
lint-code:
  stage: test
  image: lint-lizard:latest
  script:
    - lint-lizard --format junit --output-dir ./reports
  artifacts:
    when: always
    reports:
      junit: reports/junit.xml
  allow_failure: true  # Non-blocking mode
```

---

## Contract Versioning

**Current Version**: 1.0.0

**Stability Guarantee**:

- Minor version bumps (1.1.0, 1.2.0) may add new options but will not remove or change existing behavior
- Major version bumps (2.0.0) may introduce breaking changes to CLI syntax or exit codes
- Patch versions (1.0.1) are bug fixes only; no CLI changes

**Deprecation Policy**:

- Deprecated options will be marked in `--help` output
- Deprecated options will continue to work for at least one major version
- Warnings logged when deprecated options are used

---

## Testing the CLI Contract

### Unit Tests

```python
# test_cli.py
from click.testing import CliRunner
from lint_lizard.cli import main

def test_version_flag():
    runner = CliRunner()
    result = runner.invoke(main, ['--version'])
    assert result.exit_code == 0
    assert 'lint-lizard version 1.0.0' in result.output

def test_help_flag():
    runner = CliRunner()
    result = runner.invoke(main, ['--help'])
    assert result.exit_code == 0
    assert 'Usage:' in result.output

def test_invalid_format():
    runner = CliRunner()
    result = runner.invoke(main, ['--format', 'xml'])
    assert result.exit_code == 2
    assert 'Invalid format' in result.output
```

### Integration Tests

```bash
# test_cli.sh

# Test default execution
lint-lizard ./tests/fixtures/clean
assert_exit_code 0

# Test blocking mode with issues
lint-lizard --mode blocking ./tests/fixtures/with-issues
assert_exit_code 1

# Test non-blocking mode with issues
lint-lizard --mode non-blocking ./tests/fixtures/with-issues
assert_exit_code 0

# Test JUnit output
lint-lizard --format junit --output-dir /tmp/reports ./tests/fixtures/clean
assert_file_exists /tmp/reports/junit.xml
```

---

## Future Enhancements (Post-v1.0)

Potential CLI additions (not committed for v1.0):

1. `--quiet` flag: Suppress console output except errors
2. `--verbose` flag: Include debug logging
3. `--fix` flag: Auto-fix issues where possible (out of scope for v1.0)
4. `--include` / `--exclude` patterns: File filtering beyond type
5. `--baseline` file: Ignore issues present in baseline run

These require spec updates and will be considered based on user feedback.
