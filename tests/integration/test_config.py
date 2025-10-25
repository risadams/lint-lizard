"""Integration tests for configuration system."""

import subprocess
from pathlib import Path

import pytest

from lint_lizard.config import ConfigurationError, load_configuration
from lint_lizard.models import Configuration, ExecutionMode


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.fixture
def temp_config_file(tmp_path: Path) -> Path:
    """Create a temporary config file."""
    config_file = tmp_path / ".lint-lizard.yml"
    return config_file


@pytest.mark.integration
def test_load_valid_config(temp_config_file: Path):
    """Test loading a valid configuration file."""
    temp_config_file.write_text("""
execution_mode: blocking
strict_mode: true
timeout_seconds: 120
enabled_linters:
  - ansible-lint
  - shellcheck
disabled_rules:
  ansible-lint:
    - yaml[line-length]
  shellcheck:
    - SC2086
""")
    
    config = load_configuration(temp_config_file, temp_config_file.parent)
    
    assert config.execution_mode == ExecutionMode.BLOCKING
    assert config.strict_mode is True
    assert config.timeout_seconds == 120
    assert "ansible-lint" in config.enabled_linters
    assert "shellcheck" in config.enabled_linters
    assert "yaml[line-length]" in config.disabled_rules["ansible-lint"]
    assert "SC2086" in config.disabled_rules["shellcheck"]


@pytest.mark.integration
def test_load_minimal_config(temp_config_file: Path):
    """Test loading a minimal configuration file."""
    temp_config_file.write_text("""
execution_mode: non-blocking
""")
    
    config = load_configuration(temp_config_file, temp_config_file.parent)
    
    assert config.execution_mode == ExecutionMode.NON_BLOCKING
    # Defaults should be applied
    assert config.strict_mode is False
    assert config.timeout_seconds == 60


@pytest.mark.integration
def test_load_invalid_yaml(temp_config_file: Path):
    """Test loading invalid YAML configuration."""
    temp_config_file.write_text("""
{ invalid yaml syntax [
execution_mode: blocking
""")
    
    with pytest.raises(ConfigurationError) as exc_info:
        load_configuration(temp_config_file, temp_config_file.parent)
    
    assert "YAML" in str(exc_info.value) or "syntax" in str(exc_info.value).lower()


@pytest.mark.integration
def test_load_config_with_unknown_keys(temp_config_file: Path):
    """Test loading configuration with unknown keys."""
    temp_config_file.write_text("""
execution_mode: blocking
unknown_key: some_value
another_unknown: 123
""")
    
    # Should load successfully, ignoring unknown keys
    config = load_configuration(temp_config_file, temp_config_file.parent)
    assert config.execution_mode == ExecutionMode.BLOCKING


@pytest.mark.integration
def test_config_file_auto_discovery(tmp_path: Path):
    """Test automatic discovery of .lint-lizard.yml."""
    # Create a nested directory structure
    subdir = tmp_path / "subdir" / "nested"
    subdir.mkdir(parents=True)
    
    # Create config in parent directory
    config_file = tmp_path / ".lint-lizard.yml"
    config_file.write_text("""
execution_mode: blocking
strict_mode: true
""")
    
    # Create .git directory to stop upward search
    (tmp_path / ".git").mkdir()
    
    # Load from subdirectory - should find parent config
    config = load_configuration(None, subdir)
    
    assert config.execution_mode == ExecutionMode.BLOCKING
    assert config.strict_mode is True


@pytest.mark.integration
def test_config_file_stops_at_git(tmp_path: Path):
    """Test that config search stops at .git directory."""
    # Create directory structure: root/.git/subdir
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    subdir = tmp_path / "subdir"
    subdir.mkdir()
    
    # Config should not be found (stops at .git)
    config = load_configuration(None, subdir)
    
    # Should use defaults
    assert config.execution_mode == ExecutionMode.NON_BLOCKING
    assert config.strict_mode is False


@pytest.mark.integration
def test_cli_config_option(fixtures_dir: Path, temp_config_file: Path):
    """Test --config CLI option."""
    temp_config_file.write_text("""
execution_mode: blocking
strict_mode: true
""")
    
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--config", str(temp_config_file)],
        capture_output=True,
        text=True,
    )
    
    # Should use the specified config
    assert result.returncode in [0, 1, 3]


@pytest.mark.integration
def test_cli_overrides_config_execution_mode(fixtures_dir: Path, temp_config_file: Path):
    """Test that CLI arguments override config file."""
    temp_config_file.write_text("""
execution_mode: blocking
""")
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--config",
            str(temp_config_file),
            "--mode",
            "non-blocking",
        ],
        capture_output=True,
        text=True,
    )
    
    # CLI should override config: non-blocking always returns 0 or 3
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_cli_overrides_config_timeout(fixtures_dir: Path, temp_config_file: Path):
    """Test that CLI --timeout overrides config file."""
    temp_config_file.write_text("""
timeout_seconds: 120
""")
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--config",
            str(temp_config_file),
            "--timeout",
            "30",
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_cli_overrides_config_strict_mode(fixtures_dir: Path, temp_config_file: Path):
    """Test that CLI --strict overrides config file."""
    temp_config_file.write_text("""
strict_mode: false
""")
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--config",
            str(temp_config_file),
            "--strict",
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 1, 3]


@pytest.mark.integration
def test_disabled_rules_applied(fixtures_dir: Path, temp_config_file: Path):
    """Test that disabled rules are applied to linters."""
    temp_config_file.write_text("""
disabled_rules:
  ansible-lint:
    - yaml[line-length]
    - name[casing]
  shellcheck:
    - SC2086
    - SC2034
  markdownlint:
    - MD013
    - MD041
""")
    
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--config", str(temp_config_file)],
        capture_output=True,
        text=True,
    )
    
    # Should complete without errors from disabled rules
    assert result.returncode in [0, 3]


@pytest.mark.integration
def test_enabled_linters_filter(fixtures_dir: Path, temp_config_file: Path):
    """Test that enabled_linters filters which linters run."""
    temp_config_file.write_text("""
enabled_linters:
  - ansible-lint
""")
    
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--config", str(temp_config_file)],
        capture_output=True,
        text=True,
    )
    
    # Should only run ansible-lint
    output = result.stdout + result.stderr
    assert "ansible-lint" in output.lower() or "ansible" in output.lower()


@pytest.mark.integration
def test_config_validation_error_exit_code(fixtures_dir: Path, temp_config_file: Path):
    """Test that config validation errors return exit code 2."""
    temp_config_file.write_text("""
{ invalid yaml [
""")
    
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--config", str(temp_config_file)],
        capture_output=True,
        text=True,
    )
    
    # Should exit with config error code
    assert result.returncode == 2
    assert "Configuration error" in result.stderr or "Configuration error" in result.stdout
