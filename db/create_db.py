#in db/create_db.py
"""Create and initialize the SQLite database for the Library Desk Agent."""

import sqlite3
from pathlib import Path

DB_DIR = Path(__file__).parent
DB_PATH = DB_DIR / "library.db"

SQL_FILES = [
    DB_DIR / "schema_books.sql",
    DB_DIR / "schema_customers_orders.sql",
    DB_DIR / "schema_messages_tools.sql",
    DB_DIR / "seed.sql"
]

def init_database():
    """Initialize the database only if it doesn't exist"""
    
    if DB_PATH.exists():
        print(f"🗄️  Database already exists at {DB_PATH}. Leaving it untouched.")
        return

    conn = None  

    print("🗄️  Creating Library Desk Agent Database...")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Execute each SQL file
        for sql_file in SQL_FILES:
            print(f"📄 Executing {sql_file.name}...")
            with open(sql_file, 'r', encoding='utf-8') as f:
                cursor.executescript(f.read())

        conn.commit()
        print("✅ Database created and seeded successfully!")

    except Exception as e:
        print(f"❌ Error during database initialization: {e}")

        if conn is not None:
            try:
                conn.rollback()
            except Exception as rollback_err:
                print(f"⚠️  Could not rollback: {rollback_err}")
        raise

    finally:

        if conn is not None:
            try:
                conn.close()
            except Exception as close_err:
                print(f"⚠️  Could not close connection: {close_err}")

if __name__ == "__main__":
    init_database()
