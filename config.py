import os
import sys
from pathlib import Path

APP_NAME = "StudioMD Manager"
DB_NAME = "studiomd.db"
BASE_DIR = Path(__file__).resolve().parent
LOCALAPPDATA = Path(os.getenv("LOCALAPPDATA", BASE_DIR))
APP_DATA_DIR = LOCALAPPDATA / APP_NAME
BACKUP_DIR = APP_DATA_DIR / "backups"
DOCUMENTS_DIR = Path.home() / "Documents" / APP_NAME
LEGACY_DB_PATH = BASE_DIR / "database" / DB_NAME
DB_PATH = APP_DATA_DIR / DB_NAME
TEMA = "dark"
BACKUP_AUTOMATICO = True
QUANTIDADE_BACKUPS = 20
VERSAO = "0.4.1"


def resource_path(*segments: str) -> Path:
    base_dir = Path(getattr(sys, "_MEIPASS", BASE_DIR))
    return base_dir.joinpath(*segments)
