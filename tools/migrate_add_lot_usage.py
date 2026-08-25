# =====================================
# migrate_add_lot_usage.py
# ロット使用履歴テーブル追加
# =====================================

import sqlite3
import configparser
from pathlib import Path
import os

# =====================================
# project root
# =====================================
BASE_DIR = Path(__file__).resolve().parents[1]

# =====================================
# config.ini load
# database path is fixed by config.ini
# =====================================
cfg = configparser.ConfigParser()
cfg.read(BASE_DIR / "config.ini", encoding="utf-8")

db_path = cfg.get("database", "path", fallback="erp.db").strip()

if not os.path.isabs(db_path):
    db_path = BASE_DIR / db_path

# =====================================
# connect
# =====================================
con = sqlite3.connect(db_path)

# =====================================
# create table
# =====================================
con.execute(
    """
    CREATE TABLE IF NOT EXISTS t_lot_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prototype_no TEXT NOT NULL,
        product_type TEXT,
        serial_no TEXT,
        part_id TEXT NOT NULL,
        lot_no INTEGER NOT NULL,
        qty REAL NOT NULL,
        used_at TEXT NOT NULL,
        note TEXT
    )
    """
)

con.commit()
con.close()

print("OK: t_lot_usage ready")