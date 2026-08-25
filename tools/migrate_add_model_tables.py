import sqlite3
import configparser

# ----------------------------
# config.ini からDB取得
# ----------------------------
config = configparser.ConfigParser()
config.read("config.ini", encoding="utf-8")

db_path = config["database"]["path"]

conn = sqlite3.connect(db_path)
cur = conn.cursor()


# ----------------------------
# 製品マスタ
# ----------------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS m_model(
    model_id TEXT PRIMARY KEY,
    product_type TEXT NOT NULL,
    model_name TEXT,
    serial_required INTEGER DEFAULT 1,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")


# ----------------------------
# BOM
# ----------------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS t_model_bom(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id TEXT NOT NULL,
    part_id TEXT NOT NULL,
    qty_per_unit REAL NOT NULL,
    sort_no INTEGER DEFAULT 0
)
""")


# ----------------------------
# シリアル連番
# ----------------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS t_product_serial_seq(
    product_type TEXT PRIMARY KEY,
    last_no INTEGER DEFAULT 0,
    updated_at TEXT
)
""")


# ----------------------------
# 試作番号連番
# ----------------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS t_prototype_seq(
    product_type TEXT PRIMARY KEY,
    last_no INTEGER DEFAULT 0,
    updated_at TEXT
)
""")


conn.commit()
conn.close()

print("OK: model tables created")