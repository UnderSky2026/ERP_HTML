import os
import sqlite3


def column_exists(cur, table, column):
    cur.execute(f"PRAGMA table_info({table})")
    return any(r[1] == column for r in cur.fetchall())


def main():

    db = os.environ.get("ERP_DB", r"F:\Zドライブ\開発コード\ERP_HTML\erp.db")
    db = os.path.normpath(db)

    con = sqlite3.connect(db)
    cur = con.cursor()

    if not column_exists(cur, "t_po", "requested_date"):
        cur.execute(
            "ALTER TABLE t_po ADD COLUMN requested_date TEXT"
        )
        print("[OK] added column requested_date")

    con.commit()
    con.close()

    print("[DONE]")


if __name__ == "__main__":
    main()