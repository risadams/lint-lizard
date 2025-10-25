"""Lint Lizard - Automated code quality checks for Ansible, Bash, and Markdown."""

__version__ = "1.0.0"
__author__ = "Lint Lizard Contributors"

from lint_lizard.models import (
    Configuration,
    ExitCode,
    ExecutionMode,
    ExecutionResult,
    LinterResult,
    LinterStatus,
    LintingIssue,
    Severity,
)

__all__ = [
    "Configuration",
    "ExitCode",
    "ExecutionMode",
    "ExecutionResult",
    "LinterResult",
    "LinterStatus",
    "LintingIssue",
    "Severity",
]
