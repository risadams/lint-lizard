# Data Model: Lint Lizard Core

**Feature**: 001-lint-lizard-core  
**Date**: 2025-10-25  
**Status**: Complete

## Overview

Lint Lizard is a stateless CLI tool with no persistent storage. The data model defines in-memory structures for configuration, execution state, and results. All entities are immutable dataclasses for thread safety during parallel linter execution.

---

## Core Entities

### 1. LintingIssue

Represents a single problem detected by a linter.

**Attributes**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file_path` | `Path` | Yes | Absolute or relative path to the file containing the issue |
| `line` | `int` | Yes | Line number where issue occurs (1-indexed) |
| `column` | `int` | No | Column number where issue occurs (1-indexed); None if linter doesn't provide it |
| `severity` | `Severity` | Yes | Enum: ERROR, WARNING, INFO |
| `rule_id` | `str` | Yes | Linter-specific rule identifier (e.g., "yaml[trailing-spaces]") |
| `message` | `str` | Yes | Human-readable description of the issue |
| `linter` | `str` | Yes | Source linter name: "ansible-lint", "shellcheck", or "markdownlint" |

**Validation Rules**:

- `line` must be >= 1
- `column` must be >= 1 if provided
- `severity` must be valid enum value
- `rule_id` and `message` cannot be empty strings

**Relationships**:

- Many LintingIssues belong to one ExecutionResult
- LintingIssues are grouped by `file_path` for reporting

**State Transitions**: None (immutable after creation)

**Example**:

```python
@dataclass(frozen=True)
class LintingIssue:
    file_path: Path
    line: int
    column: Optional[int]
    severity: Severity
    rule_id: str
    message: str
    linter: str
    
    def __post_init__(self):
        if self.line < 1:
            raise ValueError("line must be >= 1")
        if self.column is not None and self.column < 1:
            raise ValueError("column must be >= 1")
```

---

### 2. Configuration

Represents user-specified settings loaded from `.lint-lizard.yml` or CLI arguments.

**Attributes**:

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `enabled_linters` | `set[str]` | No | `{"ansible-lint", "shellcheck", "markdownlint"}` | Which linters to run |
| `disabled_rules` | `dict[str, list[str]]` | No | `{}` | Rules to exclude per linter |
| `strict_mode` | `bool` | No | `False` | Treat all warnings as errors |
| `output_formats` | `list[str]` | No | `["console"]` | Output formats: "console", "junit", "json" |
| `output_dir` | `Path` | No | `Path("./lint-results")` | Directory for JUnit/JSON files |
| `execution_mode` | `ExecutionMode` | No | `ExecutionMode.BLOCKING` | Enum: BLOCKING, NON_BLOCKING |
| `timeout_seconds` | `int` | No | `60` | Per-linter timeout |
| `color_output` | `Optional[bool]` | No | `None` | Force color on/off; None = auto-detect |
| `file_patterns` | `dict[str, list[str]]` | No | `{}` | File inclusion/exclusion patterns per type |

**Validation Rules**:

- `enabled_linters` must be subset of `{"ansible-lint", "shellcheck", "markdownlint"}`
- `output_formats` must be subset of `{"console", "junit", "json"}`
- `timeout_seconds` must be >= 1
- `disabled_rules` keys must match `enabled_linters`

**Relationships**:

- One Configuration per execution
- Configuration is read-only after loading (frozen dataclass)

**State Transitions**: None (loaded once at startup)

**Example YAML**:

```yaml
# .lint-lizard.yml
enabled_linters:
  - ansible-lint
  - shellcheck
  # markdownlint disabled

disabled_rules:
  ansible-lint:
    - yaml[line-length]
    - name[casing]
  shellcheck:
    - SC2034  # Unused variable

strict_mode: true
output_formats:
  - console
  - junit
output_dir: ./reports
execution_mode: blocking
timeout_seconds: 120
```

---

### 3. ExecutionResult

Aggregated outcome of a complete linting run.

**Attributes**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `start_time` | `datetime` | Yes | Execution start timestamp (UTC) |
| `end_time` | `datetime` | Yes | Execution end timestamp (UTC) |
| `files_scanned` | `int` | Yes | Total number of files processed |
| `issues` | `list[LintingIssue]` | Yes | All issues found (empty list if none) |
| `linter_results` | `dict[str, LinterResult]` | Yes | Per-linter execution details |
| `exit_code` | `ExitCode` | Yes | Enum: SUCCESS, LINT_FAILURES, CONFIG_ERROR, SYSTEM_ERROR |

**Derived Properties**:

- `duration: timedelta` → `end_time - start_time`
- `issues_by_severity: dict[Severity, int]` → Count issues grouped by severity
- `issues_by_linter: dict[str, int]` → Count issues grouped by linter
- `has_errors: bool` → True if any issue has severity ERROR

**Validation Rules**:

- `end_time` must be >= `start_time`
- `files_scanned` must be >= 0
- `issues` must not contain duplicates (same file/line/rule combination)

**Relationships**:

- One ExecutionResult per CLI invocation
- Contains many LintingIssues
- Contains many LinterResults

**State Transitions**: 

1. **Initialized** → Create with start_time, empty issues
2. **Running** → Accumulate issues as linters complete
3. **Completed** → Set end_time and exit_code

---

### 4. LinterResult

Execution details for a single linter.

**Attributes**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `linter_name` | `str` | Yes | "ansible-lint", "shellcheck", or "markdownlint" |
| `version` | `str` | Yes | Linter version string (e.g., "6.22.1") |
| `files_processed` | `int` | Yes | Number of files scanned by this linter |
| `issues_found` | `int` | Yes | Number of issues detected |
| `execution_time` | `timedelta` | Yes | Time spent running this linter |
| `status` | `LinterStatus` | Yes | Enum: SUCCESS, FAILED, TIMEOUT, SKIPPED |
| `error_message` | `Optional[str]` | No | Error details if status != SUCCESS |

**Validation Rules**:

- `files_processed` must be >= 0
- `issues_found` must be >= 0
- `execution_time` must be > 0 if status == SUCCESS
- `error_message` must be non-empty if status != SUCCESS

**Relationships**:

- Many LinterResults belong to one ExecutionResult
- One LinterResult per enabled linter

**State Transitions**:

1. **Pending** → Linter queued for execution
2. **Running** → Subprocess spawned
3. **Completed** → Process exited; status set based on exit code/timeout

---

## Supporting Enums

### Severity

```python
class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
```

### ExecutionMode

```python
class ExecutionMode(Enum):
    BLOCKING = "blocking"       # Exit code 1 on any issues
    NON_BLOCKING = "non-blocking"  # Exit code 0 regardless of issues
```

### ExitCode

```python
class ExitCode(Enum):
    SUCCESS = 0           # No issues or non-blocking mode
    LINT_FAILURES = 1     # Issues found in blocking mode
    CONFIG_ERROR = 2      # Invalid config file or CLI args
    SYSTEM_ERROR = 3      # Missing linter, timeout, permission denied
```

### LinterStatus

```python
class LinterStatus(Enum):
    SUCCESS = "success"   # Completed without errors
    FAILED = "failed"     # Linter crashed or returned unexpected exit code
    TIMEOUT = "timeout"   # Process killed after timeout
    SKIPPED = "skipped"   # Linter disabled in config
```

---

## File Type Detection

### FileType

```python
class FileType(Enum):
    ANSIBLE = "ansible"
    SHELL = "shell"
    MARKDOWN = "markdown"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class DetectedFile:
    path: Path
    file_type: FileType
    
    @classmethod
    def detect(cls, path: Path) -> 'DetectedFile':
        """Detect file type based on extension and content."""
        suffix = path.suffix.lower()
        
        if suffix == '.md':
            return cls(path, FileType.MARKDOWN)
        elif suffix in ('.sh', '.bash'):
            return cls(path, FileType.SHELL)
        elif suffix in ('.yml', '.yaml'):
            # Content-based detection for Ansible
            if is_ansible_file(path):
                return cls(path, FileType.ANSIBLE)
            else:
                return cls(path, FileType.UNKNOWN)
        else:
            return cls(path, FileType.UNKNOWN)
```

---

## Linter Adapter Interface

### Abstract Base Class

```python
from abc import ABC, abstractmethod

class LinterAdapter(ABC):
    """Abstract interface for linter implementations."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Linter name (ansible-lint, shellcheck, markdownlint)."""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """Linter version string."""
        pass
    
    @property
    @abstractmethod
    def supported_file_types(self) -> set[FileType]:
        """File types this linter can process."""
        pass
    
    @abstractmethod
    def lint(
        self,
        files: list[Path],
        config: Configuration,
    ) -> list[LintingIssue]:
        """
        Run linter on specified files.
        
        Args:
            files: List of file paths to lint
            config: Global configuration
            
        Returns:
            List of issues found
            
        Raises:
            LinterError: If linter execution fails
            TimeoutError: If linter exceeds timeout
        """
        pass
```

### Concrete Implementations

Each linter (ansible-lint, shellcheck, markdownlint) extends `LinterAdapter` and implements:

- Command construction with disabled rules
- Subprocess execution with timeout
- Output parsing to `LintingIssue` objects
- Error handling and status mapping

---

## Data Flow

```
1. CLI Entry
   ↓
2. Configuration Loading (.lint-lizard.yml + CLI args)
   ↓
3. File Discovery & Detection
   ↓ (list of DetectedFile)
4. Linter Orchestration
   ├→ AnsibleLintAdapter.lint()
   ├→ ShellCheckAdapter.lint()
   └→ MarkdownLintAdapter.lint()
   ↓ (list of LintingIssue)
5. Result Aggregation (ExecutionResult)
   ↓
6. Output Formatting
   ├→ ConsoleFormatter
   ├→ JUnitFormatter
   └→ JSONFormatter
   ↓
7. Exit with ExitCode
```

---

## Validation & Constraints

### Configuration Validation

Performed at load time (fail fast):

```python
def validate_config(config: Configuration) -> None:
    """Validate configuration values."""
    # Check linter names
    valid_linters = {"ansible-lint", "shellcheck", "markdownlint"}
    invalid = config.enabled_linters - valid_linters
    if invalid:
        raise ConfigError(f"Unknown linters: {invalid}")
    
    # Check output formats
    valid_formats = {"console", "junit", "json"}
    invalid = set(config.output_formats) - valid_formats
    if invalid:
        raise ConfigError(f"Unknown output formats: {invalid}")
    
    # Check disabled rules match enabled linters
    for linter in config.disabled_rules:
        if linter not in config.enabled_linters:
            raise ConfigError(
                f"Cannot disable rules for '{linter}': linter not enabled"
            )
```

### Issue Deduplication

Prevent duplicate issues (same file/line/rule):

```python
def deduplicate_issues(issues: list[LintingIssue]) -> list[LintingIssue]:
    """Remove duplicate issues based on file/line/rule_id."""
    seen = set()
    unique = []
    
    for issue in issues:
        key = (issue.file_path, issue.line, issue.rule_id)
        if key not in seen:
            seen.add(key)
            unique.append(issue)
    
    return unique
```

---

## Schema Versioning

### JSON Output Schema Version

Include schema version in JSON output for forward compatibility:

```json
{
  "schema_version": "1.0.0",
  "lint_lizard_version": "1.0.0",
  "timestamp": "2025-10-25T16:49:00Z",
  "summary": { ... },
  "issues": [ ... ]
}
```

Future versions may add fields without breaking parsers that ignore unknown fields (lenient parsing).

---

## Performance Considerations

### Lazy Loading

- Configuration: Load once at startup
- File detection: Stream directory traversal (don't load all paths into memory)
- Linter execution: Parallel execution via thread pool

### Memory Constraints

- Maximum 200MB RAM budget (constitutional constraint)
- Stream linter output line-by-line (don't buffer full output)
- Clear issue lists after each formatter completes

---

## Error Scenarios

| Scenario | Behavior | Exit Code |
|----------|----------|-----------|
| Invalid YAML syntax in config | ConfigError raised; print error with line number | 2 |
| Missing linter binary | SystemError raised; print installation instructions | 3 |
| Linter timeout | LinterStatus.TIMEOUT; include in ExecutionResult | 3 |
| Permission denied on file | Skip file; log warning; continue | 0 or 1 |
| No files match filter | ExecutionResult with 0 files_scanned | 0 |
| Linter crash (unexpected exit code) | LinterStatus.FAILED; include stderr in error_message | 3 |

---

## Testing Approach

### Unit Tests

- Dataclass validation (invalid values raise exceptions)
- Enum edge cases (invalid string conversions)
- Configuration loading from YAML
- Issue deduplication logic

### Integration Tests

- Full data flow: config → detection → linting → formatting
- Mock linter subprocesses to simulate various outputs
- Verify ExecutionResult aggregates correctly

### Test Fixtures

Minimal example of each entity:

```python
# test_models.py

def test_linting_issue_validation():
    # Valid issue
    issue = LintingIssue(
        file_path=Path("test.yml"),
        line=10,
        column=5,
        severity=Severity.ERROR,
        rule_id="yaml[syntax]",
        message="Invalid YAML",
        linter="ansible-lint",
    )
    assert issue.line == 10
    
    # Invalid issue (line < 1)
    with pytest.raises(ValueError):
        LintingIssue(
            file_path=Path("test.yml"),
            line=0,  # Invalid
            column=None,
            severity=Severity.ERROR,
            rule_id="test",
            message="Test",
            linter="test",
        )
```

---

## Future Enhancements

Potential model extensions for post-v1.0:

1. **Fix Suggestions**: Add `suggested_fix: Optional[str]` to LintingIssue
2. **Issue Fingerprints**: Add unique hash for tracking issues across runs
3. **Historical Results**: Persist ExecutionResult to SQLite for trend analysis
4. **Rule Metadata**: Expand to include rule severity overrides, documentation URLs
5. **Custom Rules**: Add `CustomRule` entity for user-defined patterns

These are deferred pending user feedback on v1.0.
