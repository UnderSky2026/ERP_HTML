import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cols = [r[1] for r in cur.execute("PRAGMA table_info(m_bom)").fetchall()]

if "pos_code" not in cols:
    cur.execute("ALTER TABLE m_bom ADD COLUMN pos_code TEXT")

con.commit()
con.close()

print("OK: m_bom.pos_code ready")