from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

from app.routes import auth, products, orders, chat

app = FastAPI()
@app.get("/")
def root():
    return {"message": "Fashion E-Commerce Chatbot Backend is running"}

security = HTTPBearer()
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(chat.router)


