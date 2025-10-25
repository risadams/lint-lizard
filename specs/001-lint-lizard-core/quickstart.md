# Quickstart: Lint Lizard Core

**Version**: 1.0.0  
**Date**: 2025-10-25  
**Audience**: DevOps engineers, developers, platform teams

## What is Lint Lizard?

Lint Lizard provides automated code quality checks for Ansible playbooks, Bash scripts, and Markdown documentation. It orchestrates three industry-standard linters (ansible-lint, shellcheck, markdownlint) and delivers results in multiple formats (console, JUnit XML, JSON) for both local development and CI/CD pipelines.

**Key Benefits**:

- ✅ **Zero Configuration**: Sensible defaults work out-of-the-box
- ✅ **Pipeline Native**: Designed for GitLab CI/CD, or GitHub Actions integration
- ✅ **Offline Capable**: All dependencies bundled in Docker image
- ✅ **Multi-Platform**: Runs on GitLab Runner, Windows Docker Desktop, WSL2, GitHub Actions
- ✅ **Actionable Feedback**: Clear error messages with file/line numbers

---

## Prerequisites

- **Docker**: Version 20.10+ (for local runs or CI/CD)
- **Git** (optional): For repository-based workflows

**Supported Platforms**:

- GitLab Runner (Docker executor)
- GitHub Actions (Docker executor)
- Windows 10/11 with Docker Desktop
- WSL2 (Ubuntu 20.04+, Debian 11+)
- macOS with Docker Desktop

---

## Quick Start (5 Minutes)

### 1. Pull the Docker Image

```bash
docker pull lint-lizard:latest
```

### 2. Run Lint Lizard on Your Repository

```bash
# Navigate to your repository
cd /path/to/your/repo

# Run linting
docker run --rm \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest
```

**Expected Output**:

```
Linting 15 files...

playbooks/deploy.yml
  10:1  warning  Tasks should be named  name[missing]

scripts/backup.sh
  5:3   error    Quote variable to prevent splitting  SC2086

README.md
  12:1  info     No trailing spaces  MD009

Summary:
  Files scanned: 15
  Issues found:  3 (1 error, 1 warning, 1 info)
  Duration:      4.2s

Exit code: 1 (linting failures)
```

### 3. Integrate into GitLab CI/CD

Add to `.gitlab-ci.yml`:

```yaml
stages:
  - test

lint-code:
  stage: test
  image: lint-lizard:latest
  script:
    - lint-lizard --format junit --output-dir ./reports
  artifacts:
    when: always
    reports:
      junit: reports/junit.xml
  allow_failure: true  # Warning-only mode
```

Commit and push. GitLab will run Lint Lizard on every merge request!

---

## Common Usage Patterns

### Local Development

#### Lint Current Directory

```bash
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest
```

#### Lint Specific Directory

```bash
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest ./playbooks
```

#### Lint Only Ansible Files

```bash
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest --type ansible
```

#### Non-Blocking Mode (Always Exit 0)

```bash
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest --mode non-blocking
```

### CI/CD Integration

#### Generate JUnit XML for Test Reports

```yaml
lint-code:
  image: lint-lizard:latest
  script:
    - lint-lizard --format junit --output-dir ./reports
  artifacts:
    reports:
      junit: reports/junit.xml
```

#### Generate JSON for Dashboards

```yaml
lint-code:
  image: lint-lizard:latest
  script:
    - lint-lizard --format json --output-dir ./reports
  artifacts:
    paths:
      - reports/results.json
```

#### Fail Pipeline on Issues (Blocking Mode)

```yaml
lint-code:
  image: lint-lizard:latest
  script:
    - lint-lizard --mode blocking  # Default; explicit for clarity
  allow_failure: false  # Prevent merge if issues found
```

---

## Configuration (Optional)

Create `.lint-lizard.yml` at repository root:

```yaml
# Enable/disable linters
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
    - SC2034  # Unused variable

# Treat warnings as errors
strict_mode: false

# Output preferences
output_formats:
  - console
  - junit
output_dir: ./lint-results

# Execution behavior
execution_mode: blocking  # or: non-blocking
timeout_seconds: 60
```

**Note**: Configuration is entirely optional. Lint Lizard works without any config file using sensible defaults.

---

## Output Formats

### Console (Human-Readable)

Default output format with color-coded severity (auto-detected based on terminal).

```
playbooks/deploy.yml
  15:3  error    Trailing spaces found  yaml[trailing-spaces]
  28:1  warning  Tasks should be named  name[missing]
```

### JUnit XML (CI/CD Integration)

Standard JUnit XML format for GitLab Test Reports, Jenkins, etc.

```bash
docker run --rm \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest \
  --format junit --output-dir ./reports
```

**Output File**: `./reports/junit.xml`

### JSON (Programmatic Consumption)

Structured JSON for dashboards, aggregation tools, custom reporting.

```bash
docker run --rm \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest \
  --format json --output-dir ./reports
```

**Output File**: `./reports/results.json`

---

## Windows-Specific Instructions

### PowerShell

```powershell
# Lint current directory
docker run --rm -v ${PWD}:/workspace -w /workspace lint-lizard:latest

# With custom config
docker run --rm `
  -v ${PWD}:/workspace `
  -w /workspace `
  lint-lizard:latest `
  --config /workspace/.lint-lizard.yml
```

### Command Prompt

```cmd
docker run --rm -v %cd%:/workspace -w /workspace lint-lizard:latest
```

### WSL2

```bash
# From WSL terminal
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest
```

---

## Troubleshooting

### Issue: "Linter not found: ansible-lint"

**Cause**: Docker image not pulled or outdated.

**Solution**:

```bash
docker pull lint-lizard:latest
```

### Issue: "Permission denied" on Linux

**Cause**: Docker running as root creates files owned by root.

**Solution**: Use the `--user` flag to match your UID/GID:

```bash
docker run --rm \
  --user $(id -u):$(id -g) \
  -v $(pwd):/workspace \
  -w /workspace \
  lint-lizard:latest
```

### Issue: "No files to lint"

**Cause**: No supported files (Ansible/Bash/Markdown) found in target directory.

**Solution**: Verify file extensions:

- Ansible: `.yml`, `.yaml` (with Ansible keywords)
- Shell: `.sh`, `.bash`
- Markdown: `.md`

### Issue: Exit code 0 but issues found

**Cause**: Non-blocking mode enabled.

**Solution**: Use blocking mode (default):

```bash
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest --mode blocking
```

### Issue: Colors not showing in CI logs

**Cause**: TTY auto-detection disabled colors (expected behavior).

**Solution**: Colors are intentionally disabled in CI to prevent log parser issues. This is correct behavior.

---

## Performance Tips

### Speed Up Linting

1. **Limit File Types**: Use `--type` to scan only relevant files

   ```bash
   lint-lizard --type ansible ./playbooks
   ```

2. **Increase Timeout**: For large repos, allow more time per linter

   ```bash
   lint-lizard --timeout 120
   ```

3. **Disable Unused Linters**: Create `.lint-lizard.yml` with only needed linters

   ```yaml
   enabled_linters:
     - ansible-lint  # Skip shellcheck and markdownlint
   ```

### Expected Performance

| Repository Size | Files | Execution Time |
|-----------------|-------|----------------|
| Small           | 1-10  | < 10 seconds   |
| Medium          | 10-100| < 2 minutes    |
| Large           | 100-500| 2-5 minutes   |

**Note**: Performance depends on file complexity and linter rule count.

---

## Examples by Use Case

### Example 1: Pre-Commit Check (Developer)

```bash
# Quick local check before committing
docker run --rm -v $(pwd):/workspace -w /workspace lint-lizard:latest ./my-changes
```

### Example 2: CI/CD Quality Gate (DevOps Engineer)

```yaml
# .gitlab-ci.yml
lint-code:
  stage: test
  image: lint-lizard:latest
  script:
    - lint-lizard --mode blocking --format junit --output-dir ./reports
  artifacts:
    when: always
    reports:
      junit: reports/junit.xml
  allow_failure: false  # Block merge on issues
```

### Example 3: Non-Blocking Warning Job (Team Lead)

```yaml
# .gitlab-ci.yml
lint-code:
  stage: test
  image: lint-lizard:latest
  script:
    - lint-lizard --mode non-blocking --format console
  allow_failure: true  # Don't block pipeline
```

### Example 4: Custom Rules for Project Standards (Team Lead)

```yaml
# .lint-lizard.yml
enabled_linters:
  - ansible-lint
  - shellcheck

disabled_rules:
  ansible-lint:
    - yaml[line-length]  # Allow long lines
  shellcheck:
    - SC2086  # Allow unquoted variables (team decision)

strict_mode: true  # Treat warnings as errors

# .gitlab-ci.yml
lint-code:
  stage: test
  image: lint-lizard:latest
  script:
    - lint-lizard  # Automatically picks up .lint-lizard.yml
```

---

## Next Steps

1. **Customize Configuration**: Create `.lint-lizard.yml` to tailor rules to your project
2. **Integrate into CI/CD**: Add Lint Lizard job to your GitLab pipeline
3. **Monitor Metrics**: Use JSON output to track quality trends over time
4. **Educate Team**: Share quickstart with team members for local validation

---

## Getting Help

- **Exit Codes**: See [CLI Contract](./contracts/cli-contract.md#exit-codes)
- **Configuration Options**: See [spec.md](./spec.md#functional-requirements) FR-009
- **Data Model**: See [data-model.md](./data-model.md) for output schema details

---

## Version Information

**Lint Lizard**: 1.0.0  
**Bundled Linters**:

- ansible-lint: 6.22.1
- shellcheck: 0.9.0
- markdownlint-cli: 0.37.0

---

## Changelog Summary

**v1.0.0** (Initial Release - 2025-10-25)

- ✅ Ansible, Bash, Markdown linting
- ✅ Console, JUnit XML, JSON output formats
- ✅ Blocking and non-blocking modes
- ✅ GitLab CI/CD integration
- ✅ Windows/WSL2/Linux support
- ✅ Offline operation (bundled linters)
- ✅ Optional `.lint-lizard.yml` configuration
