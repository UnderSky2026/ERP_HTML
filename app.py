import sys
import sqlite3
from pathlib import Path
import hashlib

# ルートディレクトリをパスに追加
base_dir = Path(__file__).resolve().parent
sys.path.append(str(base_dir))

from flask import Flask, render_template, session, redirect, url_for

# Blueprintおよびモジュールのインポート
from web.core.auth import auth_bp
from web.usage.routes import bp_usage as system_usage_bp
from web.trace_bp import bp_trace
from web.core.db import get_con

# 試作管理Blueprintのインポート（追加）
try:
    from web.prototype import bp_prototype
except ImportError:
    from prototype import bp_prototype

# テンプレート参照先を web/templates に固定
app = Flask(__name__, template_folder=str(base_dir / "web" / "templates"))
app.secret_key = "erp_secret_key_placeholder"

# データベースパスの設定
db_path = str(base_dir / "erp.db").replace("\\", "/")
app.config["DB_PATH"] = db_path

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# 初回起動時のデータベース初期化および初期管理者登録処理
with app.app_context():
    conn = get_con()
    if conn:
        try:
            # テーブル作成
            conn.execute("""
            CREATE TABLE IF NOT EXISTS m_employee (
                employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                login_id TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'ACTIVE'
            );
            """)
            
            # 初期管理者（admin）が存在しない場合のみ登録
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM m_employee WHERE login_id = 'admin'")
            if cur.fetchone()[0] == 0:
                # 初期パスワードのハッシュ登録
                admin_pass_hash = hash_password("admin123")
                cur.execute("""
                    INSERT INTO m_employee (login_id, password_hash, employee_name, role, status)
                    VALUES (?, ?, ?, ?, ?)
                """, ("admin", admin_pass_hash, "Administrator", "ADMIN", "ACTIVE"))
                print("デバッグ情報: 初期管理者 (admin / admin123) を登録しました。")

            conn.commit()
            print("デバッグ情報: m_employee テーブルチェック完了")
        except sqlite3.Error as e:
            print(f"デバッグ情報: 初期化時のエラー - {e}")
        finally:
            conn.close()

@app.route("/")
def index():
    """
    メインページ
    """
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template("index.html", user_name=session.get("user_name"))

# Blueprintの登録
app.register_blueprint(auth_bp)
app.register_blueprint(system_usage_bp)
app.register_blueprint(bp_trace)
app.register_blueprint(bp_prototype)  # 試作管理の登録（追加）

if __name__ == "__main__":
    print("ERP Web running: http://127.0.0.1:5002")
    app.run(host="127.0.0.1", port=5002, debug=True)