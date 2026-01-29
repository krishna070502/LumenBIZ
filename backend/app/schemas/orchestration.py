"""
Core Orchestration Schemas.

Data structures for intent classification, task decomposition,
agent responses, and final orchestrated output.
"""

from typing import List, Optional, Dict, Any, Literal
from enum import Enum
from pydantic import BaseModel, Field


class AgentId(str, Enum):
    """Identifiers for all specialist agents."""
    
    ORCHESTRATOR = "orchestrator"
    TAX_AGENT = "tax_agent"
    LEGAL_ADVISOR = "legal_advisor"
    BUSINESS_PLANNING = "business_planning"
    FINANCE_FUNDING = "finance_funding"
    MARKETING = "marketing"
    HR_HIRING = "hr_hiring"
    TECH_OPS = "tech_ops"
    COMPLIANCE_RISK = "compliance_risk"


class BusinessGoal(str, Enum):
    """User's primary business goal."""
    
    START = "start"
    GROW = "grow"
    OPTIMIZE = "optimize"
    EXIT = "exit"


# =====================================================
# Intent Classification
# =====================================================

class Intent(BaseModel):
    """
    Structured representation of user's intent.
    
    Extracted from free-text input by the orchestrator.
    """
    
    goal: BusinessGoal
    objectives: List[str] = Field(
        description="Specific objectives the user wants to achieve"
    )
    budget: Optional[float] = Field(
        default=None, description="Available budget in local currency"
    )
    timeline: Optional[str] = Field(
        default=None, description="Desired timeline for goals"
    )
    location: Dict[str, str] = Field(
        default_factory=lambda: {"country": "India"},
        description="Location details"
    )
    industry: str = Field(description="Business industry/sector")
    required_agents: Optional[List[AgentId]] = Field(
        default=None, description="Specific agents requested"
    )
    specific_questions: Optional[List[str]] = Field(
        default=None, description="Direct questions from user"
    )
    clarification_needed: Optional[List[str]] = Field(
        default=None, description="Areas needing clarification"
    )


# =====================================================
# Task Management
# =====================================================

class TaskPriority(str, Enum):
    """Task priority levels."""
    
    CRITICAL = "critical"  # Legal, Tax - must complete
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AgentTask(BaseModel):
    """
    A task assigned to a specialist agent.
    """
    
    id: str = Field(description="Unique task identifier")
    agent_id: AgentId
    instruction: str = Field(description="What the agent should do")
    context: Dict[str, Any] = Field(
        default_factory=dict, description="Business context for the task"
    )
    priority: TaskPriority = TaskPriority.MEDIUM
    dependencies: Optional[List[str]] = Field(
        default=None, description="IDs of tasks that must complete first"
    )
    
    # Provider preferences (for multi-provider routing)
    preferred_provider: Optional[str] = None
    preferred_model: Optional[str] = None


class TaskStatus(str, Enum):
    """Status of an agent task."""
    
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL = "partial"  # Completed with warnings
    ERROR = "error"
    SKIPPED = "skipped"


# =====================================================
# Agent Responses
# =====================================================

class AgentResponse(BaseModel):
    """
    Structured response from a specialist agent.
    """
    
    agent_id: AgentId
    agent_name: str
    task_id: str
    status: TaskStatus
    
    data: Dict[str, Any] = Field(
        description="Structured output from the agent"
    )
    confidence: float = Field(
        ge=0, le=1, description="Agent's confidence in the response"
    )
    
    warnings: Optional[List[str]] = Field(
        default=None, description="Cautions or caveats"
    )
    next_steps: Optional[List[str]] = Field(
        default=None, description="Recommended actions"
    )
    citations: Optional[List[str]] = Field(
        default=None, description="Source citations"
    )
    disclaimers: Optional[List[str]] = Field(
        default=None, description="Professional disclaimers"
    )
    
    # Usage tracking
    tokens_used: int = 0
    cost_estimate: float = 0.0


# =====================================================
# Roadmap & Final Output
# =====================================================

class RoadmapStep(BaseModel):
    """A step in the business action roadmap."""
    
    order: int
    category: str = Field(description="Domain area (Legal, Tax, etc.)")
    title: str
    description: str
    responsible_agent: AgentId
    priority: TaskPriority = TaskPriority.MEDIUM
    estimated_time: Optional[str] = None
    estimated_cost: Optional[str] = None
    dependencies: Optional[List[int]] = Field(
        default=None, description="Order numbers of prerequisite steps"
    )


class OrchestratedResponse(BaseModel):
    """
    Final unified response from the orchestration system.
    
    Combines all agent responses into an actionable business plan.
    """
    
    session_id: str
    
    # Summary
    summary: str = Field(
        description="Executive summary of the recommendation"
    )
    
    # Structured output
    roadmap: List[RoadmapStep] = Field(
        description="Step-by-step action plan"
    )
    agent_responses: List[AgentResponse] = Field(
        description="Individual agent contributions"
    )
    
    # Actionable items
    next_actions: List[str] = Field(
        description="Immediate actions to take"
    )
    
    # Legal/compliance
    disclaimers: List[str] = Field(
        description="Professional disclaimers"
    )
    
    # Follow-up
    follow_up_questions: Optional[List[str]] = Field(
        default=None, description="Questions to clarify for better advice"
    )
    
    # Confidence & quality
    overall_confidence: float = Field(
        ge=0, le=1, description="Weighted average confidence across agents"
    )
    low_confidence_areas: Optional[List[str]] = Field(
        default=None, description="Areas with < 0.7 confidence"
    )
    
    # Usage tracking
    total_tokens_used: int = 0
    total_cost_estimate: float = 0.0


# =====================================================
# Business Profile (for agent context)
# =====================================================

class BusinessProfileContext(BaseModel):
    """
    Business profile context passed to agents.
    """
    
    country: str = "India"
    state: Optional[str] = None
    city: Optional[str] = None
    
    business_name: Optional[str] = None
    business_idea: str
    business_type: str
    industry: str
    
    founders: int = 1
    employees: int = 0
    budget: Optional[int] = None
    funding_stage: Optional[str] = None
    
    primary_goal: BusinessGoal = BusinessGoal.START
    timeline: Optional[str] = None
    
    existing_registrations: List[str] = []
    challenges: List[str] = []
    
    # India-specific
    pan_available: Optional[bool] = None
    gst_registered: Optional[bool] = None
    existing_entity_type: Optional[str] = None
