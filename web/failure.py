from flask import Blueprint, render_template, request, redirect
import sqlite3
from pathlib import Path

bp_failure = Blueprint("failure", __name__, url_prefix="/failure")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "erp.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# 不良解析登録
@bp_failure.route("/create", methods=["GET","POST"])
def create():

    conn = get_conn()

    if request.method == "POST":

        prototype_no = request.form.get("prototype_no","")
        serial_no = request.form.get("serial_no","")
        failure_type = request.form.get("failure_type","")
        symptom = request.form.get("symptom","")
        cause_analysis = request.form.get("cause_analysis","")
        action_taken = request.form.get("action_taken","")
        result = request.form.get("result","")
        analyst = request.form.get("analyst","")
        note = request.form.get("note","")

        conn.execute("""
        INSERT INTO t_failure_analysis(
            prototype_no,
            serial_no,
            failure_type,
            symptom,
            cause_analysis,
            action_taken,
            result,
            analyst,
            analyzed_at,
            note
        )
        VALUES(
            ?,?,?,?,?,?,?,?,datetime('now'),?
        )
        """,(
            prototype_no,
            serial_no,
            failure_type,
            symptom,
            cause_analysis,
            action_taken,
            result,
            analyst,
            note
        ))

        conn.commit()

        return redirect("/failure/history")

    return render_template("failure/create.html")


# 不良履歴
@bp_failure.route("/history")
def history():

    conn = get_conn()

    rows = conn.execute("""
    SELECT *
    FROM t_failure_analysis
    ORDER BY analyzed_at DESC
    """).fetchall()

    return render_template(
        "failure/history.html",
        rows=rows
    )
