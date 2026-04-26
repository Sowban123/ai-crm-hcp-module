from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.graph_agent import run_interaction_agent
from app.core.database import get_db
from app.schemas import AIChatRequest, AIChatResponse

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/chat", response_model=AIChatResponse)
def ai_chat(payload: AIChatRequest, db: Session = Depends(get_db)):
    return run_interaction_agent(db, payload.message, payload.interaction_id)
