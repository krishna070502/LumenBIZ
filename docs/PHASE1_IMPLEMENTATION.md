# LumenBiz Phase 1: Core Platform

> Foundation Implementation - Multi-Agent AI Business Advisory System

**Status:** ✅ Complete  
**Duration:** Foundation build  
**Goal:** Create a functional multi-agent AI platform for business consulting

---

## 🎯 Phase 1 Objectives

Build the core platform capable of:
1. Understanding complex business queries
2. Routing to specialist AI agents
3. Aggregating expert responses into actionable roadmaps
4. Supporting multiple LLM providers

---

## 🏗️ Core Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface Layer                      │
│         (Next.js 15 - Chat, Profile, Roadmap Display)       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway (FastAPI)                   │
│                    /api/v1/orchestrate/consult              │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                   Orchestration Engine                       │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│   │   Intent    │→ │    Agent    │→ │     Response        │ │
│   │  Extraction │  │   Dispatch  │  │    Aggregation      │ │
│   └─────────────┘  └─────────────┘  └─────────────────────┘ │
└──────────────────────────────┬──────────────────────────────┘
                               │
           ┌───────────────────┼───────────────────┐
           ▼                   ▼                   ▼
    ┌───────────┐       ┌───────────┐       ┌───────────┐
    │   Legal   │       │    Tax    │       │  Finance  │  ... (8 Agents)
    │   Agent   │       │   Agent   │       │   Agent   │
    └───────────┘       └───────────┘       └───────────┘
           │                   │                   │
           └───────────────────┼───────────────────┘
                               ▼
                   ┌─────────────────────┐
                   │    LLM Router       │
                   │ OpenAI│Claude│Gemini│
                   └─────────────────────┘
```

---

## 📂 Implementation Details

### 1. Multi-Agent Orchestration

**Location:** `backend/app/agents/`

#### Orchestrator (The Brain)
```python
# backend/app/agents/orchestrator/engine.py
class BusinessOrchestrator:
    """
    The central brain that coordinates all specialist agents.
    
    Flow:
    1. Receive user query
    2. Extract intent, goals, and context
    3. Route to relevant agents
    4. Aggregate responses
    5. Generate unified roadmap
    """
```

**Key Features:**
| Feature | Description |
|---------|-------------|
| Intent Extraction | NLP-based goal detection (start/grow/optimize/exit) |
| Agent Routing | Maps intents to specialist agents |
| Parallel Execution | Async multi-agent consultation |
| Confidence Scoring | Weighted aggregation of agent outputs |

#### Specialist Agents (8 Domain Experts)

| Agent | File | Expertise |
|-------|------|-----------|
| Legal Advisor | `specialists/legal.py` | Registration, licenses, contracts, IP |
| Tax Agent | `specialists/tax.py` | GST, income tax, compliance |
| Finance Agent | `specialists/finance.py` | Budgeting, funding, projections |
| Business Planning | `specialists/business.py` | Strategy, market analysis |
| Marketing Agent | `specialists/marketing.py` | GTM, customer acquisition |
| HR Agent | `specialists/hr.py` | Hiring, policies, labor law |
| Tech & Ops | `specialists/tech.py` | Tools, automation, infrastructure |
| Compliance & Risk | `specialists/compliance.py` | Regulations, data protection |

**Agent Structure:**
```python
class BaseSpecialist:
    """Base class for all specialist agents."""
    
    name: str           # Agent identifier
    expertise: str      # Domain expertise
    icon: str           # UI display icon
    
    async def consult(
        self,
        query: str,
        context: BusinessContext,
    ) -> AgentResponse:
        """Generate domain-specific advice."""
        pass
```

---

### 2. Multi-Provider LLM Router

**Location:** `backend/app/llm/`

#### Architecture

```
LLMRouter
├── providers/
│   ├── openai.py      # GPT-4o, GPT-4o-mini
│   ├── anthropic.py   # Claude 3.5 Sonnet
│   └── gemini.py      # Gemini 1.5 Pro/Flash
├── router.py          # Provider selection
└── schemas.py         # Shared interfaces
```

**Features:**
| Feature | Implementation |
|---------|----------------|
| Provider Selection | Priority-based with fallback |
| Token Counting | Provider-specific tokenizers |
| Cost Tracking | Per-call cost estimation |
| Error Handling | Retry with provider fallback |

**Router Logic:**
```python
class LLMRouter:
    async def generate(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        provider: Optional[str] = None,
    ) -> LLMResponse:
        """
        Route to appropriate provider.
        
        Priority: explicit provider > default > fallback
        """
```

---

### 3. India Knowledge Base

**Location:** `backend/app/knowledge/india/`

#### Content Coverage

| Category | Details |
|----------|---------|
| Entity Types | Pvt Ltd, LLP, OPC, Partnership, Sole Prop |
| Tax Systems | GST (5%, 12%, 18%, 28%), Income Tax slabs |
| Compliance | MCA filings, GST returns, TDS |
| Licenses | FSSAI, Shop Act, Trade License, MSME |
| Registration | SPICe+, LLP Form 1, Udyam |

**Structure:**
```
knowledge/india/
├── entities/           # Business entity types
├── taxes/              # Tax structures
├── compliance/         # Filing requirements
├── licenses/           # Industry permits
└── registration/       # Incorporation steps
```

---

### 4. Web Search Integration

**Location:** `backend/app/services/search_service.py`

**Features:**
| Feature | Description |
|---------|-------------|
| SearXNG Integration | Self-hosted search engine |
| Trust Scoring | government > professional > news |
| Citation Extraction | Source attribution |
| Result Caching | Reduce duplicate searches |

**Trust Hierarchy:**
```python
TRUST_SCORES = {
    "gov.in": 1.0,      # Government sources
    "icai.org": 0.9,    # Professional bodies
    "mca.gov.in": 1.0,  # Ministry portals
    "cleartax.in": 0.7, # Tax platforms
    "default": 0.5,     # General sources
}
```

---

### 5. Database Layer

**Location:** `backend/app/models/`, `backend/app/db/`

#### Models

| Model | Purpose |
|-------|---------|
| User | Account management |
| Session | DB-backed authentication |
| Conversation | Chat history |
| Message | Individual messages |

**Session Schema:**
```python
class Session(Base):
    id: UUID
    user_id: UUID
    token_version: int      # For invalidation
    device_info: str
    ip_address: str
    is_revoked: bool
    revoked_at: Optional[datetime]
    revoked_reason: Optional[str]
    ai_calls_count: int
    ai_tokens_used: int
    ai_cost_total: Decimal
```

---

### 6. Frontend Foundation

**Location:** `frontend/src/`

#### Components Built

| Component | Location | Purpose |
|-----------|----------|---------|
| Chat Interface | `components/chat/` | Message input/display |
| Business Profile | `components/profile/` | User context input |
| Roadmap Display | `components/roadmap/` | Visual task breakdown |
| Agent Cards | `components/agents/` | Specialist display |

#### Design System

```css
/* CSS Variables */
--color-primary-500: #6366f1;    /* Indigo */
--color-secondary-500: #8b5cf6;  /* Purple */
--bg-primary: #0a0a0f;           /* Dark background */
--bg-secondary: #12121a;         /* Card background */
--radius-lg: 12px;               /* Border radius */
```

---

## 🔌 API Endpoints (Phase 1)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/orchestrate/consult` | Main consultation |
| GET | `/api/v1/orchestrate/agents` | List agents |
| POST | `/api/v1/orchestrate/search` | Web search |

---

## ✅ Phase 1 Deliverables

- [x] 8 Specialist AI Agents
- [x] Orchestration Engine with intent routing
- [x] Multi-provider LLM router (OpenAI, Anthropic, Gemini)
- [x] India regulatory knowledge base
- [x] Web search with trust scoring
- [x] PostgreSQL data layer
- [x] Next.js 15 responsive frontend
- [x] JWT authentication (basic)
- [x] Chat interface with message display
- [x] Business profile input forms

---

## 📊 Technical Specifications

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11, FastAPI 0.110+ |
| Frontend | Next.js 15, React 18, TypeScript |
| Database | PostgreSQL 16, SQLAlchemy 2 |
| ORM | SQLAlchemy async with asyncpg |
| Validation | Pydantic v2 |
| Search | SearXNG (optional) |

---

## 🧪 Testing Phase 1

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

---

## 📝 Lessons Learned

1. **Parallel Execution** - Significant latency reduction by running agents concurrently
2. **Provider Fallback** - Multi-LLM crucial for reliability
3. **Trust Scoring** - Users value source credibility indicators
4. **India-First** - Deep local knowledge builds trust

---

**Next:** [Phase 2 Documentation](./PHASE2_IMPLEMENTATION.md)
