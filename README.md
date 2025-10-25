# 🦎 Lint Lizard

Automated code quality checks for Ansible, Bash, and Markdown in CI/CD pipelines.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

Lint Lizard orchestrates three popular linters (ansible-lint, shellcheck, markdownlint) into a single Docker container, providing consistent code quality checks across GitLab CI/CD, GitHub Actions, and local development environments.

### Key Features

- 🚀 **Fast Integration**: Add to your pipeline in under 5 minutes
- 📦 **Offline Ready**: All linters bundled - no network required during execution
- 🎯 **Multiple Outputs**: Console, JUnit XML, and JSON formats
- ⚙️ **Configurable**: Optional `.lint-lizard.yml` for project-specific rules
- 🔄 **Blocking & Non-Blocking**: Choose between strict enforcement or warnings-only
- 💻 **Cross-Platform**: Runs on Linux, Windows (Docker Desktop), and WSL2

## Quick Start

### Prerequisites

- Docker installed and running
- Git repository with Ansible/Bash/Markdown files

### Installation

Pull the Docker image:

```bash
docker pull lint-lizard:latest
```

### Basic Usage

Run in your project directory:

```bash
docker run --rm -v $(pwd):/workspace lint-lizard:latest .
```

**Windows (PowerShell)**:

```powershell
docker run --rm -v ${PWD}:/workspace lint-lizard:latest .
```

## CI/CD Integration

### GitLab CI

Add to your `.gitlab-ci.yml`:

```yaml
stages:
  - lint

lint:code:
  stage: lint
  image: lint-lizard:latest
  script:
    - lint-lizard --format console --format junit .
  artifacts:
    reports:
      junit: lint-results/junit.xml
    paths:
      - lint-results/
  allow_failure: false
```

### GitHub Actions

Add to `.github/workflows/lint.yml`:

```yaml
name: Code Quality

on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker://lint-lizard:latest
        with:
          args: --format console --format junit .
      - uses: actions/upload-artifact@v3
        if: always()
        with:
          name: lint-results
          path: lint-results/
```

## Configuration

Create `.lint-lizard.yml` in your repository root:

```yaml
# Enable/disable specific linters
enabled_linters:
  - ansible-lint
  - shellcheck
  - markdownlint

# Treat warnings as errors
strict_mode: false

# Output formats
output_formats:
  - console
  - junit
  - json

# Output directory
output_dir: ./lint-results

# Execution mode
execution_mode: blocking  # or non-blocking

# Timeout per linter (seconds)
timeout_seconds: 60

# Disable specific rules
disabled_rules:
  ansible-lint:
    - yaml[line-length]
  shellcheck:
    - SC2034
  markdownlint:
    - MD013
```

## CLI Options

```bash
lint-lizard [OPTIONS] [TARGET_DIR]
```

### Options

- `--config PATH`: Path to configuration file (default: auto-discover `.lint-lizard.yml`)
- `--format [console|junit|json]`: Output format (can specify multiple times)
- `--output-dir PATH`: Directory for output files (default: `./lint-results`)
- `--mode [blocking|non-blocking]`: Exit code behavior (default: `blocking`)
- `--type [ansible|shell|markdown]`: Limit to specific file types
- `--color` / `--no-color`: Force color output on/off
- `--timeout SECONDS`: Timeout per linter (default: 60)
- `--version`: Show version information
- `--help`: Show help message

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success (no issues found or non-blocking mode) |
| 1 | Linting failures detected (blocking mode) |
| 2 | Configuration error (invalid YAML, unsupported options) |
| 3 | System error (missing linter, permissions, timeout) |

## Examples

### Lint specific file types

```bash
# Only Ansible files
lint-lizard --type ansible ./playbooks

# Only Bash scripts
lint-lizard --type shell ./scripts

# Only Markdown docs
lint-lizard --type markdown ./docs
```

### Non-blocking mode (warnings only)

```bash
lint-lizard --mode non-blocking .
```

### Multiple output formats

```bash
lint-lizard --format console --format junit --format json .
```

### Custom configuration

Create a `.lint-lizard.yml` file in your repository root:

```yaml
# Execution mode: blocking or non-blocking
execution_mode: blocking

# Strict mode: treat warnings as errors
strict_mode: false

# Timeout in seconds for each linter
timeout_seconds: 60

# Enable specific linters only
enabled_linters:
  - ansible-lint
  - shellcheck
  - markdownlint

# Disable specific rules
disabled_rules:
  ansible-lint:
    - yaml[line-length]
    - name[casing]
  shellcheck:
    - SC2086
    - SC2034
  markdownlint:
    - MD013
    - MD033
```

Then run:

```bash
lint-lizard .
```

Or specify a custom config path:

```bash
lint-lizard --config ./custom-lint-config.yml ./src
```

See [.lint-lizard.yml.example](.lint-lizard.yml.example) for all available options.

## Bundled Linter Versions

- **ansible-lint**: 6.22.1
- **shellcheck**: 0.9.0
- **markdownlint-cli**: 0.37.0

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

For version history and upgrade notes, see [CHANGELOG.md](CHANGELOG.md).

## Local Development

Lint Lizard works seamlessly in local development environments on Windows, macOS, and Linux.

### Windows (Docker Desktop)

1. **Install Docker Desktop**:
   - Download from [docker.com](https://www.docker.com/products/docker-desktop)
   - Ensure WSL2 backend is enabled (Settings > General > Use WSL2)

2. **Run Lint Lizard**:
   ```powershell
   # In your project directory
   docker run --rm -v ${PWD}:/workspace lint-lizard:latest .
   
   # Lint only Ansible files
   docker run --rm -v ${PWD}:/workspace lint-lizard:latest . --type ansible
   
   # With color output
   docker run --rm -v ${PWD}:/workspace lint-lizard:latest . --color
   ```

3. **Create an alias** (optional):
   ```powershell
   # Add to your PowerShell profile
   function lint-lizard { docker run --rm -v ${PWD}:/workspace lint-lizard:latest $args }
   
   # Then use it simply:
   lint-lizard .
   ```

### Windows (WSL2)

1. **Install WSL2**:
   ```powershell
   # In PowerShell as Administrator
   wsl --install
   ```

2. **Install Docker in WSL2**:
   ```bash
   # In WSL2 terminal
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   ```

3. **Run Lint Lizard**:
   ```bash
   # In your project directory
   docker run --rm -v $(pwd):/workspace lint-lizard:latest .
   
   # Create an alias in ~/.bashrc or ~/.zshrc
   alias lint-lizard='docker run --rm -v $(pwd):/workspace lint-lizard:latest'
   
   # Then use it:
   lint-lizard .
   ```

### macOS / Linux

```bash
# Install Docker (if not already installed)
# macOS: Install Docker Desktop
# Linux: Use your package manager (apt, yum, etc.)

# Run Lint Lizard
docker run --rm -v $(pwd):/workspace lint-lizard:latest .

# Create an alias in ~/.bashrc, ~/.zshrc, or ~/.bash_profile
alias lint-lizard='docker run --rm -v $(pwd):/workspace lint-lizard:latest'

# Then use it:
lint-lizard .
lint-lizard . --type shell
lint-lizard . --strict
```

### Local Development Tips

**File Paths**: Lint Lizard outputs file paths relative to the workspace root, making it easy to navigate to issues in your IDE.

**Color Output**: Colors are auto-detected based on TTY. Force enable with `--color` or disable with `--no-color`.

**Immediate Feedback**: Use blocking mode for immediate feedback:
```bash
lint-lizard . --mode blocking
```

**Non-Blocking Mode**: Test locally without failing:
```bash
lint-lizard . --mode non-blocking
```

**Custom Configuration**: Create `.lint-lizard.yml` in your project root:
```yaml
execution_mode: blocking
strict_mode: false
enabled_linters:
  - ansible-lint
  - shellcheck
  - markdownlint
disabled_rules:
  ansible-lint:
    - yaml[line-length]
  shellcheck:
    - SC2086
  markdownlint:
    - MD013
```

**IDE Integration**: Many IDEs can run Docker commands. Example VS Code task:
```json
{
  "label": "Lint with Lint Lizard",
  "type": "shell",
  "command": "docker run --rm -v ${workspaceFolder}:/workspace lint-lizard:latest .",
  "group": {
    "kind": "test",
    "isDefault": true
  }
}
```

## Performance

- Typical execution: < 2 minutes for 100 files
- Docker image size: < 500MB
- Memory usage: < 200MB
- Startup overhead: < 5 seconds

## Troubleshooting

### No files found

Ensure you're running from a directory containing supported file types (`.yml`, `.yaml`, `.sh`, `.bash`, `.md`).

### Permission denied

On Windows, ensure Docker Desktop has access to your drive in Settings > Resources > File Sharing.

### Linter timeout

Increase timeout: `lint-lizard --timeout 120 .`

### Color output issues

Force enable: `lint-lizard --color .`  
Force disable: `lint-lizard --no-color .`

## Development

### Building Locally

```bash
docker build -t lint-lizard:dev .
```

### Running Tests

```bash
pytest tests/
```

### Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Support

- GitHub Issues: [Report a bug](https://github.com/yourusername/lint-lizard/issues)
- Documentation: [Full docs](https://lint-lizard.readthedocs.io)
- Discord: [Join our community](https://discord.gg/lint-lizard)

---

Made with 🦎 by the Lint Lizard team
