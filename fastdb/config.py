import json
from pathlib import Path
from typing import Optional, Dict, Any

CONFIG_DIR = Path.home() / ".fastdb"
CONFIG_FILE = CONFIG_DIR / "config.json"

def config_exists():
    CONFIG_DIR.mkdir(exist_ok=True)
    if not CONFIG_FILE.is_file():
        CONFIG_FILE.touch()
        CONFIG_FILE.write_text("{}")
    CONFIG_FILE.chmod(0o600)

def save_config(data: Dict[str, Any]):
    config_exists()
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=2)

def load_config() -> Dict[str, Any]:
    config_exists()
    with open(CONFIG_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}
        
def update_config(key: str, value: Any):
    config = load_config()
    config[key] = value
    save_config(config)

def get_config_value(key: str) -> Optional[Any]:
    config = load_config()
    return config.get(key)

