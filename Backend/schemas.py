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


# ---------- ADDRESS ----------
class AddressBase(BaseModel):
    address_line: str
    city: str
    state: str
    pincode: str
    phone: str
    is_default: Optional[bool] = True


class AddressCreate(AddressBase):
    pass


class AddressOut(AddressBase):
    id: UUID

    class Config:
        from_attributes = True


# ---------- PRODUCT ----------
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    image_url: Optional[str] = None
    product_url: Optional[str] = None
    return_policy: Optional[str] = "7-day return available"


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    product_id: UUID
    class Config:
        from_attributes = True


# ---------- ORDER ----------
class OrderCreate(BaseModel):
    product_id: UUID
    address_id: UUID
    total_amount: float
    payment_method: str = "COD"


class OrderOut(BaseModel):
    id: UUID
    total_amount: float
    status: str
    payment_method: str
    payment_status: str
    created_at: datetime
    product: Optional[ProductOut] = None
    address: Optional[AddressOut] = None

    class Config:
        from_attributes = True
