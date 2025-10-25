"""Ansible-lint adapter for linting Ansible playbooks and roles."""

from __future__ import annotations

import json
import re
from pathlib import Path

from lint_lizard.linters.base import LinterAdapter
from lint_lizard.models import LintingIssue, Severity


class AnsibleLintAdapter(LinterAdapter):
    """Adapter for ansible-lint."""

    @property
    def name(self) -> str:
        """Return the linter name."""
        return "ansible-lint"

    def build_command(self, files: list[Path]) -> list[str]:
        """
        Build the ansible-lint command.

        Args:
            files: List of files to lint

        Returns:
            Command line arguments for ansible-lint
        """
        command = ["ansible-lint", "--parseable-severity", "--nocolor"]

        # Add disabled rules
        for rule in self.disabled_rules:
            command.extend(["-x", rule])

        # Add files
        command.extend([str(f) for f in files])

        return command

    def parse_output(
        self, stdout: str, stderr: str, returncode: int
    ) -> list[LintingIssue]:
        """
        Parse ansible-lint output.

        ansible-lint with --parseable-severity outputs lines in format:
        /path/to/file.yml:line:column: [severity] [rule-id] message

        Args:
            stdout: Standard output from ansible-lint
            stderr: Standard error from ansible-lint
            returncode: Exit code from ansible-lint

        Returns:
            List of linting issues
        """
        issues = []

        # ansible-lint outputs to stdout in parseable format
        for line in stdout.splitlines():
            line = line.strip()
            if not line:
                continue

            # Parse format: /path/to/file.yml:10:5: [WARNING] [yaml[line-length]] Line too long
            match = re.match(
                r"^(.+?):(\d+):(\d+):\s+\[(\w+)\]\s+\[([^\]]+)\]\s+(.+)$", line
            )
            if match:
                file_path, line_num, column, severity_str, rule_id, message = (
                    match.groups()
                )

                # Map ansible-lint severity to our Severity enum
                severity_map = {
                    "ERROR": Severity.ERROR,
                    "WARNING": Severity.WARNING,
                    "INFO": Severity.INFO,
                }
                severity = severity_map.get(severity_str.upper(), Severity.WARNING)

                issues.append(
                    LintingIssue(
                        file_path=Path(file_path),
                        line=int(line_num),
                        column=int(column),
                        severity=severity,
                        rule_id=rule_id,
                        message=message,
                        linter=self.name,
                    )
                )

        return issues
