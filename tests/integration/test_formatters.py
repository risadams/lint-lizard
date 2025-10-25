"""Integration tests for output formatters."""

import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the path to test fixtures directory."""
    return Path(__file__).parent.parent / "fixtures"


@pytest.mark.integration
def test_console_format_output(fixtures_dir: Path):
    """Test console format output (default)."""
    result = subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--format", "console"],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]
    # Should have formatted output
    assert "Lint Lizard Results" in result.stdout or "Summary" in result.stdout


@pytest.mark.integration
def test_junit_format_output(fixtures_dir: Path, tmp_path: Path):
    """Test JUnit XML format output."""
    output_dir = tmp_path / "output"
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "junit",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]
    
    # Check that JUnit XML was created
    junit_file = output_dir / "junit.xml"
    assert junit_file.exists()
    
    # Validate XML structure
    tree = ET.parse(junit_file)
    root = tree.getroot()
    
    # Should have testsuites or testsuite root
    assert root.tag in ["testsuites", "testsuite"]


@pytest.mark.integration
def test_json_format_output(fixtures_dir: Path, tmp_path: Path):
    """Test JSON format output."""
    output_dir = tmp_path / "output"
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "json",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]
    
    # Check that JSON was created
    json_file = output_dir / "results.json"
    assert json_file.exists()
    
    # Validate JSON structure
    with open(json_file) as f:
        data = json.load(f)
    
    assert "summary" in data
    assert "issues" in data
    assert "linters" in data
    assert "issues_by_severity" in data


@pytest.mark.integration
def test_multiple_format_output(fixtures_dir: Path, tmp_path: Path):
    """Test multiple output formats simultaneously."""
    output_dir = tmp_path / "output"
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "console",
            "--format",
            "junit",
            "--format",
            "json",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]
    
    # Should have console output
    assert "Lint Lizard Results" in result.stdout or "Summary" in result.stdout
    
    # Should have both files
    assert (output_dir / "junit.xml").exists()
    assert (output_dir / "results.json").exists()


@pytest.mark.integration
def test_junit_xml_schema_validation(fixtures_dir: Path, tmp_path: Path):
    """Test that JUnit XML conforms to expected schema."""
    output_dir = tmp_path / "output"
    
    subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "junit",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    junit_file = output_dir / "junit.xml"
    tree = ET.parse(junit_file)
    root = tree.getroot()
    
    # Validate required elements exist
    if root.tag == "testsuites":
        suites = root.findall("testsuite")
        assert len(suites) > 0
        suite = suites[0]
    else:
        suite = root
    
    # Suite should have required attributes
    assert "tests" in suite.attrib or "name" in suite.attrib
    
    # Should have at least one testcase
    testcases = suite.findall("testcase")
    assert len(testcases) > 0


@pytest.mark.integration
def test_json_schema_validation(fixtures_dir: Path, tmp_path: Path):
    """Test that JSON output has expected structure."""
    output_dir = tmp_path / "output"
    
    subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "json",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    json_file = output_dir / "results.json"
    with open(json_file) as f:
        data = json.load(f)
    
    # Validate summary structure
    assert "target_directory" in data["summary"]
    assert "total_files_scanned" in data["summary"]
    assert "total_issues" in data["summary"]
    assert "execution_duration" in data["summary"]
    assert "exit_code" in data["summary"]
    
    # Validate issues_by_severity
    assert "errors" in data["issues_by_severity"]
    assert "warnings" in data["issues_by_severity"]
    assert "info" in data["issues_by_severity"]
    
    # Validate linters array
    assert isinstance(data["linters"], list)
    
    # Validate issues array
    assert isinstance(data["issues"], list)
    
    # If there are issues, validate structure
    if data["issues"]:
        issue = data["issues"][0]
        assert "file" in issue
        assert "line" in issue
        assert "severity" in issue
        assert "rule_id" in issue
        assert "message" in issue
        assert "linter" in issue


@pytest.mark.integration
def test_output_directory_creation(fixtures_dir: Path, tmp_path: Path):
    """Test that output directory is created if it doesn't exist."""
    output_dir = tmp_path / "nested" / "output" / "dir"
    
    result = subprocess.run(
        [
            "lint-lizard",
            str(fixtures_dir),
            "--format",
            "junit",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    assert result.returncode in [0, 3]
    assert output_dir.exists()
    assert (output_dir / "junit.xml").exists()


@pytest.mark.integration
def test_default_output_dir(fixtures_dir: Path, tmp_path: Path, monkeypatch):
    """Test that default output directory is ./lint-results."""
    # Change to temp directory
    monkeypatch.chdir(tmp_path)
    
    subprocess.run(
        ["lint-lizard", str(fixtures_dir), "--format", "junit"],
        capture_output=True,
        text=True,
    )
    
    # Should create lint-results in current directory
    default_dir = tmp_path / "lint-results"
    assert default_dir.exists()
    assert (default_dir / "junit.xml").exists()


@pytest.mark.integration
def test_junit_with_no_issues(tmp_path: Path):
    """Test JUnit output when no issues are found."""
    output_dir = tmp_path / "output"
    
    # Create empty directory to scan
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    
    subprocess.run(
        [
            "lint-lizard",
            str(empty_dir),
            "--format",
            "junit",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    junit_file = output_dir / "junit.xml"
    assert junit_file.exists()
    
    tree = ET.parse(junit_file)
    root = tree.getroot()
    
    # Should still have valid structure
    if root.tag == "testsuites":
        suite = root.find("testsuite")
    else:
        suite = root
    
    # Should have at least one testcase (the "no issues" case)
    testcases = suite.findall("testcase")
    assert len(testcases) >= 1


@pytest.mark.integration
def test_json_with_no_issues(tmp_path: Path):
    """Test JSON output when no issues are found."""
    output_dir = tmp_path / "output"
    
    # Create empty directory to scan
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    
    subprocess.run(
        [
            "lint-lizard",
            str(empty_dir),
            "--format",
            "json",
            "--output-dir",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )
    
    json_file = output_dir / "results.json"
    with open(json_file) as f:
        data = json.load(f)
    
    assert data["summary"]["total_issues"] == 0
    assert data["issues"] == []
