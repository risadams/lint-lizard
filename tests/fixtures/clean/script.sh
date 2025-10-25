#!/bin/bash

# Clean Shell Script - Should produce ZERO linting issues
# This script follows all shellcheck best practices

set -euo pipefail

# Script configuration
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly LOG_FILE="${SCRIPT_DIR}/script.log"

# Function to log messages
log() {
    local message="$1"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] ${message}" | tee -a "${LOG_FILE}"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to perform cleanup
cleanup() {
    log "Performing cleanup..."
    # Add cleanup tasks here
}

# Set up trap for cleanup
trap cleanup EXIT

# Main execution
main() {
    log "Starting script execution"
    
    # Check required commands
    if ! command_exists "curl"; then
        log "ERROR: curl is not installed"
        exit 1
    fi
    
    # Declare variables
    local target_dir="${1:-/tmp}"
    local file_count=0
    
    # Process files
    log "Processing files in ${target_dir}"
    
    if [[ -d "${target_dir}" ]]; then
        while IFS= read -r -d '' file; do
            log "Found file: ${file}"
            ((file_count++))
        done < <(find "${target_dir}" -type f -name "*.txt" -print0)
        
        log "Processed ${file_count} files"
    else
        log "ERROR: Directory ${target_dir} does not exist"
        exit 1
    fi
    
    log "Script execution completed successfully"
    return 0
}

# Execute main function with all arguments
main "$@"
