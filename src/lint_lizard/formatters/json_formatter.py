"""JSON formatter for programmatic consumption."""

import json
from pathlib import Path

from lint_lizard.models import ExecutionResult


class JSONFormatter:
    """Formats execution results as JSON."""

    def format(self, result: ExecutionResult, target_dir: Path) -> str:
        """
        Format the execution result as JSON.

        Args:
            result: Execution result to format
            target_dir: Target directory that was scanned

        Returns:
            JSON string
        """
        # Collect all issues
        all_issues = [
            issue
            for linter_result in result.linter_results
            for issue in linter_result.issues
        ]

        # Build JSON structure
        output = {
            "summary": {
                "target_directory": str(target_dir),
                "total_files_scanned": result.total_files_scanned,
                "total_issues": result.total_issues,
                "execution_duration": result.execution_duration,
                "exit_code": result.exit_code.value,
                "overall_status": result.overall_status.value,
            },
            "issues_by_severity": {
                "errors": result.issues_by_severity.get("ERROR", 0),
                "warnings": result.issues_by_severity.get("WARNING", 0),
                "info": result.issues_by_severity.get("INFO", 0),
            },
            "linters": [
                {
                    "name": linter_result.linter_name,
                    "status": linter_result.status.value,
                    "files_scanned": linter_result.files_scanned,
                    "issues_found": len(linter_result.issues),
                    "execution_time": linter_result.execution_time,
                    "error_message": linter_result.error_message,
                }
                for linter_result in result.linter_results
            ],
            "issues": [
                {
                    "file": str(issue.file_path),
                    "line": issue.line,
                    "column": issue.column,
                    "severity": issue.severity.value,
                    "rule_id": issue.rule_id,
                    "message": issue.message,
                    "linter": issue.linter,
                }
                for issue in all_issues
            ],
        }

        return json.dumps(output, indent=2)

    def write(self, result: ExecutionResult, target_dir: Path, output_path: Path) -> None:
        """
        Write the execution result as JSON to a file.

        Args:
            result: Execution result to format
            target_dir: Target directory that was scanned
            output_path: Path to write the JSON file
        """
        json_content = self.format(result, target_dir)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json_content)
