"""
Prometheus Metrics and Monitoring.

Provides:
- Request metrics (count, latency)
- Business metrics (AI usage, costs)
- Health check endpoint
- Prometheus-compatible /metrics endpoint
"""

from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field
from collections import defaultdict
import time

from fastapi import APIRouter, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response


router = APIRouter(tags=["monitoring"])


@dataclass
class MetricValue:
    """A single metric value."""
    value: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """
    In-memory metrics collector.
    
    Provides Prometheus-compatible output format.
    For production, use prometheus-client library.
    """
    
    def __init__(self):
        self._counters: Dict[str, float] = defaultdict(float)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, list] = defaultdict(list)
        self._labels: Dict[str, Dict[str, str]] = {}
    
    def inc_counter(
        self,
        name: str,
        value: float = 1,
        labels: Optional[Dict[str, str]] = None,
    ) -> None:
        """Increment a counter."""
        key = self._make_key(name, labels)
        self._counters[key] += value
        if labels:
            self._labels[key] = labels
    
    def set_gauge(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
    ) -> None:
        """Set a gauge value."""
        key = self._make_key(name, labels)
        self._gauges[key] = value
        if labels:
            self._labels[key] = labels
    
    def observe_histogram(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
    ) -> None:
        """Observe a histogram value."""
        key = self._make_key(name, labels)
        self._histograms[key].append(value)
        # Keep last 1000 observations
        if len(self._histograms[key]) > 1000:
            self._histograms[key] = self._histograms[key][-1000:]
        if labels:
            self._labels[key] = labels
    
    def _make_key(self, name: str, labels: Optional[Dict[str, str]]) -> str:
        """Create a unique key from name and labels."""
        if not labels:
            return name
        label_str = ",".join(f'{k}="{v}"' for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def get_prometheus_format(self) -> str:
        """Get metrics in Prometheus format."""
        lines = []
        
        # Counters
        for key, value in self._counters.items():
            lines.append(f"{key} {value}")
        
        # Gauges
        for key, value in self._gauges.items():
            lines.append(f"{key} {value}")
        
        # Histograms (simplified - sum and count)
        for key, values in self._histograms.items():
            if values:
                lines.append(f"{key}_count {len(values)}")
                lines.append(f"{key}_sum {sum(values)}")
                lines.append(f"{key}_avg {sum(values)/len(values):.4f}")
        
        return "\n".join(lines)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics as JSON summary."""
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {
                k: {
                    "count": len(v),
                    "sum": sum(v) if v else 0,
                    "avg": sum(v) / len(v) if v else 0,
                    "min": min(v) if v else 0,
                    "max": max(v) if v else 0,
                }
                for k, v in self._histograms.items()
            },
        }


# Global metrics collector
metrics = MetricsCollector()


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to collect request metrics."""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Record metrics
        duration = time.time() - start_time
        path = request.url.path
        method = request.method
        status_code = response.status_code
        
        labels = {
            "method": method,
            "path": self._normalize_path(path),
            "status": str(status_code),
        }
        
        metrics.inc_counter("http_requests_total", labels=labels)
        metrics.observe_histogram("http_request_duration_seconds", duration, labels=labels)
        
        return response
    
    def _normalize_path(self, path: str) -> str:
        """Normalize path to reduce cardinality."""
        # Replace UUIDs with placeholder
        parts = path.split("/")
        normalized = []
        for part in parts:
            # UUID pattern
            if len(part) == 36 and part.count("-") == 4:
                normalized.append("{id}")
            else:
                normalized.append(part)
        return "/".join(normalized)


# =====================================================
# Monitoring Endpoints
# =====================================================

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


@router.get("/health/ready")
async def readiness_check():
    """Kubernetes readiness probe."""
    # Check dependencies
    checks = {
        "database": True,  # Would check DB connection
        "redis": True,     # Would check Redis connection
    }
    
    all_ready = all(checks.values())
    
    return {
        "ready": all_ready,
        "checks": checks,
    }


@router.get("/health/live")
async def liveness_check():
    """Kubernetes liveness probe."""
    return {"alive": True}


@router.get("/metrics")
async def get_metrics():
    """Prometheus-compatible metrics endpoint."""
    return Response(
        content=metrics.get_prometheus_format(),
        media_type="text/plain",
    )


@router.get("/metrics/json")
async def get_metrics_json():
    """Get metrics as JSON."""
    return metrics.get_summary()


# =====================================================
# Business Metrics Helpers
# =====================================================

def record_llm_call(
    provider: str,
    model: str,
    tokens: int,
    cost: float,
    duration: float,
) -> None:
    """Record an LLM API call."""
    labels = {"provider": provider, "model": model}
    metrics.inc_counter("llm_calls_total", labels=labels)
    metrics.inc_counter("llm_tokens_total", tokens, labels=labels)
    metrics.inc_counter("llm_cost_total", cost, labels=labels)
    metrics.observe_histogram("llm_duration_seconds", duration, labels=labels)


def record_agent_execution(
    agent: str,
    success: bool,
    duration: float,
) -> None:
    """Record an agent execution."""
    labels = {"agent": agent, "success": str(success).lower()}
    metrics.inc_counter("agent_executions_total", labels=labels)
    metrics.observe_histogram("agent_duration_seconds", duration, labels=labels)


def record_document_generation(
    doc_type: str,
    success: bool,
) -> None:
    """Record document generation."""
    labels = {"type": doc_type, "success": str(success).lower()}
    metrics.inc_counter("documents_generated_total", labels=labels)


def set_active_sessions(count: int) -> None:
    """Set current active session count."""
    metrics.set_gauge("active_sessions", count)
