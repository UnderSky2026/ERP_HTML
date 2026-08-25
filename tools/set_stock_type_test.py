import sqlite3
con = sqlite3.connect("erp.db")

# 1件目 → HOLD
con.execute("""
UPDATE t_receipt
SET stock_type='HOLD'
WHERE receipt_id = (
    SELECT receipt_id FROM t_receipt LIMIT 1
)
""")

# 2件目 → NG（存在すれば）
con.execute("""
UPDATE t_receipt
SET stock_type='NG'
WHERE receipt_id = (
    SELECT receipt_id FROM t_receipt LIMIT 1 OFFSET 1
)
""")

con.commit()
print("OK")
con.close()
