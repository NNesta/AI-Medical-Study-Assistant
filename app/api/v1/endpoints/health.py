from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """Basic liveness check, also reports which Claude model is configured."""
    return HealthResponse(status="ok", model=settings.LLM_MODEL)
