import sqlite3
import configparser
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[1]

cfg = configparser.ConfigParser()
cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

db_path = (cfg.get("database", "path", fallback="") or "").strip()

if db_path:
    if not os.path.isabs(db_path):
        db_path = str(BASE_DIR / db_path)
else:
    db_path = str(BASE_DIR / "erp.db")

db_path = os.path.normpath(db_path)

con = sqlite3.connect(db_path)
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS t_product_serial (
    serial_no TEXT PRIMARY KEY,
    prototype_no TEXT,
    product_type TEXT,
    created_at TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS t_product_serial_seq (
    product_type TEXT PRIMARY KEY,
    last_no INTEGER,
    updated_at TEXT
)
""")

con.commit()
con.close()

print("OK: serial tables ready")