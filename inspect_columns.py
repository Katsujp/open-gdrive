
import sqlite3
import os

user_id = "100496698758779304655"
db_path = os.path.expandvars(rf'%LOCALAPPDATA%\Google\DriveFS\{user_id}\metadata_sqlite_db')

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Clearly list columns for 'items'
    print(f"--- Columns in 'items' table ---")
    cursor.execute("PRAGMA table_info(items)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"Name: {col[1]}, Type: {col[2]}")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
