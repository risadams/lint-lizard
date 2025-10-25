"""Configuration file loading and validation for Lint Lizard."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import yaml

from lint_lizard.models import Configuration, ExecutionMode


class ConfigurationError(Exception):
    """Raised when configuration is invalid."""
    pass


def load_configuration(config_path: Optional[Path] = None, target_dir: Path = Path(".")) -> Configuration:
    """Load configuration from YAML file or use defaults.
    
    Args:
        config_path: Explicit path to configuration file (bypasses auto-discovery)
        target_dir: Directory to start upward search from (if config_path not specified)
    
    Returns:
        Configuration object with loaded or default settings
    
    Raises:
        ConfigurationError: If configuration file is invalid or malformed
    """
    if config_path:
        # Explicit config path provided
        if not config_path.exists():
            raise ConfigurationError(f"Configuration file not found: {config_path}")
        return _load_from_file(config_path)
    
    # Auto-discover configuration file
    found_config = _find_config_file(target_dir)
    if found_config:
        return _load_from_file(found_config)
    
    # No configuration file found - use defaults
    return Configuration()


def _find_config_file(start_dir: Path) -> Optional[Path]:
    """Search upward from target directory to repository root for .lint-lizard.yml.
    
    Stops at the first .lint-lizard.yml found or .git directory (repository root).
    
    Args:
        start_dir: Directory to start search from
    
    Returns:
        Path to configuration file if found, None otherwise
    """
    current = start_dir.resolve()
    
    # Traverse upward until we hit filesystem root
    while current != current.parent:
        config_file = current / ".lint-lizard.yml"
        if config_file.exists():
            return config_file
        
        # Stop at repository root (.git directory)
        if (current / ".git").exists():
            return None
        
        current = current.parent
    
    return None


def _load_from_file(config_path: Path) -> Configuration:
    """Load and validate configuration from YAML file.
    
    Args:
        config_path: Path to YAML configuration file
    
    Returns:
        Configuration object
    
    Raises:
        ConfigurationError: If file is malformed or contains invalid options
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigurationError(
            f"Malformed YAML in {config_path}: {e}\n"
            f"Check syntax at line {e.problem_mark.line + 1 if hasattr(e, 'problem_mark') else '?'}"
        ) from e
    except Exception as e:
        raise ConfigurationError(f"Failed to read {config_path}: {e}") from e
    
    if config_data is None:
        # Empty file - use defaults
        return Configuration()
    
    if not isinstance(config_data, dict):
        raise ConfigurationError(
            f"Configuration must be a YAML mapping (dict), got {type(config_data).__name__}"
        )
    
    # Extract and validate fields
    try:
        enabled_linters = set(config_data.get("enabled_linters", ["ansible-lint", "shellcheck", "markdownlint"]))
        disabled_rules = config_data.get("disabled_rules", {})
        strict_mode = config_data.get("strict_mode", False)
        output_formats = config_data.get("output_formats", ["console"])
        output_dir = Path(config_data.get("output_dir", "./lint-results"))
        
        execution_mode_str = config_data.get("execution_mode", "blocking")
        execution_mode = ExecutionMode.BLOCKING if execution_mode_str == "blocking" else ExecutionMode.NON_BLOCKING
        
        timeout_seconds = config_data.get("timeout_seconds", 60)
        color_output = config_data.get("color_output", None)
        file_patterns = config_data.get("file_patterns", {})
        
        # Detect unsupported keys
        valid_keys = {
            "enabled_linters", "disabled_rules", "strict_mode", "output_formats",
            "output_dir", "execution_mode", "timeout_seconds", "color_output", "file_patterns"
        }
        invalid_keys = set(config_data.keys()) - valid_keys
        if invalid_keys:
            raise ConfigurationError(
                f"Unsupported configuration keys: {', '.join(invalid_keys)}\n"
                f"Valid keys: {', '.join(sorted(valid_keys))}"
            )
        
        return Configuration(
            enabled_linters=enabled_linters,
            disabled_rules=disabled_rules,
            strict_mode=strict_mode,
            output_formats=output_formats,
            output_dir=output_dir,
            execution_mode=execution_mode,
            timeout_seconds=timeout_seconds,
            color_output=color_output,
            file_patterns=file_patterns,
        )
    except (TypeError, ValueError) as e:
        raise ConfigurationError(f"Invalid configuration values: {e}") from e


def validate_configuration(config: Configuration) -> None:
    """Additional runtime validation of configuration.
    
    Args:
        config: Configuration to validate
    
    Raises:
        ConfigurationError: If configuration has logical errors
    """
    # Configuration dataclass already validates constraints in __post_init__
    # This function can be extended for additional runtime checks
    pass
