"""
Orchestration API Endpoints.

Provides the main API for interacting with the multi-agent system.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.schemas.orchestration import (
    BusinessGoal,
    OrchestratedResponse,
    BusinessProfileContext,
)
from app.agents.orchestrator import Orchestrator, get_orchestrator


router = APIRouter(prefix="/orchestrate", tags=["Orchestration"])


# =====================================================
# Request/Response Schemas
# =====================================================

class ConsultRequest(BaseModel):
    """Request to consult the AI business advisors."""
    
    query: str = Field(
        description="User's business question or request",
        min_length=10,
        max_length=5000,
    )
    
    # Business profile (can be provided or created from query)
    business_idea: Optional[str] = Field(
        default=None, description="Business idea or description"
    )
    business_type: Optional[str] = Field(
        default=None, description="Type of business (e.g., E-commerce, SaaS)"
    )
    industry: Optional[str] = Field(
        default=None, description="Industry sector"
    )
    
    # Location
    country: str = Field(default="India")
    state: Optional[str] = None
    city: Optional[str] = None
    
    # Financials
    budget: Optional[int] = Field(
        default=None, description="Budget in local currency"
    )
    
    # Team
    founders: int = Field(default=1, ge=1)
    employees: int = Field(default=0, ge=0)
    
    # Goal
    goal: Optional[str] = Field(
        default="start",
        description="Primary goal: start, grow, optimize, exit"
    )
    
    # Additional context
    existing_registrations: Optional[list[str]] = None
    challenges: Optional[list[str]] = None
    
    model_config = {"json_schema_extra": {
        "examples": [{
            "query": "I want to start a cloud kitchen in Bangalore with ₹10 lakh budget",
            "business_type": "Cloud Kitchen",
            "industry": "Food & Beverage",
            "city": "Bangalore",
            "state": "Karnataka",
            "budget": 1000000,
            "founders": 2,
        }]
    }}


# =====================================================
# API Endpoints
# =====================================================

@router.post("/consult", response_model=OrchestratedResponse)
async def consult_advisors(
    request: ConsultRequest,
    orchestrator: Orchestrator = Depends(get_orchestrator),
) -> OrchestratedResponse:
    """
    Consult the AI business advisors.
    
    This is the main endpoint for getting business guidance.
    The orchestrator will:
    1. Analyze your query to understand your intent
    2. Route to relevant specialist agents (Legal, Tax, Finance, etc.)
    3. Execute all agents in parallel
    4. Merge responses into a unified action plan
    
    Returns a structured response with:
    - Executive summary
    - Step-by-step roadmap
    - Individual agent recommendations
    - Next actions to take
    - Professional disclaimers
    """
    try:
        # Map goal string to enum
        goal_map = {
            "start": BusinessGoal.START,
            "grow": BusinessGoal.GROW,
            "optimize": BusinessGoal.OPTIMIZE,
            "exit": BusinessGoal.EXIT,
        }
        goal = goal_map.get(request.goal or "start", BusinessGoal.START)

        # Build business profile context
        profile = BusinessProfileContext(
            country=request.country,
            state=request.state,
            city=request.city,
            business_idea=request.business_idea or request.query,
            business_type=request.business_type or "General Business",
            industry=request.industry or "General",
            founders=request.founders,
            employees=request.employees,
            budget=request.budget,
            primary_goal=goal,
            existing_registrations=request.existing_registrations or [],
            challenges=request.challenges or [],
        )

        # Run orchestration
        response = await orchestrator.orchestrate(
            user_input=request.query,
            profile=profile,
        )

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Orchestration failed: {str(e)}"
        )


@router.get("/health")
async def orchestration_health():
    """Health check for orchestration service."""
    orchestrator = get_orchestrator()
    
    return {
        "status": "healthy",
        "available_agents": list(orchestrator.agents.keys()),
        "llm_providers": orchestrator.llm.available_providers,
    }
