"""Shell script detection using file extension."""
from __future__ import annotations

from pathlib import Path


def is_shell_script(file_path: Path) -> bool:
    """Check if a file is a shell script based on extension.
    
    Args:
        file_path: Path to file to check
    
    Returns:
        True if file has .sh or .bash extension, False otherwise
    """
    return file_path.suffix in {".sh", ".bash"}


def find_shell_scripts(directory: Path) -> list[Path]:
    """Find all shell scripts in a directory tree.
    
    Args:
        directory: Root directory to search
    
    Returns:
        List of paths to shell scripts
    """
    shell_scripts = []
    
    for pattern in ["*.sh", "*.bash"]:
        shell_scripts.extend(directory.rglob(pattern))
    
    return shell_scripts
