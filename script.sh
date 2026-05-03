#!/bin/bash
set -e

# Configuração
IMAGE_NAME="${DOCKER_IMAGE:-ai-dev-gateway}"
REGISTRY="docker.io"
DOCKER_USERNAME="${DOCKER_USERNAME:-}"
DOCKER_TOKEN="${DOCKER_TOKEN:-}"

# Get git info for tagging
GIT_SHA=$(git rev-parse --short HEAD 2>/dev/null || echo "latest")
GIT_BRANCH="${GIT_BRANCH:-$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "main")}"
BUILD_DATE=$(date -u +%Y%m%d-%H%M%S)

# Full image names
FULL_IMAGE="${REGISTRY}/${DOCKER_USERNAME}/${IMAGE_NAME}"

echo "=========================================="
echo "  Docker Build & Push Pipeline"
echo "=========================================="
echo "  Image: ${FULL_IMAGE}"
echo "  Git SHA: ${GIT_SHA}"
echo "  Branch: ${GIT_BRANCH}"
echo "  Build Date: ${BUILD_DATE}"
echo "=========================================="

# Login to Docker Hub
if [[ -z "${DOCKER_TOKEN}" ]] || [[ -z "${DOCKER_USERNAME}" ]]; then
    echo "ERROR: DOCKER_USERNAME and DOCKER_TOKEN must be set"
    exit 1
fi

echo "Logging into Docker Hub..."
echo "${DOCKER_TOKEN}" | docker login -u "${DOCKER_USERNAME}" --password-stdin

# Build the image with multiple tags
echo "Building Docker image..."
docker build \
    --build-arg BUILD_DATE="${BUILD_DATE}" \
    --build-arg GIT_SHA="${GIT_SHA}" \
    --tag "${FULL_IMAGE}:${GIT_SHA}" \
    --tag "${FULL_IMAGE}:${GIT_BRANCH}" \
    --tag "${FULL_IMAGE}:latest" \
    .

# Push all tags
echo "Pushing to Docker Hub..."
docker push -a "${FULL_IMAGE}"

echo ""
echo "=========================================="
echo "  Build and push completed successfully!"
echo "=========================================="
echo "  Pushed tags:"
echo "    - ${FULL_IMAGE}:${GIT_SHA}"
echo "    - ${FULL_IMAGE}:${GIT_BRANCH}"
echo "    - ${FULL_IMAGE}:latest"
echo "=========================================="