import sqlite3
import os

db_path = 'marketmind_v4.db'
if not os.path.exists(db_path):
    print(f"Error: {db_path} not found")
else:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    print("Tables found:")
    for t in sorted(tables):
        print(f"- {t}")
    conn.close()
