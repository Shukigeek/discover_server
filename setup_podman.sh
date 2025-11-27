#!/bin/bash
set -e

IMAGE_NAME="drone-server"
CONTAINER_NAME="drone-server"
DOCKERFILE="dockerfiles/drone.Dockerfile"

CONFIG_JSON_HOST="$HOME/Desktop/discover_server/config.json"
CONFIG_JSON_CONTAINER="/app/config.json"

SERVICE_FILE="$HOME/.config/systemd/user/$CONTAINER_NAME.service"

### 1. Build Image
podman build -f "$DOCKERFILE" -t "$IMAGE_NAME" .

### 2. Create systemd service
mkdir -p "$(dirname "$SERVICE_FILE")"

cat > "$SERVICE_FILE" <<EOF
[Unit]
Description=$CONTAINER_NAME service
After=network-online.target

[Service]
ExecStart=/usr/bin/podman run --rm \\
  --name $CONTAINER_NAME \\
  --net host \\
  -v $CONFIG_JSON_HOST:$CONFIG_JSON_CONTAINER \\
  localhost/$IMAGE_NAME:latest
ExecStop=/usr/bin/podman stop $CONTAINER_NAME
Restart=always

[Install]
WantedBy=default.target
EOF

### 3. Reload + Enable + Start
systemctl --user daemon-reload
systemctl --user enable --now "$CONTAINER_NAME.service"

echo "✅ Service created and running"

