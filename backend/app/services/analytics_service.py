"""
Analytics Service - Usage Tracking and Cost Optimization.

Provides:
- Real-time usage tracking
- Cost estimation and aggregation
- Budget monitoring and alerts
- Provider fallback recommendations
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from uuid import UUID
import uuid

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import (
    UsageRecord,
    DailyUsageSummary,
    BudgetThreshold,
    LLMProvider,
    calculate_cost_cents,
)


class AnalyticsService:
    """Service for tracking and analyzing LLM usage."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_usage(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_ms: int,
        user_id: Optional[UUID] = None,
        session_id: Optional[UUID] = None,
        conversation_id: Optional[UUID] = None,
        agent_id: Optional[str] = None,
    ) -> UsageRecord:
        """Record a single LLM usage event."""
        # Calculate cost
        total_tokens = input_tokens + output_tokens
        cost_cents = calculate_cost_cents(model, input_tokens, output_tokens)
        
        # Map provider string to enum
        provider_enum = LLMProvider.OPENAI
        if "anthropic" in provider.lower() or "claude" in model.lower():
            provider_enum = LLMProvider.ANTHROPIC
        elif "gemini" in provider.lower() or "gemini" in model.lower():
            provider_enum = LLMProvider.GEMINI
        
        record = UsageRecord(
            id=uuid.uuid4(),
            user_id=user_id,
            session_id=session_id,
            conversation_id=conversation_id,
            agent_id=agent_id,
            provider=provider_enum,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            cost_cents=cost_cents,
            latency_ms=latency_ms,
        )
        
        self.db.add(record)
        await self.db.commit()
        return record

    async def get_user_usage_today(self, user_id: UUID) -> Dict[str, Any]:
        """Get today's usage for a user."""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        result = await self.db.execute(
            select(
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost_cents"),
                func.avg(UsageRecord.latency_ms).label("avg_latency_ms"),
            )
            .where(UsageRecord.user_id == user_id)
            .where(UsageRecord.created_at >= today_start)
        )
        row = result.one()
        
        return {
            "date": today_start.isoformat(),
            "request_count": row.request_count or 0,
            "total_tokens": row.total_tokens or 0,
            "total_cost_cents": round(row.total_cost_cents or 0, 2),
            "total_cost_usd": round((row.total_cost_cents or 0) / 100, 4),
            "avg_latency_ms": round(row.avg_latency_ms or 0),
        }

    async def get_user_usage_range(
        self,
        user_id: UUID,
        start_date: datetime,
        end_date: datetime,
    ) -> List[Dict[str, Any]]:
        """Get daily usage for a date range."""
        result = await self.db.execute(
            select(
                func.date(UsageRecord.created_at).label("date"),
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost_cents"),
            )
            .where(UsageRecord.user_id == user_id)
            .where(UsageRecord.created_at >= start_date)
            .where(UsageRecord.created_at <= end_date)
            .group_by(func.date(UsageRecord.created_at))
            .order_by(func.date(UsageRecord.created_at))
        )
        
        return [
            {
                "date": str(row.date),
                "request_count": row.request_count,
                "total_tokens": row.total_tokens or 0,
                "total_cost_cents": round(row.total_cost_cents or 0, 2),
                "total_cost_usd": round((row.total_cost_cents or 0) / 100, 4),
            }
            for row in result
        ]

    async def get_usage_by_agent(
        self,
        user_id: UUID,
        days: int = 30,
    ) -> List[Dict[str, Any]]:
        """Get usage breakdown by agent."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        result = await self.db.execute(
            select(
                UsageRecord.agent_id,
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost_cents"),
                func.avg(UsageRecord.latency_ms).label("avg_latency_ms"),
            )
            .where(UsageRecord.user_id == user_id)
            .where(UsageRecord.created_at >= start_date)
            .where(UsageRecord.agent_id.isnot(None))
            .group_by(UsageRecord.agent_id)
            .order_by(func.sum(UsageRecord.cost_cents).desc())
        )
        
        return [
            {
                "agent_id": row.agent_id,
                "request_count": row.request_count,
                "total_tokens": row.total_tokens or 0,
                "total_cost_cents": round(row.total_cost_cents or 0, 2),
                "total_cost_usd": round((row.total_cost_cents or 0) / 100, 4),
                "avg_latency_ms": round(row.avg_latency_ms or 0),
            }
            for row in result
        ]

    async def get_usage_by_provider(
        self,
        user_id: UUID,
        days: int = 30,
    ) -> List[Dict[str, Any]]:
        """Get usage breakdown by LLM provider."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        result = await self.db.execute(
            select(
                UsageRecord.provider,
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost_cents"),
            )
            .where(UsageRecord.user_id == user_id)
            .where(UsageRecord.created_at >= start_date)
            .group_by(UsageRecord.provider)
            .order_by(func.sum(UsageRecord.cost_cents).desc())
        )
        
        return [
            {
                "provider": row.provider.value,
                "request_count": row.request_count,
                "total_tokens": row.total_tokens or 0,
                "total_cost_cents": round(row.total_cost_cents or 0, 2),
                "total_cost_usd": round((row.total_cost_cents or 0) / 100, 4),
            }
            for row in result
        ]

    async def check_budget_status(self, user_id: UUID) -> Dict[str, Any]:
        """Check if user is approaching or exceeding budget limits."""
        # Get budget threshold
        threshold_result = await self.db.execute(
            select(BudgetThreshold).where(BudgetThreshold.user_id == user_id)
        )
        threshold = threshold_result.scalar_one_or_none()
        
        if not threshold:
            return {"has_budget": False, "status": "no_budget_set"}
        
        # Get today's usage
        today_usage = await self.get_user_usage_today(user_id)
        today_cost = today_usage["total_cost_cents"]
        
        # Get this month's usage
        month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_result = await self.db.execute(
            select(func.sum(UsageRecord.cost_cents))
            .where(UsageRecord.user_id == user_id)
            .where(UsageRecord.created_at >= month_start)
        )
        month_cost = month_result.scalar() or 0
        
        # Check status
        status = "ok"
        should_fallback = False
        should_block = False
        
        # Daily limit check
        if threshold.daily_limit_cents:
            daily_percent = (today_cost / threshold.daily_limit_cents) * 100
            if daily_percent >= 100:
                status = "daily_limit_exceeded"
                should_block = threshold.block_at_limit
                should_fallback = threshold.fallback_to_cheaper
            elif daily_percent >= threshold.alert_at_percent:
                status = "daily_limit_warning"
                should_fallback = threshold.fallback_to_cheaper
        
        # Monthly limit check
        if threshold.monthly_limit_cents:
            monthly_percent = (month_cost / threshold.monthly_limit_cents) * 100
            if monthly_percent >= 100:
                status = "monthly_limit_exceeded"
                should_block = threshold.block_at_limit
                should_fallback = threshold.fallback_to_cheaper
            elif monthly_percent >= threshold.alert_at_percent:
                status = "monthly_limit_warning"
                should_fallback = threshold.fallback_to_cheaper
        
        return {
            "has_budget": True,
            "status": status,
            "today_cost_cents": round(today_cost, 2),
            "month_cost_cents": round(month_cost, 2),
            "daily_limit_cents": threshold.daily_limit_cents,
            "monthly_limit_cents": threshold.monthly_limit_cents,
            "daily_percent": round((today_cost / threshold.daily_limit_cents * 100) if threshold.daily_limit_cents else 0, 1),
            "monthly_percent": round((month_cost / threshold.monthly_limit_cents * 100) if threshold.monthly_limit_cents else 0, 1),
            "should_fallback_to_cheaper": should_fallback,
            "should_block": should_block,
        }

    async def set_budget(
        self,
        user_id: UUID,
        daily_limit_cents: Optional[float] = None,
        monthly_limit_cents: Optional[float] = None,
        alert_at_percent: int = 80,
        fallback_to_cheaper: bool = True,
        block_at_limit: bool = False,
    ) -> BudgetThreshold:
        """Set or update user's budget threshold."""
        # Check if exists
        result = await self.db.execute(
            select(BudgetThreshold).where(BudgetThreshold.user_id == user_id)
        )
        threshold = result.scalar_one_or_none()
        
        if threshold:
            # Update
            threshold.daily_limit_cents = daily_limit_cents
            threshold.monthly_limit_cents = monthly_limit_cents
            threshold.alert_at_percent = alert_at_percent
            threshold.fallback_to_cheaper = fallback_to_cheaper
            threshold.block_at_limit = block_at_limit
            threshold.updated_at = datetime.utcnow()
        else:
            # Create
            threshold = BudgetThreshold(
                id=uuid.uuid4(),
                user_id=user_id,
                daily_limit_cents=daily_limit_cents,
                monthly_limit_cents=monthly_limit_cents,
                alert_at_percent=alert_at_percent,
                fallback_to_cheaper=fallback_to_cheaper,
                block_at_limit=block_at_limit,
            )
            self.db.add(threshold)
        
        await self.db.commit()
        return threshold

    async def get_realtime_stats(self) -> Dict[str, Any]:
        """Get real-time platform statistics (admin only)."""
        now = datetime.utcnow()
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)
        
        # Last hour
        hour_result = await self.db.execute(
            select(
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost"),
            )
            .where(UsageRecord.created_at >= hour_ago)
        )
        hour_row = hour_result.one()
        
        # Last 24 hours
        day_result = await self.db.execute(
            select(
                func.count(UsageRecord.id).label("request_count"),
                func.sum(UsageRecord.total_tokens).label("total_tokens"),
                func.sum(UsageRecord.cost_cents).label("total_cost"),
                func.count(func.distinct(UsageRecord.user_id)).label("unique_users"),
            )
            .where(UsageRecord.created_at >= day_ago)
        )
        day_row = day_result.one()
        
        return {
            "last_hour": {
                "requests": hour_row.request_count or 0,
                "tokens": hour_row.total_tokens or 0,
                "cost_usd": round((hour_row.total_cost or 0) / 100, 2),
            },
            "last_24h": {
                "requests": day_row.request_count or 0,
                "tokens": day_row.total_tokens or 0,
                "cost_usd": round((day_row.total_cost or 0) / 100, 2),
                "unique_users": day_row.unique_users or 0,
            },
        }
