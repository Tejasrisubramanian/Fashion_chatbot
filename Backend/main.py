from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

# ✅ Import routers from Backend/routes
from Backend.routes import auth, products, orders, chat, semantic

# Initialize FastAPI app
app = FastAPI(title="Fashion E-Commerce Chatbot Backend")


# CORS settings (frontend allowed origins)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # Frontend URLs allowed
    allow_credentials=True,
    allow_methods=["*"],            # Allow all HTTP methods
    allow_headers=["*"],            # Allow all headers
)

# Root route (health check)
@app.get("/")
def root():
    return {"message": "Fashion E-Commerce Chatbot Backend is running"}

# Security (JWT / token-based auth ready)
security = HTTPBearer()

# ✅ Register routers (attached with prefixes inside each router file)
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(chat.router)
app.include_router(semantic.router)

