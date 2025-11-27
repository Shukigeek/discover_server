import json
import logging
from pathlib import Path

CONFIG_FILE = (Path(__file__).parent / "../config.json").resolve()


def _load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Failed to load config.json: {e}")
        return {}


_cfg = _load_config()

# ----- Network Settings -----
IP_ADDRESS: str = _cfg.get("IP_ADDRESS", "0.0.0.0")
BROADCAST_IP: str = _cfg.get("BROADCAST_IP", "255.255.255.255")

PING_PORT: int = int(_cfg.get("PING_PORT", 9999))
JSON_PORT: int = int(_cfg.get("JSON_PORT", 10000))

# ----- Drone Settings -----
DRONE_BUFFER_SIZE: int = int(_cfg.get("DRONE_BUFFER_SIZE", 1024))
PING_INTERVAL: float = float(_cfg.get("PING_INTERVAL", 2))

# ----- Ground Settings -----
GROUND_BUFFER_SIZE: int = int(_cfg.get("GROUND_BUFFER_SIZE", 4096))

# ----- Misc -----
REPETITIONS: int = int(_cfg.get("REPETITIONS", 15))

# ----- Init Attempts -----
MAX_SOCKET_INIT_ATTEMPTS: int = int(_cfg.get("MAX_SOCKET_INIT_ATTEMPTS", 10))
