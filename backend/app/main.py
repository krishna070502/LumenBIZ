"""
LumenBiz FastAPI Application

Main entry point for the backend API.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.v1.router import api_router
from app.db.session import init_db

# GraphQL - optional, requires strawberry-graphql
try:
    from app.api.graphql import graphql_router
    GRAPHQL_AVAILABLE = True
except ImportError:
    graphql_router = None
    GRAPHQL_AVAILABLE = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        description="Multi-Agent AI Business Services Platform - Your digital consulting firm",
        version="0.1.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # REST API router
    app.include_router(api_router, prefix="/api/v1")
    
    # GraphQL API (optional)
    if GRAPHQL_AVAILABLE and graphql_router:
        app.include_router(graphql_router, prefix="/api")
        print("✅ GraphQL API enabled at /api/graphql")

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": "0.1.0",
            "graphql_enabled": GRAPHQL_AVAILABLE,
        }

    return app


app = create_app()

