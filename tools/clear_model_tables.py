import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("DELETE FROM m_model")
cur.execute("DELETE FROM m_model_design")
cur.execute("DELETE FROM m_model_spec")

con.commit()
con.close()

print("OK: cleared m_model / m_model_design / m_model_spec")