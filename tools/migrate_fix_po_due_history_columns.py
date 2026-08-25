import os
import sqlite3


def _col_exists(cur, table: str, col: str) -> bool:
    cur.execute(f"PRAGMA table_info({table})")
    return any(r[1] == col for r in cur.fetchall())


def main():
    db_path = os.environ.get("ERP_DB", r"F:\Zドライブ\開発コード\ERP_HTML\erp.db")
    db_path = os.path.normpath(db_path)

    con = sqlite3.connect(db_path)
    try:
        cur = con.cursor()

        # テーブルが無い場合は作る（最新版）
        cur.execute("""
        CREATE TABLE IF NOT EXISTS t_po_due_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_no TEXT NOT NULL,
            due_date TEXT,
            reason_code TEXT,
            memo TEXT,
            changed_at TEXT DEFAULT (datetime('now'))
        )
        """)

        # 既存テーブルが古い場合に備え、足りない列だけ足す
        if not _col_exists(cur, "t_po_due_history", "reason_code"):
            cur.execute("ALTER TABLE t_po_due_history ADD COLUMN reason_code TEXT")
            print("[OK] added column: reason_code")

        if not _col_exists(cur, "t_po_due_history", "memo"):
            cur.execute("ALTER TABLE t_po_due_history ADD COLUMN memo TEXT")
            print("[OK] added column: memo")

        if not _col_exists(cur, "t_po_due_history", "changed_at"):
            cur.execute("ALTER TABLE t_po_due_history ADD COLUMN changed_at TEXT")
            print("[OK] added column: changed_at")
            # 既存行があれば NULL のままでもOK（表示は空になる）

        con.commit()
        print("[OK] migrate_fix_po_due_history_columns done")
    finally:
        con.close()


if __name__ == "__main__":
    main()