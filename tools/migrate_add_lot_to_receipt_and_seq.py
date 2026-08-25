import os
import sqlite3


def _col_exists(cur, table: str, col: str) -> bool:
    cur.execute(f"PRAGMA table_info({table})")
    return any(r[1] == col for r in cur.fetchall())


def main():
    db = os.environ.get("ERP_DB", r"F:\Zドライブ\開発コード\ERP_HTML\erp.db")
    db = os.path.normpath(db)

    con = sqlite3.connect(db)
    try:
        cur = con.cursor()

        # 1) t_receipt に lot_no を追加（無ければ）
        if not _col_exists(cur, "t_receipt", "lot_no"):
            cur.execute("ALTER TABLE t_receipt ADD COLUMN lot_no TEXT")
            print("[OK] added column: t_receipt.lot_no")
        else:
            print("[SKIP] t_receipt.lot_no already exists")

        # 2) 部品別ロット採番テーブル
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS t_part_lot_seq (
                part_id TEXT PRIMARY KEY,
                last_lot_no INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        print("[OK] ensured table: t_part_lot_seq")

        con.commit()
        print("[DONE] migrate_add_lot_to_receipt_and_seq")
    finally:
        con.close()


if __name__ == "__main__":
    main()