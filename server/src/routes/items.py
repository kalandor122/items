"""
CRUD routes for wishlist items, plus a URL-scrape helper.

GET    /               – list items  (optional ?category_id= & ?purchased=)
GET    /{id}           – get one item
POST   /               – create an item
PATCH  /{id}           – update an item
DELETE /{id}           – delete an item
POST   /scrape         – scrape a product URL for title / image
"""

from decimal import Decimal
from uuid import UUID

try:
    from asyncpg.exceptions import ForeignKeyViolationError
except ImportError:
    from ..asyncpg_compat import ForeignKeyViolationError
from fastapi import APIRouter, HTTPException, Query, status

from ..db import get_pool
from ..models import (
    ItemCreate,
    ItemResponse,
    ItemUpdate,
    ScrapeRequest,
    ScrapeResponse,
)
from ..services.scraper import scrape_product

router = APIRouter()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _row_to_item(row: dict) -> dict:
    """Convert a joined row (items + categories columns) into an ItemResponse dict."""
    item = {
        "id": row["id"],
        "title": row["title"],
        "image_url": row["image_url"],
        "product_url": row["product_url"],
        "price": row["price"],
        "need_level": row["need_level"],
        "want_level": row["want_level"],
        "category_id": row["category_id"],
        "notes": row["notes"],
        "purchased": row["purchased"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }

    # Build nested category object if the join produced a category row
    if row.get("cat_id") is not None:
        item["category"] = {
            "id": row["cat_id"],
            "name": row["cat_name"],
            "color": row["cat_color"],
            "created_at": row["cat_created_at"],
        }
    else:
        item["category"] = None

    return item


_ITEM_COLS = (
    "i.id, i.title, i.image_url, i.product_url, i.price, "
    "i.need_level, i.want_level, i.category_id, i.notes, "
    "i.purchased, i.created_at, i.updated_at"
)

_CAT_COLS = "c.id AS cat_id, c.name AS cat_name, c.color AS cat_color, c.created_at AS cat_created_at"

_BASE_QUERY = f"""
    SELECT {_ITEM_COLS}, {_CAT_COLS}
    FROM items i
    LEFT JOIN categories c ON i.category_id = c.id
"""


# ---------------------------------------------------------------------------
# LIST
# ---------------------------------------------------------------------------
@router.get("/", response_model=list[ItemResponse])
async def list_items(
    category_id: UUID | None = Query(None),
    purchased: bool | None = Query(None),
):
    pool = await get_pool()

    query = _BASE_QUERY + " WHERE 1=1"
    params: list = []
    idx = 1

    if category_id is not None:
        query += f" AND i.category_id = ${idx}"
        params.append(category_id)
        idx += 1

    if purchased is not None:
        query += f" AND i.purchased = ${idx}"
        params.append(purchased)
        idx += 1

    query += " ORDER BY i.created_at DESC"

    rows = await pool.fetch(query, *params)
    return [_row_to_item(dict(r)) for r in rows]


# ---------------------------------------------------------------------------
# GET ONE
# ---------------------------------------------------------------------------
@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: UUID):
    pool = await get_pool()
    row = await pool.fetchrow(
        _BASE_QUERY + " WHERE i.id = $1",
        item_id,
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} not found",
        )
    return _row_to_item(dict(row))


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(body: ItemCreate):
    pool = await get_pool()
    try:
        import uuid
        item_id = uuid.uuid4()
        row = await pool.fetchrow(
            """
            INSERT INTO items
                (id, title, image_url, product_url, price, need_level, want_level,
                 category_id, notes)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING id, title, image_url, product_url, price, need_level,
                      want_level, category_id, notes, purchased,
                      created_at, updated_at
            """,
            item_id,
            body.title,
            body.image_url,
            body.product_url,
            body.price,
            body.need_level,
            body.want_level,
            body.category_id,
            body.notes,
        )
    except ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category {body.category_id} does not exist",
        )

    return await _hydrate_item(pool, dict(row))


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------
@router.patch("/{item_id}/", response_model=ItemResponse)
async def update_item(item_id: UUID, body: ItemUpdate):
    pool = await get_pool()

    # Build dynamic SET clause from non-None fields
    set_parts: list[str] = []
    params: list = []
    idx = 1

    update_fields = body.model_dump(exclude_unset=True)
    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    for field, value in update_fields.items():
        set_parts.append(f"{field} = ${idx}")
        params.append(value)
        idx += 1

    set_clause = ", ".join(set_parts)
    params.append(item_id)

    try:
        row = await pool.fetchrow(
            f"""
            UPDATE items SET {set_clause}
            WHERE id = ${idx}
            RETURNING id, title, image_url, product_url, price, need_level,
                      want_level, category_id, notes, purchased,
                      created_at, updated_at
            """,
            *params,
        )
    except ForeignKeyViolationError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Referenced category does not exist",
        )

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} not found",
        )

    return await _hydrate_item(pool, dict(row))


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------
@router.delete("/{item_id}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: UUID):
    pool = await get_pool()
    result = await pool.execute(
        "DELETE FROM items WHERE id = $1",
        item_id,
    )
    if result == "DELETE 0":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} not found",
        )


# ---------------------------------------------------------------------------
# SCRAPE
# ---------------------------------------------------------------------------
@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_url(body: ScrapeRequest):
    """Fetch a product page and return the extracted title + image URL."""
    result = await scrape_product(body.url)
    return ScrapeResponse(**result)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
async def _hydrate_item(pool, item_row: dict) -> dict:
    """After an INSERT or UPDATE, re-fetch with the category join."""
    row = await pool.fetchrow(
        _BASE_QUERY + " WHERE i.id = $1",
        item_row["id"],
    )
    if row is None:
        # SQLite fallback: return the raw row directly
        return _row_to_item(item_row)
    return _row_to_item(dict(row))
