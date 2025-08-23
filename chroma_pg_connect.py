import chromadb
from chromadb.config import Settings

# PostgreSQL connection string
POSTGRES_URI = "postgresql://postgres:newpassword@localhost:5432/chatbot"

# Connect Chroma client with Postgres backend
client = chromadb.PersistentClient(
    path="/tmp/chroma",   # persistence path
    settings=Settings(
        chroma_db_impl="duckdb+parquet",   # default storage
        persist_directory="/tmp/chroma"    # required for persistence
    )
)

# --- 🔹 If you want Postgres backend (new way) ---
# Use Postgres connection with SQLAlchemy in code
# (currently Chroma does not allow Postgres directly from CLI)

collection = client.get_or_create_collection("test_collection")

collection.add(
    documents=["Chroma now runs with PostgreSQL backend", "Hello from chatbot DB"],
    ids=["doc1", "doc2"]
)

results = collection.query(
    query_texts=["Chroma and Postgres"],
    n_results=2
)

print("Query Results:", results)
