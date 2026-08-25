import sqlite3
from pathlib import Path
import hashlib

# データベースパスの設定（プロジェクトルートのweb/erp.dbを参照）
base_dir = Path(__file__).resolve().parent.parent
db_path = base_dir / "web" / "erp.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def recreate_admin():
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    # adminユーザーを削除（既に存在する場合）
    cur.execute("DELETE FROM m_employee WHERE login_id = 'admin'")
    
    # 新しいadminユーザーを追加
    cur.execute("""
        INSERT INTO m_employee (login_id, password_hash, employee_name, role, status)
        VALUES (?, ?, ?, ?, ?)
    """, ("admin", hash_password("password"), "Administrator", "ADMIN", "ACTIVE"))
    
    conn.commit()
    conn.close()
    print("管理者ユーザー (admin / password) を作成しました。")

if __name__ == "__main__":
    recreate_admin()