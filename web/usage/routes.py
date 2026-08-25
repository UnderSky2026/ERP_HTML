from flask import Blueprint, render_template, request
import sqlite3
from datetime import date
from config import load_settings

bp_usage = Blueprint("usage", __name__)


# ----------------------------
# 共通DB接続
# ----------------------------
def get_conn():
    settings = load_settings()
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------
# ロット残数
# ----------------------------
def get_lot_balance(conn, part_id, lot_no):
    r = conn.execute("""
        SELECT COALESCE(SUM(qty), 0)
        FROM t_receipt
        WHERE part_id = ? AND lot_no = ? AND is_void = 0
    """, (part_id, lot_no)).fetchone()

    receipt_qty = float(r[0] or 0)

    u = conn.execute("""
        SELECT COALESCE(SUM(qty), 0)
        FROM t_lot_usage
        WHERE part_id = ? AND lot_no = ?
    """, (part_id, lot_no)).fetchone()

    used_qty = float(u[0] or 0)

    return receipt_qty - used_qty


# ----------------------------
# 使用可能ロット
# ----------------------------
def get_available_lots(conn, part_id):
    rows = conn.execute("""
        SELECT
            lot_no,
            MIN(receipt_date) AS first_receipt_date
        FROM t_receipt
        WHERE part_id = ? AND is_void = 0
        GROUP BY lot_no
        ORDER BY first_receipt_date, lot_no
    """, (part_id,)).fetchall()

    result = []

    for r in rows:
        balance = get_lot_balance(conn, part_id, r["lot_no"])

        if balance > 0:
            result.append({
                "lot_no": r["lot_no"],
                "balance": balance,
                "receipt_date": r["first_receipt_date"],
                "recommend": 1 if len(result) == 0 else 0
            })

    return result


# ----------------------------
# 在庫画面
# ----------------------------
@bp_usage.route("/usage/trace")
def trace_lot():
    conn = get_conn()

    lot_no = (request.args.get("lot_no") or "").strip()
    rows = []

    if lot_no:
        rows = conn.execute("""
            SELECT
                u.prototype_no,
                u.product_type,
                u.serial_no,
                u.part_id,
                u.lot_no,
                u.qty,
                u.used_at,
                r.po_no,
                r.receipt_date,
                s.name AS supplier_name
            FROM t_lot_usage u
            LEFT JOIN t_receipt r
              ON u.part_id = r.part_id
             AND u.lot_no = r.lot_no
            LEFT JOIN t_po p
              ON r.po_no = p.po_no
            LEFT JOIN m_supplier s
              ON p.supplier_id = s.supplier_id
            WHERE u.lot_no = ?
            ORDER BY u.used_at DESC, u.id DESC
        """, (lot_no,)).fetchall()

    conn.close()

    return render_template(
        "usage/trace.html",
        prototype_no=f"LOT {lot_no}" if lot_no else "LOT",
        rows=rows
    )


# ----------------------------
# トレーサビリティ
# ----------------------------
@bp_usage.route("/trace/<prototype_no>")
def trace_prototype(prototype_no):
    conn = get_conn()

    rows = conn.execute("""
        SELECT
            u.prototype_no,
            u.product_type,
            u.serial_no,
            u.part_id,
            u.lot_no,
            u.qty,
            u.used_at,
            r.po_no,
            r.receipt_date,
            s.name AS supplier_name
        FROM t_lot_usage u
        LEFT JOIN t_receipt r
          ON u.part_id = r.part_id
         AND u.lot_no = r.lot_no
        LEFT JOIN t_po p
          ON r.po_no = p.po_no
        LEFT JOIN m_supplier s
          ON p.supplier_id = s.supplier_id
        WHERE u.prototype_no = ?
        ORDER BY u.part_id, u.lot_no
    """, (prototype_no,)).fetchall()

    conn.close()

    return render_template(
        "usage/trace.html",
        prototype_no=prototype_no,
        rows=rows
    )


# ----------------------------
# usage一覧
# ----------------------------
@bp_usage.route("/usage/list")
def usage_list():
    conn = get_conn()

    rows = conn.execute("""
        SELECT part_id, lot_no, qty, created_at
        FROM t_lot_usage
        ORDER BY created_at DESC
        LIMIT 100
    """).fetchall()

    conn.close()

    return render_template(
        "usage/list.html",
        rows=rows
    )