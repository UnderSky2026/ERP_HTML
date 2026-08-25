from flask import Blueprint, request, redirect, render_template
import sqlite3
from pathlib import Path
import configparser

bp_bom_position = Blueprint("bom_position", __name__, url_prefix="/master/bom_position")

BASE_DIR = Path(__file__).resolve().parent.parent

cfg = configparser.ConfigParser()
cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

DB_PATH = BASE_DIR / cfg.get("DB", "path", fallback="erp.db")


def get_con():
    con = sqlite3.connect(DB_PATH, timeout=5)
    con.row_factory = sqlite3.Row
    return con


@bp_bom_position.route("/", methods=["GET", "POST"])
def index():

    con = get_con()
    cur = con.cursor()

    if request.method == "POST":

        pos_code = request.form.get("pos_code", "").strip()
        pos_name = request.form.get("pos_name", "").strip()

        if pos_code == "" or pos_name == "":
            con.close()
            return redirect("/master/bom_position/?error=必須項目")

        try:
            cur.execute("""
                INSERT INTO m_bom_position(pos_code,pos_name)
                VALUES (?,?)
            """, (pos_code, pos_name))

            con.commit()

        except sqlite3.IntegrityError:
            pass

        con.close()

        return redirect("/master/bom_position/")

    rows = cur.execute("""
        SELECT pos_code,pos_name
        FROM m_bom_position
        ORDER BY pos_code
    """).fetchall()

    con.close()

    return render_template(
        "bom_position.html",
        rows=rows
    )
