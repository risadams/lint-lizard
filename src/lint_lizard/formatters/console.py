"""Console formatter for human-readable output."""

from __future__ import annotations

import sys
from pathlib import Path

from colorama import Fore, Style, init

from lint_lizard.models import ExecutionResult, Severity

# Initialize colorama for cross-platform color support
init(autoreset=True)


class ConsoleFormatter:
    """Formats execution results for console output."""

    def __init__(self, use_color: bool = True):
        """
        Initialize the console formatter.

        Args:
            use_color: Whether to use color in output (auto-detected from TTY if None)
        """
        # Auto-detect TTY if use_color is True
        if use_color:
            self.use_color = sys.stdout.isatty()
        else:
            self.use_color = False

    def format(self, result: ExecutionResult, target_dir: Path) -> str:
        """
        Format the execution result for console output.

        Args:
            result: Execution result to format
            target_dir: Target directory that was scanned

        Returns:
            Formatted string for console output
        """
        lines = []

        # Header
        lines.append(self._colorize("\n" + "=" * 60, Fore.CYAN))
        lines.append(self._colorize("Lint Lizard Results", Fore.CYAN, bold=True))
        lines.append(self._colorize("=" * 60, Fore.CYAN))
        lines.append(f"Target: {target_dir}")
        lines.append("")

        # Group issues by file
        all_issues = [issue for linter_result in result.linter_results for issue in linter_result.issues]

        if all_issues:
            issues_by_file = {}
            for issue in all_issues:
                if issue.file_path not in issues_by_file:
                    issues_by_file[issue.file_path] = []
                issues_by_file[issue.file_path].append(issue)

            # Sort files for consistent output
            for file_path in sorted(issues_by_file.keys()):
                lines.append(self._colorize(f"\n{file_path}", Fore.WHITE, bold=True))

                # Sort issues by line number
                for issue in sorted(issues_by_file[file_path], key=lambda i: i.line):
                    # Format: "  line:col  [SEVERITY] [rule-id] message (linter)"
                    location = f"  {issue.line}"
                    if issue.column:
                        location += f":{issue.column}"
                    location = location.ljust(12)

                    severity_str = self._format_severity(issue.severity)
                    rule_id = f"[{issue.rule_id}]".ljust(20)
                    message = f"{issue.message} ({self._colorize(issue.linter, Fore.CYAN)})"

                    lines.append(f"{location} {severity_str} {rule_id} {message}")
        else:
            lines.append(self._colorize("✓ No issues found!", Fore.GREEN, bold=True))

        # Summary
        lines.append(self._colorize("\n" + "=" * 60, Fore.CYAN))
        lines.append(self._colorize("Summary", Fore.CYAN, bold=True))
        lines.append(self._colorize("=" * 60, Fore.CYAN))
        lines.append(f"Files scanned: {result.total_files_scanned}")
        lines.append(f"Total issues: {result.total_issues}")

        if result.issues_by_severity:
            lines.append("")
            if result.issues_by_severity.get(Severity.ERROR, 0) > 0:
                lines.append(
                    f"  {self._colorize('Errors:', Fore.RED, bold=True)} {result.issues_by_severity[Severity.ERROR]}"
                )
            if result.issues_by_severity.get(Severity.WARNING, 0) > 0:
                lines.append(
                    f"  {self._colorize('Warnings:', Fore.YELLOW, bold=True)} {result.issues_by_severity[Severity.WARNING]}"
                )
            if result.issues_by_severity.get(Severity.INFO, 0) > 0:
                lines.append(
                    f"  {self._colorize('Info:', Fore.BLUE, bold=True)} {result.issues_by_severity[Severity.INFO]}"
                )

        lines.append(f"\nExecution time: {result.execution_duration:.2f}s")
        lines.append(self._colorize("=" * 60 + "\n", Fore.CYAN))

        return "\n".join(lines)

    def _format_severity(self, severity: Severity) -> str:
        """
        Format severity with color.

        Args:
            severity: Severity level

        Returns:
            Formatted severity string
        """
        severity_map = {
            Severity.ERROR: (Fore.RED, "ERROR  "),
            Severity.WARNING: (Fore.YELLOW, "WARNING"),
            Severity.INFO: (Fore.BLUE, "INFO   "),
        }
        color, text = severity_map[severity]
        return self._colorize(f"[{text}]", color, bold=True)

    def _colorize(self, text: str, color: str, bold: bool = False) -> str:
        """
        Apply color to text if color output is enabled.

        Args:
            text: Text to colorize
            color: Colorama color constant
            bold: Whether to make text bold

        Returns:
            Colorized text or plain text if colors disabled
        """
        if not self.use_color:
            return text

        if bold:
            return f"{Style.BRIGHT}{color}{text}{Style.RESET_ALL}"
        return f"{color}{text}{Style.RESET_ALL}"
