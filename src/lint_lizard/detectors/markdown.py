"""Markdown file detection using file extension."""
from __future__ import annotations

from pathlib import Path


def is_markdown_file(file_path: Path) -> bool:
    """Check if a file is a Markdown file based on extension.
    
    Args:
        file_path: Path to file to check
    
    Returns:
        True if file has .md extension, False otherwise
    """
    return file_path.suffix == ".md"


def find_markdown_files(directory: Path) -> list[Path]:
    """Find all Markdown files in a directory tree.
    
    Args:
        directory: Root directory to search
    
    Returns:
        List of paths to Markdown files
    """
    return list(directory.rglob("*.md"))
