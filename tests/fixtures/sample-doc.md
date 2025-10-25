# Sample Markdown Documentation

This is a valid Markdown document for testing Lint Lizard.

## Introduction

Lint Lizard is an automated code quality tool for DevOps teams.

## Features

- **Ansible Linting**: Validates Ansible playbooks and roles
- **Bash Script Linting**: Checks shell scripts for common issues
- **Markdown Linting**: Ensures documentation follows best practices

## Installation

```bash
docker pull lint-lizard:latest
```

## Usage

Basic usage:

```bash
lint-lizard .
```

With custom configuration:

```bash
lint-lizard --config .lint-lizard.yml --format junit .
```

## Configuration

Create a `.lint-lizard.yml` file:

```yaml
enabled_linters:
  - ansible-lint
  - shellcheck
  - markdownlint

strict_mode: false

output_formats:
  - console
  - junit
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0    | Success |
| 1    | Linting failures |
| 2    | Configuration error |
| 3    | System error |

## Examples

### GitLab CI Integration

```yaml
lint:
  image: lint-lizard:latest
  script:
    - lint-lizard .
```

### Local Development

```bash
docker run --rm -v $(pwd):/workspace lint-lizard:latest .
```

## Support

For issues and questions, please visit our GitHub repository.
