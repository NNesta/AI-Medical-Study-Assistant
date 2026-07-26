"""
Conversation service.

Coordinates the CRUD layer and the Claude client so the API route itself
stays a thin "receive request -> call service -> return response" layer.
"""

from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app import crud
from app.core.config import settings
from app.models.message import Message
from app.services.claude_client import ask_claude


def _to_model_history(messages: List[Message]) -> List[dict]:
    """Convert ORM Message rows into the {"role", "content"} dicts Claude expects."""
    return [{"role": m.role, "content": m.content} for m in messages]


def send_message(db: Session, session_id: Optional[str], user_message: str) -> Tuple[str, str, int]:
    """
    Handle one turn of the conversation:
      1. Get or create the conversation.
      2. Store the student's message.
      3. Ask Claude, using the (trimmed) conversation history for context.
      4. Store Claude's reply.

    Returns (session_id, reply_text, turn_count).
    Raises ValueError if a session_id was given but doesn't exist.
    """
    if session_id is None:
        conversation = crud.create_conversation(db)
        session_id = conversation.id
    else:
        conversation = crud.get_conversation(db, session_id)
        if conversation is None:
            raise ValueError(f"Unknown session_id '{session_id}'")

    crud.add_message(db, session_id, role="user", content=user_message)

    recent_messages = crud.get_messages(db, session_id, limit=settings.MAX_HISTORY_MESSAGES)
    reply_text = ask_claude(_to_model_history(recent_messages))

    crud.add_message(db, session_id, role="assistant", content=reply_text)

    turn_count = crud.count_user_messages(db, session_id)
    return session_id, reply_text, turn_count
