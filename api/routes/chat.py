"""
Chat API routes.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from typing import Dict

from api.schemas.chat import (
    ChatRequest, 
    ChatResponse, 
    DomainsListResponse,
    DomainInfo,
    ErrorResponse
)
from config.settings import load_config, DOMAINS
from core.chatbot import Chatbot


# Store chatbot instances (in production, use Redis/database)
chatbot_instances: Dict[str, Chatbot] = {}

router = APIRouter(prefix="/chat", tags=["chat"])


def get_chatbot(domain: str) -> Chatbot:
    """Get or create chatbot instance for domain."""
    if domain not in chatbot_instances:
        config = load_config(domain)
        chatbot_instances[domain] = Chatbot(config)
    return chatbot_instances[domain]


@router.post(
    "",
    response_model=ChatResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Send a message to the chatbot",
    description="Process a user message and get a domain-specific response."
)
async def chat(request: ChatRequest):
    """
    Chat with the domain-specific AI assistant.
    
    - **message**: Your question or message
    - **domain**: Domain to use (artificial_intelligence, finance, medical, law)
    - **conversation_id**: Optional ID to maintain conversation context
    """
    try:
        # Get chatbot for requested domain
        chatbot = get_chatbot(request.domain.value)
        
        # Process the query
        result = chatbot.process_query(request.message)
        
        return ChatResponse(
            success=True,
            response=result["response"],
            is_domain_valid=result["is_domain_valid"],
            confidence=result["confidence"],
            method=result["method"],
            domain=chatbot.current_domain,
            conversation_id=request.conversation_id
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/domains",
    response_model=DomainsListResponse,
    summary="List available domains",
    description="Get all available domains with their descriptions."
)
async def list_domains():
    """List all available domains."""
    domains = []
    for key, config in DOMAINS.items():
        domains.append(DomainInfo(
            key=key,
            name=config.name,
            description=config.description[:200] + "...",
            keyword_count=len(config.keywords)
        ))
    
    return DomainsListResponse(domains=domains)


@router.post(
    "/{domain}/clear",
    summary="Clear conversation history",
    description="Clear the conversation history for a specific domain."
)
async def clear_history(domain: str):
    """Clear conversation history for a domain."""
    if domain in chatbot_instances:
        chatbot_instances[domain].clear_history()
        return {"success": True, "message": f"History cleared for {domain}"}
    
    return {"success": False, "message": "No history to clear"}