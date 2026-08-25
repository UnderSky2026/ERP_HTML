import sqlite3
import configparser
from pathlib import Path
import os

# -------------------------
# project root
# -------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB = BASE_DIR / "erp.db"

# -------------------------
# config.ini
# -------------------------
cfg = configparser.ConfigParser()
cfg.read(BASE_DIR / "config.ini", encoding="utf-8")

db_path = cfg.get("database", "path", fallback="erp.db")

if not os.path.isabs(db_path):
    db_path = BASE_DIR / db_path

db_path = os.path.normpath(str(db_path))

print("DB:", db_path)

# -------------------------
# connect
# -------------------------
conn = sqlite3.connect(db_path)

# -------------------------
# column check
# -------------------------
cols = conn.execute(
    "PRAGMA table_info(t_lot_usage)"
).fetchall()

col_names = [c[1] for c in cols]

if "status" not in col_names:

    conn.execute("""
    ALTER TABLE t_lot_usage
    ADD COLUMN status TEXT DEFAULT 'DONE'
    """)

    conn.commit()
    print("OK: status column added")

else:
    print("SKIP: status column already exists")

conn.close()