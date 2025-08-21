# backend/app/llm.py

import os
import requests
from app.config import settings
from app.rag import chroma_client

class LLMClient:
    """Simple LLM + RAG client for Fashion Chatbot"""

    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or settings.OPENROUTER_API_KEY
        self.model = model or settings.OPENROUTER_MODEL
        self.headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    def query(self, user_msg, top_k=3):
        """
        Perform RAG search + LLM completion
        Returns LLM response as a string
        """
        # Step 1: Retrieve relevant products from Chroma
        try:
            collection = chroma_client.get_collection("products")
            results = collection.query(
                query_texts=[user_msg],
                n_results=top_k
            )
            retrieved_docs = [d for d in results['documents'][0]] if results['documents'] else []
        except Exception as e:
            retrieved_docs = []
            print("Chroma query failed:", e)

        context_text = "\n".join(retrieved_docs) if retrieved_docs else "No specific product matches."

        # Step 2: Query LLM API
        payload = {
            "model": self.model,
            "input": f"User: {user_msg}\nContext: {context_text}\nAssistant:",
        }
        try:
            response = requests.post("https://api.openrouter.ai/v1/completions", json=payload, headers=self.headers)
            response.raise_for_status()
            answer = response.json()["completion"]
        except Exception as e:
            answer = f"Sorry, I couldn't process your request: {e}"

        return answer

# Instantiate global client
llm_client = LLMClient()
