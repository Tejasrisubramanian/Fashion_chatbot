# backend/routes/chat.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from Backend.db import get_db
from Backend.agent import run_agent   # Gemini agent we built

router = APIRouter(
    prefix="/chat",
    tags=["Chatbot"],
)

# ---------- RESPONSE MODELS ----------
class ProductCard(BaseModel):
    name: str
    description: str | None = None
    price: float
    category: str | None = None
    image_url: str | None = None
    product_url: str | None = None
    return_policy: str | None = None

class ChatRequest(BaseModel):
    user_query: str
    user_id: int | None = None   # optional for order/recommendation tools

class ChatResponse(BaseModel):
    answer: str
    products: list[ProductCard] = []


# ---------- CHAT ENDPOINT ----------
@router.post("/", response_model=ChatResponse)
def chat_with_bot(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Chatbot endpoint (Gemini Agentic AI):
    1. Takes user query
    2. Passes it to Gemini agent (with tool-calling)
    3. Returns structured response with answer + optional product cards
    """

    user_query = request.user_query.strip()
    if not user_query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # ✅ Run Gemini agent with DB + query
    result = run_agent(user_query=user_query, db=db, user_id=request.user_id)

    # ✅ Default safe response
    answer = result.get("answer", "Sorry, I could not understand your request.")
    products: list[ProductCard] = []

    # ✅ If the agent returned products (from search/recommend tools), map them into ProductCard
    if "products" in result and isinstance(result["products"], list):
        for item in result["products"]:
            products.append(ProductCard(
                name=item.get("name", "Unknown"),
                description=item.get("description", ""),
                price=item.get("price", 0.0),
                category=item.get("category", None),
                image_url=item.get("image_url", None),
                product_url=item.get("product_url", None),
                return_policy=item.get("return_policy", None)
            ))

    return ChatResponse(answer=answer, products=products)
