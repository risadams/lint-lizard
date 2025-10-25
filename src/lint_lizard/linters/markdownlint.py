"""Markdownlint adapter for linting Markdown files."""

from __future__ import annotations

import json
from pathlib import Path

from lint_lizard.linters.base import LinterAdapter
from lint_lizard.models import LintingIssue, Severity


class MarkdownlintAdapter(LinterAdapter):
    """Adapter for markdownlint-cli."""

    @property
    def name(self) -> str:
        """Return the linter name."""
        return "markdownlint"

    def build_command(self, files: list[Path]) -> list[str]:
        """
        Build the markdownlint command.

        Args:
            files: List of files to lint

        Returns:
            Command line arguments for markdownlint
        """
        command = ["markdownlint", "--json"]

        # Add disabled rules
        if self.disabled_rules:
            for rule in self.disabled_rules:
                command.extend(["--disable", rule])

        # Add files
        command.extend([str(f) for f in files])

        return command

    def parse_output(
        self, stdout: str, stderr: str, returncode: int
    ) -> list[LintingIssue]:
        """
        Parse markdownlint JSON output.

        Markdownlint with --json outputs an object mapping files to arrays of issues:
        {
          "file1.md": [
            {
              "lineNumber": 1,
              "ruleNames": ["MD041", "first-line-heading"],
              "ruleDescription": "First line in file should be a top level heading",
              "errorDetail": null,
              "errorContext": null,
              "errorRange": null
            }
          ]
        }

        Args:
            stdout: Standard output from markdownlint (JSON)
            stderr: Standard error from markdownlint
            returncode: Exit code from markdownlint

        Returns:
            List of linting issues
        """
        issues = []

        if not stdout.strip():
            return issues

        try:
            markdownlint_issues = json.loads(stdout)
        except json.JSONDecodeError:
            # If JSON parsing fails, return empty list
            return issues

        for file_path, file_issues in markdownlint_issues.items():
            for issue in file_issues:
                # markdownlint issues are always warnings (style/formatting)
                severity = Severity.WARNING

                # Get the first rule name (usually the MD code)
                rule_names = issue.get("ruleNames", [])
                rule_id = rule_names[0] if rule_names else "unknown"

                # Build message from description and detail
                message = issue.get("ruleDescription", "Markdown linting issue")
                if issue.get("errorDetail"):
                    message = f"{message}: {issue['errorDetail']}"

                issues.append(
                    LintingIssue(
                        file_path=Path(file_path),
                        line=issue.get("lineNumber", 1),
                        column=None,  # markdownlint doesn't always provide column
                        severity=severity,
                        rule_id=rule_id,
                        message=message,
                        linter=self.name,
                    )
                )

        return issues
