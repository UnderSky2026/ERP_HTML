import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("""
DELETE FROM m_model_header
WHERE TRIM(IFNULL(header_code, '')) = ''
   OR TRIM(IFNULL(name, '')) = ''
""")

con.commit()
print("deleted:", cur.rowcount)

con.close()