"""
SSE Streaming API for Real-Time Orchestration.

Provides Server-Sent Events endpoint for progressive agent updates.
"""

import json
from typing import AsyncGenerator
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.agents.orchestrator import Orchestrator
from app.llm import get_llm_router
from app.services import get_search_service


router = APIRouter(prefix="/orchestrate", tags=["streaming"])


class StreamConsultRequest(BaseModel):
    """Request for streaming consultation."""
    query: str = Field(..., min_length=10, description="User's business question")
    business_idea: str | None = None
    business_type: str | None = None
    industry: str | None = None
    country: str = "India"
    state: str | None = None
    city: str | None = None
    budget: int | None = None
    founders: int = 1
    employees: int = 0
    goal: str = "start"
    existing_registrations: list[str] = []
    challenges: list[str] = []


async def event_generator(request: StreamConsultRequest) -> AsyncGenerator[str, None]:
    """
    Generate SSE events as orchestration progresses.
    
    Event Types:
    - init: Orchestration started
    - intent: Intent extracted from query
    - agents_selected: Agents chosen for this task
    - tasks: Task breakdown created
    - agent_start: Specific agent started working
    - agent_complete: Agent finished with response
    - agent_error: Agent encountered an error
    - roadmap: Priority-sorted action plan ready
    - summary: Final summary generated
    - complete: Full response ready
    - error: Fatal error occurred
    """
    try:
        # Initialize
        yield f"event: init\ndata: {json.dumps({'status': 'starting'})}\n\n"
        
        orchestrator = Orchestrator(
            llm_router=get_llm_router(),
            search_service=get_search_service(),
        )
        
        # Build context from request
        context = {
            "country": request.country,
            "state": request.state,
            "city": request.city,
            "business_idea": request.business_idea,
            "business_type": request.business_type,
            "industry": request.industry,
            "founders": request.founders,
            "employees": request.employees,
            "budget": request.budget,
            "primary_goal": request.goal,
            "existing_registrations": request.existing_registrations,
            "challenges": request.challenges,
        }
        
        # Stream the consultation
        async for event in orchestrator.consult_stream(
            query=request.query,
            context=context,
        ):
            event_type = event.get("type", "update")
            event_data = event.get("data", {})
            
            yield f"event: {event_type}\ndata: {json.dumps(event_data)}\n\n"
        
    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"


@router.post("/stream")
async def stream_consultation(request: StreamConsultRequest):
    """
    Stream orchestration progress via Server-Sent Events (SSE).
    
    This endpoint provides real-time updates as each agent processes
    the request, making the multi-agent experience feel immediate
    rather than batch-delayed.
    
    **Event Stream Format:**
    ```
    event: agent_start
    data: {"agent": "legal_advisor", "task": "Analyze business registration"}
    
    event: agent_complete
    data: {"agent": "legal_advisor", "confidence": 0.85, "next_steps": [...]}
    ```
    
    **Usage (JavaScript):**
    ```javascript
    const eventSource = new EventSource('/api/v1/orchestrate/stream');
    eventSource.onmessage = (e) => console.log(JSON.parse(e.data));
    ```
    """
    return StreamingResponse(
        event_generator(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


@router.get("/stream/health")
async def stream_health():
    """Check if streaming endpoint is available."""
    return {"status": "ok", "streaming": True}
