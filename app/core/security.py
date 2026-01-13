"""
Security utilities
JWT token creation and verification, password hashing
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
import bcrypt
import hashlib

from app.core.config import settings


def create_access_token(data: Dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Dict:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY,
                             algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise ValueError("Invalid token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    # Hash password with SHA256 first to handle bcrypt's 72-byte limit
    password_hash = hashlib.sha256(plain_password.encode()).hexdigest()
    # Convert to bytes for bcrypt
    password_bytes = password_hash.encode('utf-8')
    # Verify using bcrypt
    return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    """Hash a password using SHA256 + bcrypt to handle passwords longer than 72 bytes"""
    # First hash with SHA256 to handle bcrypt's 72-byte limit
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    # Convert to bytes for bcrypt
    password_bytes = password_hash.encode('utf-8')
    # Generate salt and hash with bcrypt
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # Return as string
    return hashed.decode('utf-8')
