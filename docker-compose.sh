#!/bin/bash
set -euo pipefail

echo "attempting to start docker"
# Load the docker-compose file
docker compose -f docker-compose.dev.yml up