from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from ..config import get_settings
from ..models import Holding

logger = logging.getLogger(__name__)


async def extract_holdings(image_path: Path) -> List[Holding]:
    settings = get_settings()
    if not settings.openai_api_key:
        logger.info("OPENAI_API_KEY not configured; returning demo holdings.")
        return _demo_holdings()

    # Placeholder for actual GPT Vision integration.
    logger.warning("Vision extraction not implemented; using demo data.")
    return _demo_holdings()


def _demo_holdings() -> List[Holding]:
    return [
        Holding(
            symbol="AAPL",
            name="Apple Inc.",
            asset_type="stock",
            quantity=10,
            cost_basis=1500,
            currency="USD",
            confidence=0.7,
        ),
        Holding(
            symbol="US10Y",
            name="US Treasury 10Y",
            asset_type="bond",
            quantity=5,
            cost_basis=5000,
            currency="USD",
            confidence=0.65,
        ),
    ]
