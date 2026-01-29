"""
Dynamic Task Prioritization Engine.

Provides intelligent task prioritization based on:
- Agent confidence scores
- Time-sensitivity detection
- Dependency analysis
- Budget/resource constraints
- Real-time feedback loops
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import re


class Priority(str, Enum):
    """Task priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    SKIP = "skip"


class TaskStatus(str, Enum):
    """Task execution status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Task:
    """Represents a prioritized task."""
    id: str
    title: str
    description: str
    category: str
    priority: Priority = Priority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    confidence: float = 0.5  # Agent confidence (0-1)
    estimated_time: str = "TBD"
    estimated_cost: float = 0.0
    dependencies: List[str] = field(default_factory=list)
    deadline: Optional[datetime] = None
    is_time_sensitive: bool = False
    agent_source: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PrioritizationContext:
    """Context for prioritization decisions."""
    budget_remaining: float = float('inf')
    time_remaining: Optional[timedelta] = None
    completed_tasks: List[str] = field(default_factory=list)
    failed_tasks: List[str] = field(default_factory=list)
    user_location: str = "IN"  # Country code
    business_type: Optional[str] = None


class TaskPrioritizer:
    """
    Dynamic task prioritization engine.
    
    Features:
    - Confidence-based reprioritization
    - Time-sensitive task detection
    - Dependency resolution
    - Budget-aware skipping
    """
    
    # Keywords that indicate time-sensitivity
    TIME_SENSITIVE_KEYWORDS = [
        "deadline", "urgent", "immediately", "asap", "today",
        "this week", "expiring", "due date", "time-bound",
        "renewal", "filing deadline", "compliance date",
    ]
    
    # High-priority categories
    HIGH_PRIORITY_CATEGORIES = [
        "legal_compliance", "registration", "tax_filing",
        "permits", "licenses", "regulatory",
    ]
    
    def __init__(self, context: Optional[PrioritizationContext] = None):
        self.context = context or PrioritizationContext()
        self.tasks: Dict[str, Task] = {}
        self.dependency_graph: Dict[str, List[str]] = {}
    
    def add_task(self, task: Task) -> None:
        """Add a task to the prioritization engine."""
        self.tasks[task.id] = task
        self.dependency_graph[task.id] = task.dependencies
        
        # Auto-detect time sensitivity
        if not task.is_time_sensitive:
            task.is_time_sensitive = self._detect_time_sensitivity(task)
        
        # Initial priority adjustment
        self._adjust_priority(task)
    
    def add_tasks_from_roadmap(self, roadmap: List[Dict[str, Any]]) -> List[Task]:
        """Create tasks from orchestration roadmap output."""
        created_tasks = []
        
        for i, step in enumerate(roadmap):
            task = Task(
                id=f"task_{i+1}",
                title=step.get("title", f"Step {i+1}"),
                description=step.get("description", ""),
                category=step.get("category", "general"),
                priority=self._parse_priority(step.get("priority", "medium")),
                estimated_time=step.get("estimated_time", "TBD"),
                agent_source=step.get("agent", None),
                confidence=step.get("confidence", 0.5),
                metadata=step,
            )
            self.add_task(task)
            created_tasks.append(task)
        
        return created_tasks
    
    def reprioritize_on_feedback(
        self,
        task_id: str,
        new_confidence: float,
        feedback: Optional[str] = None,
    ) -> List[Task]:
        """
        Reprioritize based on agent feedback.
        
        If an agent returns low confidence, we may:
        - Deprioritize dependent tasks
        - Elevate alternative approaches
        - Skip low-value follow-ups
        """
        if task_id not in self.tasks:
            return []
        
        task = self.tasks[task_id]
        old_confidence = task.confidence
        task.confidence = new_confidence
        
        affected_tasks = []
        
        # Low confidence handling
        if new_confidence < 0.3:
            # Deprioritize dependent tasks
            for tid, deps in self.dependency_graph.items():
                if task_id in deps:
                    dependent_task = self.tasks.get(tid)
                    if dependent_task and dependent_task.priority != Priority.CRITICAL:
                        dependent_task.priority = Priority.LOW
                        dependent_task.metadata["deprioritized_reason"] = f"Depends on low-confidence task {task_id}"
                        affected_tasks.append(dependent_task)
        
        # High confidence - boost dependents
        elif new_confidence > 0.8 and old_confidence < 0.8:
            for tid, deps in self.dependency_graph.items():
                if task_id in deps:
                    dependent_task = self.tasks.get(tid)
                    if dependent_task and dependent_task.priority == Priority.LOW:
                        dependent_task.priority = Priority.MEDIUM
                        dependent_task.metadata["reprioritized_reason"] = f"Parent task {task_id} has high confidence"
                        affected_tasks.append(dependent_task)
        
        return affected_tasks
    
    def get_prioritized_tasks(self) -> List[Task]:
        """
        Get tasks in priority order, respecting dependencies.
        
        Returns tasks sorted by:
        1. Time-sensitivity (deadline proximity)
        2. Priority level
        3. Dependency order (parents first)
        4. Confidence (higher first)
        """
        # Topological sort for dependencies
        sorted_ids = self._topological_sort()
        
        # Get tasks in dependency order
        tasks = [self.tasks[tid] for tid in sorted_ids if tid in self.tasks]
        
        # Sort by priority criteria
        def priority_key(task: Task) -> tuple:
            priority_order = {
                Priority.CRITICAL: 0,
                Priority.HIGH: 1,
                Priority.MEDIUM: 2,
                Priority.LOW: 3,
                Priority.SKIP: 4,
            }
            
            # Time sensitivity score
            time_score = 0 if task.is_time_sensitive else 1
            if task.deadline:
                days_until = (task.deadline - datetime.now()).days
                time_score = min(days_until / 30, 1) if days_until > 0 else 0
            
            return (
                time_score,
                priority_order.get(task.priority, 2),
                -task.confidence,  # Higher confidence first
            )
        
        return sorted(tasks, key=priority_key)
    
    def apply_budget_constraints(self, budget: float) -> List[Task]:
        """
        Mark tasks to skip based on budget constraints.
        
        Returns list of tasks marked as SKIP.
        """
        remaining_budget = budget
        skipped = []
        
        # Process in reverse priority (skip lowest value first)
        tasks = sorted(
            self.tasks.values(),
            key=lambda t: (
                t.priority == Priority.CRITICAL,
                t.priority == Priority.HIGH,
                t.confidence,
            ),
        )
        
        for task in tasks:
            if task.estimated_cost > 0:
                if task.estimated_cost > remaining_budget:
                    if task.priority not in [Priority.CRITICAL]:
                        task.priority = Priority.SKIP
                        task.status = TaskStatus.SKIPPED
                        task.metadata["skip_reason"] = "budget_constraint"
                        skipped.append(task)
                else:
                    remaining_budget -= task.estimated_cost
        
        return skipped
    
    def get_dependency_graph(self) -> Dict[str, Any]:
        """
        Get visualization-ready dependency graph.
        
        Returns structure for frontend rendering.
        """
        nodes = []
        edges = []
        
        for task_id, task in self.tasks.items():
            nodes.append({
                "id": task_id,
                "label": task.title,
                "priority": task.priority.value,
                "status": task.status.value,
                "confidence": task.confidence,
            })
            
            for dep in task.dependencies:
                edges.append({
                    "from": dep,
                    "to": task_id,
                })
        
        return {"nodes": nodes, "edges": edges}
    
    def _detect_time_sensitivity(self, task: Task) -> bool:
        """Detect if task is time-sensitive based on content."""
        text = f"{task.title} {task.description}".lower()
        return any(kw in text for kw in self.TIME_SENSITIVE_KEYWORDS)
    
    def _adjust_priority(self, task: Task) -> None:
        """Adjust task priority based on various factors."""
        # Time-sensitive tasks get elevated
        if task.is_time_sensitive and task.priority == Priority.MEDIUM:
            task.priority = Priority.HIGH
        
        # Critical categories
        if task.category.lower() in self.HIGH_PRIORITY_CATEGORIES:
            if task.priority in [Priority.MEDIUM, Priority.LOW]:
                task.priority = Priority.HIGH
        
        # Low confidence tasks
        if task.confidence < 0.3 and task.priority != Priority.CRITICAL:
            task.priority = Priority.LOW
    
    def _parse_priority(self, priority_str: str) -> Priority:
        """Parse priority string to enum."""
        mapping = {
            "critical": Priority.CRITICAL,
            "high": Priority.HIGH,
            "medium": Priority.MEDIUM,
            "low": Priority.LOW,
            "skip": Priority.SKIP,
        }
        return mapping.get(priority_str.lower(), Priority.MEDIUM)
    
    def _topological_sort(self) -> List[str]:
        """Topological sort of tasks by dependencies."""
        visited = set()
        result = []
        
        def visit(task_id: str):
            if task_id in visited:
                return
            visited.add(task_id)
            for dep in self.dependency_graph.get(task_id, []):
                visit(dep)
            result.append(task_id)
        
        for task_id in self.tasks:
            visit(task_id)
        
        return result
    
    def get_summary(self) -> Dict[str, Any]:
        """Get prioritization summary."""
        tasks_by_priority = {}
        for p in Priority:
            tasks_by_priority[p.value] = len([
                t for t in self.tasks.values() if t.priority == p
            ])
        
        return {
            "total_tasks": len(self.tasks),
            "by_priority": tasks_by_priority,
            "time_sensitive": len([t for t in self.tasks.values() if t.is_time_sensitive]),
            "skipped": len([t for t in self.tasks.values() if t.status == TaskStatus.SKIPPED]),
            "avg_confidence": sum(t.confidence for t in self.tasks.values()) / max(len(self.tasks), 1),
        }
