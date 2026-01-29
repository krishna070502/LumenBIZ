"""
Auth Service - Session Management.

Handles:
- User registration and login
- Session creation with token versioning
- Session validation and revocation
- AI usage tracking per session
"""

from typing import Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
import uuid

from app.models.user import User
from app.models.session import Session
from app.core.security import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_session_id,
    TokenPayload,
)
from app.config import settings


class AuthService:
    """
    Authentication and session management service.
    
    Provides:
    - User registration with password hashing
    - Login with session creation
    - Token validation against database
    - Session revocation (logout, logout-all)
    - AI usage tracking per session
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register_user(
        self,
        email: str,
        password: str,
        full_name: Optional[str] = None,
    ) -> User:
        """
        Register a new user.
        
        Returns the created user (without password).
        """
        # Check if user exists
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        existing = result.scalar_one_or_none()
        
        if existing:
            raise ValueError("User with this email already exists")

        # Create user
        user = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            is_active=True,
            is_verified=False,  # Email verification can be added
        )

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def login(
        self,
        email: str,
        password: str,
        device_info: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> Tuple[User, str, str, str]:
        """
        Authenticate user and create session.
        
        Returns:
            Tuple of (user, access_token, refresh_token, session_id)
        """
        # Find user
        result = await self.db.execute(
            select(User).where(User.email == email, User.is_active == True)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid email or password")

        # Create session
        session_id = generate_session_id()
        token_version = 1

        session = Session(
            user_id=user.id,
            session_id=session_id,
            token_version=token_version,
            device_info=device_info,
            ip_address=ip_address,
            is_active=True,
            expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        self.db.add(session)
        await self.db.commit()

        # Generate tokens
        access_token = create_access_token(
            user_id=str(user.id),
            session_id=session_id,
            token_version=token_version,
        )

        refresh_token = create_refresh_token(
            user_id=str(user.id),
            session_id=session_id,
            token_version=token_version,
        )

        return user, access_token, refresh_token, session_id

    async def validate_token(self, token: str) -> Optional[Tuple[User, Session]]:
        """
        Validate an access token against the database.
        
        This is the core of DB-backed session management:
        - Decodes JWT to get session_id and token_version
        - Checks session exists and is not revoked
        - Validates token_version matches (for invalidation)
        
        Returns tuple of (user, session) if valid, None otherwise.
        """
        try:
            payload = decode_token(token)
        except Exception:
            return None

        if not payload or not payload.session_id:
            return None

        # Find session in database
        result = await self.db.execute(
            select(Session).where(
                Session.session_id == payload.session_id,
                Session.is_active == True,
                Session.revoked == False,
            )
        )
        session = result.scalar_one_or_none()

        if not session:
            return None

        # Validate token version matches
        if session.token_version != payload.token_version:
            return None  # Token was invalidated

        # Check expiration
        if not session.is_valid():
            return None

        # Refresh last activity
        session.refresh_activity()
        await self.db.commit()

        # Get user
        user_result = await self.db.execute(
            select(User).where(User.id == session.user_id, User.is_active == True)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            return None

        return user, session

    async def refresh_tokens(
        self,
        refresh_token: str,
    ) -> Optional[Tuple[str, str]]:
        """
        Refresh access token using refresh token.
        
        Returns new (access_token, refresh_token) pair.
        """
        result = await self.validate_token(refresh_token)
        
        if not result:
            return None

        user, session = result

        # Generate new tokens with same session
        access_token = create_access_token(
            user_id=str(user.id),
            session_id=session.session_id,
            token_version=session.token_version,
        )

        new_refresh_token = create_refresh_token(
            user_id=str(user.id),
            session_id=session.session_id,
            token_version=session.token_version,
        )

        return access_token, new_refresh_token

    async def logout(self, session_id: str, reason: str = "user_logout") -> bool:
        """
        Revoke a specific session.
        """
        result = await self.db.execute(
            select(Session).where(Session.session_id == session_id)
        )
        session = result.scalar_one_or_none()

        if session:
            session.revoke(reason)
            await self.db.commit()
            return True

        return False

    async def logout_all(self, user_id: uuid.UUID, reason: str = "user_logout_all") -> int:
        """
        Revoke all sessions for a user.
        
        Returns count of revoked sessions.
        """
        result = await self.db.execute(
            select(Session).where(
                Session.user_id == user_id,
                Session.is_active == True,
                Session.revoked == False,
            )
        )
        sessions = result.scalars().all()

        count = 0
        for session in sessions:
            session.revoke(reason)
            count += 1

        await self.db.commit()
        return count

    async def invalidate_session_tokens(self, session_id: str) -> bool:
        """
        Invalidate all tokens for a session by incrementing token_version.
        
        This forces any existing tokens to become invalid without
        revoking the session itself. Useful for "sign out other devices".
        """
        result = await self.db.execute(
            select(Session).where(Session.session_id == session_id)
        )
        session = result.scalar_one_or_none()

        if session:
            session.token_version += 1
            await self.db.commit()
            return True

        return False

    async def record_ai_usage(
        self,
        session_id: str,
        tokens_used: int = 0,
        cost_estimate: float = 0.0,
    ) -> bool:
        """
        Record AI usage for a session.
        
        This is called after each LLM call to track:
        - Number of AI calls
        - Total tokens consumed
        - Estimated cost
        
        Used for:
        - Abuse detection
        - Enterprise billing
        - Rate limiting per plan
        """
        result = await self.db.execute(
            select(Session).where(Session.session_id == session_id)
        )
        session = result.scalar_one_or_none()

        if session:
            session.record_ai_usage(tokens_used, cost_estimate)
            await self.db.commit()
            return True

        return False

    async def get_session_ai_usage(
        self,
        session_id: str,
    ) -> Optional[dict]:
        """
        Get AI usage stats for a session.
        """
        result = await self.db.execute(
            select(Session).where(Session.session_id == session_id)
        )
        session = result.scalar_one_or_none()

        if session:
            return {
                "ai_calls_count": session.ai_calls_count,
                "ai_tokens_used": session.ai_tokens_used,
                "ai_cost_estimate": session.ai_cost_estimate,
            }

        return None

    async def get_user_total_ai_usage(
        self,
        user_id: uuid.UUID,
    ) -> dict:
        """
        Get total AI usage across all sessions for a user.
        """
        result = await self.db.execute(
            select(Session).where(Session.user_id == user_id)
        )
        sessions = result.scalars().all()

        return {
            "total_calls": sum(s.ai_calls_count for s in sessions),
            "total_tokens": sum(s.ai_tokens_used for s in sessions),
            "total_cost": sum(s.ai_cost_estimate for s in sessions),
            "session_count": len(sessions),
        }
