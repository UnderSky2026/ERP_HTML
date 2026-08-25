import sqlite3
from datetime import datetime

con = sqlite3.connect("erp.db")

con.execute("""
CREATE TABLE IF NOT EXISTS m_employee (
    employee_id TEXT PRIMARY KEY,
    employee_name TEXT NOT NULL,
    login_id TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    created_at TEXT NOT NULL
)
""")

con.commit()
con.close()

print("m_employee created")