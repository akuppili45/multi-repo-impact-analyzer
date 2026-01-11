"""
Authentication API endpoints
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr


router = APIRouter(prefix="/auth", tags=["authentication"])


class LoginRequest(BaseModel):
    """Login request model"""
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    """Login response model"""
    token: str
    user_id: int
    # NOTE: If we add 'email_verified: bool' as required field,
    # it would be a BREAKING CHANGE affecting frontend and mobile apps!


class User(BaseModel):
    """User model"""
    id: int
    email: str
    created_at: datetime


# Mock user database
USERS_DB = {
    1: {"id": 1, "email": "user@example.com", "password_hash": "hashed_password", "created_at": datetime.now()},
    2: {"id": 2, "email": "admin@example.com", "password_hash": "hashed_admin", "created_at": datetime.now()},
}


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    User login endpoint
    
    Returns JWT token on successful authentication.
    
    BREAKING CHANGE SCENARIO:
    If we add a required field like 'email_verified' to LoginResponse,
    all clients (frontend-app, mobile-app) must be updated!
    """
    # Mock authentication logic
    user = None
    for u in USERS_DB.values():
        if u["email"] == request.email:
            user = u
            break
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # In real app: verify password, generate JWT
    # For demo: just return mock token
    return LoginResponse(
        token=f"jwt_token_for_user_{user['id']}",
        user_id=user["id"]
    )


@router.post("/logout")
async def logout():
    """User logout endpoint"""
    return {"message": "Logged out successfully"}


@router.get("/verify")
async def verify_token(token: str):
    """
    Verify JWT token
    
    Returns user info if token is valid
    """
    # Mock token verification
    if not token.startswith("jwt_token_for_user_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    return {"valid": True, "message": "Token is valid"}

