#!/bin/bash
set -e

CONTAINER_NAME="drone-server"
IMAGE_NAME="drone-server"

QUADLET_FILE="$HOME/.config/containers/systemd/${CONTAINER_NAME}.container"

echo "Stopping systemd service..."
systemctl --user disable --now "${CONTAINER_NAME}.service" 2>/dev/null || true

echo "Removing Quadlet file..."
rm -f "$QUADLET_FILE"

echo "Reloading systemd..."
systemctl --user daemon-reload

echo "Removing Podman container (if exists)..."
podman rm -f "$CONTAINER_NAME" 2>/dev/null || true

echo "Removing Podman image..."
podman rmi -f "$IMAGE_NAME" 2>/dev/null || true

echo "🎉 Everything removed for Quadlet version."
