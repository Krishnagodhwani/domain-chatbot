"""
Health check routes.
"""

from fastapi import APIRouter

from api.schemas.chat import HealthResponse
from config.settings import load_config
from core.chatbot import Chatbot


router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API and LLM are working."
)
async def health_check():
    """Check API health."""
    try:
        config = load_config()
        chatbot = Chatbot(config)
        
        return HealthResponse(
            status="healthy",
            model=config.groq.model_name,
            domain=config.domain.name,
            available=chatbot.is_ready
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            model="unknown",
            domain="unknown",
            available=False
        )


@router.get("/", summary="Root endpoint")
async def root():
    """API root."""
    return {
        "message": "Domain-Specific AI Chatbot API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }