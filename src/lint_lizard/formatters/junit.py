"""JUnit XML formatter for CI/CD integration."""

from pathlib import Path

from junitparser import Error, Failure, JUnitXml, TestCase, TestSuite

from lint_lizard.models import ExecutionResult, Severity


class JUnitFormatter:
    """Formats execution results as JUnit XML."""

    def format(self, result: ExecutionResult, target_dir: Path) -> str:
        """
        Format the execution result as JUnit XML.

        Args:
            result: Execution result to format
            target_dir: Target directory that was scanned

        Returns:
            JUnit XML string
        """
        # Create test suite
        suite = TestSuite(f"Lint Lizard - {target_dir.name}")
        suite.timestamp = None  # Could add timestamp if needed

        # Group issues by file
        all_issues = [
            issue
            for linter_result in result.linter_results
            for issue in linter_result.issues
        ]

        if all_issues:
            issues_by_file = {}
            for issue in all_issues:
                if issue.file_path not in issues_by_file:
                    issues_by_file[issue.file_path] = []
                issues_by_file[issue.file_path].append(issue)

            # Create a test case for each file with issues
            for file_path, issues in issues_by_file.items():
                test_case = TestCase(
                    name=str(file_path.relative_to(target_dir))
                    if file_path.is_relative_to(target_dir)
                    else str(file_path),
                    classname="lint",
                )

                # Add failures for each issue
                for issue in issues:
                    message = f"[{issue.severity.value}] {issue.rule_id}: {issue.message}"
                    location = f"Line {issue.line}"
                    if issue.column:
                        location += f", Column {issue.column}"

                    failure_text = f"{location}\n{message}\nLinter: {issue.linter}"

                    if issue.severity == Severity.ERROR:
                        test_case.result = [Error(message=message, text=failure_text)]
                    else:
                        # Warnings and info as failures
                        test_case.result = [Failure(message=message, text=failure_text)]

                suite.add_testcase(test_case)
        else:
            # No issues - add a passing test case
            test_case = TestCase(
                name="No linting issues found",
                classname="lint",
            )
            suite.add_testcase(test_case)

        # Set suite properties
        suite.tests = len(suite)
        suite.failures = sum(
            1 for tc in suite for r in (tc.result or []) if isinstance(r, Failure)
        )
        suite.errors = sum(
            1 for tc in suite for r in (tc.result or []) if isinstance(r, Error)
        )
        suite.time = result.execution_duration

        # Create XML document
        xml = JUnitXml()
        xml.add_testsuite(suite)

        # tostring() returns bytes, decode to string
        xml_bytes = xml.tostring()
        if isinstance(xml_bytes, bytes):
            return xml_bytes.decode('utf-8')
        return xml_bytes

    def write(self, result: ExecutionResult, target_dir: Path, output_path: Path) -> None:
        """
        Write the execution result as JUnit XML to a file.

        Args:
            result: Execution result to format
            target_dir: Target directory that was scanned
            output_path: Path to write the XML file
        """
        xml_content = self.format(result, target_dir)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(xml_content)
