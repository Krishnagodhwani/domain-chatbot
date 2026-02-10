"""
OTP (One-Time Password) utilities for passwordless login.
"""

import random
import string
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional
import threading

# In-memory OTP storage (use Redis in production!)
_otp_storage: Dict[str, dict] = {}
_lock = threading.Lock()

def generate_otp(email: str, expiry_minutes: int = 10) -> str:
    """
    Generate a 6-digit OTP for email.
    Returns the OTP code.
    """
    # Generate 6-digit code
    otp = ''.join(random.choices(string.digits, k=6))
    
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expiry_minutes)
    
    with _lock:
        _otp_storage[email.lower()] = {
            'code': otp,
            'expires_at': expires_at,
            'attempts': 0
        }
    
    return otp

def verify_otp(email: str, otp: str, max_attempts: int = 3) -> bool:
    """
    Verify OTP for email.
    Returns True if valid, False otherwise.
    """
    email = email.lower()
    
    with _lock:
        stored = _otp_storage.get(email)
        
        if not stored:
            return False
        
        # Check expiry
        if datetime.now(timezone.utc) > stored['expires_at']:
            del _otp_storage[email]
            return False
        
        # Check attempts
        if stored['attempts'] >= max_attempts:
            del _otp_storage[email]
            return False
        
        # Verify code
        if stored['code'] == otp:
            del _otp_storage[email]  # Remove after successful use
            return True
        
        # Increment attempts
        stored['attempts'] += 1
        return False

def cleanup_expired_otps():
    """Remove expired OTPs (call periodically)."""
    now = datetime.now(timezone.utc)
    with _lock:
        expired = [
            email for email, data in _otp_storage.items() 
            if now > data['expires_at']
        ]
        for email in expired:
            del _otp_storage[email]

def get_otp_for_display(email: str) -> Optional[str]:
    """
    Get OTP for testing purposes only.
    Remove this in production!
    """
    email = email.lower()
    with _lock:
        data = _otp_storage.get(email)
        return data['code'] if data else None