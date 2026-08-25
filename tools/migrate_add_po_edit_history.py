# =====================================
# migrate_add_po_edit_history.py
# PO編集履歴テーブル追加
# =====================================

import sqlite3
import configparser
from pathlib import Path
import os
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[1]

cfg = configparser.ConfigParser()
cfg.read(BASE_DIR / "config.ini", encoding="utf-8")

db_path = cfg.get("database", "path", fallback="erp.db")

if not os.path.isabs(db_path):
    db_path = BASE_DIR / db_path

con = sqlite3.connect(db_path)

con.execute(
"""
CREATE TABLE IF NOT EXISTS t_po_edit_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    po_no TEXT NOT NULL,
    old_part_id TEXT,
    new_part_id TEXT,
    old_qty REAL,
    new_qty REAL,
    old_requested_date TEXT,
    new_requested_date TEXT,
    changed_at TEXT
)
"""
)

con.commit()
con.close()

print("OK: t_po_edit_history ready")