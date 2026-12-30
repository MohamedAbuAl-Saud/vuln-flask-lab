import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def build_config(overrides=None):
    config = {
        "SECRET_KEY": os.environ.get("SECRET_KEY", "vuln-lab-secret-key-change-me"),
        "DATABASE": os.environ.get("DATABASE", str(BASE_DIR / "instance" / "lab.db")),
        "UPLOAD_DIR": os.environ.get("UPLOAD_DIR", str(BASE_DIR / "lab_files")),
        "INTERNAL_TOKEN": os.environ.get("INTERNAL_TOKEN", "internal-service-token-lab"),
        "AUTH_SECRET": os.environ.get("AUTH_SECRET", "jwt-secret-lab"),
        "LAB_MODE": os.environ.get("LAB_MODE", "training"),
        "JSON_SORT_KEYS": False,
    }
    if overrides:
        config.update(overrides)
    return config
