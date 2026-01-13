"""
Authentication endpoints
Google OAuth implementation
"""

from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google.auth.transport import requests
from google.oauth2 import id_token
from typing import Optional
from urllib.parse import urlencode

from app.db.base import get_db
from app.models.user import User
from app.core.config import settings
from app.core.security import create_access_token

router = APIRouter()


@router.get("/google")
async def google_auth():
    """Initiate Google OAuth flow"""
    from google_auth_oauthlib.flow import Flow

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
            }
        },
        scopes=["openid", "https://www.googleapis.com/auth/userinfo.email",
                "https://www.googleapis.com/auth/userinfo.profile"],
    )
    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI

    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )

    return {"authorization_url": authorization_url, "state": state}


@router.get("/google/callback")
async def google_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db),
):
    """Handle Google OAuth callback"""
    from google_auth_oauthlib.flow import Flow

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
            }
        },
        scopes=["openid", "https://www.googleapis.com/auth/userinfo.email",
                "https://www.googleapis.com/auth/userinfo.profile"],
    )
    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI

    try:
        flow.fetch_token(code=code)
        credentials = flow.credentials

        # Verify the ID token
        idinfo = id_token.verify_oauth2_token(
            credentials.id_token,
            requests.Request(),
            settings.GOOGLE_CLIENT_ID,
        )

        google_id = idinfo.get("sub")
        email = idinfo.get("email")
        full_name = idinfo.get("name")
        avatar_url = idinfo.get("picture")

        if not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not provided by Google",
            )

        # Find or create user
        user = db.query(User).filter(User.google_id == google_id).first()

        if not user:
            # Check if user with email exists
            user = db.query(User).filter(User.email == email).first()
            if user:
                # Link Google account to existing user
                user.google_id = google_id
                if not user.avatar_url:
                    user.avatar_url = avatar_url
                if not user.full_name:
                    user.full_name = full_name
            else:
                # Create new user
                user = User(
                    email=email,
                    full_name=full_name,
                    avatar_url=avatar_url,
                    google_id=google_id,
                    is_verified=True,
                )
                db.add(user)
        else:
            # Update user info
            user.email = email
            if full_name:
                user.full_name = full_name
            if avatar_url:
                user.avatar_url = avatar_url
            user.is_verified = True

        db.commit()
        db.refresh(user)

        # Create access token
        access_token = create_access_token(
            data={"sub": user.email, "user_id": user.id})

        # Redirect to frontend callback with token
        frontend_callback_url = settings.FRONTEND_CALLBACK_URL

        # Pass token in URL query params
        # Frontend will extract it and store it
        redirect_url = f"{frontend_callback_url}?token={access_token}"

        return RedirectResponse(url=redirect_url)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Authentication failed: {str(e)}",
        )


@router.get("/me")
async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """Get current authenticated user"""
    from app.core.security import verify_token

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
        )

    try:
        # Extract token from "Bearer <token>"
        token = authorization.replace("Bearer ", "")
        payload = verify_token(token)
        user_id = payload.get("user_id")

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "avatar_url": user.avatar_url,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
