import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

con = sqlite3.connect(DB_PATH)
con.row_factory = sqlite3.Row

cols = [r["name"] for r in con.execute("PRAGMA table_info(t_receipt)").fetchall()]

if "stock_type" not in cols:
    con.execute("ALTER TABLE t_receipt ADD COLUMN stock_type TEXT NOT NULL DEFAULT 'NORMAL'")
    con.execute("UPDATE t_receipt SET stock_type = 'NORMAL' WHERE stock_type IS NULL OR stock_type = ''")
    con.commit()
    print("[OK] added column: t_receipt.stock_type")
else:
    con.execute("UPDATE t_receipt SET stock_type = 'NORMAL' WHERE stock_type IS NULL OR stock_type = ''")
    con.commit()
    print("[OK] column already exists: t_receipt.stock_type")

print("[DONE]")
con.close()
