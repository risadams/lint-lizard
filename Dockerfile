FROM python:3.11-alpine

# Metadata
LABEL maintainer="Lint Lizard Contributors"
LABEL description="Automated code quality checks for Ansible, Bash, and Markdown"
LABEL version="1.0.0"

# Install system dependencies and linters
RUN apk add --no-cache \
    bash \
    git \
    nodejs \
    npm \
    && pip install --no-cache-dir \
    ansible-lint==6.22.1 \
    && apk add --no-cache shellcheck==0.9.0 \
    && npm install -g markdownlint-cli@0.37.0

# Set working directory
WORKDIR /workspace

# Copy application code
COPY src/ /app/src/
COPY pyproject.toml /app/

# Install lint-lizard
RUN pip install --no-cache-dir /app

# Set entrypoint
ENTRYPOINT ["lint-lizard"]

# Default command (help)
CMD ["--help"]
