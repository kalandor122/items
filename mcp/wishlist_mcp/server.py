"""Wishlist MCP Server — exposes wishlist CRUD + haul builder to AI agents."""

from __future__ import annotations

import json
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from mcp.server.fastmcp import FastMCP

from .db import get_pool

mcp = FastMCP("wishlist-mcp")


def _row_to_dict(row) -> dict:
    result = {}
    for key in row.keys():
        val = row[key]
        if isinstance(val, (datetime, date)):
            val = val.isoformat()
        elif isinstance(val, (UUID, Decimal)):
            val = str(val)
        result[key] = val
    return result


def _fmt(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False, default=str)


# ── Items ─────────────────────────────────────────────────────────

@mcp.tool()
async def list_items(
    category_id: Optional[str] = None,
    purchased: Optional[bool] = None,
) -> str:
    """List all wishlist items. Optionally filter by category or purchased status.

    Args:
        category_id: Optional category UUID to filter by
        purchased: Optional boolean — true for purchased only, false for unpurchased
    """
    pool = await get_pool()
    query = """
        SELECT i.*, c.name AS category_name, c.color AS category_color
        FROM items i
        LEFT JOIN categories c ON i.category_id = c.id
        WHERE 1=1
    """
    params = []
    idx = 0

    if category_id:
        idx += 1
        query += f" AND i.category_id = ${idx}"
        params.append(category_id)
    if purchased is not None:
        idx += 1
        query += f" AND i.purchased = ${idx}"
        params.append(purchased)

    query += " ORDER BY i.created_at DESC"
    rows = await pool.fetch(query, *params)
    return _fmt([_row_to_dict(r) for r in rows])


@mcp.tool()
async def get_item(item_id: str) -> str:
    """Get a single wishlist item by UUID.

    Args:
        item_id: Item UUID
    """
    pool = await get_pool()
    row = await pool.fetchrow(
        """SELECT i.*, c.name AS category_name, c.color AS category_color
           FROM items i
           LEFT JOIN categories c ON i.category_id = c.id
           WHERE i.id = $1""",
        item_id,
    )
    if not row:
        return json.dumps({"error": "Item not found"})
    return _fmt(_row_to_dict(row))


@mcp.tool()
async def create_item(
    title: str,
    price: float,
    need_level: int = 5,
    want_level: int = 5,
    image_url: Optional[str] = None,
    product_url: Optional[str] = None,
    category_id: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Add a new item to the wishlist.

    Args:
        title: Item name (required)
        price: Price in dollars (required)
        need_level: How much you need it (1-10, default 5)
        want_level: How much you want it (1-10, default 5)
        image_url: URL to product image
        product_url: Link to product page (AliExpress, Amazon, etc.)
        category_id: Optional category UUID
        notes: Optional notes
    """
    pool = await get_pool()
    need = max(1, min(10, need_level))
    want = max(1, min(10, want_level))
    row = await pool.fetchrow(
        """INSERT INTO items (title, image_url, product_url, price, need_level, want_level, category_id, notes)
           VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
           RETURNING *""",
        title.strip(), image_url, product_url, str(price),
        need, want, category_id, notes,
    )
    return _fmt(_row_to_dict(row))


@mcp.tool()
async def update_item(
    item_id: str,
    title: Optional[str] = None,
    image_url: Optional[str] = None,
    product_url: Optional[str] = None,
    price: Optional[float] = None,
    need_level: Optional[int] = None,
    want_level: Optional[int] = None,
    category_id: Optional[str] = None,
    notes: Optional[str] = None,
    purchased: Optional[bool] = None,
) -> str:
    """Update a wishlist item. Only provide fields you want to change.

    Args:
        item_id: Item UUID (required)
        title: New title
        image_url: New image URL
        product_url: New product link
        price: New price
        need_level: New need level (1-10)
        want_level: New want level (1-10)
        category_id: New category UUID
        notes: New notes
        purchased: Mark as purchased (true) or unpurchased (false)
    """
    pool = await get_pool()
    existing = await pool.fetchrow("SELECT * FROM items WHERE id = $1", item_id)
    if not existing:
        return json.dumps({"error": "Item not found"})

    sets = []
    params = []
    idx = 0

    fields = {
        "title": title,
        "image_url": image_url,
        "product_url": product_url,
        "price": str(price) if price is not None else None,
        "need_level": max(1, min(10, need_level)) if need_level is not None else None,
        "want_level": max(1, min(10, want_level)) if want_level is not None else None,
        "category_id": category_id,
        "notes": notes,
        "purchased": purchased,
    }

    for field, val in fields.items():
        if val is not None:
            idx += 1
            params.append(val)
            sets.append(f"{field} = ${idx}")

    if not sets:
        return _fmt(_row_to_dict(existing))

    sets.append("updated_at = NOW()")
    idx += 1
    params.append(item_id)

    await pool.execute(
        f"UPDATE items SET {', '.join(sets)} WHERE id = ${idx}",
        *params,
    )
    return await get_item(item_id)


@mcp.tool()
async def delete_item(item_id: str) -> str:
    """Delete a wishlist item permanently.

    Args:
        item_id: Item UUID
    """
    pool = await get_pool()
    result = await pool.fetchrow(
        "DELETE FROM items WHERE id = $1 RETURNING id", item_id
    )
    if not result:
        return json.dumps({"error": "Item not found"})
    return json.dumps({"deleted": True, "item_id": item_id})


# ── Categories ────────────────────────────────────────────────────

@mcp.tool()
async def list_categories() -> str:
    """List all categories."""
    pool = await get_pool()
    rows = await pool.fetch("SELECT * FROM categories ORDER BY name ASC")
    return _fmt([_row_to_dict(r) for r in rows])


@mcp.tool()
async def create_category(name: str, color: str = "#7c3aed") -> str:
    """Create a new category.

    Args:
        name: Category name (unique)
        color: Hex color code, defaults to purple #7c3aed
    """
    pool = await get_pool()
    try:
        row = await pool.fetchrow(
            "INSERT INTO categories (name, color) VALUES ($1, $2) RETURNING *",
            name.strip(), color,
        )
        return _fmt(_row_to_dict(row))
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── Haul Builder ──────────────────────────────────────────────────

@mcp.tool()
async def run_haul_builder(budget: float) -> str:
    """Run the haul builder optimization.

    Given a budget, returns the optimal selection of unpurchased items
    maximizing total score (need_level × 1.5 + want_level).
    Uses 0/1 knapsack dynamic programming.

    Args:
        budget: Maximum budget in dollars
    """
    pool = await get_pool()
    rows = await pool.fetch(
        "SELECT * FROM items WHERE purchased = FALSE ORDER BY created_at DESC"
    )

    if not rows:
        return json.dumps({"error": "No unpurchased items in wishlist"})

    # Build knapsack input
    items = []
    for row in rows:
        price_float = float(row["price"])
        score = row["need_level"] * 1.5 + row["want_level"]
        items.append({
            "id": str(row["id"]),
            "price_cents": int(round(price_float * 100)),
            "score": score,
            "item": _row_to_dict(row),
        })

    budget_cents = int(budget * 100)
    n = len(items)

    # 0/1 knapsack DP
    dp = [-1.0] * (budget_cents + 1)
    dp[0] = 0.0
    choice = [-1] * (budget_cents + 1)

    for i in range(n):
        cost = items[i]["price_cents"]
        score = items[i]["score"]
        for j in range(budget_cents, cost - 1, -1):
            if dp[j - cost] >= 0:
                candidate = dp[j - cost] + score
                if candidate > dp[j]:
                    dp[j] = candidate
                    choice[j] = i

    # Find best state
    best_cents = 0
    best_score = 0.0
    for j in range(budget_cents + 1):
        if dp[j] > best_score:
            best_score = dp[j]
            best_cents = j

    # Backtrack
    selected_indices = []
    remaining = best_cents
    while remaining > 0:
        idx = choice[remaining]
        if idx < 0:
            break
        selected_indices.append(idx)
        remaining -= items[idx]["price_cents"]

    selected = [items[i] for i in reversed(selected_indices)]
    total_spent = best_cents / 100.0

    return _fmt({
        "items": [{"item": s["item"], "score": s["score"]} for s in selected],
        "total_price": round(total_spent, 2),
        "total_score": best_score,
        "remaining_budget": round(budget - total_spent, 2),
        "items_count": len(selected),
    })


# ── Stats ─────────────────────────────────────────────────────────

@mcp.tool()
async def get_stats() -> str:
    """Get wishlist statistics: total items, purchased, unpurchased value."""
    pool = await get_pool()
    total = await pool.fetchval("SELECT COUNT(*)::int FROM items")
    purchased = await pool.fetchval(
        "SELECT COUNT(*)::int FROM items WHERE purchased = TRUE"
    )
    total_value = await pool.fetchval(
        "SELECT COALESCE(SUM(price), 0)::float FROM items WHERE purchased = FALSE"
    )

    return _fmt({
        "total_items": total,
        "purchased": purchased,
        "unpurchased": total - purchased,
        "total_value_unpurchased": round(total_value, 2),
    })


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
