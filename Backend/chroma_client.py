import chromadb
from chromadb.utils import embedding_functions

# Initialize ChromaDB client
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

chroma_client = chromadb.PersistentClient(path="chroma_store")

collection = chroma_client.get_or_create_collection(
    name="postgres_vectors",
    embedding_function=embedding_func
)
