from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.schemas import ChatRequest, ChatResponse
from app.agents.langgraph_agent import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        result = run_agent(
            message=request.message,
            interaction_id=request.interaction_id,
            current_form_state=request.current_form_state or {},
            db=db
        )
        return ChatResponse(
            reply=result.get("reply", "I processed your request."),
            extracted_fields=result.get("extracted_fields", {}),
            tool_used=result.get("tool_used", "extract_and_log_interaction")
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )
