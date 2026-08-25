from flask import Blueprint, render_template, request, redirect
import sqlite3
import configparser
from pathlib import Path
import os
from datetime import datetime

bp_brazing = Blueprint("brazing", __name__, url_prefix="/brazing")

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = str(BASE_DIR / "erp.db")


def get_conn():
    cfg = configparser.ConfigParser()
    cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

    db_path = (cfg.get("database", "path", fallback="") or "").strip()

    if db_path:
        if not os.path.isabs(db_path):
            db_path = str(BASE_DIR / db_path)
    else:
        db_path = DEFAULT_DB_PATH

    conn = sqlite3.connect(os.path.normpath(db_path))
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------
# ろう付け登録
# ----------------------------
@bp_brazing.route("/create", methods=["GET", "POST"])
def create():

    conn = get_conn()

    selected = request.args.get("prototype")

    prototypes = conn.execute("""
        SELECT prototype_no
        FROM t_prototype
        ORDER BY created_at DESC
        LIMIT 50
    """).fetchall()

    if request.method == "POST":

        prototype_no = request.form["prototype_no"]
        step_no = request.form["step_no"]
        machine_id = request.form["machine_id"]
        pattern_no = request.form["pattern_no"]
        temperature = request.form["temperature"]
        vacuum = request.form["vacuum"]
        time_sec = request.form["time_sec"]
        operator = request.form["operator"]

        conn.execute("""
            INSERT INTO t_brazing(
                prototype_no,
                step_no,
                machine_id,
                pattern_no,
                temperature,
                vacuum,
                time_sec,
                operator,
                created_at
            )
            VALUES(
                ?,?,?,?,?,?,?,?,
                ?
            )
        """, (
            prototype_no,
            step_no,
            machine_id,
            pattern_no,
            temperature,
            vacuum,
            time_sec,
            operator,
            datetime.now().isoformat()
        ))

        conn.commit()
        conn.close()

        return redirect("/brazing/history?prototype=" + prototype_no)

    conn.close()

    return render_template(
        "brazing/create.html",
        prototypes=prototypes,
        selected=selected
    )


# ----------------------------
# ろう付け履歴
# ----------------------------
@bp_brazing.route("/history")
def history():

    prototype = request.args.get("prototype")

    conn = get_conn()

    if prototype:

        rows = conn.execute("""
            SELECT
                id,
                prototype_no,
                step_no,
                machine_id,
                pattern_no,
                temperature,
                vacuum,
                time_sec,
                operator,
                created_at
            FROM t_brazing
            WHERE prototype_no = ?
            ORDER BY created_at DESC
        """, (prototype,)).fetchall()

    else:

        rows = conn.execute("""
            SELECT
                id,
                prototype_no,
                step_no,
                machine_id,
                pattern_no,
                temperature,
                vacuum,
                time_sec,
                operator,
                created_at
            FROM t_brazing
            ORDER BY created_at DESC
            LIMIT 200
        """).fetchall()

    conn.close()

    return render_template(
        "brazing/history.html",
        rows=rows
    )
