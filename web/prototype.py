from flask import Blueprint, render_template, request, redirect, url_for
import sqlite3
import configparser
from pathlib import Path
import os
from datetime import datetime
import json
import openpyxl

bp_prototype = Blueprint("prototype", __name__, url_prefix="/prototype")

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
# 試作機登録
# ----------------------------
@bp_prototype.route("/create", methods=["GET", "POST"])
def create():

    conn = get_conn()

    models = conn.execute("""
        SELECT
            model_id,
            product_type,
            model_name,
            serial_required
        FROM m_model
        WHERE is_active = 1
        ORDER BY product_type, model_id
    """).fetchall()

    if request.method == "POST":

        model_id = request.form["model_id"]

        model = conn.execute("""
            SELECT *
            FROM m_model
            WHERE model_id = ?
        """, (model_id,)).fetchone()

        product_type = model["product_type"]

        proto_row = conn.execute("""
            SELECT last_no
            FROM t_prototype_seq
            WHERE product_type = ?
        """, (product_type,)).fetchone()

        if proto_row:
            proto_no = proto_row["last_no"] + 1
            conn.execute("""
                UPDATE t_prototype_seq
                SET last_no = ?
                WHERE product_type = ?
            """, (proto_no, product_type))
        else:
            proto_no = 1
            conn.execute("""
                INSERT INTO t_prototype_seq(product_type,last_no)
                VALUES(?,?)
            """, (product_type, proto_no))

        prototype_no = f"{product_type}-P{proto_no:04d}"

        serial_no = None

        if int(model["serial_required"]) == 1:

            serial_row = conn.execute("""
                SELECT last_no
                FROM t_product_serial_seq
                WHERE product_type = ?
            """, (product_type,)).fetchone()

            if serial_row:
                serial_no_i = serial_row["last_no"] + 1
                conn.execute("""
                    UPDATE t_product_serial_seq
                    SET last_no = ?
                    WHERE product_type = ?
                """, (serial_no_i, product_type))
            else:
                serial_no_i = 1
                conn.execute("""
                    INSERT INTO t_product_serial_seq(product_type,last_no)
                    VALUES(?,?)
                """, (product_type, serial_no_i))

            serial_no = f"{product_type}-{serial_no_i:04d}"

        conn.execute("""
            INSERT INTO t_prototype(
                prototype_no,
                product_type,
                serial_no,
                model_id,
                created_at
            )
            VALUES(
                ?,?,?,?,
                ?
            )
        """, (
            prototype_no,
            product_type,
            serial_no,
            model_id,
            datetime.now().isoformat()
        ))

        conn.commit()
        conn.close()

        return redirect("/prototype/list")

    conn.close()

    return render_template(
        "prototype/create.html",
        models=models
    )


# ----------------------------
# 試作一覧
# ----------------------------
@bp_prototype.route("/list")
def list_view():

    conn = get_conn()

    rows = conn.execute("""
        SELECT
            prototype_no,
            product_type,
            serial_no,
            model_id,
            created_at
        FROM t_prototype
        ORDER BY created_at DESC
        LIMIT 200
    """).fetchall()

    conn.close()

    return render_template(
        "prototype/list.html",
        rows=rows
    )


# ----------------------------
# 試作使用部品
# ----------------------------
@bp_prototype.route("/view")
def view():

    prototype = request.args.get("prototype")

    conn = get_conn()

    rows = conn.execute("""
        SELECT
            part_id,
            lot_no,
            qty,
            used_at
        FROM t_lot_usage
        WHERE prototype_no = ?
        ORDER BY used_at
    """, (prototype,)).fetchall()

    conn.close()

    return render_template(
        "prototype/view.html",
        rows=rows,
        prototype=prototype
    )


# ----------------------------
# 試作検査情報（Excel解析・マッピング機能）
# ----------------------------
@bp_prototype.route("/inspection", methods=["GET", "POST"])
def inspection_view():
    prototype_no = request.args.get("prototype_no") or request.form.get("prototype_no")
    if not prototype_no:
        return redirect(url_for("prototype.list_view"))

    headers = []
    file_data_json = ""
    message = None

    conn = get_conn()

    # ① Excelファイルのアップロードと解析
    if request.method == "POST" and request.form.get("action") == "upload":
        file = request.files.get("excel_file")
        if file and file.filename.endswith((".xlsx", ".xls")):
            wb = openpyxl.load_workbook(file, data_only=True)
            sheet = wb.active
            rows = list(sheet.iter_rows(values_only=True))
            if rows:
                headers = [str(c) if c is not None else f"列{i+1}" for i, c in enumerate(rows[0])]
                data_rows = []
                for r in rows[1:]:
                    data_rows.append([str(c) if c is not None else "" for c in r])
                file_data_json = json.dumps(data_rows, ensure_ascii=False)
                message = "Excelファイルの読み込みが完了しました。項目の紐付けを指定してください。"

    # ② マッピングデータインポート（重複データはスキップ）
    if request.method == "POST" and request.form.get("action") == "import":
        data_rows = json.loads(request.form.get("file_data_json", "[]"))
        m_date_idx = request.form.get("map_inspection_date")
        m_name_idx = request.form.get("map_item_name")
        m_val_idx = request.form.get("map_val_text")
        m_unit_idx = request.form.get("map_unit")
        m_judge_idx = request.form.get("map_judge")

        inserted_count = 0
        skipped_count = 0

        for r in data_rows:
            item_name = r[int(m_name_idx)] if m_name_idx != "" and int(m_name_idx) < len(r) else ""
            if not item_name.strip():
                continue

            insp_date = r[int(m_date_idx)] if m_date_idx != "" and int(m_date_idx) < len(r) else ""
            val_text = r[int(m_val_idx)] if m_val_idx != "" and int(m_val_idx) < len(r) else ""
            unit = r[int(m_unit_idx)] if m_unit_idx != "" and int(m_unit_idx) < len(r) else ""
            judge = r[int(m_judge_idx)] if m_judge_idx != "" and int(m_judge_idx) < len(r) else ""

            # 既存データとの比較（変化・重複チェック）
            cur = conn.cursor()
            cur.execute("""
                SELECT COUNT(*) FROM t_prototype_inspection
                WHERE prototype_no = ? AND item_name = ? AND val_text = ? AND (inspection_date = ? OR inspection_date IS NULL)
            """, (prototype_no, item_name, val_text, insp_date))
            
            if cur.fetchone()[0] == 0:
                conn.execute("""
                    INSERT INTO t_prototype_inspection (prototype_no, inspection_date, item_name, val_text, unit, judge)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (prototype_no, insp_date, item_name, val_text, unit, judge))
                inserted_count += 1
            else:
                skipped_count += 1

        conn.commit()
        message = f"インポート処理完了: 新規追加 {inserted_count} 件 / 重複スキップ {skipped_count} 件"

    # 登録済みデータの取得
    cur = conn.cursor()
    cur.execute("""
        SELECT inspection_date, item_name, val_text, unit, judge, created_at
        FROM t_prototype_inspection
        WHERE prototype_no = ?
        ORDER BY id DESC
    """, (prototype_no,))
    inspections = [dict(row) for row in cur.fetchall()]
    conn.close()

    return render_template(
        "prototype/inspection.html",
        prototype_no=prototype_no,
        inspections=inspections,
        headers=headers,
        file_data_json=file_data_json,
        message=message
    )