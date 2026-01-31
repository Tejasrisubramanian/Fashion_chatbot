from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from uuid import UUID

from Backend import models, schemas
from Backend.db import get_db
from Backend.rag import collection  # ✅ Chroma integration

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

# ---------- CREATE PRODUCT (Admin/Seeding only) ----------
@router.post("/", response_model=schemas.ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """
    Add a new product (admin/seed purpose).
    Also syncs the product into Chroma DB for semantic search.
    """
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    # ✅ Sync product into Chroma with full metadata
    try:
        collection.add(
            ids=[str(db_product.product_id)],
            documents=[f"{db_product.name} - {db_product.description}"],
            metadatas=[{
                "product_id": str(db_product.product_id),
                "name": db_product.name,
                "description": db_product.description,
                "price": db_product.price,
                "category": db_product.category,
                "url": db_product.product_url,
                "image": db_product.image_url,
                "return_policy": db_product.return_policy
            }],
        )
    except Exception as e:
        print(f"⚠️ Failed to sync product to Chroma: {e}")

    return db_product


# ---------- LIST PRODUCTS (User-facing) ----------
@router.get("/", response_model=List[schemas.ProductOut])
def list_products(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(None, description="Search term (name/category)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price filter"),
):
    """
    List products with optional filters (open to all users).
    """
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid price range: min_price cannot be greater than max_price",
        )

    query = db.query(models.Product)

    if q:
        query = query.filter(
            or_(
                models.Product.name.ilike(f"%{q}%"),
                models.Product.category.ilike(f"%{q}%"),
            )
        )

    if category:
        query = query.filter(models.Product.category.ilike(f"%{category}%"))

    if min_price is not None:
        query = query.filter(models.Product.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Product.price <= max_price)

    return query.all()


# ---------- GET SINGLE PRODUCT (User-facing) ----------
@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    """
    Get details of a single product by its UUID (open to all users).
    """
    product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found",
        )
    return product
