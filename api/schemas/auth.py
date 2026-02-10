"""
Authentication schemas.
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, Literal
import re


class UserCreate(BaseModel):
    """User registration schema."""
    email: EmailStr
    name: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=8)
    
    @validator('password')
    def validate_password_bytes(cls, v):
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password too long')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "name": "John Doe",
                "password": "SecurePass123"
            }
        }


class PasswordlessLoginRequest(BaseModel):
    """Request passwordless login (sends magic link/OTP)."""
    email: EmailStr
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com"
            }
        }


class PasswordlessVerify(BaseModel):
    """Verify passwordless login with OTP."""
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "otp": "123456"
            }
        }


class UserResponse(BaseModel):
    """User response schema."""
    id: int
    email: str
    name: str
    provider: Optional[str] = None
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str
    user: UserResponse