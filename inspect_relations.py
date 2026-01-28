
import sqlite3
import os

user_id = "100496698758779304655"
db_path = os.path.expandvars(rf'%LOCALAPPDATA%\Google\DriveFS\{user_id}\metadata_sqlite_db')

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    targets = ['stable_parents', 'roots']
    for target in targets:
        print(f"\n--- Columns in '{target}' ---")
        cursor.execute(f"PRAGMA table_info({target})")
        columns = cursor.fetchall()
        for col in columns:
            print(f"Name: {col[1]}, Type: {col[2]}")
            
        print(f"\n--- First 5 rows of '{target}' ---")
        cursor.execute(f"SELECT * FROM {target} LIMIT 5")
        rows = cursor.fetchall()
        for row in rows:
            print(f"  {row}")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
