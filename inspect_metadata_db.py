
import sqlite3
import os

# Set the user ID found in the previous step
user_id = "100496698758779304655"
db_path = os.path.expandvars(rf'%LOCALAPPDATA%\Google\DriveFS\{user_id}\metadata_sqlite_db')

if not os.path.exists(db_path):
    print(f"Database not found at: {db_path}")
    exit(1)

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    print(f"--- Analyzing {db_path} ---")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print("Tables found:")
    for table in tables:
        print(f"- {table[0]}")

    # Inspect 'items' table if it exists (common in DriveFS)
    target_tables = ['items', 'local_entry', 'entry', 'files']
    for target in target_tables:
        if (target,) in tables:
            print(f"\n--- Schema of '{target}' table ---")
            cursor.execute(f"PRAGMA table_info({target})")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            print(f"\n--- First 3 rows of '{target}' ---")
            try:
                cursor.execute(f"SELECT * FROM {target} LIMIT 3")
                rows = cursor.fetchall()
                for row in rows:
                    print(f"  {row}")
            except Exception as e:
                print(f"  Error reading rows: {e}")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
