from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from uuid import UUID

from Backend import models, schemas
from Backend.db import get_db

# Create router for product-related endpoints
router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.get("/", response_model=List[schemas.ProductOut])
def list_products(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(
        None,
        min_length=1,
        max_length=100,
        description="Search term for product name or category"
    ),
    category: Optional[str] = Query(
        None, description="Filter products by category"
    ),
    min_price: Optional[float] = Query(
        None, ge=0, description="Minimum price filter"
    ),
    max_price: Optional[float] = Query(
        None, ge=0, description="Maximum price filter"
    ),
):
    """
    Get a list of products with optional search, category, and price filters.
    """
    # Validate price range
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid price range: min_price cannot be greater than max_price",
        )

    # Base query
    query = db.query(models.Product)

    # Apply search filter
    if q:
        query = query.filter(
            or_(
                models.Product.name.ilike(f"%{q}%"),
                models.Product.category.ilike(f"%{q}%"),
            )
        )

    # Apply category filter
    if category:
        query = query.filter(models.Product.category.ilike(f"%{category}%"))

    # Apply price filters
    if min_price is not None:
        query = query.filter(models.Product.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Product.price <= max_price)

    return query.all()


@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    """
    Get details of a single product by its UUID.
    """
    product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found",
        )
    return product
