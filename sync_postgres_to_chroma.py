import psycopg2
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.utils import embedding_functions
import os
from dotenv import load_dotenv
load_dotenv()

# 1. Connect to PostgreSQL
conn = psycopg2.connect(
    dbname=os.getenv("PG_DB"),
    user=os.getenv("PG_USER"),
    password=os.getenv("PG_PASSWORD"),
    host=os.getenv("PG_HOST"),
    port=os.getenv("PG_PORT")
)

cur = conn.cursor()

# 2. Get all table names in public schema
cur.execute("""
    SELECT table_name 
    FROM information_schema.tables 
    WHERE table_schema='public'
""")
tables = [row[0] for row in cur.fetchall()]
print(f"📌 Found tables: {tables}")

# 3. Initialize embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# 4. Initialize ChromaDB
chroma_client = chromadb.PersistentClient(path="chroma")
collection = chroma_client.get_or_create_collection(
    name="postgres_vectors",
    embedding_function=embedding_func
)

# 5. Loop through all tables and insert into Chroma
for table_name in tables:
    print(f"\n🔍 Processing table: {table_name}")
    
    df = pd.read_sql(f"SELECT * FROM {table_name};", conn)
    print(f"✅ {len(df)} rows fetched from {table_name}")
    
    # Convert each row into text
    for idx, row in df.iterrows():
        text = " ".join([str(x) for x in row.values])  # join all column values
        embedding = model.encode(text).tolist()

        collection.add(
            ids=[f"{table_name}_{idx}"],  # unique id = table + row index
            documents=[text],
            metadatas={"table": table_name}
        )

print("\n🎉 All tables stored in Chroma successfully!")

conn.close()
