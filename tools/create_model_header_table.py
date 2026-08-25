import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS m_model_header (
    header_code TEXT PRIMARY KEY,
    name TEXT NOT NULL
)
""")

con.commit()
con.close()

print("OK: m_model_header ready")