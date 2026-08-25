from flask import render_template, request, redirect
from . import bp_usage
from web.core.db import get_conn

@bp_usage.route("/create", methods=["GET", "POST"])
def usage_create():

    print("★★ usage/create.py 通過 ★★")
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

    selected_model_id = request.values.get("model_id", "").strip()

    selected_model = None
    bom_rows = []
    prototype_preview = ""
    serial_preview = ""
    error_message = ""

    posted_lot_no = {}
    posted_qty = {}
    note_value = request.values.get("note", "").strip()

    if selected_model_id:
        selected_model = conn.execute("""
            SELECT *
            FROM m_model
            WHERE model_id = ?
        """, (selected_model_id,)).fetchone()

        if selected_model:
            bom_db_rows = conn.execute("""
                SELECT
                    b.id,
                    b.part_id,
                    b.qty_per_unit,
                    b.sort_no,
                    COALESCE(p.name, '') AS part_name
                FROM t_model_bom b
                LEFT JOIN m_part p
                  ON b.part_id = p.part_id
                WHERE b.model_id = ?
                ORDER BY b.sort_no, b.id
            """, (selected_model_id,)).fetchall()

            for idx, r in enumerate(bom_db_rows):
                lots = get_available_lots(conn, r["part_id"])

                max_balance = 0
                for lot in lots:
                    if lot["balance"] > max_balance:
                        max_balance = lot["balance"]

                shortage = max_balance < float(r["qty_per_unit"])

                bom_rows.append({
                    "part_id": r["part_id"],
                    "part_name": r["part_name"],
                    "qty_per_unit": float(r["qty_per_unit"]),
                    "lots": lots,
                    "max_balance": max_balance,
                    "shortage": shortage
                })

                if request.method == "POST":
                    posted_lot_no[idx] = request.form.get(f"lot_no_{idx}", "").strip()
                    posted_qty[idx] = request.form.get(f"qty_{idx}", "").strip()

            prototype_preview = get_next_display_no(
                conn,
                "t_prototype_seq",
                selected_model["product_type"]
            )

            if int(selected_model["serial_required"]) == 1:
                serial_preview = get_next_display_no(
                    conn,
                    "t_product_serial_seq",
                    selected_model["product_type"]
                )

    if request.method == "POST":
        if not selected_model:
            conn.close()
            return render_template(
                "usage/create.html",
                models=models,
                selected_model=None,
                bom_rows=[],
                prototype_preview="",
                serial_preview="",
                error_message="モデルを選択してください",
                posted_lot_no=posted_lot_no,
                posted_qty=posted_qty,
                note_value=note_value
            )

        submit_rows = []

        for i, row in enumerate(bom_rows):
            lot_no = request.form.get(f"lot_no_{i}", "").strip()
            qty_str = request.form.get(f"qty_{i}", "").strip()

            if not lot_no:
                error_message = "ロットを選択してください"
                break

            lot_exists = False
            for lot in row["lots"]:
                if lot["lot_no"] == lot_no:
                    lot_exists = True
                    break

            if not lot_exists:
                error_message = "ロットを選択してください"
                break

            try:
                qty = float(qty_str)
            except Exception:
                error_message = "入力数量が不正です"
                break

            if qty <= 0:
                error_message = "入力数量が不正です"
                break

            balance = get_lot_balance(conn, row["part_id"], lot_no)

            if balance < qty:
                error_message = "在庫数の上限を超えています"
                break

            submit_rows.append({
                "part_id": row["part_id"],
                "lot_no": lot_no,
                "qty": qty
            })

        if not error_message:
            prototype_no = issue_next_no(
                conn,
                "t_prototype_seq",
                selected_model["product_type"]
            )

            serial_no = ""
            if int(selected_model["serial_required"]) == 1:
                serial_no = issue_next_no(
                    conn,
                    "t_product_serial_seq",
                    selected_model["product_type"]
                )

                conn.execute("""
                    INSERT INTO t_product_serial(
                        serial_no,
                        prototype_no,
                        product_type,
                        created_at
                    )
                    VALUES(
                        ?, ?, ?,
                        CURRENT_TIMESTAMP
                    )
                """, (
                    serial_no,
                    prototype_no,
                    selected_model["product_type"]
                ))

            for row in submit_rows:
                conn.execute("""
                    INSERT INTO t_lot_usage(
                        prototype_no,
                        product_type,
                        serial_no,
                        part_id,
                        lot_no,
                        qty,
                        used_at,
                        note
                    )
                    VALUES(
                        ?, ?, ?, ?, ?, ?,
                        CURRENT_TIMESTAMP,
                        ?
                    )
                """, (
                    prototype_no,
                    selected_model["product_type"],
                    serial_no,
                    row["part_id"],
                    row["lot_no"],
                    row["qty"],
                    note_value
                ))

            conn.commit()
            conn.close()
            return redirect("/usage/history")

    conn.close()

    return render_template(
        "usage/create.html",
        models=models,
        selected_model=selected_model,
        bom_rows=bom_rows,
        prototype_preview=prototype_preview,
        serial_preview=serial_preview,
        error_message=error_message,
        posted_lot_no=posted_lot_no,
        posted_qty=posted_qty,
        note_value=note_value
    )


# ----------------------------
# 使用履歴
# ----------------------------



@bp_usage.route("/history")
def usage_history():
    return render_template("usage/history.html")

