"""
Combines every endpoint router under app/api/v1/endpoints/ into one
router, which app/main.py then mounts under the API_V1_PREFIX.

Adding a new group of endpoints later is just:
  1. create app/api/v1/endpoints/your_feature.py with its own router
  2. include_router() it here
"""

from fastapi import APIRouter

from app.api.v1.endpoints import chat, health, sessions

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(sessions.router)
