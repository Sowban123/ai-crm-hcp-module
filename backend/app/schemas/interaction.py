from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


SentimentType = Literal["Positive", "Neutral", "Negative"]


class InteractionBase(BaseModel):
    hcp_name: str = Field(..., min_length=2, max_length=255)
    interaction_type: str = Field(..., min_length=2, max_length=100)
    interaction_datetime: datetime
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: SentimentType = "Neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    summary: Optional[str] = None


class InteractionCreate(InteractionBase):
    source: str = "manual"


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    interaction_type: Optional[str] = Field(default=None, min_length=2, max_length=100)
    interaction_datetime: Optional[datetime] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[SentimentType] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    summary: Optional[str] = None


class InteractionResponse(InteractionBase):
    id: int
    source: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AIExtractedInteraction(BaseModel):
    interaction_id: Optional[int] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_datetime: Optional[datetime] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[SentimentType] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    summary: Optional[str] = None


class AIChatRequest(BaseModel):
    message: str = Field(..., min_length=5)
    interaction_id: Optional[int] = None


class AIChatResponse(BaseModel):
    message: str
    extracted_interaction: AIExtractedInteraction
    history: list[dict]
