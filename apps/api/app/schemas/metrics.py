from pydantic import BaseModel


class TokenMetrics(BaseModel):
    original_tokens: int
    optimized_tokens: int
    reduction_percent: float


class CostEstimate(BaseModel):
    original_cost: float
    optimized_cost: float
    saved: float
    currency: str = "USD"


class ProcessResult(BaseModel):
    markdown: str
    metrics: TokenMetrics
    cost: CostEstimate
