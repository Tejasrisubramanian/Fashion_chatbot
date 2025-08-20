from .db import SessionLocal
from .models import Product
from sentence_transformers import SentenceTransformer
import chromadb

def reindex_products(db):
    """
    Create embeddings for all products and store in Chroma DB
    """
    print("🔹 Reindexing products in Chroma DB...")
    
    # Chroma client
    from fastapi import FastAPI
    app = FastAPI()
    client = chromadb.PersistentClient(path="/app/chroma_data")
    collection_name = "products"
    if collection_name not in [c.name for c in client.list_collections()]:
        collection = client.create_collection(name=collection_name)
    else:
        collection = client.get_collection(name=collection_name)

    # Load products from DB
    products = db.query(Product).all()
    
    # Use a sentence transformer for embeddings
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    for p in products:
        text = f"{p.name}. {p.category}. {p.description or ''}"
        embedding = model.encode(text).tolist()
        # Add to Chroma DB
        collection.add(
            ids=[str(p.product_id)],
            metadatas=[{"name": p.name, "category": p.category}],
            embeddings=[embedding]
        )
    print(f"✅ Reindexed {len(products)} products")
