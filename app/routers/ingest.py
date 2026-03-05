from fastapi import APIRouter
from app.schemas.api_schemas import IngestRequest, IngestResponse
from app.services import chroma_service
from app.config import settings

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
def ingest_docs(req: IngestRequest = None):
    docs_dir = (req.docs_dir if req and req.docs_dir else None) or settings.DOCS_DIR
    count = chroma_service.ingest_documents(docs_dir)
    return IngestResponse(ingested=count, message=f"Successfully ingested {count} chunks")
