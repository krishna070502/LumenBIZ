"""Conversation and Message models."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional, List
import uuid
import enum

from sqlalchemy import String, DateTime, ForeignKey, JSON, Text, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.business_profile import BusinessProfile


class MessageRole(str, enum.Enum):
    """Message role types."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    AGENT = "agent"


class Conversation(Base):
    """Conversation model storing chat history."""
    
    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    business_profile_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("business_profiles.id"), nullable=True
    )

    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Orchestration persistence (Phase 2.2)
    last_intent: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    last_roadmap: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    orchestration_responses: Mapped[Optional[list]] = mapped_column(JSON, default=[])
    context_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # For long chats

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="conversations")
    business_profile: Mapped[Optional["BusinessProfile"]] = relationship(
        "BusinessProfile", back_populates="conversations"
    )
    messages: Mapped[List["Message"]] = relationship(
        "Message", 
        back_populates="conversation", 
        order_by="Message.created_at",
        lazy="selectin"
    )


class Message(Base):
    """Individual message in a conversation."""
    
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False, index=True
    )

    role: Mapped[MessageRole] = mapped_column(Enum(MessageRole), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # For agent messages
    agent_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    agent_response: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Orchestration metadata
    orchestration_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    conversation: Mapped["Conversation"] = relationship("Conversation", back_populates="messages")
