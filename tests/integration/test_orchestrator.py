"""Integration tests for the orchestrator."""

from __future__ import annotations

from pathlib import Path

import pytest

from lint_lizard.models import Configuration, ExecutionMode, ExitCode, LinterStatus
from lint_lizard.orchestrator import Orchestrator


@pytest.fixture
def default_config() -> Configuration:
    """Return a default configuration."""
    return Configuration()


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.mark.integration
def test_orchestrator_scan_fixtures(default_config: Configuration, fixtures_dir: Path):
    """Test orchestrator scanning fixtures directory."""
    orchestrator = Orchestrator(default_config)
    result = orchestrator.run(fixtures_dir)

    assert result.total_files_scanned > 0
    assert result.exit_code == ExitCode.SUCCESS
    assert result.overall_status in [LinterStatus.SUCCESS, LinterStatus.FAILED]
    assert len(result.linter_results) > 0


@pytest.mark.integration
def test_orchestrator_ansible_filter(default_config: Configuration, fixtures_dir: Path):
    """Test orchestrator with Ansible file filter."""
    orchestrator = Orchestrator(default_config)
    result = orchestrator.run(fixtures_dir, file_type="ansible")

    # Should have run ansible-lint
    linter_names = [r.linter_name for r in result.linter_results]
    assert "ansible-lint" in linter_names
    assert "shellcheck" not in linter_names
    assert "markdownlint" not in linter_names


@pytest.mark.integration
def test_orchestrator_shell_filter(default_config: Configuration, fixtures_dir: Path):
    """Test orchestrator with shell file filter."""
    orchestrator = Orchestrator(default_config)
    result = orchestrator.run(fixtures_dir, file_type="shell")

    # Should have run shellcheck
    linter_names = [r.linter_name for r in result.linter_results]
    assert "shellcheck" in linter_names
    assert "ansible-lint" not in linter_names
    assert "markdownlint" not in linter_names


@pytest.mark.integration
def test_orchestrator_markdown_filter(default_config: Configuration, fixtures_dir: Path):
    """Test orchestrator with Markdown file filter."""
    orchestrator = Orchestrator(default_config)
    result = orchestrator.run(fixtures_dir, file_type="markdown")

    # Should have run markdownlint
    linter_names = [r.linter_name for r in result.linter_results]
    assert "markdownlint" in linter_names
    assert "ansible-lint" not in linter_names
    assert "shellcheck" not in linter_names


@pytest.mark.integration
def test_orchestrator_blocking_mode(fixtures_dir: Path):
    """Test orchestrator in blocking mode."""
    config = Configuration(execution_mode=ExecutionMode.BLOCKING)
    orchestrator = Orchestrator(config)
    result = orchestrator.run(fixtures_dir)

    # With valid fixtures, should succeed
    assert result.exit_code == ExitCode.SUCCESS


@pytest.mark.integration
def test_orchestrator_non_blocking_mode(fixtures_dir: Path):
    """Test orchestrator in non-blocking mode."""
    config = Configuration(execution_mode=ExecutionMode.NON_BLOCKING)
    orchestrator = Orchestrator(config)
    result = orchestrator.run(fixtures_dir)

    # Non-blocking always returns success
    assert result.exit_code == ExitCode.SUCCESS


@pytest.mark.integration
def test_orchestrator_strict_mode(fixtures_dir: Path):
    """Test orchestrator in strict mode."""
    config = Configuration(strict_mode=True, execution_mode=ExecutionMode.BLOCKING)
    orchestrator = Orchestrator(config)
    result = orchestrator.run(fixtures_dir)

    # In strict mode, even warnings would cause failure
    # But with valid fixtures, should still succeed
    assert result.exit_code in [ExitCode.SUCCESS, ExitCode.LINT_FAILURE]


@pytest.mark.integration
def test_orchestrator_timeout(fixtures_dir: Path):
    """Test orchestrator with custom timeout."""
    config = Configuration(timeout_seconds=30)
    orchestrator = Orchestrator(config)
    result = orchestrator.run(fixtures_dir)

    # Should complete within timeout
    assert result.execution_duration < 30
    assert all(r.status != LinterStatus.TIMEOUT for r in result.linter_results)


@pytest.mark.integration
def test_orchestrator_disabled_rules(fixtures_dir: Path):
    """Test orchestrator with disabled rules."""
    config = Configuration(
        disabled_rules={
            "ansible-lint": ["yaml[line-length]"],
            "shellcheck": ["SC2086"],
            "markdownlint": ["MD041"],
        }
    )
    orchestrator = Orchestrator(config)
    result = orchestrator.run(fixtures_dir)

    # Should complete successfully
    assert result.overall_status in [LinterStatus.SUCCESS, LinterStatus.FAILED]
