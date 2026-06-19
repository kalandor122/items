from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    name: str
    color: str = "#7c3aed"


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class ItemBase(BaseModel):
    title: str
    image_url: Optional[str] = None
    product_url: Optional[str] = None
    price: Decimal = Decimal("0")
    need_level: int = Field(ge=1, le=10, default=5)
    want_level: int = Field(ge=1, le=10, default=5)
    category_id: Optional[UUID] = None
    notes: Optional[str] = None


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    image_url: Optional[str] = None
    product_url: Optional[str] = None
    price: Optional[Decimal] = None
    need_level: Optional[int] = Field(None, ge=1, le=10)
    want_level: Optional[int] = Field(None, ge=1, le=10)
    category_id: Optional[UUID] = None
    notes: Optional[str] = None
    purchased: Optional[bool] = None


class ItemResponse(ItemBase):
    id: UUID
    purchased: bool
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None

    model_config = {"from_attributes": True}


class ScrapeRequest(BaseModel):
    url: str


class ScrapeResponse(BaseModel):
    title: Optional[str] = None
    image_url: Optional[str] = None
    error: Optional[str] = None


class HaulRequest(BaseModel):
    budget: Decimal = Field(gt=0)


class HaulItem(BaseModel):
    item: ItemResponse
    score: float  # need × 1.5 + want


class HaulResponse(BaseModel):
    items: list[HaulItem]
    total_price: Decimal
    total_score: float
    remaining_budget: Decimal
