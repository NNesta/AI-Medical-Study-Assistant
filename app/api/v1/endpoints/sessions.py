from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud
from app.api.deps import get_db
from app.schemas.message import MessageRead
from app.schemas.session import SessionDeletedResponse, SessionHistoryResponse

router = APIRouter()


@router.get("/sessions/{session_id}", response_model=SessionHistoryResponse, tags=["Sessions"])
def get_session_history(session_id: str, db: Session = Depends(get_db)):
    """Fetch the full message history for a given conversation."""
    conversation = crud.get_conversation(db, session_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail=f"Unknown session_id '{session_id}'.")

    messages = crud.get_messages(db, session_id)
    return SessionHistoryResponse(
        session_id=conversation.id,
        created_at=conversation.created_at,
        messages=[MessageRead.model_validate(m) for m in messages],
    )


@router.delete("/sessions/{session_id}", response_model=SessionDeletedResponse, tags=["Sessions"])
def delete_session(session_id: str, db: Session = Depends(get_db)):
    """Delete a conversation and forget its history."""
    deleted = crud.delete_conversation(db, session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Unknown session_id '{session_id}'.")
    return SessionDeletedResponse(session_id=session_id, deleted=True)
