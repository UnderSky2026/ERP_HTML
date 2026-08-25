import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS m_model (
    model_id TEXT PRIMARY KEY,
    header_code TEXT NOT NULL,
    model_name TEXT NOT NULL,
    serial_required INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS m_model_design (
    design_id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id TEXT NOT NULL,
    design_model TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS m_model_spec (
    spec_id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id TEXT NOT NULL,
    sales_model TEXT NOT NULL
)
""")

con.commit()
con.close()

print("OK: m_model / m_model_design / m_model_spec ready")