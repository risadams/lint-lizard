"""Integration tests for Lint Lizard CLI."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.mark.integration
def test_cli_help():
    """Test that CLI help works."""
    result = subprocess.run(
        ["lint-lizard", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Lint Lizard" in result.stdout
    assert "TARGET_DIR" in result.stdout


@pytest.mark.integration
def test_cli_lint_fixtures(fixtures_dir: Path):
    """Test linting the fixtures directory."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir)],
        capture_output=True,
        text=True,
    )
    # Fixtures should be valid, so exit code should be 0
    assert result.returncode == 0
    assert "No issues found" in result.stdout or "Total issues: 0" in result.stdout


@pytest.mark.integration
def test_cli_blocking_mode(fixtures_dir: Path):
    """Test CLI with blocking mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--mode", "blocking"],
        capture_output=True,
        text=True,
    )
    # Should succeed with valid fixtures
    assert result.returncode == 0


@pytest.mark.integration
def test_cli_non_blocking_mode(fixtures_dir: Path):
    """Test CLI with non-blocking mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--mode", "non-blocking"],
        capture_output=True,
        text=True,
    )
    # Non-blocking always returns 0
    assert result.returncode == 0


@pytest.mark.integration
def test_cli_type_filter_ansible(fixtures_dir: Path):
    """Test CLI with type filter for Ansible."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "ansible"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    # Should mention ansible in output
    assert "ansible" in result.stdout.lower()


@pytest.mark.integration
def test_cli_type_filter_shell(fixtures_dir: Path):
    """Test CLI with type filter for shell."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "shell"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


@pytest.mark.integration
def test_cli_type_filter_markdown(fixtures_dir: Path):
    """Test CLI with type filter for Markdown."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "markdown"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


@pytest.mark.integration
def test_cli_no_color(fixtures_dir: Path):
    """Test CLI with color disabled."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--no-color"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    # Should not contain ANSI color codes (basic check)
    # Color codes typically start with \033[
    assert "\033[" not in result.stdout


@pytest.mark.integration
def test_cli_timeout(fixtures_dir: Path):
    """Test CLI with custom timeout."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--timeout", "30"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


@pytest.mark.integration
def test_cli_strict_mode(fixtures_dir: Path):
    """Test CLI with strict mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--strict"],
        capture_output=True,
        text=True,
    )
    # With valid fixtures, should still succeed in strict mode
    assert result.returncode == 0
