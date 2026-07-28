from sqlalchemy.orm import Session

from app import crud
from app.core.config import settings
from app.models.message import Message
from app.services.claude_client import ask_claude


def _to_model_history(messages: list[Message]) -> list[dict]:
    return [{"role": m.role, "content": m.content} for m in messages]


def send_message(
    db: Session, session_id: str | None, user_message: str
) -> tuple[str, str, int]:
    if session_id is None:
        conversation = crud.create_conversation(db)
        session_id = conversation.id
    else:
        conversation = crud.get_conversation(db, session_id)
        if conversation is None:
            raise ValueError(f"Unknown session_id '{session_id}'")

    crud.add_message(db, session_id, role="user", content=user_message)

    recent_messages = crud.get_messages(
        db, session_id, limit=settings.MAX_HISTORY_MESSAGES
    )
    reply_text = ask_claude(_to_model_history(recent_messages))

    crud.add_message(db, session_id, role="assistant", content=reply_text)

    turn_count = crud.count_user_messages(db, session_id)
    return session_id, reply_text, turn_count
