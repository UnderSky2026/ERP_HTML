import configparser
from pathlib import Path

def get_db_path():
    root = Path(__file__).resolve().parent.parent
    ini_path = root / "config.ini"

    if not ini_path.exists():
        return str(root / "erp.db")

    cp = configparser.ConfigParser()
    cp.read(ini_path, encoding="utf-8")

    return cp.get("database", "path", fallback=str(root / "erp.db"))

def get_default_lang():
    cp = configparser.ConfigParser()
    ini_path = Path(__file__).resolve().parent.parent.parent / "config.ini"

    if ini_path.exists():
        cp.read(ini_path, encoding="utf-8")
        return cp.get("i18n", "default_lang", fallback="ja")

    return "ja"

