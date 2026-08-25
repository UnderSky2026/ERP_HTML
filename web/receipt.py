from flask import Blueprint, render_template, request, redirect
import sqlite3
from pathlib import Path

bp_receipt = Blueprint("receipt", __name__, url_prefix="/receipt")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"

def get_conn():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


@bp_receipt.route("/create", methods=["GET","POST"], strict_slashes=False)
def create():

    conn = get_conn()

    po_no = request.args.get("po_no", "").strip()
    message = ""
    po = None

    # --- PO取得 ---
    if po_no:
        po = conn.execute("""
            SELECT *
            FROM t_po
            WHERE po_no = ?
        """, (po_no,)).fetchone()

    if request.method == "POST":

        po_no = request.form.get("po_no", "").strip()

        po = conn.execute("""
            SELECT *
            FROM t_po
            WHERE po_no = ?
        """, (po_no,)).fetchone()

        if not po:
            return "POが存在しない", 400

        part_id = po["part_id"]
        qty = float(request.form.get("qty") or 0)

        # --- ロット採番 ---
        row = conn.execute("""
            SELECT last_lot_no
            FROM t_part_lot_seq
            WHERE part_id = ?
        """, (part_id,)).fetchone()

        if row:
            last_lot_no = row["last_lot_no"] + 1
            conn.execute("""
                UPDATE t_part_lot_seq
                SET last_lot_no = ?, updated_at = CURRENT_TIMESTAMP
                WHERE part_id = ?
            """, (last_lot_no, part_id))
        else:
            last_lot_no = 1
            conn.execute("""
                INSERT INTO t_part_lot_seq(part_id, last_lot_no)
                VALUES (?, ?)
            """, (part_id, last_lot_no))

        lot_no = f"L{part_id[-3:]}{str(last_lot_no).zfill(4)}"

        # --- 入荷登録 ---
        conn.execute("""
            INSERT INTO t_receipt(
                po_no,
                part_id,
                lot_no,
                qty,
                receipt_date
            )
            VALUES (?, ?, ?, ?, date('now'))
        """, (po_no, part_id, lot_no, qty))

        # --- 在庫反映 ---
        row = conn.execute("""
            SELECT qty
            FROM t_stock
            WHERE part_id = ? AND lot_no = ?
        """, (part_id, lot_no)).fetchone()

        if row:
            conn.execute("""
                UPDATE t_stock
                SET qty = qty + ?
                WHERE part_id = ? AND lot_no = ?
            """, (qty, part_id, lot_no))
        else:
            conn.execute("""
                INSERT INTO t_stock(part_id, lot_no, qty)
                VALUES (?, ?, ?)
            """, (part_id, lot_no, qty))

        conn.commit()
        message = "登録しました"

    return render_template(
        "receipt/create.html",
        po=po,
        po_no=po_no,
        message=message
    )


@bp_receipt.route("/history")
def history():
    conn = get_conn()

    rows = conn.execute("""
    SELECT rowid as id, *
    FROM t_receipt
    ORDER BY rowid DESC
    """).fetchall()

    return render_template("receipt/history.html", rows=rows)


@bp_receipt.route("/close/<int:id>")
def close(id):
    conn = get_conn()

    conn.execute("""
    UPDATE t_receipt
    SET status='CLOSED'
    WHERE rowid=?
    """,(id,))

    conn.commit()
    return redirect("/receipt/history")


