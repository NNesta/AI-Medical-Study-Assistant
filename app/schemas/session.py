from datetime import datetime

from pydantic import BaseModel

from app.schemas.message import MessageRead


class SessionHistoryResponse(BaseModel):
    session_id: str
    created_at: datetime
    messages: list[MessageRead]


class SessionDeletedResponse(BaseModel):
    session_id: str
    deleted: bool
