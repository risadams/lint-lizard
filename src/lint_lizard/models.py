"""Core data models for Lint Lizard."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class Severity(Enum):
    """Severity levels for linting issues."""
    
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ExecutionMode(Enum):
    """Execution modes determining exit code behavior."""
    
    BLOCKING = "blocking"
    NON_BLOCKING = "non-blocking"


class ExitCode(Enum):
    """Exit codes for the CLI."""
    
    SUCCESS = 0
    LINT_FAILURE = 1
    CONFIG_ERROR = 2
    SYSTEM_ERROR = 3


class LinterStatus(Enum):
    """Status of a linter execution."""
    
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    SKIPPED = "skipped"


@dataclass(frozen=True)
class LintingIssue:
    """Represents a single linting issue detected by a linter.
    
    Attributes:
        file_path: Absolute or relative path to the file containing the issue
        line: Line number where issue occurs (1-indexed)
        column: Column number where issue occurs (1-indexed); None if not available
        severity: Severity level (ERROR, WARNING, INFO)
        rule_id: Linter-specific rule identifier
        message: Human-readable description of the issue
        linter: Source linter name (ansible-lint, shellcheck, markdownlint)
    """
    
    file_path: Path
    line: int
    severity: Severity
    rule_id: str
    message: str
    linter: str
    column: Optional[int] = None
    
    def __post_init__(self) -> None:
        """Validate field constraints."""
        if self.line < 1:
            raise ValueError(f"line must be >= 1, got {self.line}")
        if self.column is not None and self.column < 1:
            raise ValueError(f"column must be >= 1, got {self.column}")
        if not self.rule_id:
            raise ValueError("rule_id cannot be empty")
        if not self.message:
            raise ValueError("message cannot be empty")


@dataclass(frozen=True)
class Configuration:
    """User-specified configuration settings.
    
    Attributes:
        enabled_linters: Set of linters to run
        disabled_rules: Rules to exclude per linter
        strict_mode: Treat all warnings as errors
        output_formats: Output formats to generate
        output_dir: Directory for JUnit/JSON files
        execution_mode: Blocking or non-blocking
        timeout_seconds: Per-linter timeout
        color_output: Force color on/off; None = auto-detect
        file_patterns: File inclusion/exclusion patterns per type
    """
    
    enabled_linters: set[str] = field(
        default_factory=lambda: {"ansible-lint", "shellcheck", "markdownlint"}
    )
    disabled_rules: dict[str, list[str]] = field(default_factory=dict)
    strict_mode: bool = False
    output_formats: list[str] = field(default_factory=lambda: ["console"])
    output_dir: Path = field(default_factory=lambda: Path("./lint-results"))
    execution_mode: ExecutionMode = ExecutionMode.BLOCKING
    timeout_seconds: int = 60
    color_output: Optional[bool] = None
    file_patterns: dict[str, list[str]] = field(default_factory=dict)
    
    def __post_init__(self) -> None:
        """Validate configuration constraints."""
        valid_linters = {"ansible-lint", "shellcheck", "markdownlint"}
        if not self.enabled_linters.issubset(valid_linters):
            invalid = self.enabled_linters - valid_linters
            raise ValueError(f"Invalid linters: {invalid}")
        
        valid_formats = {"console", "junit", "json"}
        invalid_formats = set(self.output_formats) - valid_formats
        if invalid_formats:
            raise ValueError(f"Invalid output formats: {invalid_formats}")
        
        if self.timeout_seconds < 1:
            raise ValueError(f"timeout_seconds must be >= 1, got {self.timeout_seconds}")
        
        # Validate disabled_rules keys match enabled_linters
        invalid_keys = set(self.disabled_rules.keys()) - self.enabled_linters
        if invalid_keys:
            raise ValueError(f"disabled_rules keys must match enabled_linters: {invalid_keys}")


@dataclass(frozen=True)
class LinterResult:
    """Result from a single linter execution.
    
    Attributes:
        linter_name: Name of the linter (ansible-lint, shellcheck, markdownlint)
        status: Execution status (SUCCESS, FAILED, TIMEOUT, SKIPPED)
        issues: List of issues found
        execution_time: Time taken to execute (seconds)
        files_scanned: Number of files scanned
        error_message: Error message if status is FAILED or TIMEOUT
    """
    
    linter_name: str
    status: LinterStatus
    issues: list[LintingIssue]
    execution_time: float
    files_scanned: int
    error_message: Optional[str] = None


@dataclass(frozen=True)
class ExecutionResult:
    """Aggregated outcome of a linting run.
    
    Attributes:
        linter_results: Results from each linter
        total_files_scanned: Total files scanned across all linters
        total_issues: Total issues found
        issues_by_severity: Issues grouped by severity
        overall_status: Overall pass/fail status
        execution_duration: Total execution time (seconds)
        exit_code: Exit code to return
    """
    
    linter_results: list[LinterResult]
    total_files_scanned: int
    total_issues: int
    issues_by_severity: dict[Severity, int]
    overall_status: str  # "passed" or "failed"
    execution_duration: float
    exit_code: ExitCode
