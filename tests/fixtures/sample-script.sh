#!/bin/bash
# Valid Bash script for testing

set -euo pipefail

# Configuration
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly LOG_FILE="${SCRIPT_DIR}/deploy.log"

# Functions
log_message() {
    local message="$1"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] ${message}" | tee -a "${LOG_FILE}"
}

check_prerequisites() {
    log_message "Checking prerequisites..."
    
    if ! command -v docker &> /dev/null; then
        log_message "ERROR: Docker is not installed"
        return 1
    fi
    
    if ! command -v git &> /dev/null; then
        log_message "ERROR: Git is not installed"
        return 1
    fi
    
    log_message "Prerequisites check passed"
    return 0
}

deploy_application() {
    local app_name="$1"
    log_message "Deploying ${app_name}..."
    
    # Pull latest code
    git pull origin main || {
        log_message "ERROR: Failed to pull latest code"
        return 1
    }
    
    # Build Docker image
    docker build -t "${app_name}:latest" . || {
        log_message "ERROR: Failed to build Docker image"
        return 1
    }
    
    log_message "Deployment successful"
    return 0
}

# Main execution
main() {
    log_message "Starting deployment process"
    
    if ! check_prerequisites; then
        log_message "ERROR: Prerequisites check failed"
        exit 1
    fi
    
    deploy_application "my-app" || {
        log_message "ERROR: Deployment failed"
        exit 1
    }
    
    log_message "Deployment process completed successfully"
    exit 0
}

main "$@"
