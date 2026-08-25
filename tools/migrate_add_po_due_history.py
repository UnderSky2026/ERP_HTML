import os
import sqlite3

DB = os.environ.get(
    "ERP_DB",
    r"F:\Zドライブ\開発コード\ERP_HTML\erp.db"
)

con = sqlite3.connect(DB)
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS t_po_due_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    po_no TEXT NOT NULL,          -- 例: PO20260305-001
    due_date TEXT,                -- YYYY-MM-DD
    reason_code TEXT,             -- config.ini の理由コード
    memo TEXT,                    -- 任意メモ
    changed_at TEXT DEFAULT (datetime('now'))
)
""")

con.commit()
con.close()

print("OK: t_po_due_history ready")