from flask import Blueprint, render_template, request
import sqlite3
import configparser
from pathlib import Path
import os

bp_serial = Blueprint("serial", __name__, url_prefix="/serial")

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = str(BASE_DIR / "erp.db")


def get_conn():
    config = configparser.ConfigParser()
    config.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

    db_path = (config.get("database", "path", fallback="") or "").strip()

    if db_path:
        if not os.path.isabs(db_path):
            db_path = str(BASE_DIR / db_path)
    else:
        db_path = DEFAULT_DB_PATH

    conn = sqlite3.connect(os.path.normpath(db_path))
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------
# シリアル候補API（オートコンプリート）
# ----------------------------
@bp_serial.route("/api/suggest")
def serial_suggest():

    q = (request.args.get("q") or "").strip()

    rows = []

    if q:

        conn = get_conn()

        rows = conn.execute("""
            SELECT DISTINCT serial_no
            FROM t_lot_usage
            WHERE serial_no LIKE ?
            ORDER BY serial_no
            LIMIT 10
        """, (q + "%",)).fetchall()

        conn.close()

    return {
        "items": [r["serial_no"] for r in rows]
    }


# ----------------------------
# シリアル検索
# ----------------------------
@bp_serial.route("/search")
def search():

    serial_no = (request.args.get("serial_no") or "").strip()

    rows = []

    if serial_no:

        conn = get_conn()

        rows = conn.execute("""
            SELECT
                u.prototype_no,
                u.product_type,
                u.serial_no,
                u.part_id,
                p.name AS part_name,
                u.lot_no,
                u.qty,
                u.used_at,
                r.po_no,
                r.receipt_date,
                s.name AS supplier_name
            FROM t_lot_usage u
            LEFT JOIN m_part p
              ON u.part_id = p.part_id
            LEFT JOIN t_receipt r
              ON u.part_id = r.part_id
             AND u.lot_no = r.lot_no
            LEFT JOIN t_po po
              ON r.po_no = po.po_no
            LEFT JOIN m_supplier s
              ON po.supplier_id = s.supplier_id
            WHERE u.serial_no = ?
            ORDER BY u.part_id, u.lot_no
        """, (serial_no,)).fetchall()

        conn.close()

    return render_template(
        "serial/search.html",
        serial_no=serial_no,
        rows=rows
    )
