from datetime import datetime
from typing import List, Literal
from pydantic import BaseModel, Field


AssetType = Literal["stock", "bond", "fund", "cash"]


class Holding(BaseModel):
    symbol: str = Field(..., description="Ticker or identifier")
    name: str
    asset_type: AssetType
    quantity: float = Field(..., ge=0)
    cost_basis: float = Field(..., ge=0)
    currency: str = "USD"
    confidence: float | None = Field(None, ge=0, le=1)
    current_price: float | None = Field(None, ge=0)
    market_value: float | None = Field(None, ge=0)
    pnl: float | None


class Totals(BaseModel):
    invested: float
    market_value: float
    pnl: float


class AnalysisResult(BaseModel):
    generated_at: datetime
    holdings: List[Holding]
    totals: Totals
    allocation: List[dict]
    warnings: List[str] = Field(default_factory=list)
    recommendations: str


class HealthResponse(BaseModel):
    status: str
    environment: str
