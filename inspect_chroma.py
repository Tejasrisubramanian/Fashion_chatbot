import sqlite3

# Full path to your chroma.sqlite3 file
db_path = r"C:\Users\91790\Desktop\e-commerce bot\chroma\chroma.sqlite3"

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# List all tables in the database
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables in Chroma DB:", tables)

# Show first rows from embeddings table (if exists)
if ('embeddings',) in tables:
    cursor.execute("SELECT * FROM embeddings LIMIT 5;")
    rows = cursor.fetchall()
    print("\nSample embeddings data:")
    for row in rows:
        print(row)

# Show collections table (which stores metadata)
if ('collections',) in tables:
    cursor.execute("SELECT * FROM collections;")
    collections = cursor.fetchall()
    print("\nCollections:")
    for col in collections:
        print(col)

conn.close()
