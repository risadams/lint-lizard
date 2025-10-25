"""ShellCheck adapter for linting shell scripts."""

from __future__ import annotations

import json
from pathlib import Path

from lint_lizard.linters.base import LinterAdapter
from lint_lizard.models import LintingIssue, Severity


class ShellCheckAdapter(LinterAdapter):
    """Adapter for ShellCheck."""

    @property
    def name(self) -> str:
        """Return the linter name."""
        return "shellcheck"

    def build_command(self, files: list[Path]) -> list[str]:
        """
        Build the shellcheck command.

        Args:
            files: List of files to lint

        Returns:
            Command line arguments for shellcheck
        """
        command = ["shellcheck", "--format=json"]

        # Add disabled rules
        if self.disabled_rules:
            command.append(f"--exclude={','.join(self.disabled_rules)}")

        # Add files
        command.extend([str(f) for f in files])

        return command

    def parse_output(
        self, stdout: str, stderr: str, returncode: int
    ) -> list[LintingIssue]:
        """
        Parse shellcheck JSON output.

        ShellCheck with --format=json outputs an array of issue objects:
        [
          {
            "file": "script.sh",
            "line": 10,
            "column": 5,
            "level": "warning",
            "code": 2086,
            "message": "Double quote to prevent globbing..."
          }
        ]

        Args:
            stdout: Standard output from shellcheck (JSON)
            stderr: Standard error from shellcheck
            returncode: Exit code from shellcheck

        Returns:
            List of linting issues
        """
        issues = []

        if not stdout.strip():
            return issues

        try:
            shellcheck_issues = json.loads(stdout)
        except json.JSONDecodeError:
            # If JSON parsing fails, return empty list
            # The base class will handle this as a successful run with no issues
            return issues

        for issue in shellcheck_issues:
            # Map shellcheck level to our Severity enum
            level = issue.get("level", "warning").lower()
            severity_map = {
                "error": Severity.ERROR,
                "warning": Severity.WARNING,
                "info": Severity.INFO,
                "style": Severity.INFO,
            }
            severity = severity_map.get(level, Severity.WARNING)

            issues.append(
                LintingIssue(
                    file_path=Path(issue["file"]),
                    line=issue["line"],
                    column=issue["column"],
                    severity=severity,
                    rule_id=f"SC{issue['code']}",
                    message=issue["message"],
                    linter=self.name,
                )
            )

        return issues
