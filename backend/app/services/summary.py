from __future__ import annotations

from datetime import datetime
from typing import Iterable, List

from ..config import get_settings
from ..models import AnalysisResult, Holding, Totals


def summarize_portfolio(holdings: Iterable[Holding]) -> AnalysisResult:
    holdings = list(holdings)
    invested = sum(h.cost_basis for h in holdings)
    market_value = sum((h.market_value or h.cost_basis) for h in holdings)
    pnl = market_value - invested

    totals = Totals(invested=invested, market_value=market_value, pnl=pnl)
    allocation = _build_allocation(holdings, market_value)
    warnings = _build_warnings(holdings, allocation)
    recommendations = _build_recommendations(totals, allocation)

    return AnalysisResult(
        generated_at=datetime.utcnow(),
        holdings=holdings,
        totals=totals,
        allocation=allocation,
        warnings=warnings,
        recommendations=recommendations,
    )


def _build_allocation(holdings: List[Holding], total_value: float) -> List[dict]:
    if total_value == 0:
        total_value = 1
    allocation = []
    for holding in holdings:
        pct = ((holding.market_value or holding.cost_basis) / total_value) * 100
        allocation.append(
            {
                "symbol": holding.symbol,
                "name": holding.name,
                "asset_type": holding.asset_type,
                "allocation_pct": round(pct, 2),
            }
        )
    allocation.sort(key=lambda item: item["allocation_pct"], reverse=True)
    return allocation


def _build_warnings(holdings: List[Holding], allocation: List[dict]) -> List[str]:
    warnings: List[str] = []
    top = allocation[0] if allocation else None
    if top and top["allocation_pct"] > 40:
        warnings.append(f"{top['symbol']} concentration at {top['allocation_pct']}% exceeds 40%.")
    for holding in holdings:
        if holding.confidence is not None and holding.confidence < 0.6:
            warnings.append(f"{holding.symbol} extraction confidence is low ({holding.confidence}).")
    return warnings


def _build_recommendations(totals: Totals, allocation: List[dict]) -> str:
    settings = get_settings()
    if not allocation:
        return "未找到任何持倉，請重新上傳較清晰的截圖。"
    summary_lines = [
        f"總投入 {totals.invested:.2f} {settings.base_currency}，現在市值 {totals.market_value:.2f}，"
        f"損益 {totals.pnl:+.2f}。"
    ]
    focus = allocation[:3]
    summary_lines.append(
        "最大持倉：" + ", ".join(f"{item['symbol']} {item['allocation_pct']}%" for item in focus)
    )
    if totals.pnl > 0:
        summary_lines.append("組合整體獲利，可考慮逐步實現部分收益並拉高防禦性資產。")
    else:
        summary_lines.append("組合目前虧損，建議檢視高比重標的並分批攤平或調整。")
    return " ".join(summary_lines)
