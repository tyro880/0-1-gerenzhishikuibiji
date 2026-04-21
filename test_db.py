import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'knowledge.db')

if os.path.exists(db_path):
    print(f"Database exists: {db_path}")
    print(f"Size: {os.path.getsize(db_path)} bytes")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n=== Tables ===")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        print(f"- {table[0]}")
    
    print("\n=== Folders ===")
    try:
        cursor.execute("SELECT id, name, parent_id FROM folders")
        folders = cursor.fetchall()
        for f in folders:
            print(f"  {f[0]}: {f[1]} (parent: {f[2]})")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n=== Notes ===")
    try:
        cursor.execute("SELECT id, title, folder_id FROM notes WHERE is_deleted = 0")
        notes = cursor.fetchall()
        for n in notes:
            print(f"  {n[0]}: {n[1]} (folder: {n[2]})")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n=== Links ===")
    try:
        cursor.execute("SELECT id, source_id, target_id FROM links")
        links = cursor.fetchall()
        for l in links:
            print(f"  {l[0]}: {l[1]} -> {l[2]}")
    except Exception as e:
        print(f"  Error: {e}")
    
    conn.close()
else:
    print("Database not found!")
