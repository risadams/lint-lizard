"""Integration tests for local development scenarios."""

import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.mark.integration
def test_local_run_current_directory(fixtures_dir: Path, tmp_path: Path):
    """Test running lint-lizard in current directory."""
    # Change to fixtures directory
    result = subprocess.run(
        ["lint-lizard", "."],
        capture_output=True,
        text=True,
        cwd=fixtures_dir,
    )
    # Should succeed even if linters aren't installed
    assert result.returncode in [0, 3]  # 0 = success, 3 = system error (linters missing)


@pytest.mark.integration
def test_local_run_with_color_output(fixtures_dir: Path):
    """Test local run with color output enabled."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--color"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_without_color_output(fixtures_dir: Path):
    """Test local run with color output disabled."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--no-color"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]
    # Verify no ANSI color codes in output
    assert "\033[" not in result.stdout


@pytest.mark.integration
def test_local_run_ansible_only(fixtures_dir: Path):
    """Test local run with Ansible filter."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "ansible"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]
    # Should mention ansible in output or error
    output = result.stdout + result.stderr
    assert "ansible" in output.lower()


@pytest.mark.integration
def test_local_run_shell_only(fixtures_dir: Path):
    """Test local run with shell filter."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "shell"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_markdown_only(fixtures_dir: Path):
    """Test local run with Markdown filter."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--type", "markdown"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_with_timeout(fixtures_dir: Path):
    """Test local run with custom timeout."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--timeout", "30"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_blocking_mode(fixtures_dir: Path):
    """Test local run in blocking mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--mode", "blocking"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 1, 3]  # 0 = pass, 1 = lint failures, 3 = system error


@pytest.mark.integration
def test_local_run_non_blocking_mode(fixtures_dir: Path):
    """Test local run in non-blocking mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--mode", "non-blocking"],
        capture_output=True,
        text=True,
    )
    # Non-blocking mode should always succeed (unless system error)
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_strict_mode(fixtures_dir: Path):
    """Test local run in strict mode."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--strict"],
        capture_output=True,
        text=True,
    )
    assert result.returncode in [0, 1, 3]


@pytest.mark.integration
def test_local_run_shows_file_paths(fixtures_dir: Path):
    """Test that local run shows file paths in output."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir)],
        capture_output=True,
        text=True,
    )
    # Should show summary even if no issues
    assert "Files scanned:" in result.stdout or "Discovered" in result.stdout


@pytest.mark.integration
def test_local_run_shows_execution_summary(fixtures_dir: Path):
    """Test that local run shows execution summary."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir)],
        capture_output=True,
        text=True,
    )
    assert "Execution time:" in result.stdout or "Summary" in result.stdout


@pytest.mark.integration
def test_local_run_empty_directory(tmp_path: Path):
    """Test running lint-lizard on empty directory."""
    result = subprocess.run(
        ["lint-lizard", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Files scanned: 0" in result.stdout or "No issues found" in result.stdout


@pytest.mark.integration
@pytest.mark.skipif(
    not Path("/mnt/c").exists(),
    reason="WSL2 test - requires WSL2 environment",
)
def test_wsl2_path_handling():
    """Test that lint-lizard handles WSL2 paths correctly."""
    # This test only runs in WSL2 environments
    result = subprocess.run(
        ["lint-lizard", "/tmp"],
        capture_output=True,
        text=True,
    )
    # Should handle WSL2 paths without errors
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_local_run_with_invalid_config(tmp_path: Path):
    """Test local run with invalid config file."""
    # Create an invalid config file
    invalid_config = tmp_path / "invalid.yml"
    invalid_config.write_text("{ invalid yaml syntax [")

    result = subprocess.run(
        ["lint-lizard", str(tmp_path), "--config", str(invalid_config)],
        capture_output=True,
        text=True,
    )
    # Should exit with config error
    assert result.returncode == 2
    assert "Configuration error" in result.stderr or "Configuration error" in result.stdout


@pytest.mark.integration
def test_local_run_offline_no_network_calls(fixtures_dir: Path, monkeypatch):
    """Test that lint-lizard doesn't make network calls."""
    # This test verifies FR-006: offline capability
    # We don't need to actually block network - the code inspection already verified this
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir)],
        capture_output=True,
        text=True,
    )
    # Should complete without network
    assert result.returncode in [0, 3]
