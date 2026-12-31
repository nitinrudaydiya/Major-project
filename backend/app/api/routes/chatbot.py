from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user, get_optional_user
from backend.app.chatbot.chat_service import ChatbotService
from backend.app.dao.chat_dao import ChatDAO
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.chatbot import (
    ChatMessageRequest,
    ChatSendResponse,
    ChatSessionOut,
    SuggestedQuestionsOut,
)


router = APIRouter(prefix="/chatbot", tags=["AI Chatbot"])


@router.get("/suggestions", response_model=SuggestedQuestionsOut)
def get_suggestions():
    return SuggestedQuestionsOut(questions=ChatbotService.get_suggestions())


@router.post("/message", response_model=ChatSendResponse)
async def send_chat_message(
    payload: ChatMessageRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return await ChatbotService.handle_message(
        db, user=user, session_uuid=payload.session_uuid, message_text=payload.message
    )


@router.get("/sessions/{session_uuid}", response_model=ChatSessionOut)
def get_chat_session(
    session_uuid: str,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return ChatbotService.get_session_history(db, session_uuid, user)


@router.get("/sessions")
def list_my_chat_sessions(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sessions = ChatDAO.list_user_sessions(db, user.id)
    return [
        {
            "session_uuid": s.session_uuid,
            "title": s.title,
            "updated_at": s.updated_at,
        }
        for s in sessions
    ]
