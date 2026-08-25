from flask import Blueprint, render_template, request, redirect
import sqlite3
from pathlib import Path
import configparser
from urllib.parse import quote

bp_model_header = Blueprint("model_header", __name__, url_prefix="/model_header")

BASE_DIR = Path(__file__).resolve().parent.parent

cfg = configparser.ConfigParser()
cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

DB_PATH = BASE_DIR / cfg.get("DB", "path", fallback="erp.db")


def get_con():
    return sqlite3.connect(DB_PATH, timeout=5)


@bp_model_header.route("/list")
def list_header():
    error = request.args.get("error", "")
    con = get_con()
    try:
        cur = con.cursor()
        cur.execute("""
            SELECT header_code, name
            FROM m_model_header
            WHERE TRIM(IFNULL(header_code, '')) <> ''
            ORDER BY header_code
        """)
        rows = cur.fetchall()
    finally:
        con.close()

    return render_template("model_header_list.html", rows=rows, error=error)


@bp_model_header.route("/create", methods=["POST"])
def create_header():
    header_code = request.form.get("header_code", "").strip().upper()
    name = request.form.get("name", "").strip()

    if header_code == "":
        return redirect("/model_header/list?error=" + quote("コードは必須です"))
    if name == "":
        return redirect("/model_header/list?error=" + quote("名称は必須です"))

    con = get_con()
    try:
        cur = con.cursor()
        cur.execute("""
            INSERT INTO m_model_header(header_code, name)
            VALUES (?, ?)
        """, (header_code, name))
        con.commit()
        return redirect("/model_header/list")

    except sqlite3.IntegrityError:
        con.rollback()
        return redirect("/model_header/list?error=" + quote("そのコードは既に登録されています"))

    except sqlite3.OperationalError:
        con.rollback()
        return redirect("/model_header/list?error=" + quote("DB使用中です。少し待って再実行してください"))

    finally:
        con.close()


@bp_model_header.route("/edit/<header_code>")
def edit_header(header_code):
    error = request.args.get("error", "")

    con = get_con()
    try:
        cur = con.cursor()
        cur.execute("""
            SELECT header_code, name
            FROM m_model_header
            WHERE header_code = ?
        """, (header_code,))
        row = cur.fetchone()

        cur.execute("""
            SELECT header_code, name
            FROM m_model_header
            WHERE TRIM(IFNULL(header_code, '')) <> ''
            ORDER BY header_code
        """)
        rows = cur.fetchall()
    finally:
        con.close()

    if row is None:
        return redirect("/model_header/list?error=" + quote("対象データが見つかりません"))

    return render_template(
        "model_header_list.html",
        rows=rows,
        error=error,
        edit_row=row
    )


@bp_model_header.route("/update", methods=["POST"])
def update_header():
    old_header_code = request.form.get("old_header_code", "").strip().upper()
    header_code = request.form.get("header_code", "").strip().upper()
    name = request.form.get("name", "").strip()

    if old_header_code == "":
        return redirect("/model_header/list?error=" + quote("更新対象が不正です"))
    if header_code == "":
        return redirect(f"/model_header/edit/{old_header_code}?error=" + quote("コードは必須です"))
    if name == "":
        return redirect(f"/model_header/edit/{old_header_code}?error=" + quote("名称は必須です"))

    con = get_con()
    try:
        cur = con.cursor()
        cur.execute("""
            UPDATE m_model_header
            SET header_code = ?, name = ?
            WHERE header_code = ?
        """, (header_code, name, old_header_code))
        con.commit()
        return redirect("/model_header/list")

    except sqlite3.IntegrityError:
        con.rollback()
        return redirect(f"/model_header/edit/{old_header_code}?error=" + quote("そのコードは既に登録されています"))

    except sqlite3.OperationalError:
        con.rollback()
        return redirect(f"/model_header/edit/{old_header_code}?error=" + quote("DB使用中です。少し待って再実行してください"))

    finally:
        con.close()
