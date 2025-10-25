"""Abstract base class for linter adapters."""
from __future__ import annotations

import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from lint_lizard.models import LinterResult, LinterStatus, LintingIssue


class LinterAdapter(ABC):
    """Abstract base class for all linter adapters.
    
    Provides common functionality for executing linters with timeouts,
    parsing output, and handling errors.
    """
    
    def __init__(self, timeout: int = 60, disabled_rules: Optional[list[str]] = None):
        """Initialize linter adapter.
        
        Args:
            timeout: Timeout in seconds for linter execution
            disabled_rules: List of rule IDs to disable
        """
        self.timeout = timeout
        self.disabled_rules = disabled_rules or []
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the linter name."""
        pass
    
    @abstractmethod
    def build_command(self, files: list[Path]) -> list[str]:
        """Build the command to execute the linter.
        
        Args:
            files: List of files to lint
        
        Returns:
            Command as list of strings
        """
        pass
    
    @abstractmethod
    def parse_output(self, stdout: str, stderr: str, returncode: int) -> list[LintingIssue]:
        """Parse linter output into LintingIssue objects.
        
        Args:
            stdout: Standard output from linter
            stderr: Standard error from linter
            returncode: Exit code from linter
        
        Returns:
            List of linting issues
        """
        pass
    
    def run(self, files: list[Path]) -> LinterResult:
        """Execute linter on given files.
        
        Args:
            files: List of files to lint
        
        Returns:
            LinterResult containing execution status and issues
        """
        if not files:
            return LinterResult(
                linter_name=self.name,
                status=LinterStatus.SKIPPED,
                issues=[],
                execution_time=0.0,
                files_scanned=0,
                error_message="No files to lint"
            )
        
        import time
        start_time = time.time()
        
        try:
            command = self.build_command(files)
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False  # Don't raise on non-zero exit
            )
            
            issues = self.parse_output(result.stdout, result.stderr, result.returncode)
            execution_time = time.time() - start_time
            
            status = LinterStatus.FAILED if issues else LinterStatus.SUCCESS
            
            return LinterResult(
                linter_name=self.name,
                status=status,
                issues=issues,
                execution_time=execution_time,
                files_scanned=len(files),
                error_message=None
            )
            
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            return LinterResult(
                linter_name=self.name,
                status=LinterStatus.TIMEOUT,
                issues=[],
                execution_time=execution_time,
                files_scanned=len(files),
                error_message=f"Linter timed out after {self.timeout} seconds"
            )
        
        except FileNotFoundError as e:
            execution_time = time.time() - start_time
            # Provide helpful error message
            linter_install_help = {
                "ansible-lint": "Install: pip install ansible-lint==6.22.1",
                "shellcheck": "Install: apt-get install shellcheck (Linux) or brew install shellcheck (macOS)",
                "markdownlint": "Install: npm install -g markdownlint-cli@0.37.0"
            }
            help_msg = linter_install_help.get(self.name, "")
            error_msg = f"Linter binary not found: {self.name} is not installed or not in PATH."
            if help_msg:
                error_msg += f"\n{help_msg}"
            
            return LinterResult(
                linter_name=self.name,
                status=LinterStatus.FAILED,
                issues=[],
                execution_time=execution_time,
                files_scanned=0,
                error_message=error_msg
            )
        
        except PermissionError as e:
            execution_time = time.time() - start_time
            return LinterResult(
                linter_name=self.name,
                status=LinterStatus.FAILED,
                issues=[],
                execution_time=execution_time,
                files_scanned=0,
                error_message=f"Permission denied: Cannot access files or execute linter. Check file permissions."
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            return LinterResult(
                linter_name=self.name,
                status=LinterStatus.FAILED,
                issues=[],
                execution_time=execution_time,
                files_scanned=0,
                error_message=f"Linter execution failed: {e}"
            )
