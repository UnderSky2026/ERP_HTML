import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

positions = [
    ("ANB", "陽極ボディ"),
    ("ANC", "陽極セラミック"),
    ("GRD", "グリッド"),
    ("CATC", "陰極セラミック"),
    ("CATB", "陰極台"),
]

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

for code, name in positions:
    cur.execute("""
        INSERT OR IGNORE INTO m_bom_position(pos_code, pos_name)
        VALUES (?, ?)
    """, (code, name))

con.commit()
con.close()

print("OK: BOM positions inserted")