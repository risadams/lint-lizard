# Research: Lint Lizard Core

**Feature**: 001-lint-lizard-core  
**Date**: 2025-10-25  
**Status**: Complete

## Overview

This document captures research findings and architectural decisions for the Lint Lizard core implementation. Each decision includes rationale, alternatives considered, and implementation guidance.

---

## Decision 1: Orchestration Language - Python 3.11

### Rationale

Selected Python 3.11 over Go and Bash for the orchestration layer based on:

1. **Rich Ecosystem**: Excellent libraries for CLI (Click), YAML parsing (PyYAML), subprocess management, and file I/O
2. **DevOps Familiarity**: Target user base (DevOps engineers, platform teams) commonly uses Python for tooling
3. **Docker Integration**: First-class support in Alpine Linux base images with minimal overhead
4. **Testing Infrastructure**: pytest provides robust testing with fixtures, mocking, and Docker integration
5. **Maintainability**: Type hints (Python 3.11+) improve code clarity; balances readability with performance

### Alternatives Considered

- **Go**: Rejected due to longer development time for file I/O and YAML handling; single binary benefit offset by container distribution model
- **Bash**: Rejected due to poor error handling, difficult testing, and complexity managing subprocess coordination

### Implementation Notes

- Use `click` for CLI (decorators, auto-help, color support)
- Use `subprocess.run()` with timeout for linter execution
- Use `pathlib` for cross-platform path handling
- Pin Python 3.11 in Dockerfile for performance (faster startup vs 3.10)

---

## Decision 2: Linter Version Pinning Strategy

### Rationale

Pin exact versions of all linters (ansible-lint, shellcheck, markdownlint-cli) in Dockerfile with quarterly manual review:

1. **Reproducibility**: Identical results across all environments (CI, local Windows, WSL2)
2. **Constitutional Compliance**: Offline operation requires bundled binaries
3. **Pipeline Stability**: No surprise rule changes breaking existing pipelines
4. **Upgrade Control**: Deliberate version bumps with release notes and migration guides

### Version Selection (Initial)

- **ansible-lint**: 6.22.1 (latest stable as of Oct 2025)
- **shellcheck**: 0.9.0 (widely adopted, stable)
- **markdownlint-cli**: 0.37.0 (Node.js-based CLI wrapper)

### Upgrade Policy

- Review quarterly (Jan, Apr, Jul, Oct)
- Test against sample repositories before release
- Document breaking changes in CHANGELOG
- Support N-1 version for one quarter

### Alternatives Considered

- **Pin major versions only**: Rejected due to risk of minor version introducing new rules that fail existing pipelines
- **Use latest**: Rejected for CI/CD unpredictability

---

## Decision 3: File Type Detection - Content-Based for Ansible

### Rationale

Implement content-based detection for Ansible files (scan for keywords) while using extension-based detection for shell/markdown:

1. **Avoid False Positives**: `.gitlab-ci.yml`, `docker-compose.yml`, and other YAML files must not trigger ansible-lint
2. **Clarity**: Spec clarification confirmed this approach (Session 2025-10-25)
3. **Performance**: Keyword scan is fast (regex check on first 50 lines)
4. **Accuracy**: Ansible files reliably contain structural keywords

### Detection Algorithm

**Ansible Detection** (`.yml`/`.yaml` files):

```python
def is_ansible_file(file_path: Path) -> bool:
    """Check if YAML file contains Ansible-specific keywords."""
    ansible_keywords = [
        r'^\s*-?\s*hosts:',
        r'^\s*-?\s*tasks:',
        r'^\s*-?\s*roles:',
        r'^\s*-?\s*playbook:',
        r'^\s*-?\s*vars:',
        r'^\s*-?\s*handlers:',
    ]
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        # Check first 50 lines for performance
        for i, line in enumerate(f):
            if i >= 50:
                break
            for pattern in ansible_keywords:
                if re.match(pattern, line):
                    return True
    return False
```

**Shell Detection**: Extension-based (`.sh`, `.bash`)

**Markdown Detection**: Extension-based (`.md`)

### Alternatives Considered

- **Directory-based** (`roles/`, `playbooks/`): Rejected because not all repos follow this structure
- **All YAML is Ansible**: Rejected due to high false positive rate

---

## Decision 4: Configuration File Discovery

### Rationale

Traverse upward from target directory to repository root (identified by `.git` directory), stopping at first `.lint-lizard.yml` found:

1. **Clarity**: Spec clarification confirmed this approach (Session 2025-10-25)
2. **Git-like Behavior**: Follows familiar pattern (`.gitignore`, `.editorconfig`)
3. **Flexibility**: Works from any subdirectory
4. **Override**: `--config` CLI flag bypasses auto-discovery

### Implementation

```python
def find_config(start_dir: Path) -> Optional[Path]:
    """Search upward for .lint-lizard.yml until .git or filesystem root."""
    current = start_dir.resolve()
    
    while True:
        config_path = current / '.lint-lizard.yml'
        if config_path.exists():
            return config_path
        
        # Stop at .git directory (repository root)
        if (current / '.git').exists():
            return None
        
        # Stop at filesystem root
        parent = current.parent
        if parent == current:
            return None
        
        current = parent
```

### Alternatives Considered

- **CWD only**: Rejected for inflexibility
- **Merge hierarchy**: Rejected for complexity (deferred to future version)

---

## Decision 5: Console Color Auto-Detection

### Rationale

Auto-detect TTY and disable colors in non-interactive environments (CI/CD) with manual override flags:

1. **Clarity**: Spec clarification confirmed this approach (Session 2025-10-25)
2. **CI-Friendly**: Prevents ANSI escape codes from breaking log parsers
3. **Standard Behavior**: Follows Unix conventions (Git, ls, grep)
4. **Override Available**: `--color`/`--no-color` for edge cases

### Implementation

```python
import sys

def should_use_color() -> bool:
    """Determine if colored output should be used."""
    # Explicit CLI override takes precedence
    if '--color' in sys.argv:
        return True
    if '--no-color' in sys.argv:
        return False
    
    # Auto-detect: check if stdout is a TTY
    return sys.stdout.isatty()
```

Use `colorama` for Windows compatibility (auto-translates ANSI to Windows console API).

---

## Decision 6: Docker Base Image - Alpine Linux

### Rationale

Use Alpine Linux as Docker base image to minimize size while maintaining offline capability:

1. **Size**: Alpine + Python + linters ≈ 300-400MB (vs 800MB+ with Ubuntu)
2. **Performance**: Faster image pull and startup
3. **Package Manager**: apk provides shellcheck and Node.js (for markdownlint-cli)
4. **Security**: Smaller attack surface

### Dockerfile Structure

```dockerfile
FROM python:3.11-alpine

# Install system dependencies
RUN apk add --no-cache \
    shellcheck=0.9.0-r0 \
    nodejs \
    npm \
    && npm install -g markdownlint-cli@0.37.0

# Install ansible-lint via pip (pinned version)
RUN pip install --no-cache-dir ansible-lint==6.22.1

# Copy application
COPY src/ /app/
WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir -e .

ENTRYPOINT ["lint-lizard"]
```

### Alternatives Considered

- **Ubuntu**: Rejected for size (>800MB)
- **Scratch + static Go binary**: Rejected because not using Go

---

## Decision 7: Output Format Implementation

### Rationale

Implement three formatters (console, JUnit XML, JSON) as separate classes with shared interface:

1. **Separation of Concerns**: Each formatter handles one output type
2. **Testability**: Unit test each formatter independently
3. **Extensibility**: Easy to add new formats (e.g., SARIF for GitHub)

### JUnit XML Schema

Use `junitparser` library; map linting issues to test cases:

- **Test Suite**: One per linter (ansible-lint, shellcheck, markdownlint)
- **Test Case**: One per file scanned
- **Failure**: Linting issues found in that file
- **Properties**: Metadata (lint-lizard version, execution time, etc.)

### JSON Schema

```json
{
  "version": "1.0.0",
  "timestamp": "2025-10-25T16:49:00Z",
  "summary": {
    "files_scanned": 42,
    "issues_found": 7,
    "by_severity": {"error": 3, "warning": 4, "info": 0}
  },
  "issues": [
    {
      "file": "playbooks/deploy.yml",
      "line": 15,
      "column": 3,
      "severity": "error",
      "rule": "yaml[trailing-spaces]",
      "message": "Trailing spaces found",
      "linter": "ansible-lint"
    }
  ]
}
```

---

## Decision 8: CLI Argument Structure

### Rationale

Use Click with sensible defaults and explicit overrides:

```bash
lint-lizard [OPTIONS] [TARGET_DIR]

Options:
  --config PATH          Path to .lint-lizard.yml (overrides auto-discovery)
  --format [console|junit|json]  Output format (default: console)
  --output-dir PATH      Directory for JUnit/JSON files (default: ./lint-results)
  --mode [blocking|non-blocking]  Exit code behavior (default: blocking)
  --type [ansible|shell|markdown]  Limit to specific file type
  --color / --no-color   Force color on/off (default: auto-detect)
  --timeout INTEGER      Per-linter timeout in seconds (default: 60)
  --version              Show version and exit
  --help                 Show this message and exit

Arguments:
  TARGET_DIR  Directory to scan (default: current directory)
```

### Precedence Order

1. CLI arguments (highest)
2. `.lint-lizard.yml` (if found)
3. Built-in defaults (lowest)

---

## Decision 9: Error Handling & Exit Codes

### Rationale

Use distinct exit codes for different failure scenarios (constitutional requirement FR-014):

- **0**: Success (no issues found, or non-blocking mode with issues)
- **1**: Linting failures (issues found in blocking mode)
- **2**: Configuration errors (invalid `.lint-lizard.yml`, bad CLI args)
- **3**: System errors (missing linter, permission denied, timeout)

### Implementation Strategy

```python
class ExitCode(Enum):
    SUCCESS = 0
    LINT_FAILURES = 1
    CONFIG_ERROR = 2
    SYSTEM_ERROR = 3

def main():
    try:
        config = load_config()  # Raises ConfigError
        results = run_linters()  # Raises LinterError, TimeoutError
        
        if results.has_issues() and config.mode == 'blocking':
            sys.exit(ExitCode.LINT_FAILURES)
        else:
            sys.exit(ExitCode.SUCCESS)
            
    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(ExitCode.CONFIG_ERROR)
    except (LinterError, TimeoutError) as e:
        print(f"System error: {e}", file=sys.stderr)
        sys.exit(ExitCode.SYSTEM_ERROR)
```

---

## Decision 10: Testing Strategy

### Rationale

Multi-layered testing approach:

1. **Unit Tests**: Fast, isolated tests for detectors, formatters, config parsing
2. **Integration Tests**: CLI invocation with real linters on fixture files
3. **Docker Tests**: Build container and run end-to-end scenarios using pytest-docker

### Test Coverage Targets

- **Unit**: >90% line coverage
- **Integration**: All CLI argument combinations
- **Docker**: GitLab CI simulation, Windows/WSL2 volume mounts

### Fixture Repository

Create `tests/fixtures/` with intentional issues:

- **sample-playbook.yml**: Contains ansible-lint violations
- **sample-script.sh**: Contains shellcheck violations
- **sample-doc.md**: Contains markdownlint violations
- **clean-files/**: Valid files with no issues (for false positive testing)

---

## Best Practices Summary

### Python Code Style

- PEP 8 compliance (enforced by `black` and `ruff`)
- Type hints on all function signatures
- Docstrings for public APIs (Google style)
- Dataclasses for models (immutable where possible)

### Docker Best Practices

- Multi-stage build if needed (currently single-stage sufficient)
- Non-root user for execution (security)
- Minimal layer count (combine RUN commands)
- .dockerignore to exclude tests, specs, .git

### GitLab CI Integration Best Practices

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

## Dependencies & Versions

### Python Dependencies (pyproject.toml)

```toml
[project]
name = "lint-lizard"
version = "1.0.0"
requires-python = ">=3.11"

dependencies = [
    "click>=8.1.7",
    "colorama>=0.4.6",
    "PyYAML>=6.0.1",
    "junitparser>=3.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.3",
    "pytest-docker>=2.0.0",
    "pytest-cov>=4.1.0",
    "black>=23.11.0",
    "ruff>=0.1.6",
]
```

### Bundled Linters (Dockerfile)

- ansible-lint==6.22.1 (via pip)
- shellcheck==0.9.0 (via apk)
- markdownlint-cli==0.37.0 (via npm)

---

## Performance Considerations

### Optimization Strategies

1. **Parallel Execution**: Run linters concurrently using `concurrent.futures.ThreadPoolExecutor`
2. **Early Exit**: Stop on first linter failure in blocking mode (optional flag)
3. **File Batching**: Group files by type and pass batch to linter (where supported)
4. **Shallow Detection**: Ansible keyword scan limited to first 50 lines

### Expected Performance

- **Startup**: < 5 seconds (Python import + linter version checks)
- **Small repo (10 files)**: < 15 seconds
- **Medium repo (100 files)**: < 90 seconds
- **Large repo (500 files)**: < 4 minutes (may exceed 2-minute budget; document as known limitation)

---

## Security Considerations

### Docker Security

- Run as non-root user (UID 1000)
- Read-only filesystem (except `/app/lint-results`)
- No privileged mode required

### Input Validation

- Sanitize file paths (prevent directory traversal)
- Validate YAML config schema before parsing
- Timeout linters to prevent DoS via malicious files

---

## Open Questions for Future Versions

1. **Parallel Linter Execution**: Implement thread pool or async I/O?
2. **Incremental Linting**: Support delta/changed files only (Git diff integration)?
3. **Custom Rules**: Allow user-defined rule plugins?
4. **Cache Results**: Store linting results to skip unchanged files?

These are deferred to post-v1.0 based on user feedback.

---

## References

- [Click Documentation](https://click.palletsprojects.com/)
- [ansible-lint Rules](https://ansible-lint.readthedocs.io/rules/)
- [ShellCheck Wiki](https://www.shellcheck.net/wiki/)
- [markdownlint Rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md)
- [JUnit XML Schema](https://www.ibm.com/docs/en/developer-for-zos/14.1?topic=formats-junit-xml-format)
