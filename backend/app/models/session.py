"""Session model with AI usage tracking."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional
import uuid

from sqlalchemy import String, Boolean, DateTime, ForeignKey, Integer, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User


class Session(Base):
    """
    Database-backed session for enterprise-grade token management.
    
    Enables:
    - Session revocation (logout)
    - Logout from all devices
    - Token version invalidation
    - Session tracking/audit
    - AI usage tracking per session (for billing/abuse detection)
    """
    
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )

    # Session identification
    session_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, index=True)

    # Token version - increment to invalidate all tokens for this session
    token_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Session metadata
    device_info: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Session state
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    revocation_reason: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # AI Usage Tracking (SaaS-grade billing/abuse)
    ai_calls_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    ai_tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    ai_cost_estimate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    last_activity: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")

    def revoke(self, reason: str = "user_logout") -> None:
        """Revoke this session."""
        self.revoked = True
        self.revoked_at = datetime.utcnow()
        self.revocation_reason = reason
        self.is_active = False

    def is_valid(self) -> bool:
        """Check if session is still valid."""
        if self.revoked:
            return False
        if not self.is_active:
            return False
        if datetime.utcnow() > self.expires_at:
            return False
        return True

    def refresh_activity(self) -> None:
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()

    def record_ai_usage(
        self, 
        tokens_used: int = 0, 
        cost_estimate: float = 0.0
    ) -> None:
        """
        Record AI usage for this session.
        
        Call this after each LLM call to track:
        - Number of AI calls
        - Total tokens consumed
        - Estimated cost
        """
        self.ai_calls_count += 1
        self.ai_tokens_used += tokens_used
        self.ai_cost_estimate += cost_estimate
