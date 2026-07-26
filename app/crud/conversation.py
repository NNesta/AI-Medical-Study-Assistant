from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message


def create_conversation(db: Session) -> Conversation:
    conversation = Conversation()
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversation(db: Session, session_id: str) -> Conversation | None:
    return db.get(Conversation, session_id)


def add_message(db: Session, session_id: str, role: str, content: str) -> Message:
    message = Message(conversation_id=session_id, role=role, content=content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_messages(
    db: Session, session_id: str, limit: int | None = None
) -> list[Message]:
    query = (
        select(Message)
        .where(Message.conversation_id == session_id)
        .order_by(Message.id)
    )
    all_messages = list(db.scalars(query))
    if limit is not None and len(all_messages) > limit:
        return all_messages[-limit:]
    return all_messages


def count_user_messages(db: Session, session_id: str) -> int:
    query = (
        select(func.count())
        .select_from(Message)
        .where(Message.conversation_id == session_id, Message.role == "user")
    )
    return db.scalar(query) or 0


def delete_conversation(db: Session, session_id: str) -> bool:
    conversation = get_conversation(db, session_id)
    if conversation is None:
        return False
    db.delete(conversation)  # cascades to its messages
    db.commit()
    return True
