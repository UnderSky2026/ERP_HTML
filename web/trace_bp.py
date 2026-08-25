from flask import Blueprint, request, render_template
import sqlite3
from pathlib import Path

bp_trace = Blueprint("trace", __name__, url_prefix="/trace")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"


def get_db():
    return sqlite3.connect(DB_PATH)


@bp_trace.route("/view")
def trace_view():

    serial = request.args.get("serial_no")
    lot = request.args.get("lot_no")

    con = get_db()
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    prototype = None
    parts = []
    brazing = []
    quality = []
    failure = []
    research = []

    if serial:

        cur.execute("""
        SELECT *
        FROM t_prototype
        WHERE serial_no=?
        """, (serial,))
        prototype = cur.fetchone()

        cur.execute("""
        SELECT *
        FROM t_lot_usage
        WHERE serial_no=?
        """, (serial,))
        parts = cur.fetchall()

        cur.execute("""
        SELECT *
        FROM t_brazing
        WHERE serial_no=?
        """, (serial,))
        brazing = cur.fetchall()

        cur.execute("""
        SELECT *
        FROM t_quality
        WHERE serial_no=?
        """, (serial,))
        quality = cur.fetchall()

        cur.execute("""
        SELECT *
        FROM t_failure
        WHERE serial_no=?
        """, (serial,))
        failure = cur.fetchall()

        cur.execute("""
        SELECT *
        FROM t_research
        WHERE serial_no=?
        """, (serial,))
        research = cur.fetchall()

    if lot:

        cur.execute("""
        SELECT *
        FROM t_lot_usage
        WHERE lot_no=?
        """, (lot,))
        parts = cur.fetchall()

    con.close()

    return render_template(
        "trace/view.html",
        serial=serial,
        lot=lot,
        prototype=prototype,
        parts=parts,
        brazing=brazing,
        quality=quality,
        failure=failure,
        research=research
    )
