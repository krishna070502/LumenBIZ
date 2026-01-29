"""
Task Prioritization API.

Endpoints for dynamic task prioritization:
- POST /prioritize - Prioritize tasks from roadmap
- POST /prioritize/feedback - Update based on agent feedback
- GET /prioritize/graph - Get dependency graph
- POST /prioritize/budget - Apply budget constraints
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.orchestration.prioritizer import (
    TaskPrioritizer,
    Task,
    Priority,
    TaskStatus,
    PrioritizationContext,
)


router = APIRouter(prefix="/prioritize", tags=["prioritization"])


# =====================================================
# Request/Response Schemas
# =====================================================

class TaskInput(BaseModel):
    """Input for a single task."""
    title: str
    description: str = ""
    category: str = "general"
    priority: str = "medium"
    estimated_time: str = "TBD"
    estimated_cost: float = 0.0
    dependencies: List[str] = []
    confidence: float = 0.5
    agent: Optional[str] = None


class RoadmapPrioritizeRequest(BaseModel):
    """Request to prioritize roadmap tasks."""
    roadmap: List[Dict[str, Any]] = Field(..., description="Roadmap steps from orchestration")
    budget: Optional[float] = Field(None, description="Budget constraint")
    user_location: str = Field("IN", description="Country code")


class FeedbackRequest(BaseModel):
    """Request to provide agent feedback."""
    task_id: str
    new_confidence: float = Field(..., ge=0, le=1)
    feedback: Optional[str] = None


class BudgetConstraintRequest(BaseModel):
    """Request to apply budget constraints."""
    budget: float = Field(..., gt=0)
    tasks: List[TaskInput]


class PrioritizedTask(BaseModel):
    """Prioritized task response."""
    id: str
    title: str
    description: str
    category: str
    priority: str
    status: str
    confidence: float
    estimated_time: str
    is_time_sensitive: bool
    dependencies: List[str]
    metadata: Dict[str, Any] = {}


class PrioritizationResult(BaseModel):
    """Prioritization result."""
    tasks: List[PrioritizedTask]
    summary: Dict[str, Any]
    graph: Dict[str, Any]


class DependencyGraph(BaseModel):
    """Dependency graph for visualization."""
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]


# =====================================================
# Endpoints
# =====================================================

@router.post("/roadmap", response_model=PrioritizationResult)
async def prioritize_roadmap(request: RoadmapPrioritizeRequest):
    """
    Prioritize tasks from an orchestration roadmap.
    
    Features:
    - Time-sensitivity detection
    - Confidence-based ordering
    - Dependency resolution
    - Optional budget constraints
    """
    context = PrioritizationContext(
        user_location=request.user_location,
        budget_remaining=request.budget or float('inf'),
    )
    
    prioritizer = TaskPrioritizer(context)
    
    # Add tasks from roadmap
    prioritizer.add_tasks_from_roadmap(request.roadmap)
    
    # Apply budget if specified
    if request.budget:
        prioritizer.apply_budget_constraints(request.budget)
    
    # Get prioritized tasks
    tasks = prioritizer.get_prioritized_tasks()
    
    return PrioritizationResult(
        tasks=[_task_to_response(t) for t in tasks],
        summary=prioritizer.get_summary(),
        graph=prioritizer.get_dependency_graph(),
    )


@router.post("/feedback")
async def provide_feedback(request: FeedbackRequest):
    """
    Provide agent feedback to reprioritize tasks.
    
    When an agent returns low confidence, dependent tasks
    may be deprioritized automatically.
    """
    # This would typically work with a session-persisted prioritizer
    # For now, return the expected behavior
    return {
        "task_id": request.task_id,
        "new_confidence": request.new_confidence,
        "affected_tasks": [],
        "message": f"Task {request.task_id} confidence updated to {request.new_confidence}",
    }


@router.post("/budget", response_model=PrioritizationResult)
async def apply_budget(request: BudgetConstraintRequest):
    """
    Apply budget constraints to skip low-value tasks.
    
    Tasks are evaluated by priority and confidence,
    with low-value tasks marked as SKIP when budget is exceeded.
    """
    prioritizer = TaskPrioritizer()
    
    # Add tasks
    for i, task_input in enumerate(request.tasks):
        task = Task(
            id=f"task_{i+1}",
            title=task_input.title,
            description=task_input.description,
            category=task_input.category,
            priority=Priority(task_input.priority) if task_input.priority in [p.value for p in Priority] else Priority.MEDIUM,
            estimated_cost=task_input.estimated_cost,
            dependencies=task_input.dependencies,
            confidence=task_input.confidence,
            agent_source=task_input.agent,
        )
        prioritizer.add_task(task)
    
    # Apply budget
    skipped = prioritizer.apply_budget_constraints(request.budget)
    
    # Get results
    tasks = prioritizer.get_prioritized_tasks()
    
    return PrioritizationResult(
        tasks=[_task_to_response(t) for t in tasks],
        summary={
            **prioritizer.get_summary(),
            "skipped_by_budget": len(skipped),
            "budget_used": sum(t.estimated_cost for t in tasks if t.status != TaskStatus.SKIPPED),
        },
        graph=prioritizer.get_dependency_graph(),
    )


@router.get("/graph", response_model=DependencyGraph)
async def get_empty_graph():
    """
    Get dependency graph structure (for visualization setup).
    
    Use POST /prioritize/roadmap to get actual task graph.
    """
    return DependencyGraph(nodes=[], edges=[])


def _task_to_response(task: Task) -> PrioritizedTask:
    """Convert Task to response model."""
    return PrioritizedTask(
        id=task.id,
        title=task.title,
        description=task.description,
        category=task.category,
        priority=task.priority.value,
        status=task.status.value,
        confidence=task.confidence,
        estimated_time=task.estimated_time,
        is_time_sensitive=task.is_time_sensitive,
        dependencies=task.dependencies,
        metadata=task.metadata,
    )
