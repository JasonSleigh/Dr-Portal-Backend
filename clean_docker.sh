#!/bin/bash
set -e

echo "cleaning build no cache"
docker build --no-cache -t drportal_backend_dev:beta -f ./backend/Dockerfile .
echo "run new docker image"
bash ./docker-compose.sh
echo "done"
