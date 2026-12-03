set -euo pipefail

echo "Building the backend image for docker"
docker build -f ./backend/Dockerfile -t drportal_backend_dev:beta .

echo "saving the image as tar..."
docker save -o drportal-backend-beta.tar drportal_backend_dev:beta

echo "compressing the backend tar file"
gzip -f drportal-backend-beta.tar

echo "File size"
ls -lh drportal-backend-beta.tar.gz

echo "checksum"
sha256sum drportal-backend-beta.tar.gz || true

echo "Done"