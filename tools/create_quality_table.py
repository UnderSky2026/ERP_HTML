import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

conn = sqlite3.connect(DB_PATH)

conn.execute("""
CREATE TABLE IF NOT EXISTS t_quality_inspection (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    prototype_no TEXT,
    serial_no TEXT,

    inspection_type TEXT,

    result TEXT,

    measured_value TEXT,

    judge TEXT,

    inspector TEXT,

    inspected_at TEXT,

    note TEXT

)
""")

conn.commit()
conn.close()

print("quality table created")