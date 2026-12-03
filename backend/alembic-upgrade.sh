#!/bin/bash
set -euo pipefail

RED='\033[1;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Upgrading Alembic Head now.....${NC}"
alembic upgrade head
echo -e "${YELLOW}Alembic Head upgraded${NC}"

exec "$@"