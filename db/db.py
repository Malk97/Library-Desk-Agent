# db/db.py
import sqlite3
from pathlib import Path

from .create_db import init_database  

DB_DIR = Path(__file__).parent
DB_PATH = DB_DIR / "library.db"

if not DB_PATH.exists():
    print(f"🗄️ Database not found at {DB_PATH}, creating it...")
    init_database() 

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
    return conn

def execute_query(query, params=(), fetch=False):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)
    result = cur.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return result
