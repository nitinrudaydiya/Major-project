import uuid
from sqlalchemy.orm import Session

from backend.app.chatbot.context_builder import build_database_context
from backend.app.chatbot.llm_client import generate_assistant_reply
from backend.app.core.exceptions import NotFoundException
from backend.app.dao.chat_dao import ChatDAO
from backend.app.models import ChatMessage, ChatSession, User
from backend.app.schemas.chatbot import (
    ChatMessageOut,
    ChatSendResponse,
    ChatSessionOut,
)


WELCOME_MESSAGE = (
    "Hi! I'm the **LocalFix AI Assistant**. Ask me about service prices, "
    "category recommendations, how booking works, or check your booking status!"
)

SUGGESTED_QUESTIONS = [
    "What is the price of AC servicing?",
    "Recommend cleaning services for my home",
    "Show men's salon and spa prices",
    "What is my latest booking status?",
    "How do I pay with Cash on Delivery?",
]


class ChatbotService:
    """Orchestrates MySQL chat session persistence and AI assistant replies."""

    @staticmethod
    def get_suggestions() -> list[str]:
        return SUGGESTED_QUESTIONS

    @staticmethod
    def _get_or_create_session(
        db: Session, user: User | None, session_uuid: str | None
    ) -> ChatSession:
        if session_uuid:
            existing = ChatDAO.get_session_by_uuid(db, session_uuid)
            if existing:
                if user and existing.user_id is None:
                    existing.user_id = user.id
                    db.flush()
                return existing

        new_session = ChatSession(
            session_uuid=str(uuid.uuid4()),
            user_id=user.id if user else None,
            title="LocalFix Assistant",
        )
        db.add(new_session)
        db.flush()

        db.add(
            ChatMessage(
                session_id=new_session.id,
                sender_role="assistant",
                message_text=WELCOME_MESSAGE,
                metadata_json={"type": "welcome"},
            )
        )
        db.flush()
        return new_session

    @staticmethod
    def get_session_history(
        db: Session, session_uuid: str, user: User | None
    ) -> ChatSessionOut:
        session = ChatDAO.get_session_by_uuid(db, session_uuid)
        if not session:
            raise NotFoundException("Chat session not found")
        if session.user_id and (not user or session.user_id != user.id):
            raise NotFoundException("Chat session not found")
        return ChatSessionOut(
            session_uuid=session.session_uuid,
            title=session.title,
            messages=[ChatMessageOut.model_validate(m) for m in session.messages],
        )

    @staticmethod
    async def handle_message(
        db: Session,
        user: User | None,
        session_uuid: str | None,
        message_text: str,
    ) -> ChatSendResponse:
        session = ChatbotService._get_or_create_session(db, user, session_uuid)
        history = ChatDAO.get_recent_messages(db, session.id, limit=12)

        user_msg = ChatMessage(
            session_id=session.id,
            sender_role="user",
            message_text=message_text.strip(),
        )
        db.add(user_msg)
        db.flush()

        if len(history) <= 1:
            session.title = message_text.strip()[:80] or "LocalFix Assistant"

        db_ctx = build_database_context(db, user, message_text)
        reply_text, engine_used = await generate_assistant_reply(
            db_ctx, history, message_text.strip()
        )

        actions = db_ctx["suggested_actions"]
        if db_ctx["is_authenticated"] and db_ctx["user_bookings"]:
            actions = [{"label": "Go to My Bookings", "url": "/bookings.html"}] + actions[:2]

        assistant_msg = ChatMessage(
            session_id=session.id,
            sender_role="assistant",
            message_text=reply_text,
            metadata_json={"engine": engine_used, "suggested_actions": actions},
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(user_msg)
        db.refresh(assistant_msg)

        return ChatSendResponse(
            session_uuid=session.session_uuid,
            user_message=ChatMessageOut.model_validate(user_msg),
            assistant_message=ChatMessageOut.model_validate(assistant_msg),
            suggested_actions=actions,
        )
