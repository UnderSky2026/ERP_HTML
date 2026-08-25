from flask import Blueprint, render_template, request, redirect
import sqlite3
from pathlib import Path

bp_research = Blueprint("research", __name__, url_prefix="/research")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# 研究データ登録
@bp_research.route("/create", methods=["GET","POST"])
def create():

    conn = get_conn()

    if request.method == "POST":

        prototype_no = request.form.get("prototype_no","")
        serial_no = request.form.get("serial_no","")
        research_type = request.form.get("research_type","")
        parameter_name = request.form.get("parameter_name","")
        parameter_value = request.form.get("parameter_value","")
        test_condition = request.form.get("test_condition","")
        result = request.form.get("result","")
        researcher = request.form.get("researcher","")
        note = request.form.get("note","")

        conn.execute("""
        INSERT INTO t_research_data(
            prototype_no,
            serial_no,
            research_type,
            parameter_name,
            parameter_value,
            test_condition,
            result,
            researcher,
            tested_at,
            note
        )
        VALUES(
            ?,?,?,?,?,?,?,?,datetime('now'),?
        )
        """,(
            prototype_no,
            serial_no,
            research_type,
            parameter_name,
            parameter_value,
            test_condition,
            result,
            researcher,
            note
        ))

        conn.commit()

        return redirect("/research/history")

    return render_template("research/create.html")


# 研究履歴
@bp_research.route("/history")
def history():

    conn = get_conn()

    rows = conn.execute("""
    SELECT *
    FROM t_research_data
    ORDER BY tested_at DESC
    """).fetchall()

    return render_template(
        "research/history.html",
        rows=rows
    )
