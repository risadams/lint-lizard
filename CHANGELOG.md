# Changelog

All notable changes to Lint Lizard will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-25

### Added

#### Core Features
- Multi-language linting orchestrator supporting Ansible, Bash, and Markdown
- Docker-based packaging with bundled linters (offline capability)
- CLI with comprehensive options and auto-generated help
- Multiple execution modes: blocking and non-blocking
- Configuration system with `.lint-lizard.yml` support
- Multiple output formats: console, JUnit XML, and JSON

#### Linter Support
- ansible-lint 6.22.1 integration with parseable output format
- shellcheck 0.9.0 integration with JSON output format
- markdownlint-cli 0.37.0 integration with JSON output format

#### CLI Features
- `--version` flag showing Lint Lizard and bundled linter versions
- `--mode` for blocking/non-blocking execution
- `--type` for filtering by file type (ansible/shell/markdown)
- `--color/--no-color` with TTY auto-detection
- `--config` for custom configuration file path
- `--timeout` for linter execution timeout control
- `--strict` mode to treat warnings as errors
- `--format` supporting multiple simultaneous output formats
- `--output-dir` for artifact output directory

#### Configuration
- Optional `.lint-lizard.yml` configuration file
- Upward search from target directory to `.git` directory
- enabled_linters configuration for selective linting
- disabled_rules per-linter rule exclusions
- strict_mode configuration option
- timeout_seconds configuration
- CLI arguments override configuration file values

#### Output Formats
- Console formatter with colored output and file grouping
- JUnit XML formatter for CI/CD test report integration
- JSON formatter with structured issue data

#### Error Handling
- Comprehensive error messages for missing linters
- Helpful installation instructions for each linter
- Permission denied error handling
- Timeout handling with configurable duration
- Configuration validation with line number reporting
- "No files found" detection with helpful hints

#### CI/CD Integration
- GitLab CI example configuration with artifact publishing
- GitHub Actions example workflows
- Exit code contract: 0=success, 1=lint failures, 2=config error, 3=system error

#### Documentation
- Comprehensive README with quick start guide
- Windows, WSL2, macOS, and Linux installation instructions
- Local development setup guide
- Configuration examples and reference
- Troubleshooting section
- Example `.lint-lizard.yml` configuration file

#### Testing
- 81 integration tests across 7 test suites
- Test fixtures for valid files (sample playbook, script, markdown)
- Clean fixtures for zero false positive validation
- Comprehensive final integration test

### Bundled Dependencies

- ansible-lint 6.22.1
- shellcheck 0.9.0
- markdownlint-cli 0.37.0
- Python 3.11 (Alpine Linux base)
- Click 8.1.7+ (CLI framework)
- PyYAML 6.0.1+ (configuration parsing)
- colorama 0.4.6+ (cross-platform colors)
- junitparser 3.1.0+ (JUnit XML generation)

### Performance

- Target: < 2 minutes for 100 files
- Target: < 500MB Docker image size
- Target: < 200MB RAM usage
- Startup overhead: < 5 seconds

### Version Pinning Policy

Linter versions are pinned for reproducibility and consistent behavior across environments.

**Update Schedule**: Quarterly review (January, April, July, October)

**Update Process**:
1. Review new linter releases
2. Test against sample repositories
3. Validate no breaking changes
4. Update Dockerfile and documentation
5. Publish new Lint Lizard release

**Security Updates**: Critical security patches may be applied outside the quarterly cycle.

## Version History

### [1.0.0] - 2025-10-25
Initial release - MVP feature complete

---

## Upgrade Guide

### From Source Installation

This is the initial release. See README.md for installation instructions.

### Breaking Changes

None - initial release.

### Deprecations

None - initial release.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
