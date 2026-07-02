def estimate_cost(tokens: int, price_per_1k: float) -> float:
    return round(tokens / 1000 * price_per_1k, 6)
