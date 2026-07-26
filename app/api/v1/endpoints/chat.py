from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation_service import send_message

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Send a message to the AI Study Assistant.

    - If `session_id` is omitted, a new conversation is started and a
      fresh `session_id` is returned - save it and send it back on every
      following request to keep the conversation's memory intact.
    - The assistant only discusses medical topics. Off-topic questions
      (e.g. weather) are politely declined and it returns to whatever
      medical topic was active before the interruption.
    """
    try:
        session_id, reply, turn_count = send_message(db, request.session_id, request.message)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        # Something went wrong calling the upstream Anthropic API.
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return ChatResponse(session_id=session_id, reply=reply, turn_count=turn_count)
