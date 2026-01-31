import psycopg2
import chromadb
from sentence_transformers import SentenceTransformer

# -----------------------------
# 1. Connect to PostgreSQL
# -----------------------------
conn = psycopg2.connect(
    dbname="chatbot_db",
    user="postgres",
    password="Ktejas10",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()
print("✅ Connected to DB: chatbot_db")

# -----------------------------
# 2. Load embedding model
# -----------------------------
print("⏳ Loading embedding model: all-MiniLM-L6-v2")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# -----------------------------
# 3. Connect to Chroma
# -----------------------------
chroma_client = chromadb.PersistentClient(path="./chroma_store")
collection = chroma_client.get_or_create_collection("products")
print("✅ Connected to ChromaDB (collection: products)\n")

# -----------------------------
# 4. Fetch products
# -----------------------------
cursor.execute("""
    SELECT product_id, name, category, description, price, image_url, product_url, return_policy
    FROM products;
""")
rows = cursor.fetchall()
print(f"📦 Found {len(rows)} products in Postgres")

# -----------------------------
# 5. Store in Chroma
# -----------------------------
for idx, row in enumerate(rows):
    product_id, name, category, description, price, image_url, product_url, return_policy = row

    # Convert product to searchable text
    doc = f"{name} ({category}) - {description or ''} Price: {price}."
    if return_policy:
        doc += f" Return policy: {return_policy}."
    if product_url:
        doc += f" Buy here: {product_url}"

    # Generate embedding
    embedding = embedder.encode(doc).tolist()

    # Force all metadata to safe types
    metadata = {
        "product_id": str(product_id),
        "name": str(name) if name else "",
        "category": str(category) if category else "",
        "price": float(price) if price is not None else 0.0,
        "image_url": str(image_url) if image_url else "",
        "product_url": str(product_url) if product_url else "",
        "return_policy": str(return_policy) if return_policy else ""
    }

    # Insert into Chroma
    try:
        collection.add(
            ids=[str(product_id)],
            documents=[doc],
            embeddings=[embedding],
            metadatas=[metadata]
        )
        print(f"✅ Inserted product {name} into Chroma")
    except Exception as e:
        print(f"❌ Failed to insert product {name}: {e}")

print(f"\n📊 Total vectors in ChromaDB: {collection.count()}")

# -----------------------------
# 6. Test query
# -----------------------------
print("\n🔍 Running sample query: 'Blue Jeans'")
try:
    results = collection.query(query_texts=["Blue Jeans"], n_results=3)
    print("Top matches:", results)
except Exception as e:
    print("❌ Query test failed:", e)
