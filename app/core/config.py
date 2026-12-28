
from pathlib import Path
import yaml


BASE_DIR = Path(__file__).resolve().parents[2]


def load_config():
    """Load project configuration from config.yaml."""

    config_path = BASE_DIR / "config.yaml"

    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


config = load_config()
