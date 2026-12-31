from datetime import datetime
from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    session_uuid: str | None = Field(default=None, max_length=64)
    message: str = Field(min_length=1, max_length=1500)


class ChatMessageOut(BaseModel):
    id: int
    sender_role: str
    message_text: str
    metadata_json: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatSessionOut(BaseModel):
    session_uuid: str
    title: str
    messages: list[ChatMessageOut] = []


class ChatSendResponse(BaseModel):
    session_uuid: str
    user_message: ChatMessageOut
    assistant_message: ChatMessageOut
    suggested_actions: list[dict] = []


class SuggestedQuestionsOut(BaseModel):
    questions: list[str]
