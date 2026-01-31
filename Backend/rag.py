import chromadb
import os

# Get project root (one level up from Backend)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROMA_PATH = r"C:\Users\kavi teju\OneDrive\Desktop\ecom-chatbot\chroma_store"
print(f"📂 Using Chroma path: {CHROMA_PATH}")

# Persistent Chroma client
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection("products")
