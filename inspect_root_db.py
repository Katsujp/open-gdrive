
import sqlite3
import os

db_path = os.path.expandvars(r'%LOCALAPPDATA%\Google\DriveFS\root_preference_sqlite.db')

if not os.path.exists(db_path):
    print(f"Database not found at: {db_path}")
    exit(1)

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print("Tables found:")
    for table in tables:
        print(f"- {table[0]}")
        
        # Simple dump of first few rows for each table to find clues
        print(f"  Content of {table[0]}:")
        try:
            cursor.execute(f"SELECT * FROM {table[0]} LIMIT 5")
            rows = cursor.fetchall()
            for row in rows:
                print(f"    {row}")
        except Exception as e:
            print(f"    Error reading table: {e}")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
