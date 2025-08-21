# backend/app/rag.py

from app.models import Product
from app.db import SessionLocal
import chromadb
from chromadb.config import Settings as ChromaSettings

# Initialize Chroma client
chroma_client = chromadb.PersistentClient(path="./chroma_data")

def reindex_products(db):
    """Reindex all products into Chroma for semantic search"""
    collection_name = "products"
    
    # Check if collection exists
    try:
        collection = chroma_client.get_collection(collection_name)
    except:
        collection = chroma_client.create_collection(name=collection_name)

    # Clear existing entries
    collection.delete(where={})

    # Add products to Chroma
    products = db.query(Product).all()
    for product in products:
        collection.add(
            ids=[product.id],
            metadatas=[{
                "name": product.name,
                "category": product.category,
                "price": product.price,
                "stock_qty": product.stock_qty
            }],
            documents=[f"{product.name} - {product.category} - ₹{product.price}"]
        )
