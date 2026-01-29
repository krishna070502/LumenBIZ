# LumenBiz Phase 2: Production Enhancements

> Advanced Features - Streaming, Persistence, Documents, Multi-Country, Analytics & Infrastructure

**Status:** ✅ Complete  
**Duration:** Production enhancement phase  
**Goal:** Transform MVP into production-ready platform

---

## 🎯 Phase 2 Objectives

1. Real-time streaming for better UX
2. Persistent conversations across sessions
3. Document generation capabilities
4. Multi-country regulatory support
5. Usage analytics and cost tracking
6. Production infrastructure (caching, rate limiting, monitoring)
7. Complete authentication system

---

## ✅ P2.1: SSE Streaming

**Location:** `backend/app/api/v1/streaming.py`

### Implementation

```python
async def stream_consultation(request: StreamRequest):
    """Server-Sent Events endpoint for real-time updates."""
    
    async def event_generator():
        # Phase 1: Intent extraction
        yield f"data: {json.dumps({'type': 'intent', 'data': intent})}\n\n"
        
        # Phase 2: Agent dispatching
        for agent in selected_agents:
            yield f"data: {json.dumps({'type': 'agent_start', 'agent': agent.name})}\n\n"
            
            async for chunk in agent.stream():
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
            
            yield f"data: {json.dumps({'type': 'agent_complete', 'agent': agent.name})}\n\n"
        
        # Phase 3: Final roadmap
        yield f"data: {json.dumps({'type': 'complete', 'roadmap': roadmap})}\n\n"
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

### Event Types

| Event | Data | Purpose |
|-------|------|---------|
| `intent` | Extracted goals | Show understanding |
| `agent_start` | Agent name | Loading indicator |
| `chunk` | Text content | Real-time typing |
| `agent_complete` | Results | Agent finished |
| `complete` | Full roadmap | Final result |

### Frontend Integration

```typescript
// frontend/src/components/chat/StreamingChat.tsx
const eventSource = new EventSource(`${API_URL}/stream?${params}`);

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  switch (data.type) {
    case 'chunk':
      appendToMessage(data.content);
      break;
    case 'agent_complete':
      markAgentComplete(data.agent);
      break;
  }
};
```

---

## ✅ P2.2: Persistent Conversations

**Location:** `backend/app/services/conversation_service.py`

### Database Models

```python
class Conversation(Base):
    """Persistent conversation storage."""
    id: UUID
    user_id: UUID
    title: str                    # Auto-generated
    created_at: datetime
    updated_at: datetime
    message_count: int
    last_message_preview: str     # For sidebar display
    metadata: dict                # Business context

class Message(Base):
    """Individual messages within conversation."""
    id: UUID
    conversation_id: UUID
    role: str                     # user | assistant | system
    content: str
    agent_source: Optional[str]   # Which agent responded
    confidence: Optional[float]
    created_at: datetime
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/conversations` | List user conversations |
| POST | `/conversations` | Create new conversation |
| GET | `/conversations/{id}` | Get with messages |
| DELETE | `/conversations/{id}` | Delete conversation |
| PATCH | `/conversations/{id}` | Update title |

### Context Summarization

```python
async def get_context_window(
    conversation_id: UUID,
    max_tokens: int = 4000,
) -> List[Message]:
    """
    Get relevant context for long conversations.
    
    Strategy:
    1. Recent messages (always included)
    2. Important messages (high confidence)
    3. Summarize if exceeds limit
    """
```

### Frontend Component

```
ConversationHistory
├── Sidebar list of past chats
├── Search/filter functionality
├── Click to resume session
└── Delete with confirmation
```

---

## ✅ P2.2.5: OpenAPI → TypeScript

**Location:** `scripts/generate-types.sh`, `frontend/src/types/api.d.ts`

### Pipeline

```bash
# 1. Export OpenAPI schema from FastAPI
python -c "
from app.main import app
import json
schema = app.openapi()
print(json.dumps(schema))
" > openapi.json

# 2. Generate TypeScript types
npx openapi-typescript openapi.json -o frontend/src/types/api.d.ts
```

### Usage

```typescript
import { paths, components } from '@/types/api';

type ConsultRequest = components['schemas']['ConsultRequest'];
type ConsultResponse = components['schemas']['ConsultationResult'];
```

### npm Scripts

```json
{
  "scripts": {
    "codegen": "bash ../scripts/generate-types.sh",
    "codegen:types": "openapi-typescript ../openapi.json -o src/types/api.d.ts"
  }
}
```

---

## ✅ P2.3: Dynamic Task Prioritization

**Location:** `backend/app/orchestration/prioritizer.py`

### TaskPrioritizer Engine

```python
class TaskPrioritizer:
    """
    Intelligent task prioritization with:
    - Confidence-based reprioritization
    - Time-sensitive detection
    - Dependency resolution
    - Budget constraints
    """
    
    def add_tasks_from_roadmap(self, roadmap: List[Dict]) -> List[Task]:
        """Import orchestration output."""
    
    def reprioritize_on_feedback(
        self,
        task_id: str,
        new_confidence: float,
    ) -> List[Task]:
        """Adjust priorities based on agent feedback."""
    
    def get_prioritized_tasks(self) -> List[Task]:
        """Return tasks in optimal order."""
    
    def apply_budget_constraints(self, budget: float) -> List[Task]:
        """Skip low-value tasks at budget limit."""
```

### Time-Sensitivity Detection

```python
TIME_SENSITIVE_KEYWORDS = [
    "deadline", "urgent", "immediately", "asap", "today",
    "this week", "expiring", "due date", "filing deadline",
]

def _detect_time_sensitivity(self, task: Task) -> bool:
    text = f"{task.title} {task.description}".lower()
    return any(kw in text for kw in self.TIME_SENSITIVE_KEYWORDS)
```

### Dependency Graph API

| Endpoint | Description |
|----------|-------------|
| POST `/prioritize/roadmap` | Prioritize tasks |
| POST `/prioritize/feedback` | Update confidence |
| POST `/prioritize/budget` | Apply constraints |
| GET `/prioritize/graph` | Visualization data |

### Frontend Visualization

```
DependencyGraph Component
├── Layered layout (by dependencies)
├── Priority color coding
├── Confidence bars
├── Time-sensitive indicators
└── Click interaction
```

---

## ✅ P2.4: Document Generation

**Location:** `backend/app/documents/`, `backend/app/services/document_service.py`

### Supported Templates

| Type | Template | Placeholders |
|------|----------|--------------|
| NDA | Non-Disclosure Agreement | party_name, effective_date, confidential_info |
| Service Agreement | Client contracts | client_name, services, payment_terms |
| Business Plan | Startup plans | company_name, mission, market_analysis |
| MOU | Partnership agreements | party_a, party_b, purpose |
| Roadmap Export | Task export | title, steps[], deadlines |

### LLM Auto-Fill

```python
async def auto_fill_placeholders(
    template: str,
    context: dict,
) -> dict:
    """
    Use LLM to intelligently fill missing fields.
    
    Example:
    - Input: {"company_name": "TechCorp"}
    - LLM generates: industry, mission, target_market
    """
```

### Export Formats

| Format | Output |
|--------|--------|
| Markdown | `.md` file |
| Plain Text | `.txt` file |
| HTML | Styled `.html` |

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/documents/templates` | List available templates |
| POST | `/documents/generate` | Generate document |
| POST | `/documents/export` | Export roadmap |
| POST | `/documents/convert` | Format conversion |

### Frontend Component

```
DocumentGenerator
├── Template selector dropdown
├── Dynamic form fields
├── AI auto-fill toggle
├── Live preview
├── Copy/Download buttons
└── Syntax-highlighted output
```

---

## ✅ P2.5: Multi-Country Knowledge Modules

**Location:** `backend/app/knowledge/`

### Architecture

```python
class KnowledgeModule(ABC):
    """Abstract base for country-specific knowledge."""
    
    @property
    @abstractmethod
    def country_code(self) -> str: pass
    
    @abstractmethod
    def get_entity_types(self) -> List[EntityType]: pass
    
    @abstractmethod
    def get_tax_structure(self) -> TaxInfo: pass
    
    @abstractmethod
    def get_compliance_requirements(self) -> List[Requirement]: pass
    
    @abstractmethod
    def get_regulatory_context(self, topic: str) -> str: pass
```

### Implemented Modules

#### 🇮🇳 India (`modules/india.py`)

| Category | Details |
|----------|---------|
| **Entities** | Private Limited, LLP, OPC, Partnership, Sole Prop |
| **Taxes** | GST (5-28%), Income Tax slabs, TDS |
| **Compliance** | MCA filings, GST returns, Annual returns |
| **Registration** | SPICe+, LLP Form 1, Udyam Registration |

#### 🇦🇪 UAE (`modules/uae.py`)

| Category | Details |
|----------|---------|
| **Entities** | Free Zone LLC, Mainland LLC, Branch Office |
| **Taxes** | VAT 5%, Corporate Tax 9% (from 2023) |
| **Compliance** | Economic Substance, Ultimate Beneficial Owner |
| **Special** | Visa quotas, Free zone benefits, 100% ownership |

#### 🇺🇸 USA (`modules/usa.py`)

| Category | Details |
|----------|---------|
| **Entities** | C-Corporation, LLC, S-Corporation, Sole Prop |
| **Taxes** | Federal (21% corporate), State taxes vary |
| **Compliance** | IRS filings, State registrations, Annual reports |
| **Special** | Delaware incorporation, Pass-through taxation |

### Module Registry

```python
KNOWLEDGE_MODULES: Dict[str, KnowledgeModule] = {
    "IN": IndiaKnowledgeModule(),
    "AE": UAEKnowledgeModule(),
    "US": USAKnowledgeModule(),
}

def get_module(country_code: str) -> Optional[KnowledgeModule]:
    return KNOWLEDGE_MODULES.get(country_code.upper())
```

---

## ✅ P2.6: Analytics & Cost Optimization

**Location:** `backend/app/services/analytics_service.py`, `backend/app/api/v1/analytics.py`

### Data Models

```python
class UsageRecord(Base):
    """Individual LLM call tracking."""
    id: UUID
    user_id: UUID
    session_id: UUID
    provider: str           # openai, anthropic, gemini
    model: str              # gpt-4o, claude-3-sonnet
    input_tokens: int
    output_tokens: int
    cost_estimate: Decimal
    agent_name: Optional[str]
    created_at: datetime

class DailyUsageSummary(Base):
    """Aggregated daily statistics."""
    date: date
    user_id: UUID
    total_calls: int
    total_tokens: int
    total_cost: Decimal
    by_provider: dict
    by_agent: dict

class BudgetThreshold(Base):
    """User budget configuration."""
    user_id: UUID
    daily_limit: Decimal
    monthly_limit: Decimal
    alert_at_percent: int   # e.g., 80%
    fallback_provider: str  # cheaper alternative
```

### Analytics Service

```python
class AnalyticsService:
    async def record_usage(self, record: UsageRecord): pass
    async def get_usage_summary(self, period: str) -> Summary: pass
    async def check_budget(self, user_id: UUID) -> BudgetStatus: pass
    async def get_realtime_stats(self, user_id: UUID) -> RealtimeStats: pass
```

### Cost-Aware Provider Fallback

```python
async def select_provider(user_id: UUID, query_complexity: str):
    budget = await analytics.check_budget(user_id)
    
    if budget.remaining_percent < 20:
        return "gemini-flash"  # Cheapest
    elif query_complexity == "simple":
        return "gpt-4o-mini"
    else:
        return "gpt-4o"
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/usage` | Usage statistics |
| GET | `/analytics/budget` | Budget status |
| POST | `/analytics/budget` | Set budget limits |
| GET | `/analytics/realtime` | Live metrics |

### Frontend Dashboard

```
AnalyticsDashboard
├── Usage Summary Cards (calls, tokens, cost)
├── Cost Trend Chart (daily/weekly/monthly)
├── Agent Breakdown (pie chart)
├── Provider Distribution
├── Budget Status Bar (with threshold alert)
└── Export Button (CSV/PDF)
```

---

## ✅ P2.7: Infrastructure Upgrades

### Redis Caching (`core/redis.py`)

```python
class RedisClient:
    """Async Redis with in-memory fallback."""
    
    async def connect(self) -> bool: pass
    async def get(self, key: str) -> Optional[str]: pass
    async def set(self, key: str, value: str, ex: int = None): pass
    async def get_json(self, key: str) -> Any: pass
    async def set_json(self, key: str, value: Any, ex: int = None): pass

@cached("user", ttl_seconds=60)
async def get_user_profile(user_id: str):
    """Decorator-based caching."""
```

### Background Tasks (`core/tasks.py`)

```python
class TaskQueue:
    """Celery with async fallback."""
    
    def register_task(self, name: str, handler: Callable): pass
    async def enqueue(self, task_name: str, *args) -> str: pass
    async def get_status(self, task_id: str) -> TaskResult: pass
    async def cancel(self, task_id: str) -> bool: pass

# Registered tasks
- generate_document
- orchestrate (long consultations)
```

### Rate Limiting (`core/rate_limit.py`)

```python
class RateLimiter:
    """Sliding window algorithm."""
    
    async def is_allowed(
        self,
        key: str,
        limit: int,
        window_seconds: int,
    ) -> tuple[bool, int, int]:
        """Returns (allowed, remaining, reset_time)"""

# Default limits (requests per minute)
DEFAULT_LIMITS = {
    "/api/v1/auth/login": 10,
    "/api/v1/auth/register": 5,
    "/api/v1/orchestrate": 20,
    "/api/v1/documents/generate": 30,
    "default": 100,
}
```

### Monitoring (`core/monitoring.py`)

```python
class MetricsCollector:
    """Prometheus-compatible metrics."""
    
    def inc_counter(self, name: str, value: float = 1, labels: dict = None): pass
    def set_gauge(self, name: str, value: float, labels: dict = None): pass
    def observe_histogram(self, name: str, value: float, labels: dict = None): pass
    def get_prometheus_format(self) -> str: pass

# Built-in metrics
- http_requests_total
- http_request_duration_seconds
- llm_calls_total
- llm_tokens_total
- llm_cost_total
- active_sessions
```

### Health Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/health` | Basic health check |
| `/health/ready` | Kubernetes readiness |
| `/health/live` | Kubernetes liveness |
| `/metrics` | Prometheus format |
| `/metrics/json` | JSON format |

---

## ✅ Authentication System

**Location:** `backend/app/api/v1/auth.py`, `backend/app/services/auth_service.py`

### Backend API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Get tokens + session |
| POST | `/auth/logout` | End session |
| POST | `/auth/logout-all` | End all sessions |
| POST | `/auth/refresh` | Refresh tokens |
| GET | `/auth/me` | Current user |
| GET | `/auth/sessions` | AI usage stats |

### Security Features

| Feature | Implementation |
|---------|----------------|
| Password Hashing | bcrypt |
| Access Tokens | JWT (15 min expiry) |
| Refresh Tokens | JWT (7 day expiry) |
| Session Storage | PostgreSQL |
| Token Versioning | For forced invalidation |
| AI Usage Tracking | Per session |

### Frontend Components

```
AuthProvider (Context)
├── login(email, password)
├── register(email, password, fullName)
├── logout()
├── refreshUser()
└── auto token refresh on expiry

AuthPage
├── Login/Register tabs
├── Form validation
├── Error display
└── Loading states

ProtectedRoute
├── Wraps authenticated content
├── Shows AuthPage if not logged in
└── Loading spinner

UserMenu
├── Avatar with initials
├── Name and email
└── Sign out button
```

---

## 📊 Phase 2 Summary

| Feature | Components | Lines of Code |
|---------|------------|---------------|
| SSE Streaming | 2 files | ~300 |
| Conversations | 4 files | ~500 |
| Type Generation | 2 files | ~50 |
| Prioritization | 3 files | ~600 |
| Documents | 4 files | ~800 |
| Multi-Country | 5 files | ~700 |
| Analytics | 4 files | ~700 |
| Infrastructure | 4 files | ~600 |
| Authentication | 6 files | ~800 |

**Total Phase 2:** ~5,050 lines of production code

---

## 🧪 Verification

All Phase 2 features verified:
- ✅ Backend imports successful
- ✅ API routes registered
- ✅ Frontend builds without errors
- ✅ Type generation pipeline working

---

**Previous:** [Phase 1 Documentation](./PHASE1_IMPLEMENTATION.md)  
**Next:** [Phase 3 Roadmap](./PHASE3_ROADMAP.md)
