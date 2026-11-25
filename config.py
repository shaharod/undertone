"""Load project configuration from config.toml at the project root."""
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[2]   # src/undertone/config.py → project root

with open(ROOT / "config.toml", "rb") as f:
    _config = tomllib.load(f)

PATHS = {name: ROOT / path for name, path in _config["paths"].items()}