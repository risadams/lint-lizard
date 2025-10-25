"""Orchestrator for coordinating file detection and linting."""

from __future__ import annotations

import logging
import time
from collections import defaultdict
from pathlib import Path

from lint_lizard.detectors.ansible import find_ansible_files
from lint_lizard.detectors.markdown import find_markdown_files
from lint_lizard.detectors.shell import find_shell_scripts
from lint_lizard.linters.ansible_lint import AnsibleLintAdapter
from lint_lizard.linters.markdownlint import MarkdownlintAdapter
from lint_lizard.linters.shellcheck import ShellCheckAdapter
from lint_lizard.models import (
    Configuration,
    ExitCode,
    ExecutionResult,
    LinterStatus,
    Severity,
)

logger = logging.getLogger(__name__)


class Orchestrator:
    """Coordinates file detection and linting operations."""

    def __init__(self, config: Configuration):
        """
        Initialize the orchestrator.

        Args:
            config: Configuration object
        """
        self.config = config

        # Initialize linter adapters
        self.linters = {
            "ansible-lint": AnsibleLintAdapter(
                timeout=config.timeout_seconds,
                disabled_rules=config.disabled_rules.get("ansible-lint", []),
            ),
            "shellcheck": ShellCheckAdapter(
                timeout=config.timeout_seconds,
                disabled_rules=config.disabled_rules.get("shellcheck", []),
            ),
            "markdownlint": MarkdownlintAdapter(
                timeout=config.timeout_seconds,
                disabled_rules=config.disabled_rules.get("markdownlint", []),
            ),
        }

    def run(self, target_dir: Path, file_type: str | None = None) -> ExecutionResult:
        """
        Run linting on the target directory.

        Args:
            target_dir: Directory to scan for files
            file_type: Optional file type filter (ansible, shell, markdown)

        Returns:
            ExecutionResult with all linter results and aggregated metrics
        """
        start_time = time.time()

        # Discover files
        files_by_type = self._discover_files(target_dir, file_type)

        # Log discovery summary
        total_files = sum(len(files) for files in files_by_type.values())
        if total_files == 0:
            logger.warning(f"No files found to lint in {target_dir}")
            if file_type:
                logger.warning(f"  Filter: {file_type} files only")
                logger.warning(f"  Hint: Check that {target_dir} contains .yml/.yaml/.sh/.bash/.md files")
            else:
                logger.warning(f"  Hint: Ensure the directory contains supported file types:")
                logger.warning(f"    - Ansible: .yml, .yaml files with Ansible keywords")
                logger.warning(f"    - Shell: .sh, .bash files")
                logger.warning(f"    - Markdown: .md files")
        else:
            logger.info(f"Discovered {total_files} files to lint")
            for linter_name, files in files_by_type.items():
                if files:
                    logger.info(f"  {linter_name}: {len(files)} files")

        # Run linters
        linter_results = []
        for linter_name, files in files_by_type.items():
            if not files:
                continue

            # Skip if linter is not enabled
            if self.config.enabled_linters and linter_name not in self.config.enabled_linters:
                logger.info(f"Skipping {linter_name} (not enabled in configuration)")
                continue

            logger.info(f"Running {linter_name} on {len(files)} files...")
            linter = self.linters[linter_name]
            result = linter.run(files)
            linter_results.append(result)

            # Log result
            if result.status == LinterStatus.SUCCESS:
                logger.info(
                    f"  ✓ {linter_name} completed: {len(result.issues)} issues found in {result.execution_time:.2f}s"
                )
            elif result.status == LinterStatus.TIMEOUT:
                logger.warning(f"  ⏱ {linter_name} timed out after {self.config.timeout_seconds}s")
            elif result.status == LinterStatus.FAILED:
                logger.error(f"  ✗ {linter_name} failed: {result.error_message}")

        # Calculate aggregated metrics
        total_files_scanned = sum(r.files_scanned for r in linter_results)
        all_issues = [issue for result in linter_results for issue in result.issues]
        total_issues = len(all_issues)

        # Count issues by severity
        issues_by_severity = defaultdict(int)
        for issue in all_issues:
            issues_by_severity[issue.severity] += 1

        # Determine overall status
        overall_status = LinterStatus.SUCCESS
        if any(r.status == LinterStatus.FAILED for r in linter_results):
            overall_status = LinterStatus.FAILED
        elif any(r.status == LinterStatus.TIMEOUT for r in linter_results):
            overall_status = LinterStatus.TIMEOUT
        elif total_issues > 0:
            overall_status = LinterStatus.FAILED

        # Determine exit code
        exit_code = self._determine_exit_code(overall_status, issues_by_severity)

        execution_duration = time.time() - start_time

        # Log execution summary
        logger.info(f"\n{'='*60}")
        logger.info(f"Execution Summary")
        logger.info(f"{'='*60}")
        logger.info(f"Files scanned: {total_files_scanned}")
        logger.info(f"Total issues: {total_issues}")
        if issues_by_severity:
            logger.info(f"  Errors: {issues_by_severity[Severity.ERROR]}")
            logger.info(f"  Warnings: {issues_by_severity[Severity.WARNING]}")
            logger.info(f"  Info: {issues_by_severity[Severity.INFO]}")
        logger.info(f"Execution time: {execution_duration:.2f}s")
        logger.info(f"Exit code: {exit_code.value}")
        logger.info(f"{'='*60}\n")

        return ExecutionResult(
            linter_results=linter_results,
            total_files_scanned=total_files_scanned,
            total_issues=total_issues,
            issues_by_severity=dict(issues_by_severity),
            overall_status=overall_status,
            execution_duration=execution_duration,
            exit_code=exit_code,
        )

    def _discover_files(
        self, target_dir: Path, file_type: str | None = None
    ) -> dict[str, list[Path]]:
        """
        Discover files to lint in the target directory.

        Args:
            target_dir: Directory to scan
            file_type: Optional file type filter

        Returns:
            Dictionary mapping linter names to lists of files
        """
        files_by_type = {
            "ansible-lint": [],
            "shellcheck": [],
            "markdownlint": [],
        }

        # Determine which file types to scan
        scan_types = [file_type] if file_type else ["ansible", "shell", "markdown"]

        if "ansible" in scan_types:
            files_by_type["ansible-lint"] = find_ansible_files(target_dir)

        if "shell" in scan_types:
            files_by_type["shellcheck"] = find_shell_scripts(target_dir)

        if "markdown" in scan_types:
            files_by_type["markdownlint"] = find_markdown_files(target_dir)

        return files_by_type

    def _determine_exit_code(
        self, overall_status: LinterStatus, issues_by_severity: dict[Severity, int]
    ) -> ExitCode:
        """
        Determine the exit code based on results and configuration.

        Args:
            overall_status: Overall linting status
            issues_by_severity: Count of issues by severity

        Returns:
            Exit code
        """
        # System errors take precedence
        if overall_status == LinterStatus.TIMEOUT:
            return ExitCode.SYSTEM_ERROR

        # No issues = success
        if not issues_by_severity:
            return ExitCode.SUCCESS

        # In non-blocking mode, always return success
        from lint_lizard.models import ExecutionMode

        if self.config.execution_mode == ExecutionMode.NON_BLOCKING:
            return ExitCode.SUCCESS

        # In blocking mode with strict mode, any issue is a failure
        if self.config.strict_mode:
            return ExitCode.LINT_FAILURE

        # In blocking mode without strict mode, only errors cause failure
        if issues_by_severity.get(Severity.ERROR, 0) > 0:
            return ExitCode.LINT_FAILURE

        return ExitCode.SUCCESS
