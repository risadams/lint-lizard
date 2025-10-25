"""Ansible file detection using content-based keyword scanning."""
from __future__ import annotations

import re
from pathlib import Path


# Ansible-specific keywords that indicate a file is an Ansible playbook/role
ANSIBLE_KEYWORDS = [
    r'^\s*-?\s*hosts:',
    r'^\s*-?\s*tasks:',
    r'^\s*-?\s*roles:',
    r'^\s*-?\s*playbook:',
    r'^\s*-?\s*vars:',
    r'^\s*-?\s*handlers:',
    r'^\s*-?\s*pre_tasks:',
    r'^\s*-?\s*post_tasks:',
]


def is_ansible_file(file_path: Path) -> bool:
    """Check if a YAML file contains Ansible-specific keywords.
    
    Scans the first 50 lines of the file for Ansible structural keywords
    to distinguish Ansible playbooks/roles from other YAML files (GitLab CI,
    Docker Compose, generic config).
    
    Args:
        file_path: Path to YAML file to check
    
    Returns:
        True if file appears to be an Ansible file, False otherwise
    """
    if file_path.suffix not in {".yml", ".yaml"}:
        return False
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            # Check first 50 lines for performance
            for i, line in enumerate(f):
                if i >= 50:
                    break
                
                for pattern in ANSIBLE_KEYWORDS:
                    if re.match(pattern, line):
                        return True
    except (OSError, UnicodeDecodeError):
        # File read error - not an Ansible file
        return False
    
    return False


def find_ansible_files(directory: Path) -> list[Path]:
    """Find all Ansible files in a directory tree.
    
    Args:
        directory: Root directory to search
    
    Returns:
        List of paths to Ansible files
    """
    ansible_files = []
    
    for file_path in directory.rglob("*.y*ml"):
        if is_ansible_file(file_path):
            ansible_files.append(file_path)
    
    return ansible_files
