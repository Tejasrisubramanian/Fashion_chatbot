from pydantic import BaseModel, EmailStr
from typing import List

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ProductBase(BaseModel):
    name: str
    category: str
    price: float
    stock_qty: int

class ProductOut(ProductBase):
    id: str
    class Config:
        orm_mode = True

class OrderCreate(BaseModel):
    total_amount: float

class OrderOut(BaseModel):
    id: str
    total_amount: float
    status: str
    class Config:
        orm_mode = True

