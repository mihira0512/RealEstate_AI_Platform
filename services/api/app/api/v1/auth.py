"""
Authentication & User Management Endpoints
Login, logout, profile, registration, password reset
"""

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

# Import security functions
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    TokenData,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


# ============== Request/Response Models ==============

class LoginRequest(BaseModel):
    """User login request"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response with token"""
    access_token: str
    token_type: str
    user_id: int
    username: str
    email: str


class RegisterRequest(BaseModel):
    """User registration request"""
    username: str
    email: str
    password: str
    full_name: Optional[str] = None


class RegisterResponse(BaseModel):
    """Registration response"""
    user_id: int
    username: str
    email: str
    message: str


class ProfileResponse(BaseModel):
    """User profile response"""
    user_id: int
    username: str
    email: str
    full_name: Optional[str]
    preferences: dict


class PasswordChangeRequest(BaseModel):
    """Password change request"""
    old_password: str
    new_password: str


class PasswordChangeResponse(BaseModel):
    """Password change response"""
    message: str
    success: bool


# ============== Endpoints ==============

@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    """
    User login endpoint
    Returns JWT access token
    """
    
    # Mock user database - in production, query real database
    # Pre-hashed passwords for demo (hash of "demo123" and "investor123")
    MOCK_USERS = {
        "demo_user": {
            "user_id": 1,
            "password": "demo123",  # Plaintext for mock - use hash in production
            "email": "demo@mhpp.com",
            "full_name": "Demo User"
        },
        "investor": {
            "user_id": 2,
            "password": "investor123",  # Plaintext for mock - use hash in production
            "email": "investor@mhpp.com",
            "full_name": "Investor User"
        }
    }
    
    user = MOCK_USERS.get(request.username)
    
    # Simple password check for mock (use verify_password with hash in production)
    if not user or user["password"] != request.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    access_token = create_access_token(
        user_id=user["user_id"],
        username=request.username,
        email=user["email"]
    )
    
    logger.info(f"User {request.username} logged in successfully")
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user["user_id"],
        username=request.username,
        email=user["email"]
    )


@router.post("/register", response_model=RegisterResponse)
def register(request: RegisterRequest):
    """
    User registration endpoint
    Creates new user account
    """
    
    # Validate email format (EmailStr does this)
    # In production, check if user already exists in database
    
    new_user_id = 3  # In production, generate from database
    password_hash = hash_password(request.password)
    
    # In production, save to database
    logger.info(f"New user registered: {request.username}")
    
    return RegisterResponse(
        user_id=new_user_id,
        username=request.username,
        email=request.email,
        message="Registration successful. Please log in."
    )


@router.get("/profile", response_model=ProfileResponse)
def get_profile(current_user: TokenData = Depends(get_current_user)):
    """
    Get current user profile
    Requires valid JWT token
    """
    
    # In production, fetch full profile from database
    return ProfileResponse(
        user_id=current_user.user_id,
        username=current_user.username,
        email=current_user.email,
        full_name="User Full Name",
        preferences={
            "preferred_state": "VIC",
            "preferred_country": "AU",
            "preferred_property_type": "house",
            "price_range": {"min": 300000, "max": 1000000},
            "notification_preferences": {
                "email_alerts": True,
                "price_drops": True,
                "new_listings": True
            }
        }
    )


@router.put("/profile")
def update_profile(
    current_user: TokenData = Depends(get_current_user),
    full_name: Optional[str] = None,
    preferences: Optional[dict] = None
):
    """
    Update user profile
    """
    
    # In production, update database
    logger.info(f"User {current_user.username} updated profile")
    
    return {
        "message": "Profile updated successfully",
        "user_id": current_user.user_id
    }


@router.post("/change-password", response_model=PasswordChangeResponse)
def change_password(
    request: PasswordChangeRequest,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Change user password
    """
    
    # In production, verify old password against stored hash
    # Then update to new password hash
    
    logger.info(f"User {current_user.username} changed password")
    
    return PasswordChangeResponse(
        message="Password changed successfully",
        success=True
    )


@router.post("/logout")
def logout(current_user: TokenData = Depends(get_current_user)):
    """
    Logout endpoint
    In production, invalidate token in blacklist/cache
    """
    
    logger.info(f"User {current_user.username} logged out")
    
    return {
        "message": "Logged out successfully",
        "user_id": current_user.user_id
    }


@router.post("/refresh-token")
def refresh_token(current_user: TokenData = Depends(get_current_user)):
    """
    Refresh access token
    Returns new JWT with fresh expiration
    """
    
    new_token = create_access_token(
        user_id=current_user.user_id,
        username=current_user.username,
        email=current_user.email
    )
    
    return {
        "access_token": new_token,
        "token_type": "bearer"
    }


# Test endpoint - remove in production
@router.get("/test-login")
def test_login():
    """
    Test login credentials
    Demo user: username=demo_user, password=demo123
    """
    
    return {
        "message": "Use these credentials to test login:",
        "demo_user": {
            "username": "demo_user",
            "password": "demo123",
            "email": "demo@mhpp.com"
        },
        "investor": {
            "username": "investor",
            "password": "investor123",
            "email": "investor@mhpp.com"
        }
    }
