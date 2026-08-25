from __future__ import annotations
from web.core.db import get_con

# =====================================
# import
# =====================================
from flask import Blueprint, render_template, request, redirect, session
import sqlite3
from datetime import datetime, date
import configparser
from pathlib import Path
import os
from jinja2 import TemplateNotFound

# =====================================
# Blueprint
# =====================================
bp_po = Blueprint("po", __name__, url_prefix="/po")

# =====================================
# project root / default DB path
# ERP_HTML/web/po.py -> ERP_HTML
# =====================================
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = str(BASE_DIR / "erp.db")

# =====================================
# config.ini load
# DB path is fixed by config.ini
# =====================================
cfg = configparser.ConfigParser()
cfg.read(str(BASE_DIR / "config.ini"), encoding="utf-8")

WARN_DAYS = int(cfg.get("po_alert", "warn_days", fallback="7"))
DANGER_DAYS = int(cfg.get("po_alert", "danger_days", fallback="14"))
QTY_DECIMALS = int(cfg.get("ui", "qty_decimals", fallback="0"))


# =====================================
# DB path
# - use config.ini only
# - if relative path, resolve from project root
# =====================================
def _db_path() -> str:
    if cfg.has_option("database", "path"):
        db_path = (cfg.get("database", "path") or "").strip()
        if db_path:
            if os.path.isabs(db_path):
                return os.path.normpath(db_path)
            return os.path.normpath(str(BASE_DIR / db_path))
    return os.path.normpath(DEFAULT_DB_PATH)


# =====================================
# DB connect
# =====================================
def _connect():
    con = get_con()
    con.row_factory = sqlite3.Row
    return con


# =====================================
# role
# =====================================
def _is_admin() -> bool:
    return session.get("role") == "admin"


# =====================================
# supplier display
# general user: supplier name only
# admin: supplier_id + supplier name
# =====================================
def _supplier_display(supplier_id: str, supplier_name: str) -> str:
    sid = (supplier_id or "").strip()
    sname = (supplier_name or "").strip()

    if _is_admin():
        if sid and sname:
            return f"{sid} {sname}"
        return sid or sname

    return sname or sid


# =====================================
# date parse
# =====================================
def _parse_ymd(s: str):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return None


# =====================================
# validate YYYY-MM-DD
# =====================================
def _valid_date(s: str) -> bool:
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return True
    except Exception:
        return False


# =====================================
# days to due
# =====================================
def _days_to_due(due_date_str: str):
    d = _parse_ymd(due_date_str)
    if not d:
        return None
    return (d - date.today()).days


# =====================================
# due reason list from config.ini
# =====================================
def _load_due_reasons() -> list[dict]:
    items: list[dict] = []
    if cfg.has_section("po_due_reason"):
        for code, label in cfg.items("po_due_reason"):
            items.append({"code": code, "label": label})
    items.sort(key=lambda x: x["code"])
    return items


# =====================================
# generate PO number
# format: YYYYMMDD-0001
# =====================================
def _generate_po_no(con: sqlite3.Connection, po_date_ymd: str) -> str:
    prefix = po_date_ymd.replace("-", "")
    row = con.execute(
        "SELECT COUNT(*) FROM t_po WHERE po_no LIKE ?",
        (f"{prefix}-%",),
    ).fetchone()
    n = int(row[0] or 0) + 1
    return f"{prefix}-{n:04d}"


# =====================================
# safe next url
# =====================================
def _safe_next_url(next_url: str | None) -> str | None:
    if not next_url:
        return None
    next_url = next_url.strip()
    if not next_url.startswith("/"):
        return None
    if next_url.startswith("//"):
        return None
    if "://" in next_url:
        return None
    return next_url


# =====================================
# received qty for PO
# void receipt is excluded
# =====================================
def _received_qty(con: sqlite3.Connection, po_no: str) -> float:
    row = con.execute(
        """
        SELECT COALESCE(SUM(qty), 0)
        FROM t_receipt
        WHERE po_no = ?
          AND is_void = 0
        """,
        (po_no,),
    ).fetchone()
    return float(row[0] or 0.0)


# =====================================
# ensure PO edit history table
# migration未実行でも edit 機能が落ちないようにする
# =====================================
def _ensure_po_edit_history_table(con: sqlite3.Connection) -> None:
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS t_po_edit_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_no TEXT NOT NULL,
            old_part_id TEXT,
            new_part_id TEXT,
            old_qty REAL,
            new_qty REAL,
            old_requested_date TEXT,
            new_requested_date TEXT,
            changed_at TEXT
        )
        """
    )


# =====================================
# PO create
# =====================================
@bp_po.route("/create", methods=["GET", "POST"])
def create_po():
    con = _connect()
    try:
        if request.method == "POST":
            supplier_id = (request.form.get("supplier_id") or "").strip()
            part_id = (request.form.get("part_id") or "").strip()
            qty_raw = (request.form.get("qty") or "").strip()
            po_date = (request.form.get("po_date") or date.today().strftime("%Y-%m-%d")).strip()
            requested_date = (request.form.get("requested_date") or "").strip() or None

            errors: list[str] = []

            if not supplier_id:
                errors.append("仕入先は必須です。")

            if not part_id:
                errors.append("部品は必須です。")

            if not po_date or not _valid_date(po_date):
                errors.append("発注日の形式が不正です（YYYY-MM-DD）。")

            try:
                qty = float(qty_raw)
            except Exception:
                qty = -1

            if qty <= 0:
                errors.append("発注数は 0 より大きい値を入力してください。")

            if requested_date and (not _valid_date(requested_date)):
                errors.append("希望納期の形式が不正です（YYYY-MM-DD）。")

            suppliers = con.execute(
                "SELECT supplier_id, name AS supplier_name FROM m_supplier ORDER BY supplier_id"
            ).fetchall()

            parts = con.execute(
                "SELECT part_id, name AS part_name FROM m_part ORDER BY part_id"
            ).fetchall()

            if errors:
                try:
                    return render_template(
                        "po/create.html",
                        suppliers=suppliers,
                        parts=parts,
                        qty_decimals=QTY_DECIMALS,
                        errors=errors,
                        form={
                            "supplier_id": supplier_id,
                            "part_id": part_id,
                            "qty": qty_raw,
                            "po_date": po_date,
                            "requested_date": requested_date or "",
                        },
                    )
                except TemplateNotFound:
                    return (
                        "<br>".join(errors)
                        + "<br><a href='/po/list'>PO一覧へ</a>"
                    ), 400

            po_no = _generate_po_no(con, po_date)

            con.execute(
                """
                INSERT INTO t_po
                (po_no, po_date, supplier_id, part_id, qty, requested_date, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    po_no,
                    po_date,
                    supplier_id,
                    part_id,
                    qty,
                    requested_date,
                    datetime.now().isoformat(),
                ),
            )
            con.commit()
            return redirect(f"/po/view/{po_no}")

        suppliers = con.execute(
            "SELECT supplier_id, name AS supplier_name FROM m_supplier ORDER BY supplier_id"
        ).fetchall()

        parts = con.execute(
            "SELECT part_id, name AS part_name FROM m_part ORDER BY part_id"
        ).fetchall()

        try:
            return render_template(
                "po/create.html",
                suppliers=suppliers,
                parts=parts,
                qty_decimals=QTY_DECIMALS,
                errors=[],
                form={
                    "supplier_id": "",
                    "part_id": "",
                    "qty": "",
                    "po_date": date.today().strftime("%Y-%m-%d"),
                    "requested_date": "",
                },
            )
        except TemplateNotFound:
            html = [
                "<h1>PO作成</h1>",
                "<form method='post'>",
                f"発注日 <input name='po_date' type='date' value='{date.today().strftime('%Y-%m-%d')}'><br>",
                "仕入先 <select name='supplier_id'>"
                + "".join(
                    [
                        f"<option value='{s['supplier_id']}'>{s['supplier_id']} {s['supplier_name']}</option>"
                        for s in suppliers
                    ]
                )
                + "</select><br>",
                "部品 <select name='part_id'>"
                + "".join(
                    [
                        f"<option value='{p['part_id']}'>{p['part_id']} {p['part_name']}</option>"
                        for p in parts
                    ]
                )
                + "</select><br>",
                "希望納期 <input name='requested_date' type='date'><br>",
                "発注数 <input name='qty' type='number' step='1' min='1'><br>",
                "<button type='submit'>作成</button>",
                "</form>",
                "<br><a href='/po/list'>PO一覧へ</a>",
            ]
            return "\n".join(html)

    finally:
        con.close()


# =====================================
# PO view
# =====================================
@bp_po.route("/view/<po_no>")
def view_po(po_no: str):
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT
                p.po_no,
                p.po_date,
                p.supplier_id,
                COALESCE(s.name, '') AS supplier_name,
                p.part_id,
                COALESCE(m.name, '') AS part_name,
                p.qty,
                p.requested_date,
                p.expected_receipt_date,
                p.created_at
            FROM t_po p
            LEFT JOIN m_supplier s
              ON p.supplier_id = s.supplier_id
            LEFT JOIN m_part m
              ON p.part_id = m.part_id
            WHERE p.po_no = ?
            """,
            (po_no,),
        ).fetchone()

        if not row:
            return redirect("/po/list")

        received_qty = _received_qty(con, po_no)
        ordered_qty = float(row["qty"] or 0.0)
        remaining_qty = ordered_qty - received_qty

        if received_qty <= 0:
            status = "未入荷"
        elif received_qty < ordered_qty:
            status = "一部入荷"
        else:
            status = "完納"

        due_date = row["expected_receipt_date"] or row["requested_date"] or ""
        days_to_due = _days_to_due(due_date) if due_date else None
        is_overdue = bool(days_to_due is not None and days_to_due < 0)

        supplier_id = row["supplier_id"] or ""
        supplier_name = row["supplier_name"] or ""

        po = {
            "po_no": row["po_no"],
            "po_date": row["po_date"] or "",
            "supplier_id": supplier_id,
            "supplier_name": supplier_name,
            "supplier_display": _supplier_display(supplier_id, supplier_name),
            "part_id": row["part_id"] or "",
            "part_name": row["part_name"] or "",
            "qty": ordered_qty,
            "requested_date": row["requested_date"] or "",
            "expected_receipt_date": row["expected_receipt_date"] or "",
            "created_at": row["created_at"] or "",
            "received_qty": received_qty,
            "remaining_qty": remaining_qty,
            "status": status,
            "due_date": due_date,
            "days_to_due": days_to_due,
            "is_overdue": is_overdue,
        }

        try:
            return render_template("po/view.html", po=po)
        except TemplateNotFound:
            html = [
                "<h1>PO詳細</h1>",
                f"<div><strong>PO番号:</strong> {po['po_no']}</div>",
                f"<div><strong>発注日:</strong> {po['po_date']}</div>",
                f"<div><strong>仕入先:</strong> {po['supplier_display']}</div>",
                f"<div><strong>部品:</strong> {po['part_id']} {po['part_name']}</div>",
                f"<div><strong>発注数:</strong> {po['qty']}</div>",
                f"<div><strong>入荷数:</strong> {po['received_qty']}</div>",
                f"<div><strong>残数:</strong> {po['remaining_qty']}</div>",
                f"<div><strong>状態:</strong> {po['status']}</div>",
                f"<div><strong>希望納期:</strong> {po['requested_date']}</div>",
                f"<div><strong>回答納期:</strong> {po['expected_receipt_date']}</div>",
                f"<div><strong>基準納期:</strong> {po['due_date']}</div>",
                f"<div><strong>納期まで日数:</strong> {'' if po['days_to_due'] is None else po['days_to_due']}</div>",
                f"<div><strong>遅延:</strong> {'YES' if po['is_overdue'] else 'NO'}</div>",
                "<br>",
                f"<a href='/receipt/create?po_no={po['po_no']}'>入荷登録</a><br>",
                f"<a href='/po/due/{po['po_no']}?next=/po/view/{po['po_no']}'>納期更新</a><br>",
                f"<a href='/po/edit/{po['po_no']}?next=/po/view/{po['po_no']}'>編集</a><br>",
                "<a href='/po/list'>PO一覧へ戻る</a>",
            ]
            return "\n".join(html)

    finally:
        con.close()


# =====================================
# PO list
# =====================================
@bp_po.route("/list")
def list_po():
    con = _connect()

    rows = con.execute(
        """
        SELECT
            p.po_no,
            p.po_date,
            p.requested_date,
            p.expected_receipt_date,
            p.supplier_id,
            COALESCE(s.name, '') AS supplier_name,
            p.part_id,
            p.qty AS ordered_qty,
            COALESCE(SUM(CASE WHEN r.is_void = 0 THEN r.qty ELSE 0 END), 0) AS received_qty,
            (p.qty - COALESCE(SUM(CASE WHEN r.is_void = 0 THEN r.qty ELSE 0 END), 0)) AS remaining_qty,
            CASE
                WHEN COALESCE(SUM(CASE WHEN r.is_void = 0 THEN r.qty ELSE 0 END), 0) = 0 THEN '未入荷'
                WHEN COALESCE(SUM(CASE WHEN r.is_void = 0 THEN r.qty ELSE 0 END), 0) < p.qty THEN '一部入荷'
                ELSE '完納'
            END AS status
        FROM t_po p
        LEFT JOIN m_supplier s
          ON p.supplier_id = s.supplier_id
        LEFT JOIN t_receipt r
          ON p.po_no = r.po_no
        GROUP BY
            p.po_no,
            p.po_date,
            p.requested_date,
            p.expected_receipt_date,
            p.supplier_id,
            s.name,
            p.part_id,
            p.qty,
            p.created_at
        ORDER BY p.created_at DESC
        """
    ).fetchall()

    con.close()

    result = []
    for r in rows:
        requested = r["requested_date"]
        confirmed = r["expected_receipt_date"]

        due = confirmed if confirmed else requested
        days_to_due = _days_to_due(due) if due else None
        is_overdue = True if (days_to_due is not None and days_to_due < 0) else False

        supplier_id = r["supplier_id"] or ""
        supplier_name = r["supplier_name"] or ""

        result.append(
            {
                "po_no": r["po_no"],
                "po_date": r["po_date"],
                "requested_date": requested if requested else "",
                "expected_receipt_date": confirmed if confirmed else "",
                "due_date": due if due else "",
                "days_since": days_to_due if days_to_due is not None else "",
                "is_overdue": is_overdue,
                "supplier_id": supplier_id,
                "supplier_name": supplier_name,
                "supplier_display": _supplier_display(supplier_id, supplier_name),
                "part_id": r["part_id"],
                "ordered_qty": r["ordered_qty"],
                "received_qty": r["received_qty"],
                "remaining_qty": r["remaining_qty"],
                "status": r["status"],
            }
        )

    return render_template(
        "po/list.html",
        rows=result,
        warn_days=WARN_DAYS,
        danger_days=DANGER_DAYS,
    )


# =====================================
# due date update
# =====================================
@bp_po.route("/due/<po_no>", methods=["GET", "POST"])
def due_update(po_no: str):
    next_url = request.args.get("next") or "/po/list"
    reasons = _load_due_reasons()
    reason_codes = {r["code"] for r in reasons}

    con = _connect()
    try:
        po = con.execute(
            """
            SELECT
                po_no,
                po_date,
                supplier_id,
                part_id,
                qty,
                requested_date,
                expected_receipt_date
            FROM t_po
            WHERE po_no = ?
            """,
            (po_no,),
        ).fetchone()

        if not po:
            return redirect("/po/list")

        if request.method == "POST":
            due_date = (request.form.get("due_date") or "").strip()
            reason_code = (request.form.get("reason_code") or "").strip()
            memo = (request.form.get("memo") or "").strip()

            errors: list[str] = []

            if not due_date:
                errors.append("回答納期は必須です。")
            elif not _valid_date(due_date):
                errors.append("回答納期の形式が不正です（YYYY-MM-DD）。")

            if not reason_code:
                errors.append("理由は必須です。")
            elif reason_codes and (reason_code not in reason_codes):
                errors.append("理由コードが不正です（config.ini の定義外）。")

            if errors:
                history = con.execute(
                    """
                    SELECT id, po_no, due_date, reason_code, memo, changed_at
                    FROM t_po_due_history
                    WHERE po_no = ?
                    ORDER BY id DESC
                    """,
                    (po_no,),
                ).fetchall()

                return render_template(
                    "po/due.html",
                    po=po,
                    reasons=reasons,
                    history=history,
                    next_url=next_url,
                    errors=errors,
                    form={
                        "due_date": due_date,
                        "reason_code": reason_code,
                        "memo": memo,
                    },
                )

            con.execute(
                """
                INSERT INTO t_po_due_history (po_no, due_date, reason_code, memo)
                VALUES (?, ?, ?, ?)
                """,
                (po_no, due_date, reason_code, memo),
            )

            con.execute(
                """
                UPDATE t_po
                SET expected_receipt_date = ?
                WHERE po_no = ?
                """,
                (due_date, po_no),
            )

            con.commit()
            return redirect(next_url)

        history = con.execute(
            """
            SELECT id, po_no, due_date, reason_code, memo, changed_at
            FROM t_po_due_history
            WHERE po_no = ?
            ORDER BY id DESC
            """,
            (po_no,),
        ).fetchall()

        form = {
            "due_date": po["expected_receipt_date"] or "",
            "reason_code": "",
            "memo": "",
        }

        return render_template(
            "po/due.html",
            po=po,
            reasons=reasons,
            history=history,
            next_url=next_url,
            errors=[],
            form=form,
        )

    finally:
        con.close()


# =====================================
# PO edit
# only when received_qty = 0
# editable:
# - part_id
# - qty
# - requested_date
# =====================================
@bp_po.route("/edit/<po_no>", methods=["GET", "POST"])
def edit_po(po_no: str):
    next_url = _safe_next_url(request.args.get("next")) or "/po/list"

    con = _connect()
    try:
        po = con.execute(
            """
            SELECT po_no, po_date, supplier_id, part_id, qty, requested_date, expected_receipt_date
            FROM t_po
            WHERE po_no = ?
            """,
            (po_no,),
        ).fetchone()

        if not po:
            return redirect("/po/list")

        received_qty = _received_qty(con, po_no)

        if received_qty > 0:
            return (
                "<h2>入荷済みのため編集できません</h2>"
                "<a href='/po/list'>PO一覧へ戻る</a>"
            ), 400

        parts = con.execute(
            "SELECT part_id, name AS part_name FROM m_part ORDER BY part_id"
        ).fetchall()

        if request.method == "POST":
            part_id = (request.form.get("part_id") or "").strip()
            qty_raw = (request.form.get("qty") or "").strip()
            requested_date = (request.form.get("requested_date") or "").strip()
            requested_date_val = requested_date if requested_date else None

            errors: list[str] = []

            if not part_id:
                errors.append("部品は必須です。")

            try:
                qty = float(qty_raw)
            except Exception:
                qty = -1

            if qty <= 0:
                errors.append("数量は 0 より大きい値を入力してください。")

            if requested_date and (not _valid_date(requested_date)):
                errors.append("希望納期の形式が不正です（YYYY-MM-DD）。")

            if errors:
                html = [
                    f"<h1>PO編集 {po_no}</h1>",
                    "<div style='color:red;'><ul>",
                ]
                for e in errors:
                    html.append(f"<li>{e}</li>")
                html += [
                    "</ul></div>",
                    "<form method='post'>",
                    "<div>部品</div>",
                    "<select name='part_id'>",
                ]

                for p in parts:
                    selected = "selected" if p["part_id"] == part_id else ""
                    html.append(
                        f"<option value='{p['part_id']}' {selected}>{p['part_id']} {p['part_name']}</option>"
                    )

                html += [
                    "</select>",
                    "<div>数量</div>",
                    f"<input type='number' step='1' min='1' name='qty' value='{qty_raw}'>",
                    "<div>希望納期</div>",
                    f"<input type='date' name='requested_date' value='{requested_date}'>",
                    "<br><br>",
                    "<button type='submit'>更新</button>",
                    "</form>",
                    "<br>",
                    f"<a href='{next_url}'>戻る</a>",
                ]
                return "\n".join(html), 400

            _ensure_po_edit_history_table(con)

            con.execute(
                """
                INSERT INTO t_po_edit_history
                (
                    po_no,
                    old_part_id,
                    new_part_id,
                    old_qty,
                    new_qty,
                    old_requested_date,
                    new_requested_date,
                    changed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    po_no,
                    po["part_id"],
                    part_id,
                    po["qty"],
                    qty,
                    po["requested_date"],
                    requested_date_val,
                    datetime.now().isoformat(),
                ),
            )

            con.execute(
                """
                UPDATE t_po
                SET part_id = ?,
                    qty = ?,
                    requested_date = ?
                WHERE po_no = ?
                """,
                (
                    part_id,
                    qty,
                    requested_date_val,
                    po_no,
                ),
            )

            con.commit()
            return redirect(next_url)

        html = [
            f"<h1>PO編集 {po_no}</h1>",
            f"<div>発注日: {po['po_date']}</div>",
            f"<div>仕入先: {po['supplier_id']}</div>",
            "<div style='margin-top:12px;'>未入荷のため編集可能です。</div>",
            "<form method='post'>",
            "<div style='margin-top:12px;'>部品</div>",
            "<select name='part_id'>",
        ]

        for p in parts:
            selected = "selected" if p["part_id"] == po["part_id"] else ""
            html.append(
                f"<option value='{p['part_id']}' {selected}>{p['part_id']} {p['part_name']}</option>"
            )

        html += [
            "</select>",
            "<div style='margin-top:12px;'>数量</div>",
            f"<input type='number' step='1' min='1' name='qty' value='{po['qty']}'>",
            "<div style='margin-top:12px;'>希望納期</div>",
            f"<input type='date' name='requested_date' value='{po['requested_date'] or ''}'>",
            "<br><br>",
            "<button type='submit'>更新</button>",
            "</form>",
            "<br>",
            f"<a href='{next_url}'>戻る</a>",
        ]

        return "\n".join(html)

    finally:
        con.close()



