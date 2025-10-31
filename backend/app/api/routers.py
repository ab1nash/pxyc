"""
API Router Registration
Centralized router management for FastAPI application
"""
from fastapi import FastAPI
from .prior_authorization import router as pa_router
from .vertex_test import router as vertex_test_router
from .documentation_engine import router as documentation_router


def register_routers(app: FastAPI):
    """
    Register all API routers with the FastAPI application
    
    Usage in main.py:
        from app.api.routers import register_routers
        register_routers(app)
    """
    # Prior Authorization endpoints (Phase 3 - PAS)
    app.include_router(pa_router)

    # Vertex AI Test endpoints (AI Infrastructure)
    app.include_router(vertex_test_router)

    # Documentation Engine endpoints (AI Phase 2)
    app.include_router(documentation_router)

    # Add other routers here as they are created
    # Example:
    # from .claims import router as claims_router
    # app.include_router(claims_router)
