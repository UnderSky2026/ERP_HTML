import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS m_bom (
    bom_id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id TEXT NOT NULL,
    part_no TEXT NOT NULL,
    qty REAL NOT NULL,
    UNIQUE(model_id, part_no)
)
""")

con.commit()
con.close()

print("OK: m_bom ready")