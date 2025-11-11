from fastapi import APIRouter, File, UploadFile

from ..config import get_settings
from ..models import AnalysisResult, HealthResponse
from ..services import analyzer, market, storage, summary

router = APIRouter(prefix="/api", tags=["uploads"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", environment=settings.environment)


@router.post("/uploads", response_model=AnalysisResult)
async def create_upload(file: UploadFile = File(...)) -> AnalysisResult:
    saved_path = await storage.save_upload(file)
    holdings = await analyzer.extract_holdings(saved_path)
    enriched = await market.enrich_holdings(holdings)
    return summary.summarize_portfolio(enriched)
