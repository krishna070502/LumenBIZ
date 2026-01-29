"""
Analytics Models - Usage Tracking and Cost Optimization.

Tracks:
- Token usage per request
- Cost per agent/provider
- Daily/monthly aggregates
- Budget thresholds
"""

from datetime import datetime
from typing import Optional
import uuid
import enum

from sqlalchemy import String, DateTime, ForeignKey, Integer, Float, Enum, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.db.session import Base


class LLMProvider(str, enum.Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    FALLBACK = "fallback"


class UsageRecord(Base):
    """Individual usage record for each LLM call."""
    
    __tablename__ = "usage_records"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Who
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=True, index=True
    )
    conversation_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=True
    )
    
    # What
    agent_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    provider: Mapped[LLMProvider] = mapped_column(Enum(LLMProvider), nullable=False, index=True)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Usage
    input_tokens: Mapped[int] = mapped_column(Integer, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    
    # Cost (in USD cents for precision)
    cost_cents: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Timing
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    
    # Indexes for efficient aggregation
    __table_args__ = (
        Index('ix_usage_user_date', 'user_id', 'created_at'),
        Index('ix_usage_provider_date', 'provider', 'created_at'),
        Index('ix_usage_agent_date', 'agent_id', 'created_at'),
    )


class DailyUsageSummary(Base):
    """Pre-aggregated daily usage for fast dashboard queries."""
    
    __tablename__ = "daily_usage_summaries"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Dimensions
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    agent_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    provider: Mapped[Optional[LLMProvider]] = mapped_column(Enum(LLMProvider), nullable=True)
    
    # Aggregates
    request_count: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_cost_cents: Mapped[float] = mapped_column(Float, default=0.0)
    avg_latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    # Unique constraint per dimension combination per day
    __table_args__ = (
        Index('ix_daily_user_date', 'user_id', 'date', unique=False),
    )


class BudgetThreshold(Base):
    """Budget limits and alerts for users/organizations."""
    
    __tablename__ = "budget_thresholds"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True
    )
    
    # Limits (in USD cents)
    daily_limit_cents: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_limit_cents: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Alert thresholds (percentage of limit)
    alert_at_percent: Mapped[int] = mapped_column(Integer, default=80)
    
    # Actions when limit reached
    fallback_to_cheaper: Mapped[bool] = mapped_column(default=True)
    block_at_limit: Mapped[bool] = mapped_column(default=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Cost per 1K tokens (in USD cents) - Updated Jan 2024
COST_PER_1K_TOKENS = {
    "gpt-4o": {"input": 0.25, "output": 1.0},
    "gpt-4o-mini": {"input": 0.015, "output": 0.06},
    "gpt-4-turbo": {"input": 1.0, "output": 3.0},
    "gpt-3.5-turbo": {"input": 0.05, "output": 0.15},
    "claude-3-opus": {"input": 1.5, "output": 7.5},
    "claude-3-sonnet": {"input": 0.3, "output": 1.5},
    "claude-3-haiku": {"input": 0.025, "output": 0.125},
    "gemini-1.5-pro": {"input": 0.125, "output": 0.5},
    "gemini-1.5-flash": {"input": 0.0075, "output": 0.03},
}


def calculate_cost_cents(model: str, input_tokens: int, output_tokens: int) -> float:
    """Calculate cost in cents for a given model and token usage."""
    pricing = COST_PER_1K_TOKENS.get(model, {"input": 0.1, "output": 0.3})  # Default fallback
    input_cost = (input_tokens / 1000) * pricing["input"]
    output_cost = (output_tokens / 1000) * pricing["output"]
    return round(input_cost + output_cost, 4)
