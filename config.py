# =====================================
# config.py
# アプリ設定の読み込み（config.ini 固定）
# 方針：
# - 環境変数による上書きはしない（ERP_DB等を参照しない）
# - DBパスは config.ini [database] path に固定
# =====================================

# =====================================
# import
# =====================================
import configparser
from dataclasses import dataclass
from pathlib import Path
import os


# =====================================
# Settings
# =====================================
@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    debug: bool
    db_path: str
    default_lang: str


# =====================================
# str -> bool
# =====================================
def _to_bool(s: str, default: bool = False) -> bool:
    if s is None:
        return default
    s = str(s).strip().lower()
    return s in ("1", "true", "yes", "y", "on")


# =====================================
# 設定ロード
# - project_root は ERP_HTML
# - config.ini は ERP_HTML/config.ini 固定
# =====================================
def load_settings() -> Settings:
    project_root = Path(__file__).resolve().parents[1]  # .../ERP_HTML
    ini_path = project_root / "config.ini"

    cp = configparser.ConfigParser()
    if ini_path.exists():
        cp.read(ini_path, encoding="utf-8")

    # ---------------------------------
    # app
    # ---------------------------------
    host = cp.get("app", "host", fallback="127.0.0.1").strip()
    port = cp.getint("app", "port", fallback=5000)
    debug = _to_bool(cp.get("app", "debug", fallback="false"), default=False)

    # ---------------------------------
    # database（DBパスはここ固定）
    # 例:
    # [database]
    # path = erp.db
    # ---------------------------------
    db_ini = cp.get("database", "path", fallback="").strip()

    if not db_ini:
        db_path = str((project_root / "erp.db").resolve())
    else:
        # 相対ならプロジェクトルート基準
        if os.path.isabs(db_ini):
            db_path = str(Path(db_ini).expanduser().resolve())
        else:
            db_path = str((project_root / db_ini).resolve())

    # ---------------------------------
    # i18n
    # ---------------------------------
    default_lang = cp.get("i18n", "default_lang", fallback="ja").strip() or "ja"

    return Settings(
        host=host,
        port=port,
        debug=debug,
        db_path=db_path,
        default_lang=default_lang,
    )
