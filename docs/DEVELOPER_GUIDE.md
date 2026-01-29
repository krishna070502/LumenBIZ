# LumenBiz Developer Guide

> Complete Architecture & Onboarding for New Developers

---

## 📚 Table of Contents

1. [Quick Start](#-quick-start)
2. [Architecture Overview](#-architecture-overview)
3. [Project Structure](#-project-structure)
4. [Backend Deep Dive](#-backend-deep-dive)
5. [Frontend Deep Dive](#-frontend-deep-dive)
6. [Database Schema](#-database-schema)
7. [API Reference](#-api-reference)
8. [Adding New Features](#-adding-new-features)
9. [Testing](#-testing)
10. [Common Tasks](#-common-tasks)

---

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.11+
Node.js 18+
PostgreSQL 16
Redis (optional)
```

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env  # Add API keys
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

### Verify
- Backend: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Health: http://localhost:8000/health

---

## 🏗 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                              │
│                       (Next.js 15 + React)                          │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  Chat  │  Auth  │  Analytics  │  Documents  │  Prioritization  │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ REST API / SSE
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       API LAYER (FastAPI)                           │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  /auth  │  /orchestrate  │  /documents  │  /analytics  │ /sse  │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                              │                                      │
│  ┌───────────────────────────▼──────────────────────────────────┐   │
│  │                   ORCHESTRATION ENGINE                        │   │
│  │    Intent Extraction → Agent Dispatch → Response Aggregation  │   │
│  └───────────────────────────┬──────────────────────────────────┘   │
│                              │                                      │
│  ┌───────────────────────────▼──────────────────────────────────┐   │
│  │                   8 SPECIALIST AGENTS                         │   │
│  │  Legal │ Tax │ Finance │ Business │ Marketing │ HR │ Tech │ Risk│   │
│  └───────────────────────────┬──────────────────────────────────┘   │
│                              │                                      │
│  ┌───────────────────────────▼──────────────────────────────────┐   │
│  │                     LLM ROUTER                                │   │
│  │             OpenAI  │  Anthropic  │  Google Gemini           │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│  ┌───────────────────────────▼──────────────────────────────────┐   │
│  │                   CORE SERVICES                               │   │
│  │   Redis Cache  │  Rate Limiter  │  Task Queue  │  Monitoring  │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
    ┌───────────┐       ┌───────────┐       ┌───────────┐
    │ PostgreSQL│       │   Redis   │       │  SearXNG  │
    │ (Primary) │       │  (Cache)  │       │ (Search)  │
    └───────────┘       └───────────┘       └───────────┘
```

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Orchestrator** | The brain that routes queries to agents |
| **Specialist Agent** | Domain expert AI (Legal, Tax, etc.) |
| **LLM Router** | Selects and calls LLM providers |
| **Knowledge Module** | Country-specific regulatory data |
| **Task Prioritizer** | Reorders tasks by importance |

---

## 📂 Project Structure

```
LumenBiz/
├── backend/                      # Python FastAPI
│   ├── app/
│   │   ├── agents/               # AI Agent System
│   │   │   ├── orchestrator/     # Main brain
│   │   │   │   ├── engine.py     # Orchestration logic
│   │   │   │   └── prompts.py    # System prompts
│   │   │   └── specialists/      # 8 domain experts
│   │   │       ├── base.py       # Base agent class
│   │   │       ├── legal.py
│   │   │       ├── tax.py
│   │   │       └── ...
│   │   │
│   │   ├── api/v1/               # REST Endpoints
│   │   │   ├── router.py         # Main router
│   │   │   ├── auth.py           # Authentication
│   │   │   ├── orchestration.py  # Consult endpoint
│   │   │   ├── streaming.py      # SSE endpoint
│   │   │   ├── documents.py      # Doc generation
│   │   │   ├── analytics.py      # Usage stats
│   │   │   ├── conversations.py  # Chat history
│   │   │   └── prioritization.py # Task ordering
│   │   │
│   │   ├── core/                 # Infrastructure
│   │   │   ├── security.py       # JWT, hashing
│   │   │   ├── redis.py          # Caching
│   │   │   ├── tasks.py          # Background jobs
│   │   │   ├── rate_limit.py     # Rate limiting
│   │   │   └── monitoring.py     # Prometheus
│   │   │
│   │   ├── db/                   # Database
│   │   │   ├── session.py        # Async session
│   │   │   └── base.py           # Base model
│   │   │
│   │   ├── documents/            # Doc Templates
│   │   │   ├── templates.py      # NDA, Agreement, etc.
│   │   │   └── __init__.py
│   │   │
│   │   ├── knowledge/            # Country Knowledge
│   │   │   ├── base.py           # Abstract module
│   │   │   └── modules/
│   │   │       ├── india.py      # 🇮🇳 India
│   │   │       ├── uae.py        # 🇦🇪 UAE
│   │   │       └── usa.py        # 🇺🇸 USA
│   │   │
│   │   ├── llm/                  # LLM Layer
│   │   │   ├── router.py         # Provider selection
│   │   │   ├── schemas.py        # Common types
│   │   │   └── providers/
│   │   │       ├── openai.py
│   │   │       ├── anthropic.py
│   │   │       └── gemini.py
│   │   │
│   │   ├── models/               # SQLAlchemy Models
│   │   │   ├── user.py
│   │   │   ├── session.py
│   │   │   ├── conversation.py
│   │   │   └── analytics.py
│   │   │
│   │   ├── orchestration/        # Task Management
│   │   │   └── prioritizer.py    # Priority engine
│   │   │
│   │   ├── schemas/              # Pydantic Schemas
│   │   │   └── consultation.py
│   │   │
│   │   ├── services/             # Business Logic
│   │   │   ├── auth_service.py
│   │   │   ├── conversation_service.py
│   │   │   ├── document_service.py
│   │   │   ├── analytics_service.py
│   │   │   └── search_service.py
│   │   │
│   │   ├── config.py             # Settings
│   │   └── main.py               # FastAPI app
│   │
│   ├── alembic/                  # Migrations
│   ├── tests/                    # Test suite
│   └── pyproject.toml            # Dependencies
│
├── frontend/                     # Next.js 15
│   ├── src/
│   │   ├── app/                  # App Router
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx
│   │   │
│   │   ├── components/           # React Components
│   │   │   ├── auth/             # Login, Register
│   │   │   │   ├── AuthPage.tsx
│   │   │   │   ├── ProtectedRoute.tsx
│   │   │   │   └── UserMenu.tsx
│   │   │   ├── chat/             # Chat Interface
│   │   │   │   ├── ChatInterface.tsx
│   │   │   │   ├── StreamingChat.tsx
│   │   │   │   └── ConversationHistory.tsx
│   │   │   ├── analytics/        # Dashboard
│   │   │   │   └── AnalyticsDashboard.tsx
│   │   │   ├── documents/        # Doc Generator
│   │   │   │   └── DocumentGenerator.tsx
│   │   │   └── prioritization/   # Dependency Graph
│   │   │       └── DependencyGraph.tsx
│   │   │
│   │   ├── contexts/             # React Contexts
│   │   │   └── AuthContext.tsx
│   │   │
│   │   ├── lib/                  # Utilities
│   │   │   └── api.ts            # API client
│   │   │
│   │   ├── styles/               # CSS
│   │   │   └── globals.css
│   │   │
│   │   └── types/                # TypeScript
│   │       └── api.d.ts          # Generated from OpenAPI
│   │
│   └── package.json
│
├── docs/                         # Documentation
│   ├── LUMENBIZ_GUIDE.md         # User guide
│   ├── DEVELOPER_GUIDE.md        # This file
│   ├── DEPLOYMENT.md             # Production deploy
│   ├── PHASE1_IMPLEMENTATION.md
│   ├── PHASE2_IMPLEMENTATION.md
│   └── PHASE3_ROADMAP.md
│
└── scripts/
    └── generate-types.sh         # OpenAPI → TypeScript
```

---

## 🔧 Backend Deep Dive

### Entry Point: `app/main.py`

```python
from fastapi import FastAPI
from app.api.v1.router import api_router
from app.core.rate_limit import RateLimitMiddleware
from app.core.monitoring import MetricsMiddleware

app = FastAPI(title="LumenBiz API")

# Middleware
app.add_middleware(RateLimitMiddleware)
app.add_middleware(MetricsMiddleware)

# Routes
app.include_router(api_router, prefix="/api/v1")
```

### Agent System

**Base Agent:**
```python
# app/agents/specialists/base.py
class BaseSpecialist(ABC):
    name: str
    expertise: str
    icon: str
    
    @abstractmethod
    async def consult(
        self,
        query: str,
        context: BusinessContext,
    ) -> AgentResponse:
        """Generate domain-specific advice."""
```

**Adding a New Agent:**
```python
# app/agents/specialists/new_agent.py
class NewAgent(BaseSpecialist):
    name = "New Agent"
    expertise = "New domain"
    icon = "🆕"
    
    async def consult(self, query, context):
        # Use LLM to generate response
        response = await self.llm.generate(
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": query},
            ]
        )
        return AgentResponse(content=response.content)
```

### LLM Router

**Provider Selection:**
```python
# app/llm/router.py
class LLMRouter:
    PROVIDERS = ["openai", "anthropic", "gemini"]
    
    async def generate(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        provider: Optional[str] = None,
    ) -> LLMResponse:
        # Select provider (priority order or fallback)
        provider = provider or self._select_provider()
        return await self.providers[provider].generate(messages, model)
```

### Knowledge Modules

**Adding a New Country:**
```python
# app/knowledge/modules/new_country.py
class NewCountryModule(KnowledgeModule):
    @property
    def country_code(self) -> str:
        return "XX"
    
    def get_entity_types(self) -> List[EntityType]:
        return [
            EntityType(name="Company Type", code="XX_TYPE", ...)
        ]
    
    def get_tax_structure(self) -> TaxInfo:
        return TaxInfo(...)
```

---

## 🎨 Frontend Deep Dive

### Component Structure

```
src/components/
├── auth/                 # Authentication
│   ├── AuthPage.tsx      # Login/Register form
│   ├── ProtectedRoute.tsx # Route guard
│   └── UserMenu.tsx      # User avatar + logout
│
├── chat/                 # Chat Interface
│   ├── ChatInterface.tsx # Message list + input
│   ├── StreamingChat.tsx # SSE integration
│   └── ConversationHistory.tsx # Sidebar
│
├── analytics/            # Dashboard
│   └── AnalyticsDashboard.tsx
│
├── documents/            # Doc Generation
│   └── DocumentGenerator.tsx
│
└── prioritization/       # Task Graph
    └── DependencyGraph.tsx
```

### Auth Context

```typescript
// src/contexts/AuthContext.tsx
export function useAuth() {
  return {
    user,           // Current user or null
    isLoading,      // Auth state loading
    isAuthenticated,// Boolean
    login,          // (email, password) => void
    register,       // (email, password, name) => void
    logout,         // () => void
    refreshUser,    // () => void
  };
}
```

### API Client

```typescript
// src/lib/api.ts
const API_BASE = process.env.NEXT_PUBLIC_API_URL;

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  const token = localStorage.getItem('access_token');
  
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    },
  });
  
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}
```

### SSE Streaming

```typescript
// Usage in component
const eventSource = new EventSource(
  `${API_URL}/api/v1/orchestrate/stream?query=${encodeURIComponent(query)}`
);

eventSource.addEventListener('chunk', (e) => {
  const data = JSON.parse(e.data);
  appendToMessage(data.content);
});

eventSource.addEventListener('complete', (e) => {
  const data = JSON.parse(e.data);
  setRoadmap(data.roadmap);
  eventSource.close();
});
```

---

## 🗃 Database Schema

### Core Models

```
User
├── id: UUID (PK)
├── email: String (unique)
├── hashed_password: String
├── full_name: String?
├── is_active: Boolean
├── is_verified: Boolean
└── created_at: Timestamp

Session
├── id: UUID (PK)
├── user_id: UUID (FK → User)
├── token_version: Integer
├── device_info: String
├── ip_address: String
├── is_revoked: Boolean
├── ai_calls_count: Integer
├── ai_tokens_used: Integer
└── ai_cost_total: Decimal

Conversation
├── id: UUID (PK)
├── user_id: UUID (FK → User)
├── title: String
├── message_count: Integer
├── last_message_preview: String
├── metadata: JSON
└── created_at/updated_at: Timestamp

Message
├── id: UUID (PK)
├── conversation_id: UUID (FK → Conversation)
├── role: Enum (user/assistant/system)
├── content: Text
├── agent_source: String?
├── confidence: Float?
└── created_at: Timestamp

UsageRecord
├── id: UUID (PK)
├── user_id: UUID (FK → User)
├── session_id: UUID
├── provider: String
├── model: String
├── input_tokens: Integer
├── output_tokens: Integer
├── cost_estimate: Decimal
└── created_at: Timestamp
```

### Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 🔌 API Reference

### Authentication
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | Create account |
| `/auth/login` | POST | Get tokens |
| `/auth/logout` | POST | End session |
| `/auth/refresh` | POST | Refresh tokens |
| `/auth/me` | GET | Current user |

### Orchestration
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/orchestrate/consult` | POST | Sync consultation |
| `/orchestrate/stream` | GET | SSE streaming |
| `/orchestrate/agents` | GET | List agents |

### Documents
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/documents/templates` | GET | List templates |
| `/documents/generate` | POST | Generate doc |
| `/documents/export` | POST | Export format |

### Analytics
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analytics/usage` | GET | Usage stats |
| `/analytics/budget` | GET/POST | Budget config |
| `/analytics/realtime` | GET | Live metrics |

---

## ➕ Adding New Features

### Adding a New API Endpoint

1. **Create router file:**
```python
# app/api/v1/new_feature.py
from fastapi import APIRouter

router = APIRouter(prefix="/new-feature", tags=["new-feature"])

@router.get("/")
async def get_feature():
    return {"status": "ok"}
```

2. **Add to main router:**
```python
# app/api/v1/router.py
from app.api.v1.new_feature import router as new_feature_router
api_router.include_router(new_feature_router)
```

### Adding a New Component

1. **Create component:**
```typescript
// src/components/new-feature/NewFeature.tsx
export default function NewFeature() {
  return <div>New Feature</div>;
}
```

2. **Export:**
```typescript
// src/components/new-feature/index.ts
export { default as NewFeature } from './NewFeature';
```

### Adding a New Country

1. **Create module:**
```python
# app/knowledge/modules/new_country.py
class NewCountryModule(KnowledgeModule):
    # Implement required methods
```

2. **Auto-registered** via `modules/__init__.py`

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
pytest tests/test_auth.py -v  # Specific file
pytest -k "test_login"        # Specific test
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:watch
```

### API Testing
```bash
# Use httpie
http POST localhost:8000/api/v1/auth/login email=test@example.com password=test123

# Or curl
curl -X POST http://localhost:8000/api/v1/orchestrate/consult \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"query": "How to register a company?"}'
```

---

## 📋 Common Tasks

### Generate TypeScript Types
```bash
npm run codegen
```

### Format Code
```bash
# Backend
black app/
ruff check app/ --fix

# Frontend
npm run lint
npm run format
```

### Database Operations
```bash
# Reset database
alembic downgrade base
alembic upgrade head

# Create superuser
python -c "from app.scripts.create_user import create_admin; create_admin()"
```

### View Logs
```bash
# Backend with debug
uvicorn app.main:app --reload --log-level debug

# Docker logs
docker-compose logs -f backend
```

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| Import errors | Check virtual environment activation |
| Database connection | Verify DATABASE_URL in .env |
| Redis not working | Falls back to in-memory, check connection |
| CORS errors | Verify CORS_ORIGINS in backend config |
| Type errors | Run `npm run codegen` to sync types |

---

**Welcome to the team! 🚀**
