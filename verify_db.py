import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'knowledge.db')

if os.path.exists(db_path):
    print("Database file exists:", db_path)
    print("File size:", os.path.getsize(db_path), "bytes")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n=== Database Tables ===")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    for table in tables:
        print("  -", table[0])
    
    required_tables = ['folders', 'notes', 'tags', 'links', 'note_tags']
    missing = []
    table_names = [t[0] for t in tables]
    for t in required_tables:
        if t not in table_names:
            missing.append(t)
    
    if missing:
        print("\nMISSING TABLES:", missing)
    else:
        print("\nAll required tables exist:", required_tables)
    
    print("\n=== Folders ===")
    try:
        cursor.execute("SELECT id, name, parent_id FROM folders ORDER BY id")
        folders = cursor.fetchall()
        for f in folders:
            print(f"  {f[0]}: {f[1]} (parent: {f[2]})")
        print("  Total:", len(folders), "folders")
    except Exception as e:
        print("  Error:", e)
    
    print("\n=== Notes ===")
    try:
        cursor.execute("SELECT id, title, folder_id FROM notes WHERE is_deleted = 0 ORDER BY id")
        notes = cursor.fetchall()
        for n in notes:
            print(f"  {n[0]}: {n[1]} (folder: {n[2]})")
        print("  Total:", len(notes), "notes")
    except Exception as e:
        print("  Error:", e)
    
    print("\n=== Links ===")
    try:
        cursor.execute("SELECT id, source_id, target_id FROM links ORDER BY id")
        links = cursor.fetchall()
        for l in links:
            print(f"  {l[0]}: {l[1]} -> {l[2]}")
        print("  Total:", len(links), "links")
    except Exception as e:
        print("  Error:", e)
    
    print("\n=== Tags ===")
    try:
        cursor.execute("SELECT id, name FROM tags ORDER BY id")
        tags = cursor.fetchall()
        for t in tags:
            print(f"  {t[0]}: {t[1]}")
        print("  Total:", len(tags), "tags")
    except Exception as e:
        print("  Error:", e)
    
    print("\n=== FTS5 Virtual Tables ===")
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'")
        fts_tables = cursor.fetchall()
        for t in fts_tables:
            print("  -", t[0])
    except Exception as e:
        print("  Check error:", e)
    
    conn.close()
    print("\nDatabase verification complete!")
else:
    print("Database file NOT FOUND!")
