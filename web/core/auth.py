from web.core.db import get_conn
from flask import Blueprint, request, redirect, session, flash, render_template, url_for
import hashlib
import sqlite3

auth_bp = Blueprint("auth", __name__)

def hash_password(password):
    """
    パスワードをSHA256でハッシュ化
    """
    return hashlib.sha256(password.encode()).hexdigest()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    ログイン処理
    """
    error = ""

    if request.method == "POST":
        login_id = (request.form.get("login_id") or "").strip()
        password = request.form.get("password") or ""
        password_hash = hash_password(password)

        conn = get_conn()
        if conn is None:
            error = "データベース接続に失敗しました。"
            flash(error, "danger")
            return render_template("login.html", error=error)

        row = None
        try:
            cur = conn.execute("""
                SELECT employee_id, role, employee_name
                FROM m_employee
                WHERE login_id = ?
                  AND password_hash = ?
                  AND status = 'ACTIVE'
            """, (login_id, password_hash))
            row = cur.fetchone()
        except sqlite3.Error as e:
            error = f"データベースエラーが発生しました: {e}"
            flash(error, "danger")
        finally:
            if conn:
                conn.close()

        if row:
            session["user_id"] = row["employee_id"]
            session["role"] = row["role"]
            session["user_name"] = row["employee_name"]
            flash("ログインに成功しました！", "success")
            return redirect("/")
        else:
            if not error:
                error = "ログインIDまたはパスワードが間違っています。"
                flash(error, "danger")

    return render_template("login.html", error=error)

@auth_bp.route("/logout")
def logout():
    """
    ログアウト処理
    """
    session.clear()
    flash("ログアウトしました", "info")
    return redirect(url_for("auth.login"))