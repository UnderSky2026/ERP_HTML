import os
import sqlite3

def column_exists(cur, table: str, col: str) -> bool:
    cur.execute(f"PRAGMA table_info({table})")
    return any(r[1] == col for r in cur.fetchall())

def main():
    db_path = os.environ.get("ERP_DB", os.path.join("ERP_HTML", "erp.db"))
    db_path = os.path.normpath(db_path)

    con = sqlite3.connect(db_path)
    try:
        cur = con.cursor()

        if not column_exists(cur, "t_po", "expected_receipt_date"):
            cur.execute("ALTER TABLE t_po ADD COLUMN expected_receipt_date TEXT")
            con.commit()
            print("[OK] added t_po.expected_receipt_date")
        else:
            print("[SKIP] t_po.expected_receipt_date already exists")

    finally:
        con.close()

if __name__ == "__main__":
    main()