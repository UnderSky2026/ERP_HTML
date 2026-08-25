import pathlib

p = pathlib.Path("web/app.py")

t = p.read_text(encoding="utf-8")

bad = """
try:
                    model_id = next_model_id(header_code)
                    con = get_con()
                    cur = con.cursor()
                cur.execute("""
"""

if "product_type" not in t:
    print("修正対象が見つかりません")
    exit()

t = t.replace(
"""try:
                    model_id = next_model_id(header_code)
                    con = get_con()
                    cur = con.cursor()
                cur.execute(""",
"""try:
                    model_id = next_model_id(header_code)

                    con = get_con()
                    cur = con.cursor()

                    cur.execute("""
)

p.write_text(t, encoding="utf-8")

print("app.py 修正完了")