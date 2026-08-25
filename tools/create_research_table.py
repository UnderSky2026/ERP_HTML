import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

conn = sqlite3.connect(DB_PATH)

conn.execute("""
CREATE TABLE IF NOT EXISTS t_research_data (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    prototype_no TEXT,
    serial_no TEXT,

    research_type TEXT,

    parameter_name TEXT,
    parameter_value TEXT,

    test_condition TEXT,

    result TEXT,

    researcher TEXT,

    tested_at TEXT,

    note TEXT

)
""")

conn.commit()
conn.close()

print("research table created")