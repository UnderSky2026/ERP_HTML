from flask import Blueprint, render_template, request, redirect
import sqlite3
import configparser
from pathlib import Path
import os
from datetime import datetime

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
