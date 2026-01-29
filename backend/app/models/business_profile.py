"""Business Profile model."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional, List
import uuid

from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.conversation import Conversation


class BusinessProfile(Base):
    """
    Business profile model storing all business details.
    
    Extensible for multi-country support with India-specific fields.
    """
    
    __tablename__ = "business_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )

    # Location (extensible for multiple countries)
    country: Mapped[str] = mapped_column(String(100), default="India", nullable=False, index=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Business Details
    business_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    business_idea: Mapped[str] = mapped_column(String, nullable=False)
    business_type: Mapped[str] = mapped_column(String(100), nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Team & Finances
    founders: Mapped[int] = mapped_column(Integer, default=1)
    employees: Mapped[int] = mapped_column(Integer, default=0)
    budget: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    funding_stage: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Goals
    primary_goal: Mapped[str] = mapped_column(String(50), default="start")
    timeline: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Additional Context (JSON for flexibility)
    existing_registrations: Mapped[Optional[list]] = mapped_column(ARRAY(String), default=[])
    challenges: Mapped[Optional[list]] = mapped_column(ARRAY(String), default=[])
    additional_context: Mapped[Optional[dict]] = mapped_column(JSON, default={})

    # India-specific fields (nullable for other countries)
    pan_available: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    gst_registered: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    existing_entity_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Metadata
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="business_profiles")
    conversations: Mapped[List["Conversation"]] = relationship(
        "Conversation", back_populates="business_profile", lazy="selectin"
    )

    def to_context_dict(self) -> dict:
        """Convert to dictionary for agent context."""
        return {
            "country": self.country,
            "state": self.state,
            "city": self.city,
            "business_name": self.business_name,
            "business_idea": self.business_idea,
            "business_type": self.business_type,
            "industry": self.industry,
            "founders": self.founders,
            "employees": self.employees,
            "budget": self.budget,
            "funding_stage": self.funding_stage,
            "primary_goal": self.primary_goal,
            "timeline": self.timeline,
            "existing_registrations": self.existing_registrations or [],
            "challenges": self.challenges or [],
            "pan_available": self.pan_available,
            "gst_registered": self.gst_registered,
            "existing_entity_type": self.existing_entity_type,
        }
