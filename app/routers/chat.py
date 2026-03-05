from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.api_schemas import ChatRequest, ChatResponse
from app.services.agent_service import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    return run_agent(db, req.user_id, req.message)
