#!/bin/bash
set -euo pipefail

# Colors for text echo's
CYAN='\033[1;36m'
MAGENTA='\033[1;35m'
GREEN='\033[1;32m'
RED='\033[1;31m'
NC='\033[0m'

echo -e "${CYAN}Cleaning build no cache${NC}"
docker build --no-cache -t drportal_backend_dev:beta -f ./backend/Dockerfile .
echo -e "${MAGENTA}Run new docker image${NC}"
bash ./docker-compose.sh
echo -e "${CYAN}done${NC}"
