from fastapi import FastAPI

from app.api.v1.api import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A stateful, medical-only AI chatbot for doctors and medical "
        "students, powered by Anthropic's Claude. Start a conversation "
        "with POST /api/v1/chat (omit session_id), then keep sending the "
        "returned session_id with follow-up messages to preserve context."
    ),
    version=settings.APP_VERSION,
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)
