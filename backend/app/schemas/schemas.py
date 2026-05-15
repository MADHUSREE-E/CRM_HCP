from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    territory: Optional[str] = None
    npi_number: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class InteractionBase(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None
    rep_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[datetime] = None
    location: Optional[str] = None
    attendees: Optional[List[str]] = []
    products_discussed: Optional[List[str]] = []
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[Any]] = []
    samples_distributed: Optional[List[Any]] = []
    objectives: Optional[str] = None
    notes: Optional[str] = None
    ai_summary: Optional[str] = None
    sentiment: Optional[str] = None
    follow_up_actions: Optional[List[str]] = []
    next_steps: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(InteractionBase):
    pass


class InteractionResponse(InteractionBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    hcp: Optional[HCPResponse] = None

    model_config = {"from_attributes": True}


class ChatRequest(BaseModel):
    message: str
    interaction_id: Optional[int] = None
    current_form_state: Optional[dict] = None
    preferred_language: Optional[str] = 'en'  # User's preferred language: en, te, hi


class ChatResponse(BaseModel):
    reply: str
    extracted_fields: dict
    tool_used: str
    language_info: Optional[dict] = None
