"""
Haul builder route.

POST /  – given a budget, select the optimal subset of unpurchased
          wishlist items using a 0/1 knapsack solver.

The item *score* is computed as:  need_level × 1.5 + want_level
so that *need* carries 1.5× the weight of *want*.
"""

from fastapi import APIRouter, HTTPException, status

from ..db import get_pool
from ..models import HaulItem, HaulRequest, HaulResponse, ItemResponse
from ..services.knapsack import knapsack_optimize

router = APIRouter()


_SCORE_SQL = """
    SELECT i.id,
           i.title,
           i.image_url,
           i.product_url,
           i.price,
           i.need_level,
           i.want_level,
           i.category_id,
           i.notes,
           i.purchased,
           i.created_at,
           i.updated_at,
           c.id          AS cat_id,
           c.name        AS cat_name,
           c.color       AS cat_color,
           c.created_at  AS cat_created_at
    FROM items i
    LEFT JOIN categories c ON i.category_id = c.id
    WHERE i.purchased = FALSE
"""


def _build_item_dict(row: dict) -> dict:
    """Convert a joined row into an ItemResponse-compatible dict."""
    item = {
        "id": row["id"],
        "title": row["title"],
        "image_url": row["image_url"],
        "product_url": row["product_url"],
        "price": float(row["price"]),
        "need_level": row["need_level"],
        "want_level": row["want_level"],
        "category_id": row["category_id"],
        "notes": row["notes"],
        "purchased": row["purchased"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }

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


@router.post("/", response_model=HaulResponse)
async def compute_haul(body: HaulRequest):
    """Compute the optimal haul for the given budget."""
    budget = float(body.budget)

    pool = await get_pool()
    rows = await pool.fetch(_SCORE_SQL)

    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No unpurchased items found in the wishlist",
        )

    # Build knapsack-compatible item list
    knapsack_items: list[dict] = []
    item_lookup: dict[str, dict] = {}  # id (str) → full joined row

    for row in rows:
        r = dict(row)
        item_full = _build_item_dict(r)
        item_id_str = str(r["id"])
        item_lookup[item_id_str] = item_full

        score = r["need_level"] * 1.5 + r["want_level"]

        knapsack_items.append(
            {
                "id": item_id_str,
                "price": float(r["price"]),
                "score": score,
                "item_dict": item_full,
            }
        )

    # Run the knapsack solver
    selected, total_score, total_spent = knapsack_optimize(knapsack_items, budget)

    # Build the response
    haul_items: list[HaulItem] = []
    for sel in selected:
        item_full = sel["item_dict"]
        # Convert back to proper ItemResponse structure
        item_resp_data = {
            **item_full,
            "price": str(item_full["price"]),  # Decimal expects string
        }
        haul_items.append(
            HaulItem(
                item=item_resp_data,
                score=sel["score"],
            )
        )

    return HaulResponse(
        items=haul_items,
        total_price=str(total_spent),
        total_score=total_score,
        remaining_budget=str(round(budget - total_spent, 2)),
    )
