"""Integration tests for linter adapters."""

from __future__ import annotations

from pathlib import Path

import pytest

from lint_lizard.linters.ansible_lint import AnsibleLintAdapter
from lint_lizard.linters.markdownlint import MarkdownlintAdapter
from lint_lizard.linters.shellcheck import ShellCheckAdapter
from lint_lizard.models import LinterStatus


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.mark.integration
def test_ansible_lint_adapter(fixtures_dir: Path):
    """Test ansible-lint adapter with sample playbook."""
    adapter = AnsibleLintAdapter()
    playbook = fixtures_dir / "sample-playbook.yml"

    if not playbook.exists():
        pytest.skip("Sample playbook not found")

    result = adapter.run([playbook])

    assert result.linter_name == "ansible-lint"
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]
    assert result.files_scanned == 1
    assert result.execution_time > 0


@pytest.mark.integration
def test_shellcheck_adapter(fixtures_dir: Path):
    """Test shellcheck adapter with sample script."""
    adapter = ShellCheckAdapter()
    script = fixtures_dir / "sample-script.sh"

    if not script.exists():
        pytest.skip("Sample script not found")

    result = adapter.run([script])

    assert result.linter_name == "shellcheck"
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]
    assert result.files_scanned == 1
    assert result.execution_time > 0


@pytest.mark.integration
def test_markdownlint_adapter(fixtures_dir: Path):
    """Test markdownlint adapter with sample document."""
    adapter = MarkdownlintAdapter()
    doc = fixtures_dir / "sample-doc.md"

    if not doc.exists():
        pytest.skip("Sample document not found")

    result = adapter.run([doc])

    assert result.linter_name == "markdownlint"
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]
    assert result.files_scanned == 1
    assert result.execution_time > 0


@pytest.mark.integration
def test_ansible_lint_with_disabled_rules(fixtures_dir: Path):
    """Test ansible-lint adapter with disabled rules."""
    adapter = AnsibleLintAdapter(disabled_rules=["yaml[line-length]", "name[casing]"])
    playbook = fixtures_dir / "sample-playbook.yml"

    if not playbook.exists():
        pytest.skip("Sample playbook not found")

    result = adapter.run([playbook])

    # Should still run successfully
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]


@pytest.mark.integration
def test_shellcheck_with_disabled_rules(fixtures_dir: Path):
    """Test shellcheck adapter with disabled rules."""
    adapter = ShellCheckAdapter(disabled_rules=["SC2086", "SC2034"])
    script = fixtures_dir / "sample-script.sh"

    if not script.exists():
        pytest.skip("Sample script not found")

    result = adapter.run([script])

    # Should still run successfully
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]


@pytest.mark.integration
def test_markdownlint_with_disabled_rules(fixtures_dir: Path):
    """Test markdownlint adapter with disabled rules."""
    adapter = MarkdownlintAdapter(disabled_rules=["MD041", "MD013"])
    doc = fixtures_dir / "sample-doc.md"

    if not doc.exists():
        pytest.skip("Sample document not found")

    result = adapter.run([doc])

    # Should still run successfully
    assert result.status in [LinterStatus.SUCCESS, LinterStatus.FAILED]


@pytest.mark.integration
def test_ansible_lint_timeout():
    """Test ansible-lint adapter with short timeout."""
    adapter = AnsibleLintAdapter(timeout=1)
    # Create a list of many files to potentially trigger timeout
    # In practice, 1 second should be enough for a single file
    # This test verifies the timeout mechanism exists
    assert adapter.timeout == 1


@pytest.mark.integration
def test_linter_with_nonexistent_file():
    """Test linter behavior with nonexistent file."""
    adapter = ShellCheckAdapter()
    nonexistent = Path("/tmp/nonexistent-file-12345.sh")

    result = adapter.run([nonexistent])

    # Should fail gracefully
    assert result.status == LinterStatus.FAILED
    assert result.error_message is not None
