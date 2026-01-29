"""
Background Task Queue with Celery.

Provides:
- Async task execution
- Task scheduling
- Progress tracking
- Retry policies
"""

from typing import Any, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import asyncio
import uuid

try:
    from celery import Celery
    CELERY_AVAILABLE = True
except ImportError:
    Celery = None  # type: ignore
    CELERY_AVAILABLE = False

from app.config import settings


class TaskState(str, Enum):
    """Task execution states."""
    PENDING = "pending"
    STARTED = "started"
    SUCCESS = "success"
    FAILURE = "failure"
    RETRY = "retry"
    REVOKED = "revoked"


@dataclass
class TaskResult:
    """Result of a background task."""
    task_id: str
    state: TaskState
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: float = 0.0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class TaskQueue:
    """
    Background task queue manager.
    
    Uses Celery when available, falls back to asyncio for development.
    """
    
    def __init__(self):
        self._celery: Optional[Celery] = None
        self._tasks: Dict[str, TaskResult] = {}  # In-memory fallback
        self._handlers: Dict[str, Callable] = {}
    
    def init_celery(self) -> bool:
        """Initialize Celery if available."""
        if not CELERY_AVAILABLE:
            print("⚠️  Celery not installed, using async fallback")
            return False
        
        broker_url = getattr(settings, 'CELERY_BROKER_URL', 'redis://localhost:6379/1')
        result_backend = getattr(settings, 'CELERY_RESULT_BACKEND', 'redis://localhost:6379/2')
        
        try:
            self._celery = Celery(
                'lumenbiz',
                broker=broker_url,
                backend=result_backend,
            )
            self._celery.conf.update(
                task_serializer='json',
                accept_content=['json'],
                result_serializer='json',
                timezone='UTC',
                enable_utc=True,
                task_track_started=True,
                task_time_limit=300,  # 5 minutes max
            )
            print(f"✅ Celery initialized with broker: {broker_url}")
            return True
        except Exception as e:
            print(f"⚠️  Celery init failed: {e}")
            return False
    
    @property
    def is_celery_available(self) -> bool:
        return self._celery is not None
    
    def register_task(self, name: str, handler: Callable) -> None:
        """Register a task handler."""
        self._handlers[name] = handler
        
        if self._celery:
            # Register with Celery
            self._celery.task(name=name)(handler)
    
    async def enqueue(
        self,
        task_name: str,
        *args,
        **kwargs,
    ) -> str:
        """
        Enqueue a task for background execution.
        
        Returns task_id for tracking.
        """
        task_id = str(uuid.uuid4())
        
        if self.is_celery_available:
            # Use Celery
            result = self._celery.send_task(task_name, args=args, kwargs=kwargs)
            return result.id
        
        # Fallback: run async
        self._tasks[task_id] = TaskResult(
            task_id=task_id,
            state=TaskState.PENDING,
            started_at=None,
        )
        
        # Execute in background
        asyncio.create_task(self._execute_async(task_id, task_name, args, kwargs))
        
        return task_id
    
    async def _execute_async(
        self,
        task_id: str,
        task_name: str,
        args: tuple,
        kwargs: dict,
    ) -> None:
        """Execute task asynchronously (fallback mode)."""
        handler = self._handlers.get(task_name)
        if not handler:
            self._tasks[task_id] = TaskResult(
                task_id=task_id,
                state=TaskState.FAILURE,
                error=f"Unknown task: {task_name}",
            )
            return
        
        self._tasks[task_id].state = TaskState.STARTED
        self._tasks[task_id].started_at = datetime.utcnow()
        
        try:
            # Handle both sync and async handlers
            if asyncio.iscoroutinefunction(handler):
                result = await handler(*args, **kwargs)
            else:
                result = handler(*args, **kwargs)
            
            self._tasks[task_id].state = TaskState.SUCCESS
            self._tasks[task_id].result = result
            self._tasks[task_id].completed_at = datetime.utcnow()
            self._tasks[task_id].progress = 1.0
        except Exception as e:
            self._tasks[task_id].state = TaskState.FAILURE
            self._tasks[task_id].error = str(e)
            self._tasks[task_id].completed_at = datetime.utcnow()
    
    async def get_status(self, task_id: str) -> Optional[TaskResult]:
        """Get task status."""
        if self.is_celery_available:
            result = self._celery.AsyncResult(task_id)
            return TaskResult(
                task_id=task_id,
                state=TaskState(result.state.lower()) if result.state else TaskState.PENDING,
                result=result.result if result.successful() else None,
                error=str(result.result) if result.failed() else None,
            )
        
        return self._tasks.get(task_id)
    
    async def cancel(self, task_id: str) -> bool:
        """Cancel a pending task."""
        if self.is_celery_available:
            self._celery.control.revoke(task_id, terminate=True)
            return True
        
        if task_id in self._tasks:
            self._tasks[task_id].state = TaskState.REVOKED
            return True
        return False


# Global task queue
_task_queue: Optional[TaskQueue] = None


def get_task_queue() -> TaskQueue:
    """Get the global task queue."""
    global _task_queue
    if _task_queue is None:
        _task_queue = TaskQueue()
        _task_queue.init_celery()
    return _task_queue


# =====================================================
# Pre-defined Background Tasks
# =====================================================

async def generate_document_task(
    doc_type: str,
    context: dict,
) -> dict:
    """Background task for document generation."""
    from app.services.document_service import get_document_service
    
    service = get_document_service()
    from app.documents import DocumentType
    
    result = await service.generate_document(
        doc_type=DocumentType(doc_type),
        context=context,
        auto_fill=True,
    )
    return result


async def orchestrate_task(
    query: str,
    session_id: Optional[str] = None,
) -> dict:
    """Background task for orchestration."""
    from app.orchestration import BusinessOrchestrator
    
    orchestrator = BusinessOrchestrator()
    result = await orchestrator.consult(query, session_id=session_id)
    return result.model_dump()


# Register tasks
def register_default_tasks():
    """Register default background tasks."""
    queue = get_task_queue()
    queue.register_task("generate_document", generate_document_task)
    queue.register_task("orchestrate", orchestrate_task)
