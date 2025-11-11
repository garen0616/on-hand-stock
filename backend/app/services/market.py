from __future__ import annotations

import logging
from typing import Iterable, List

import httpx

from ..config import get_settings
from ..models import Holding

logger = logging.getLogger(__name__)
FMP_QUOTE_URL = "https://financialmodelingprep.com/api/v3/quote-short/{symbol}"


async def enrich_holdings(holdings: Iterable[Holding]) -> List[Holding]:
    settings = get_settings()
    enriched: List[Holding] = []
    async with httpx.AsyncClient(timeout=10) as client:
        for holding in holdings:
            price = await _fetch_price(client, holding.symbol, settings.fmp_api_key)
            mv = price * holding.quantity if price is not None else None
            pnl = mv - holding.cost_basis if mv is not None else None
            enriched.append(
                holding.model_copy(
                    update={
                        "current_price": price,
                        "market_value": mv,
                        "pnl": pnl,
                    }
                )
            )
    return enriched


async def _fetch_price(client: httpx.AsyncClient, symbol: str, api_key: str | None) -> float | None:
    if not api_key:
        logger.info("FMP_API_KEY not set; using fallback price for %s.", symbol)
        return None
    try:
        response = await client.get(
            FMP_QUOTE_URL.format(symbol=symbol.upper()),
            params={"apikey": api_key},
        )
        response.raise_for_status()
        data = response.json()
        if data:
            return float(data[0]["price"])
    except Exception as exc:  # pragma: no cover - logging path
        logger.warning("Failed to fetch price for %s: %s", symbol, exc)
    return None
