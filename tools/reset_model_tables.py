import sqlite3
import configparser
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
INI_PATH = BASE_DIR / "config.ini"
DEFAULT_DB = (BASE_DIR / "erp.db").resolve()

cp = configparser.ConfigParser()
cp.read(INI_PATH, encoding="utf-8")

db_path = cp.get("DB", "path", fallback="").strip()
if not db_path:
    db_path = cp.get("db", "path", fallback="").strip()

if not db_path:
    DB = DEFAULT_DB
elif os.path.isabs(db_path):
    DB = Path(db_path).resolve()
else:
    DB = (BASE_DIR / db_path).resolve()

print("DB =", DB)

con = sqlite3.connect(DB)
cur = con.cursor()

for table_name in ["m_model", "m_model_design", "m_model_spec"]:
    try:
        cur.execute(f"DELETE FROM {table_name}")
        print(f"cleared: {table_name}")
    except sqlite3.OperationalError as e:
        print(f"skip: {table_name} -> {e}")

con.commit()

print("\n[m_model rows after clear]")
try:
    rows = cur.execute("""
        SELECT model_id, header_code, model_name, serial_required, created_at
        FROM m_model
        ORDER BY model_id
    """).fetchall()
    print(rows)
except sqlite3.OperationalError as e:
    print("check error:", e)

con.close()
print("DONE")