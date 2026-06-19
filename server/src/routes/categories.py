"""
CRUD routes for wishlist categories.

GET    /             – list all categories
POST   /             – create a category
GET    /{id}         – get one category
PATCH  /{id}         – update a category
DELETE /{id}         – delete a category
"""

from uuid import UUID

try:
    from asyncpg.exceptions import UniqueViolationError
except ImportError:
    from ..asyncpg_compat import UniqueViolationError
from fastapi import APIRouter, HTTPException, status

from ..db import get_pool
from ..models import CategoryCreate, CategoryResponse

router = APIRouter()


# ---------------------------------------------------------------------------
# LIST
# ---------------------------------------------------------------------------
@router.get("/", response_model=list[CategoryResponse])
async def list_categories():
    pool = await get_pool()
    rows = await pool.fetch(
        "SELECT id, name, color, created_at FROM categories ORDER BY name"
    )
    return [dict(row) for row in rows]


# ---------------------------------------------------------------------------
# GET ONE
# ---------------------------------------------------------------------------
@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: UUID):
    pool = await get_pool()
    row = await pool.fetchrow(
        "SELECT id, name, color, created_at FROM categories WHERE id = $1",
        category_id,
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category {category_id} not found",
        )
    return dict(row)


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(body: CategoryCreate):
    pool = await get_pool()
    try:
        row = await pool.fetchrow(
            """
            INSERT INTO categories (name, color)
            VALUES ($1, $2)
            RETURNING id, name, color, created_at
            """,
            body.name,
            body.color,
        )
    except UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A category named '{body.name}' already exists",
        )
    return dict(row)


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------
@router.patch("/{category_id}/", response_model=CategoryResponse)
async def update_category(category_id: UUID, body: CategoryCreate):
    pool = await get_pool()
    try:
        row = await pool.fetchrow(
            """
            UPDATE categories
            SET name = $2, color = $3
            WHERE id = $1
            RETURNING id, name, color, created_at
            """,
            category_id,
            body.name,
            body.color,
        )
    except UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A category named '{body.name}' already exists",
        )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category {category_id} not found",
        )
    return dict(row)


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------
@router.delete("/{category_id}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: UUID):
    pool = await get_pool()
    result = await pool.execute(
        "DELETE FROM categories WHERE id = $1",
        category_id,
    )
    if result == "DELETE 0":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category {category_id} not found",
        )
