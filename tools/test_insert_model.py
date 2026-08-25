import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

print("DB =", DB_PATH)

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

cur.execute("""
INSERT INTO m_model
(model_id, header_code, model_name, serial_required, product_type, created_at)
VALUES
('IND-00001','IND','2105',1,'MODEL',datetime('now'))
""")

con.commit()
con.close()

print("insert OK")