from fastapi import APIRouter
from ..chroma_client import collection

router = APIRouter(prefix="/semantic", tags=["Semantic Search"])

@router.get("/search")
def semantic_search(query: str, n_results: int = 3):
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    return results
