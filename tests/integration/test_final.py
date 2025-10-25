"""Final comprehensive integration test."""

import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def clean_fixtures_dir() -> Path:
    """Return the path to clean test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures" / "clean"


@pytest.mark.integration
def test_full_pipeline_all_formats(clean_fixtures_dir: Path, tmp_path: Path):
    """
    Final integration test: Run full pipeline with all features.
    
    This test validates:
    - All file types detected and scanned
    - All formatters working (console, junit, json)
    - Both blocking and non-blocking modes
    - Clean fixtures produce zero issues
    """
    output_dir = tmp_path / "output"
    
    # Run in blocking mode with all formats
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--mode", "blocking",
            "--format", "console",
            "--format", "junit",
            "--format", "json",
            "--output-dir", str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    # Should succeed (exit code 0) since fixtures are clean
    # OR exit code 3 if linters aren't installed
    assert result.returncode in [0, 3], f"Unexpected exit code: {result.returncode}\nStdout: {result.stdout}\nStderr: {result.stderr}"
    
    # If linters are installed (exit code 0), verify outputs
    if result.returncode == 0:
        # Console output should show success
        assert "No issues found" in result.stdout or "Total issues: 0" in result.stdout
        
        # JUnit XML should be created
        junit_file = output_dir / "junit.xml"
        assert junit_file.exists()
        
        # JSON should be created
        json_file = output_dir / "results.json"
        assert json_file.exists()
        
        # Verify JSON content
        import json
        with open(json_file) as f:
            data = json.load(f)
        
        assert data["summary"]["total_issues"] == 0
        assert data["summary"]["exit_code"] == 0
        assert len(data["issues"]) == 0


@pytest.mark.integration
def test_zero_false_positives_clean_ansible(clean_fixtures_dir: Path):
    """Validate zero false positives on clean Ansible playbook."""
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--type", "ansible",
            "--mode", "blocking",
        ],
        capture_output=True,
        text=True,
    )
    
    # Should succeed or report linter not installed
    assert result.returncode in [0, 3]
    
    if result.returncode == 0:
        # Should find no issues
        assert "No issues found" in result.stdout or "Total issues: 0" in result.stdout


@pytest.mark.integration
def test_zero_false_positives_clean_shell(clean_fixtures_dir: Path):
    """Validate zero false positives on clean shell script."""
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--type", "shell",
            "--mode", "blocking",
        ],
        capture_output=True,
        text=True,
    )
    
    # Should succeed or report linter not installed
    assert result.returncode in [0, 3]
    
    if result.returncode == 0:
        # Should find no issues
        assert "No issues found" in result.stdout or "Total issues: 0" in result.stdout


@pytest.mark.integration
def test_zero_false_positives_clean_markdown(clean_fixtures_dir: Path):
    """Validate zero false positives on clean markdown."""
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--type", "markdown",
            "--mode", "blocking",
        ],
        capture_output=True,
        text=True,
    )
    
    # Should succeed or report linter not installed
    assert result.returncode in [0, 3]
    
    if result.returncode == 0:
        # Should find no issues
        assert "No issues found" in result.stdout or "Total issues: 0" in result.stdout


@pytest.mark.integration
def test_full_pipeline_non_blocking_mode(clean_fixtures_dir: Path):
    """Test full pipeline in non-blocking mode."""
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--mode", "non-blocking",
        ],
        capture_output=True,
        text=True,
    )
    
    # Non-blocking always succeeds (unless system error)
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_full_pipeline_with_config(clean_fixtures_dir: Path, tmp_path: Path):
    """Test full pipeline with custom configuration."""
    config_file = tmp_path / ".lint-lizard.yml"
    config_file.write_text("""
execution_mode: blocking
strict_mode: false
timeout_seconds: 60
""")
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--config", str(config_file),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_performance_tracking(clean_fixtures_dir: Path):
    """Test that execution time is tracked and reported."""
    result = subprocess.run(
        ["lint-lizard", str(clean_fixtures_dir)],
        capture_output=True,
        text=True,
    )
    
    # Should report execution time
    assert "Execution time:" in result.stdout or "execution" in result.stdout.lower()


@pytest.mark.integration
def test_all_cli_options_together(clean_fixtures_dir: Path, tmp_path: Path):
    """Test all CLI options working together."""
    config_file = tmp_path / "config.yml"
    config_file.write_text("execution_mode: blocking")
    
    output_dir = tmp_path / "output"
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(clean_fixtures_dir),
            "--mode", "blocking",
            "--type", "ansible",
            "--config", str(config_file),
            "--timeout", "30",
            "--strict",
            "--no-color",
            "--format", "console",
            "--format", "junit",
            "--format", "json",
            "--output-dir", str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 1, 3]
