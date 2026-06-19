"""
0/1 Knapsack DP solver for the wishlist haul builder.

Converts floating-point budget to integer cents so the DP table
uses exact arithmetic.  Returns the subset of items that maximises
total score without exceeding the budget.
"""

from decimal import Decimal
from math import floor


def knapsack_optimize(
    items: list[dict],
    budget: float,
) -> tuple[list[dict], float, float]:
    """Solve the 0/1 knapsack problem with a DP table indexed by cents.

    Each item dict must contain:
        id         – any identifier
        price      – float (the item cost)
        score      – float (need_level * 1.5 + want_level)
        item_dict  – the full item object (passed through unmodified)

    Returns (selected_items, total_score, total_spent):
        selected_items – list of the original item dicts that were chosen
        total_score    – sum of scores of selected items (float)
        total_spent    – actual dollars spent (float)
    """
    if not items or budget <= 0:
        return [], 0.0, 0.0

    # ------------------------------------------------------------------
    # Convert budget to integer cents (floor).  Multiply prices by 100
    # and round to the nearest cent to avoid floating-point drift.
    # ------------------------------------------------------------------
    budget_cents = floor(budget * 100)

    # Build parallel arrays of integer costs in cents
    n = len(items)
    costs: list[int] = []
    scores: list[float] = []
    for it in items:
        price_cents = int(round(it["price"] * 100))
        costs.append(price_cents)
        scores.append(it["score"])

    # ------------------------------------------------------------------
    # DP table: dp[j] = maximum score achievable with exactly j cents.
    # We use -1.0 to mean "unreachable".
    # ------------------------------------------------------------------
    dp = [-1.0] * (budget_cents + 1)
    dp[0] = 0.0

    # Track which item was chosen at each state for backtracking
    # choice[j] = index of the last item added to reach state j, or -1
    choice = [-1] * (budget_cents + 1)

    # Standard 0/1 knapsack DP
    for i in range(n):
        cost = costs[i]
        score = scores[i]
        # Traverse backwards to avoid reusing the same item
        for j in range(budget_cents, cost - 1, -1):
            if dp[j - cost] >= 0:
                candidate = dp[j - cost] + score
                if candidate > dp[j]:
                    dp[j] = candidate
                    choice[j] = i

    # ------------------------------------------------------------------
    # Find the best achievable state (highest score anywhere in the table).
    # ------------------------------------------------------------------
    best_cents = 0
    best_score = 0.0
    for j in range(budget_cents + 1):
        if dp[j] > best_score:
            best_score = dp[j]
            best_cents = j

    total_spent = best_cents / 100.0

    # ------------------------------------------------------------------
    # Backtrack to recover selected items.
    # ------------------------------------------------------------------
    selected_indices: list[int] = []
    remaining = best_cents
    while remaining > 0:
        idx = choice[remaining]
        if idx < 0:
            break  # should not happen, but guard against corruption
        selected_indices.append(idx)
        remaining -= costs[idx]

    # Build the result list preserving original item order
    selected_items = [items[i] for i in reversed(selected_indices)]

    return selected_items, best_score, total_spent


# ---------------------------------------------------------------------------
# Verification / smoke test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_items = [
        {
            "id": 1,
            "price": 25.00,
            "score": 10.0,
            "item_dict": {"title": "Budget gadget"},
        },
        {
            "id": 2,
            "price": 50.00,
            "score": 25.0,
            "item_dict": {"title": "Mid-range widget"},
        },
        {
            "id": 3,
            "price": 75.00,
            "score": 30.0,
            "item_dict": {"title": "Premium thing"},
        },
        {
            "id": 4,
            "price": 30.00,
            "score": 12.0,
            "item_dict": {"title": "Filler item"},
        },
    ]

    budget = 100.0

    selected, total_score, total_spent = knapsack_optimize(test_items, budget)

    print("=== Knapsack Optimizer Smoke Test ===")
    print(f"Budget: ${budget:.2f}")
    print(f"Selected {len(selected)} item(s):")
    for it in selected:
        print(f"  - {it['item_dict']['title']}  (${it['price']:.2f}, score={it['score']})")
    print(f"Total score : {total_score}")
    print(f"Total spent : ${total_spent:.2f}")
    print(f"Remaining   : ${budget - total_spent:.2f}")

    # Expected: items 1 + 3 ($25+$75=$100, score 10+30=40) — optimal.
    # Other candidates: 2+4 ($80, 37), 3 alone ($75, 30), etc.
    assert len(selected) >= 1, "Should select at least one item"
    assert total_spent <= budget, "Must not exceed budget"
    print("\nAll assertions passed!")
