from fastapi import FastAPI
from app.config import settings
from app.utils.logger import RequestIDMiddleware, get_logger
from app.routers import health, ingest, predict, chat

logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI Decision System with RAG, Agent Orchestration, and Predictive Scoring",
)

app.add_middleware(RequestIDMiddleware)

app.include_router(health.router, tags=["Health"])
app.include_router(ingest.router, tags=["Ingest"])
app.include_router(predict.router, tags=["Predict"])
app.include_router(chat.router, tags=["Chat"])


@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
