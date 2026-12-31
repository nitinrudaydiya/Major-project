from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import ChatMessage, ChatSession


class ChatDAO:
    """Data access operations for MySQL-backed AI chat sessions and messages."""

    @staticmethod
    def get_session_by_uuid(db: Session, session_uuid: str) -> ChatSession | None:
        stmt = (
            select(ChatSession)
            .options(joinedload(ChatSession.messages))
            .where(ChatSession.session_uuid == session_uuid)
        )
        return db.scalar(stmt)

    @staticmethod
    def list_user_sessions(db: Session, user_id: int, limit: int = 10) -> list[ChatSession]:
        stmt = (
            select(ChatSession)
            .where(ChatSession.user_id == user_id)
            .order_by(ChatSession.updated_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def get_recent_messages(db: Session, session_id: int, limit: int = 12) -> list[ChatMessage]:
        stmt = (
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        rows = list(db.scalars(stmt).all())
        rows.reverse()
        return rows
