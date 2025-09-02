import psycopg2
import chromadb
from sentence_transformers import SentenceTransformer

# -----------------------------
# 1. Connect to PostgreSQL
# -----------------------------
conn = psycopg2.connect(
    dbname="chatbot",
    user="postgres",
    password="newpassword",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()
print("Connected to DB: chatbot")

# -----------------------------
# 2. Load embedding model
# -----------------------------
print("Loading embedding model: all-MiniLM-L6-v2")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# -----------------------------
# 3. Connect to Chroma
# -----------------------------
chroma_client = chromadb.PersistentClient(path="./chroma_store")
collection = chroma_client.get_or_create_collection("ecom_data")
print("Connected to ChromaDB...\n")

# -----------------------------
# 4. Fetch data from tables
# -----------------------------
tables = ["orders", "order_items", "products", "user_preferences", "chat_logs", "users"]

for table in tables:
    try:
        cursor.execute(f"SELECT * FROM {table} LIMIT 10;")  # fetch sample
        rows = cursor.fetchall()

        print(f"Processing table: {table}")
        print(f" → {len(rows)} rows fetched")

        if len(rows) == 0:
            print(f"Skipping {table} (empty)")
            continue

        for idx, row in enumerate(rows):
            row_str = " ".join([str(x) for x in row if x is not None])  # Convert row to string
            embedding = embedder.encode(row_str).tolist()

            # Store in Chroma
            collection.add(
                ids=[f"{table}_{idx}"],
                documents=[row_str],
                embeddings=[embedding],
                metadatas=[{"table": table}]
            )

        print(f"Stored {len(rows)} rows from {table} into ChromaDB")

    except Exception as e:
        print(f" Error processing {table}: {e}")

# -----------------------------
# 5. Summary
# -----------------------------
print("\n Sync complete!")
print(f" Total vectors in ChromaDB: {collection.count()}")

# -----------------------------
# 6. Test query
# -----------------------------
print("\n Running sample query test:")
try:
    results = collection.query(
        query_texts=["Blue Jeans"],  # change keyword
        n_results=3
    )
    print("Top matches:", results)
except Exception as e:
    print("Query test failed:", e)
