from fastapi import APIRouter
from app.schemas.api_schemas import HealthResponse
from app.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(status="ok", version=settings.APP_VERSION, service=settings.APP_NAME)
