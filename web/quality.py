from flask import Blueprint, render_template, request, redirect
import sqlite3
from pathlib import Path

bp_quality = Blueprint("quality", __name__, url_prefix="/quality")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# =========================
# 検査登録
# =========================

@bp_quality.route("/create", methods=["GET","POST"])
def create():

    conn = get_conn()

    if request.method == "POST":

        prototype_no = request.form.get("prototype_no","")
        serial_no = request.form.get("serial_no","")
        inspection_type = request.form.get("inspection_type","")
        result = request.form.get("result","")
        measured_value = request.form.get("measured_value","")
        judge = request.form.get("judge","")
        inspector = request.form.get("inspector","")
        note = request.form.get("note","")

        conn.execute("""
        INSERT INTO t_quality_inspection(
            prototype_no,
            serial_no,
            inspection_type,
            result,
            measured_value,
            judge,
            inspector,
            inspected_at,
            note
        )
        VALUES(
            ?,?,?,?,?,?,?,datetime('now'),?
        )
        """,(
            prototype_no,
            serial_no,
            inspection_type,
            result,
            measured_value,
            judge,
            inspector,
            note
        ))

        conn.commit()

        return redirect("/quality/history")

    return render_template("quality/create.html")


# =========================
# 検査履歴
# =========================

@bp_quality.route("/history")
def history():

    conn = get_conn()

    rows = conn.execute("""
    SELECT *
    FROM t_quality_inspection
    ORDER BY inspected_at DESC
    """).fetchall()

    return render_template(
        "quality/history.html",
        rows=rows
    )


# =========================
# 検査検索
# =========================

@bp_quality.route("/search")
def search():

    prototype_no = request.args.get("prototype_no","")
    serial_no = request.args.get("serial_no","")

    conn = get_conn()

    sql = """
    SELECT *
    FROM t_quality_inspection
    WHERE 1=1
    """

    params = []

    if prototype_no:
        sql += " AND prototype_no = ?"
        params.append(prototype_no)

    if serial_no:
        sql += " AND serial_no = ?"
        params.append(serial_no)

    sql += " ORDER BY inspected_at DESC"

    rows = conn.execute(sql,params).fetchall()

    return render_template(
        "quality/search.html",
        rows=rows,
        prototype_no=prototype_no,
        serial_no=serial_no
    )
