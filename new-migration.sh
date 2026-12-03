#!/bin/bash
# Set the exit status to 1 if any command in the pipeline fails
set -euo pipefail

# Check if the correct number of arguments are provided
if [ "$#" -lt 1 ]; then
  # If not, print the usage message and exit with a non-zero status
  echo "Usage: $0 <migration_name>"
  exit 1
fi

# Get the message from the first argument
MESSAGE="$1"

# Run the alembic revision command
# The -f option specifies the docker-compose file to use
# The exec option runs the command inside the backend container
# The alembic revision --autogenerate -m "$MESSAGE" command generates a new migration
docker compose -f docker-compose.dev.yml exec backend alembic revision --autogenerate -m "$MESSAGE"