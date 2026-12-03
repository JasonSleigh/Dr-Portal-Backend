#!/bin/bash
set -euo pipefail

YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Shutting Docker down${NC}"
docker compose -f docker-compose.dev.yml down --remove-orphans
echo -e "${YELLOW}Docker is down${NC}"
