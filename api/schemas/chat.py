"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class DomainEnum(str, Enum):
    """Available domains."""
    artificial_intelligence = "artificial_intelligence"
    finance = "finance"
    medical = "medical"
    law = "law"


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    domain: DomainEnum = Field(default=DomainEnum.artificial_intelligence, description="Domain for the query")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID for continuity")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "What is machine learning?",
                "domain": "artificial_intelligence",
                "conversation_id": "conv_123"
            }
        }


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    success: bool
    response: str
    is_domain_valid: bool
    confidence: float = Field(..., ge=0.0, le=1.0)
    method: str
    domain: str
    conversation_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "response": "Machine learning is...",
                "is_domain_valid": True,
                "confidence": 0.95,
                "method": "keyword",
                "domain": "Artificial Intelligence",
                "conversation_id": "conv_123"
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model: str
    domain: str
    available: bool


class DomainInfo(BaseModel):
    """Domain information."""
    key: str
    name: str
    description: str
    keyword_count: int


class DomainsListResponse(BaseModel):
    """List of available domains."""
    domains: List[DomainInfo]


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    detail: Optional[str] = None