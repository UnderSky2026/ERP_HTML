import os
import sys
from pathlib import Path

# 削除対象ファイルリスト
TARGET_FILES = [
    # 1. コピー・複製ファイル
    "app - コピー.py",
    "app - コピー (2).py",
    "app copy.py",
    # 2. ルート直下の単発・一時用スクリプト
    "create_employee.py",
    "create_user.py",
    "fix_user.py",
    "check_db.py",
    "erp.bat",
    # 3. 重複している起動・環境構築バッチ
    "rebuild_venv.bat",
    "run_erp.bat",
    # 4. 個別データ検証用の使い捨てツール
    "tools/check_hold_ng_target.py",
    "tools/check_model_header.py",
    "tools/check_model_table.py",
    "tools/check_p004.py",
    "tools/check_stock_type.py",
]


def main():
    # 実行時のカレントディレクトリおよびスクリプト位置からベース位置を判定
    current_dir = Path.cwd()
    script_dir = Path(__file__).resolve().parent

    if current_dir.name == "ERP_HTML":
        base_dir = current_dir
    elif script_dir.name == "ERP_HTML":
        base_dir = script_dir
    elif (current_dir / "ERP_HTML").exists():
        base_dir = current_dir / "ERP_HTML"
    else:
        base_dir = current_dir

    print("========================================")
    print(f" 実行基準ディレクトリ: {base_dir}")
    print(" 不要ファイル削除処理を開始します")
    print("========================================")

    deleted_count = 0
    not_found_count = 0
    error_count = 0

    for rel_path in TARGET_FILES:
        target_path = (base_dir / rel_path).resolve()

        if target_path.exists():
            if target_path.is_file():
                try:
                    target_path.unlink()
                    print(f"[削除完了] {rel_path}")
                    deleted_count += 1
                except Exception as e:
                    print(f"[エラー] {rel_path} の削除に失敗: {e}")
                    error_count += 1
            else:
                print(f"[スキップ] {rel_path} はファイルではありません")
        else:
            print(f"[対象なし] {rel_path} (探索パス: {target_path})")
            not_found_count += 1

    print("========================================")
    print("処理結果:")
    print(f"  - 削除成功: {deleted_count} 件")
    print(f"  - 存在なし: {not_found_count} 件")
    print(f"  - エラー:   {error_count} 件")
    print("========================================")


if __name__ == "__main__":
    main()