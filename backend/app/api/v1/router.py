"""
API v1 Router.

Aggregates all API endpoints.
"""

from fastapi import APIRouter

from app.api.v1.orchestration import router as orchestration_router
from app.api.v1.streaming import router as streaming_router
from app.api.v1.conversations import router as conversations_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.documents import router as documents_router
from app.api.v1.auth import router as auth_router
from app.api.v1.prioritization import router as prioritization_router


api_router = APIRouter()

# Include routers
api_router.include_router(auth_router)
api_router.include_router(orchestration_router)
api_router.include_router(streaming_router)
api_router.include_router(conversations_router)
api_router.include_router(analytics_router)
api_router.include_router(documents_router)
api_router.include_router(prioritization_router)

# Add more routers as they're created:
# api_router.include_router(profiles_router)

