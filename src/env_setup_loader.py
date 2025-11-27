# drone_setup.py
# mypy: ignore-errors

import logging
import os
from dataclasses import asdict, dataclass
from typing import Dict

import psutil


# -----------------------------
# Data Class
# -----------------------------
@dataclass
class SetupData:
    """Setup aircraft data including system metrics"""

    aircraft_id: str
    aircraft_name: str
    aircraft_type: str
    len_mission: int
    mission_type: str
    disk_total_gb: float
    disk_free_gb: float
    disk_used_percent: float
    ram_total_gb: float
    ram_free_gb: float
    ram_used_percent: float
    cpu_cores: float
    cpu_percent: float

    def to_dict(self) -> Dict:
        """Convert dataclass to dict for JSON serialization."""
        return asdict(self)


# -----------------------------
# EnvSetupLoader
# -----------------------------
class EnvSetupLoader:
    """Manages configuration loading from environment files and variables"""

    # Default static values (used if psutil fails or not available)
    DEFAULT_VALUES = {
        # Aircraft identity
        "AIRCRAFT_ID": "DRN01",
        "AIRCRAFT_NAME": "SkyHunter",
        "AIRCRAFT_TYPE": "Quadcopter",
        "LEN_MISSION": "5",
        "MISSION_TYPE": "Surveillance",
        "DISK_PATH": "/",
        # System defaults
        "DISK_TOTAL_GB": 32,
        "DISK_FREE_GB": 20,
        "DISK_USED_PERCENT": 37.5,
        "RAM_TOTAL_GB": 2,
        "RAM_FREE_GB": 1,
        "RAM_USED_PERCENT": 50.0,
        "CPU_CORES": 4,
        "CPU_PERCENT": 12.5,
    }

    @classmethod
    def load_from_env_file(cls, env_file_path: str = ".env") -> Dict[str, str]:
        """Load variables from environment file"""
        env_vars = {}
        if os.path.exists(env_file_path):
            try:
                with open(env_file_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            key, value = line.split("=", 1)
                            env_vars[key.strip()] = value.strip().strip('"').strip("'")
                logging.info(f"Loaded configuration from {env_file_path}")
            except Exception as e:
                logging.warning(f"Failed to read env file {env_file_path}: {e}")
        return env_vars

    @classmethod
    def get_disk_info(cls, path: str = "/") -> Dict[str, float]:
        """Return disk total, free and usage percent, fallback to defaults"""
        try:
            usage = psutil.disk_usage(path)
            return {
                "total_gb": round(usage.total / 1024 ** 3, 2),
                "free_gb": round(usage.free / (1024 ** 3)),
                "used_percent": usage.percent,
            }
        except Exception as e:
            logging.warning(f"Using default disk info because psutil failed: {e}")
            return {
                "total_gb": cls.DEFAULT_VALUES["DISK_TOTAL_GB"],
                "free_gb": cls.DEFAULT_VALUES["DISK_FREE_GB"],
                "used_percent": cls.DEFAULT_VALUES["DISK_USED_PERCENT"],
            }

    @classmethod
    def get_ram_info(cls) -> Dict[str, float]:
        """Return RAM total, free and usage percent, fallback to defaults"""
        try:
            mem = psutil.virtual_memory()
            return {
                "total_gb": int(mem.total / (1024 ** 3)),
                "free_gb": int(mem.available / (1024 ** 3)),
                "used_percent": mem.percent,
            }
        except Exception as e:
            logging.warning(f"Using default RAM info because psutil failed: {e}")
            return {
                "total_gb": cls.DEFAULT_VALUES["RAM_TOTAL_GB"],
                "free_gb": cls.DEFAULT_VALUES["RAM_FREE_GB"],
                "used_percent": cls.DEFAULT_VALUES["RAM_USED_PERCENT"],
            }

    @classmethod
    def get_cpu_info(cls) -> Dict[str, float]:
        """Return CPU cores and usage percent, fallback to defaults"""
        try:
            return {
                "cores": psutil.cpu_count(),
                "percent": psutil.cpu_percent(interval=None),
            }
        except Exception as e:
            logging.warning(f"Using default CPU info because psutil failed: {e}")
            return {
                "cores": cls.DEFAULT_VALUES["CPU_CORES"],
                "percent": cls.DEFAULT_VALUES["CPU_PERCENT"],
            }

    @classmethod
    def create_setup_data(cls, env_file_path: str = ".env") -> SetupData:
        """Create SetupData from environment file or environment variables"""
        env_vars = cls.load_from_env_file(env_file_path)

        aircraft_id = (
            env_vars.get("AIRCRAFT_ID")
            or os.getenv("AIRCRAFT_ID")
            or cls.DEFAULT_VALUES["AIRCRAFT_ID"]
        )
        aircraft_name = (
            env_vars.get("AIRCRAFT_NAME")
            or os.getenv("AIRCRAFT_NAME")
            or cls.DEFAULT_VALUES["AIRCRAFT_NAME"]
        )
        aircraft_type = (
            env_vars.get("AIRCRAFT_TYPE")
            or os.getenv("AIRCRAFT_TYPE")
            or cls.DEFAULT_VALUES["AIRCRAFT_TYPE"]
        )
        len_mission = int(
            env_vars.get("LEN_MISSION")
            or os.getenv("LEN_MISSION")
            or cls.DEFAULT_VALUES["LEN_MISSION"]
        )
        mission_type = (
            env_vars.get("MISSION_TYPE")
            or os.getenv("MISSION_TYPE")
            or cls.DEFAULT_VALUES["MISSION_TYPE"]
        )
        disk_path = (
            env_vars.get("DISK_PATH")
            or os.getenv("DISK_PATH")
            or cls.DEFAULT_VALUES["DISK_PATH"]
        )

        disk_info = cls.get_disk_info(disk_path)
        ram_info = cls.get_ram_info()
        cpu_info = cls.get_cpu_info()

        return SetupData(
            aircraft_id=aircraft_id,
            aircraft_name=aircraft_name,
            aircraft_type=aircraft_type,
            len_mission=len_mission,
            mission_type=mission_type,
            disk_total_gb=disk_info["total_gb"],
            disk_free_gb=disk_info["free_gb"],
            disk_used_percent=disk_info["used_percent"],
            ram_total_gb=ram_info["total_gb"],
            ram_free_gb=ram_info["free_gb"],
            ram_used_percent=ram_info["used_percent"],
            cpu_cores=cpu_info["cores"],
            cpu_percent=cpu_info["percent"],
        )


# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    setup = EnvSetupLoader.create_setup_data()
    logging.info(setup.to_dict())
