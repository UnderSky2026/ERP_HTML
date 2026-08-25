from flask import Blueprint, request, redirect, render_template
import sqlite3
from pathlib import Path
import configparser

bp_bom = Blueprint("bom", __name__, url_prefix="/bom")

BASE_DIR = Path(__file__).resolve().parent.parent

cfg = configparser.ConfigParser()
cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

DB_PATH = BASE_DIR / cfg.get("DB", "path", fallback="erp.db")


def get_con():
    con = sqlite3.connect(DB_PATH, timeout=5)
    con.row_factory = sqlite3.Row
    return con


@bp_bom.route("/", methods=["GET", "POST"])
def bom_index():
    error = request.args.get("error", "")
    model_id = request.args.get("model_id", "").strip()

    con = get_con()
    cur = con.cursor()

    if request.method == "POST":
        model_id = request.form.get("model_id", "").strip()
        pos_code = request.form.get("pos_code", "").strip()
        part_no = request.form.get("part_no", "").strip()
        qty = request.form.get("qty", "").strip()

        if model_id == "":
            con.close()
            return redirect("/bom?error=対象製品必須")
        if pos_code == "":
            con.close()
            return redirect(f"/bom?model_id={model_id}&error=ポジション必須")
        if part_no == "":
            con.close()
            return redirect(f"/bom?model_id={model_id}&error=構成部品必須")
        if qty == "":
            con.close()
            return redirect(f"/bom?model_id={model_id}&error=数量必須")

        try:
            qty_val = float(qty)
        except ValueError:
            con.close()
            return redirect(f"/bom?model_id={model_id}&error=数量は数値")

        try:
            cur.execute("""
                INSERT INTO m_bom (model_id, pos_code, part_no, qty)
                VALUES (?, ?, ?, ?)
            """, (model_id, pos_code, part_no, qty_val))
            con.commit()
            con.close()
            return redirect(f"/bom?model_id={model_id}")
        except sqlite3.IntegrityError:
            con.close()
            return redirect(f"/bom?model_id={model_id}&error=同じ部品は登録済み")

    models = cur.execute("""
        SELECT model_id, model_name
        FROM m_model
        ORDER BY model_id
    """).fetchall()

    positions = cur.execute("""
        SELECT pos_code, pos_name
        FROM m_bom_position
        ORDER BY pos_code
    """).fetchall()

    parts = cur.execute("""
        SELECT part_no, part_name
        FROM t_part
        WHERE status = 'ACTIVE'
        ORDER BY part_no
    """).fetchall()

    selected_model_name = ""
    if model_id != "":
        row = cur.execute("""
            SELECT model_name
            FROM m_model
            WHERE model_id = ?
        """, (model_id,)).fetchone()
        if row:
            selected_model_name = row["model_name"]

    rows = []
    if model_id != "":
        rows = cur.execute("""
            SELECT
                b.bom_id,
                b.model_id,
                b.pos_code,
                bp.pos_name,
                b.part_no,
                p.part_name,
                b.qty
            FROM m_bom b
            LEFT JOIN m_bom_position bp ON b.pos_code = bp.pos_code
            LEFT JOIN t_part p ON b.part_no = p.part_no
            WHERE b.model_id = ?
            ORDER BY b.pos_code, b.part_no
        """, (model_id,)).fetchall()

    con.close()

    return render_template(
        "bom.html",
        error=error,
        model_id=model_id,
        models=models,
        positions=positions,
        parts=parts,
        rows=rows,
        selected_model_name=selected_model_name
    )


@bp_bom.route("/delete/<int:bom_id>", methods=["POST"])
def bom_delete(bom_id):
    model_id = request.form.get("model_id", "").strip()

    con = get_con()
    cur = con.cursor()
    cur.execute("DELETE FROM m_bom WHERE bom_id = ?", (bom_id,))
    con.commit()
    con.close()

    return redirect(f"/bom?model_id={model_id}")
