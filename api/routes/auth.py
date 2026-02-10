"""
Authentication routes with passwordless login for OAuth users.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request, Form, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import os
import secrets
import html

from api.database import get_db, User
from api.schemas.auth import (
    Token, UserResponse, UserCreate, 
    PasswordlessLoginRequest, PasswordlessVerify
)
from api.oauth import oauth
from api.utils.security import hash_password, verify_password
from api.utils.otp import generate_otp, verify_otp, get_otp_for_display
from api.utils.email import send_otp_email


router = APIRouter(prefix="/auth", tags=["authentication"])

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_hex(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7

security = HTTPBearer()


def create_access_token(data: dict):
    """Create JWT token."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    """Get current user from token."""
    user = db.query(User).filter(User.email == token_data.get("sub")).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ==================== PASSWORDLESS LOGIN FOR GOOGLE USERS ====================

@router.post("/passwordless/request")
async def request_passwordless_login(
    request: Request,
    login_data: PasswordlessLoginRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Request passwordless login.
    Sends OTP to email if user exists and is a Google OAuth user.
    """
    email = html.escape(login_data.email.lower().strip())
    
    # Check if user exists
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        # Don't reveal if user exists
        return {
            "message": "If an account exists, a login code has been sent.",
            "email": email
        }
    
    # Check if user is a Google OAuth user (no password)
    if user.hashed_password:
        raise HTTPException(
            status_code=400,
            detail="This account has a password. Please use regular login."
        )
    
    # Generate OTP
    otp = generate_otp(email)
    
    # Send email in background (non-blocking)
    background_tasks.add_task(send_otp_email, email, otp, user.name)
    
    # PRODUCTION RESPONSE (safe - no OTP exposed)
    return {
        "message": "Login code sent to your email.",
        "email": email
    }
    
    # DEVELOPMENT ONLY - Uncomment below for testing:
    # return {
    #     "message": "Login code sent to your email.",
    #     "email": email,
    #     "dev_otp": otp,
    #     "note": "Development mode - OTP shown for testing"
    # }


@router.post("/passwordless/verify", response_model=Token)
def verify_passwordless_login(
    verify_data: PasswordlessVerify,
    db: Session = Depends(get_db)
):
    """
    Verify OTP and login user without password.
    Only works for Google OAuth users.
    """
    email = html.escape(verify_data.email.lower().strip())
    otp = verify_data.otp.strip()
    
    # Verify OTP
    if not verify_otp(email, otp):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired code."
        )
    
    # Get user
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Double-check this is a Google user (no password)
    if user.hashed_password:
        raise HTTPException(
            status_code=400,
            detail="This account requires a password."
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create token
    access_token = create_access_token(data={"sub": user.email, "name": user.name})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        }
    }


# ==================== REGULAR ROUTES (unchanged) ====================

@router.post("/register", response_model=Token)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register new user with email/password."""
    email = html.escape(user_data.email.lower().strip())
    name = html.escape(user_data.name.strip())
    
    # Check if user exists
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    hashed_pw = hash_password(user_data.password) if user_data.password else None
    
    # Create user
    user = User(
        email=email,
        name=name,
        hashed_password=hashed_pw,
        provider="email"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    access_token = create_access_token(data={"sub": user.email, "name": user.name})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        }
    }


@router.post("/login", response_model=Token)
def login(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Login with email/password."""
    email = html.escape(email.lower().strip())
    
    # Find user
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Check if user has password
    if not user.hashed_password:
        # This is a Google user - suggest passwordless login
        raise HTTPException(
            status_code=400,
            detail="This account uses Google login. Use 'Login without password' option."
        )
    
    # Verify password
    if not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    access_token = create_access_token(data={"sub": user.email, "name": user.name})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        }
    }


# ==================== GOOGLE OAUTH (unchanged) ====================

@router.get("/google/login")
async def google_login(request: Request):
    """Initiate Google OAuth login."""
    redirect_uri = "http://localhost:8000/auth/google/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/google/callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Google OAuth callback."""
    try:
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            raise HTTPException(status_code=400, detail="Failed to get user info")
        
        email = user_info.get('email')
        name = user_info.get('name')
        google_id = user_info.get('sub')
        
        # Check if user exists
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            # Create new Google user (no password)
            user = User(
                email=email,
                name=name,
                provider="google",
                provider_id=google_id,
                hashed_password=None  # No password for Google users
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        # Create JWT token
        access_token = create_access_token(data={"sub": email, "name": name})
        
        # Redirect to frontend with token
        frontend_url = "http://localhost:5500/index.html"
        redirect_url = f"{frontend_url}?token={access_token}&email={email}&name={name}"
        
        return RedirectResponse(url=redirect_url, status_code=302)
        
    except Exception as e:
        frontend_url = "http://localhost:5500/index.html"
        error_url = f"{frontend_url}?error={str(e)}"
        return RedirectResponse(url=error_url, status_code=302)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info."""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name,
        "provider": current_user.provider
    }