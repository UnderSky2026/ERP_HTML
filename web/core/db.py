import sqlite3
from pathlib import Path

# データベースファイルのパス：ルートディレクトリ（web/core/db.py から2つ上）の erp.db を指す
BASE_DIR = Path(__file__).resolve().parent.parent.parent  # ルートフォルダ
DEFAULT_DB_PATH = str(BASE_DIR / "erp.db").replace("\\", "/")

print(f"デバッグ情報: データベースファイルのパスは {DEFAULT_DB_PATH} です。")

def get_con():
    """
    データベース接続関数
    """
    try:
        conn = sqlite3.connect(DEFAULT_DB_PATH)
        conn.row_factory = sqlite3.Row  # 辞書形式で行を返す
        return conn
    except sqlite3.Error as e:
        print(f"デバッグ情報: データベース接続エラー - {e}")
        return None

# 互換性のため
get_conn = get_con