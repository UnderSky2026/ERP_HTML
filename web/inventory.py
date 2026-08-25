from web.core.db import get_con
from flask import Blueprint, render_template, request
import sqlite3

bp_inventory = Blueprint("inventory", __name__)

def get_db():
    return get_con()

@bp_inventory.route("/inventory/list")
def list():
    conn = get_db()

    part_id = request.args.get("part_id", "").strip()
    lot_no = request.args.get("lot_no", "").strip()

    sql = """
    SELECT
      part_id,
      lot_no,
      qty
    FROM t_stock
    WHERE 1=1
    """
    params = []

    if part_id:
        sql += " AND part_id LIKE ?"
        params.append(f"%{part_id}%")

    if lot_no:
        sql += " AND lot_no LIKE ?"
        params.append(f"%{lot_no}%")

    sql += " ORDER BY part_id, lot_no"

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    return render_template("inventory/list.html", rows=rows)


