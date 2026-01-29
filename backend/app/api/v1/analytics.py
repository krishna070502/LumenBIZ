"""
Analytics API - Usage Dashboard and Cost Management.

Endpoints:
- GET /analytics/usage/today - Today's usage summary
- GET /analytics/usage/range - Usage for date range
- GET /analytics/usage/by-agent - Breakdown by agent
- GET /analytics/usage/by-provider - Breakdown by provider
- GET /analytics/budget - Budget status and limits
- PUT /analytics/budget - Set budget thresholds
- GET /analytics/realtime - Real-time platform stats (admin)
"""

from typing import Optional
from datetime import datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.analytics_service import AnalyticsService


router = APIRouter(prefix="/analytics", tags=["analytics"])


# =====================================================
# Request/Response Schemas
# =====================================================

class UsageSummary(BaseModel):
    """Usage summary response."""
    date: str
    request_count: int
    total_tokens: int
    total_cost_cents: float
    total_cost_usd: float
    avg_latency_ms: Optional[int] = None


class AgentUsage(BaseModel):
    """Usage breakdown by agent."""
    agent_id: str
    request_count: int
    total_tokens: int
    total_cost_cents: float
    total_cost_usd: float
    avg_latency_ms: int


class ProviderUsage(BaseModel):
    """Usage breakdown by provider."""
    provider: str
    request_count: int
    total_tokens: int
    total_cost_cents: float
    total_cost_usd: float


class BudgetStatus(BaseModel):
    """Current budget status."""
    has_budget: bool
    status: str
    today_cost_cents: Optional[float] = None
    month_cost_cents: Optional[float] = None
    daily_limit_cents: Optional[float] = None
    monthly_limit_cents: Optional[float] = None
    daily_percent: Optional[float] = None
    monthly_percent: Optional[float] = None
    should_fallback_to_cheaper: bool = False
    should_block: bool = False


class BudgetUpdate(BaseModel):
    """Update budget thresholds."""
    daily_limit_usd: Optional[float] = Field(None, ge=0)
    monthly_limit_usd: Optional[float] = Field(None, ge=0)
    alert_at_percent: int = Field(80, ge=0, le=100)
    fallback_to_cheaper: bool = True
    block_at_limit: bool = False


class RealtimeStats(BaseModel):
    """Real-time platform statistics."""
    last_hour: dict
    last_24h: dict


# =====================================================
# Endpoints
# =====================================================

@router.get("/usage/today", response_model=UsageSummary)
async def get_usage_today(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get today's usage summary for the authenticated user."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    usage = await service.get_user_usage_today(user_uuid)
    return UsageSummary(**usage)


@router.get("/usage/range")
async def get_usage_range(
    user_id: str,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get usage for a date range (defaults to last 30 days)."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    # Parse dates or use defaults
    if start_date and end_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
    else:
        end = datetime.utcnow()
        start = end - timedelta(days=days)
    
    usage = await service.get_user_usage_range(user_uuid, start, end)
    return {"usage": usage, "start_date": start.isoformat(), "end_date": end.isoformat()}


@router.get("/usage/by-agent")
async def get_usage_by_agent(
    user_id: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get usage breakdown by agent."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    usage = await service.get_usage_by_agent(user_uuid, days)
    return {"agents": usage, "days": days}


@router.get("/usage/by-provider")
async def get_usage_by_provider(
    user_id: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get usage breakdown by LLM provider."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    usage = await service.get_usage_by_provider(user_uuid, days)
    return {"providers": usage, "days": days}


@router.get("/budget", response_model=BudgetStatus)
async def get_budget_status(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get current budget status and limits."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    status = await service.check_budget_status(user_uuid)
    return BudgetStatus(**status)


@router.put("/budget")
async def set_budget(
    request: BudgetUpdate,
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Set or update budget thresholds."""
    service = AnalyticsService(db)
    
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    # Convert USD to cents
    daily_cents = request.daily_limit_usd * 100 if request.daily_limit_usd else None
    monthly_cents = request.monthly_limit_usd * 100 if request.monthly_limit_usd else None
    
    threshold = await service.set_budget(
        user_id=user_uuid,
        daily_limit_cents=daily_cents,
        monthly_limit_cents=monthly_cents,
        alert_at_percent=request.alert_at_percent,
        fallback_to_cheaper=request.fallback_to_cheaper,
        block_at_limit=request.block_at_limit,
    )
    
    return {
        "status": "updated",
        "daily_limit_usd": request.daily_limit_usd,
        "monthly_limit_usd": request.monthly_limit_usd,
    }


@router.get("/realtime", response_model=RealtimeStats)
async def get_realtime_stats(
    db: AsyncSession = Depends(get_db),
    # TODO: Add admin authentication
):
    """Get real-time platform statistics (admin only)."""
    service = AnalyticsService(db)
    stats = await service.get_realtime_stats()
    return RealtimeStats(**stats)
