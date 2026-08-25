import sqlite3
import configparser
from pathlib import Path
import os

# -------------------------
# プロジェクトルート
# -------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB = BASE_DIR / "erp.db"

# -------------------------
# config.ini 読み込み
# -------------------------
cfg = configparser.ConfigParser()
cfg.read(BASE_DIR / "config.ini", encoding="utf-8")

db_path = cfg.get("database", "path", fallback="erp.db")

if not os.path.isabs(db_path):
    db_path = BASE_DIR / db_path

db_path = os.path.normpath(str(db_path))

print("DB:", db_path)

# -------------------------
# DB接続
# -------------------------
conn = sqlite3.connect(db_path)

# -------------------------
# テーブル作成
# -------------------------
conn.execute("""
CREATE TABLE IF NOT EXISTS m_supplier_part (
    supplier_id TEXT NOT NULL,
    part_id TEXT NOT NULL,
    is_deleted INTEGER DEFAULT 0,
    PRIMARY KEY (supplier_id, part_id)
);
""")

conn.commit()
conn.close()

print("OK: m_supplier_part created")