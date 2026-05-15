from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.schemas import ChatRequest, ChatResponse
from app.agents.langgraph_agent import run_agent
from app.utils.language_processor import get_language_processor

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        # Detect language from input
        lang_processor = get_language_processor()
        lang_info = lang_processor.process_input(request.message)
        
        # Use user's preferred language or detected language
        preferred_lang = request.preferred_language or lang_info['detected_language']
        
        # Use translated text (English) for agent processing
        input_text = lang_info['translated_text'] if lang_info['is_translated'] else request.message
        
        result = run_agent(
            message=input_text,
            interaction_id=request.interaction_id,
            current_form_state=request.current_form_state or {},
            db=db
        )
        
        # Update language info with user's preferred language
        lang_info['user_preferred_language'] = preferred_lang
        
        return ChatResponse(
            reply=result.get("reply", "I processed your request."),
            extracted_fields=result.get("extracted_fields", {}),
            tool_used=result.get("tool_used", "extract_and_log_interaction"),
            language_info=lang_info
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )
