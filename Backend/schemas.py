from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID

# ---------- USER ----------
class UserCreate(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: UUID
    name: Optional[str] = None
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# ---------- TOKEN ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    session_id: UUID

class TokenData(BaseModel):
    sub: Optional[str] = None  # email
    jti: Optional[str] = None
    sid: Optional[str] = None

# ---------- SESSIONS ----------
class SessionOut(BaseModel):
    id: UUID
    created_at: datetime
    expires_at: Optional[datetime] = None
    is_revoked: int

    class Config:
        from_attributes = True

# ---------- PRODUCT ----------
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: UUID   # change to int if your Product model uses Integer PK
    created_at: datetime

    class Config:
        from_attributes = True

# ---------- ORDER ----------
class OrderCreate(BaseModel):
    total_amount: float

class OrderOut(BaseModel):
    id: UUID
    total_amount: float
    status: str
    products: List[ProductOut] = []   # ✅ includes list of products
