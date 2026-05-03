#!/bin/sh

set -eu

OPENCODE_PORT="${OPENCODE_PORT:-4096}"
NANOBOT_PORT="${NANOBOT_PORT:-18790}"
NANOBOT_WS_PORT="${NANOBOT_WS_PORT:-18791}"
NANOBOT_WEBUI_PORT="${NANOBOT_WEBUI_PORT:-5173}"
NANOBOT_SRC_DIR="${NANOBOT_SRC_DIR:-/opt/nanobot-src}"
WORKSPACE_DIR="${WORKSPACE_DIR:-/workspace}"
SERVICE_LOG_DIR="${SERVICE_LOG_DIR:-/tmp/service-logs}"
NANOBOT_CONFIG_DIR="${HOME}/.nanobot"
NANOBOT_CONFIG_FILE="${NANOBOT_CONFIG_DIR}/config.json"
NANOBOT_PROVIDER="${NANOBOT_PROVIDER:-openrouter}"
NANOBOT_MODEL="${NANOBOT_MODEL:-anthropic/claude-opus-4-6}"
NANOBOT_API_KEY="${NANOBOT_API_KEY:-${OPENROUTER_API_KEY:-${OPENAI_API_KEY:-placeholder-key}}}"

mkdir -p "${SERVICE_LOG_DIR}" "${NANOBOT_CONFIG_DIR}"

if [ ! -f "${NANOBOT_CONFIG_FILE}" ]; then
  NANOBOT_CONFIG_FILE="${NANOBOT_CONFIG_FILE}" \
  NANOBOT_PROVIDER="${NANOBOT_PROVIDER}" \
  NANOBOT_MODEL="${NANOBOT_MODEL}" \
  NANOBOT_API_KEY="${NANOBOT_API_KEY}" \
  NANOBOT_WS_PORT="${NANOBOT_WS_PORT}" \
    python3 - <<'PY'
import json
import os
from pathlib import Path

config = {
    "providers": {
        os.environ["NANOBOT_PROVIDER"]: {
            "apiKey": os.environ["NANOBOT_API_KEY"],
        }
    },
    "agents": {
        "defaults": {
            "provider": os.environ["NANOBOT_PROVIDER"],
            "model": os.environ["NANOBOT_MODEL"],
        }
    },
    "channels": {
        "websocket": {
            "enabled": True,
            "host": "127.0.0.1",
            "port": int(os.environ["NANOBOT_WS_PORT"]),
            "path": "/",
        }
    },
}

Path(os.environ["NANOBOT_CONFIG_FILE"]).write_text(json.dumps(config, indent=2))
PY
fi

BROWSER=/bin/true \
  nanobot gateway > "${SERVICE_LOG_DIR}/nanobot.log" 2>&1 &

cd "${NANOBOT_SRC_DIR}/webui"

NANOBOT_API_URL="http://127.0.0.1:${NANOBOT_WS_PORT}" \
  BROWSER=/bin/true \
  npm run dev > "${SERVICE_LOG_DIR}/nanobot-webui.log" 2>&1 &

mkdir -p "${WORKSPACE_DIR}"
cd "${WORKSPACE_DIR}"

BROWSER=/bin/true \
  opencode web --hostname 127.0.0.1 --port "${OPENCODE_PORT}" --base-path /opencode > "${SERVICE_LOG_DIR}/opencode.log" 2>&1 &

exec nginx -g 'daemon off;'
