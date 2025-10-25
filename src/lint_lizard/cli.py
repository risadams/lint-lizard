"""Command-line interface for Lint Lizard."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import click

from lint_lizard import __version__
from lint_lizard.config import ConfigurationError, load_configuration
from lint_lizard.formatters.console import ConsoleFormatter
from lint_lizard.formatters.json_formatter import JSONFormatter
from lint_lizard.formatters.junit import JUnitFormatter
from lint_lizard.models import ExitCode
from lint_lizard.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


@click.command()
@click.version_option(
    version=__version__,
    prog_name="Lint Lizard",
    message="%(prog)s %(version)s\n\nBundled linters:\n  ansible-lint 6.22.1\n  shellcheck 0.9.0\n  markdownlint-cli 0.37.0",
)
@click.argument(
    "target_dir",
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    default=".",
)
@click.option(
    "--mode",
    type=click.Choice(["blocking", "non-blocking"], case_sensitive=False),
    default=None,
    help="Execution mode: blocking (fail on errors) or non-blocking (always succeed).",
)
@click.option(
    "--type",
    "file_type",
    type=click.Choice(["ansible", "shell", "markdown"], case_sensitive=False),
    default=None,
    help="Filter to specific file type (default: scan all types).",
)
@click.option(
    "--color/--no-color",
    default=True,
    help="Enable or disable colored output (default: auto-detect TTY).",
)
@click.option(
    "--config",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Path to configuration file (default: search for .lint-lizard.yml).",
)
@click.option(
    "--timeout",
    type=int,
    default=None,
    help="Timeout in seconds for each linter (default: 60).",
)
@click.option(
    "--strict",
    is_flag=True,
    default=None,
    help="Strict mode: fail on any issue (errors, warnings, info).",
)
@click.option(
    "--format",
    "output_formats",
    type=click.Choice(["console", "junit", "json"], case_sensitive=False),
    multiple=True,
    default=["console"],
    help="Output format(s) - can be specified multiple times (default: console).",
)
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
    default="./lint-results",
    help="Output directory for JUnit/JSON files (default: ./lint-results).",
)
def main(
    target_dir: Path,
    mode: str | None,
    file_type: str | None,
    color: bool,
    config: Path | None,
    timeout: int | None,
    strict: bool | None,
    output_formats: tuple[str, ...],
    output_dir: Path,
) -> None:
    """
    Lint Lizard - Multi-language linting tool for CI/CD pipelines.

    Scans TARGET_DIR for Ansible playbooks, shell scripts, and Markdown files,
    running appropriate linters and reporting results.

    Examples:

    \b
      # Lint current directory
      lint-lizard .

    \b
      # Lint specific directory in blocking mode
      lint-lizard /path/to/code --mode blocking

    \b
      # Lint only Ansible files
      lint-lizard . --type ansible

    \b
      # Use custom configuration file
      lint-lizard . --config /path/to/config.yml
    """
    try:
        # Load configuration
        configuration = load_configuration(config, target_dir)

        # Override configuration with CLI options
        from lint_lizard.models import ExecutionMode

        if mode:
            configuration.execution_mode = (
                ExecutionMode.BLOCKING if mode == "blocking" else ExecutionMode.NON_BLOCKING
            )

        if timeout is not None:
            configuration.timeout_seconds = timeout

        if strict is not None:
            configuration.strict_mode = strict

        if not color:
            configuration.color_output = False

        # Run orchestrator
        orchestrator = Orchestrator(configuration)
        result = orchestrator.run(target_dir, file_type)

        # Output results in requested formats
        for format_type in output_formats:
            if format_type == "console":
                formatter = ConsoleFormatter(use_color=configuration.color_output)
                output = formatter.format(result, target_dir)
                click.echo(output)
            elif format_type == "junit":
                formatter = JUnitFormatter()
                output_path = output_dir / "junit.xml"
                formatter.write(result, target_dir, output_path)
                click.echo(f"JUnit XML written to: {output_path}", err=True)
            elif format_type == "json":
                formatter = JSONFormatter()
                output_path = output_dir / "results.json"
                formatter.write(result, target_dir, output_path)
                click.echo(f"JSON written to: {output_path}", err=True)

        # Exit with appropriate code
        sys.exit(result.exit_code.value)

    except ConfigurationError as e:
        click.echo(f"Configuration error: {e}", err=True)
        sys.exit(ExitCode.CONFIG_ERROR.value)

    except Exception as e:
        click.echo(f"System error: {e}", err=True)
        logging.exception("Unexpected error occurred")
        sys.exit(ExitCode.SYSTEM_ERROR.value)


if __name__ == "__main__":
    main()
