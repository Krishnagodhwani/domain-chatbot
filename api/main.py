"""
FastAPI application with OAuth authentication.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
import os

from api.routes import health, chat, auth


app = FastAPI(
    title="Domain-Specific AI Chatbot API",
    description="AI chatbot with Google OAuth and multi-user support",
    version="2.0.0"
)

# CORS MUST BE FIRST (before SessionMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],  # Fixed: removed trailing space
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Session middleware AFTER CORS
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "your-secret-key-here"),
    max_age=3600,
    same_site="lax",
    https_only=False  # Set to True in production
)

# Include routers
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(auth.router)

@app.on_event("startup")
async def startup():
    print("🚀 API started with OAuth support!")