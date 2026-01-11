"""
User management API endpoints
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr


router = APIRouter(prefix="/users", tags=["users"])


class UserResponse(BaseModel):
    """User response model"""
    id: int
    email: str
    created_at: datetime
    # NON-BREAKING: Adding optional fields like 'last_login_at' is safe
    # last_login_at: Optional[datetime] = None


class CreateUserRequest(BaseModel):
    """Create user request"""
    email: EmailStr
    password: str


class UpdateUserRequest(BaseModel):
    """Update user request"""
    email: Optional[EmailStr] = None


# Mock user database
USERS_DB = {
    1: {"id": 1, "email": "user@example.com", "created_at": datetime.now()},
    2: {"id": 2, "email": "admin@example.com", "created_at": datetime.now()},
}


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """
    Get user by ID
    
    IMPACT SCENARIO:
    - Called by frontend-app to show user profile
    - Called by mobile-app for user settings
    - Called by reporting-service for analytics
    """
    user = USERS_DB.get(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    return UserResponse(**user)


@router.get("/", response_model=List[UserResponse])
async def list_users(limit: int = 10, offset: int = 0):
    """List all users with pagination"""
    users = list(USERS_DB.values())[offset:offset + limit]
    return [UserResponse(**u) for u in users]


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(request: CreateUserRequest):
    """
    Create new user
    
    DEPENDENCY NOTE:
    This uses the auth-lib for password hashing (not shown in demo)
    """
    new_id = max(USERS_DB.keys()) + 1
    
    new_user = {
        "id": new_id,
        "email": request.email,
        "created_at": datetime.now()
    }
    
    USERS_DB[new_id] = new_user
    
    return UserResponse(**new_user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, request: UpdateUserRequest):
    """Update user information"""
    user = USERS_DB.get(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    if request.email:
        user["email"] = request.email
    
    return UserResponse(**user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    """Delete user"""
    if user_id not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    del USERS_DB[user_id]
    return None

