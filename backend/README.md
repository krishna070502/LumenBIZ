# LumenBiz Backend

Multi-Agent AI Business Services Platform - Backend API

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16
- Redis (optional, for caching/sessions)
- SearXNG (optional, for search)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Run migrations (when set up)
# alembic upgrade head

# Start the server
uvicorn app.main:app --reload --port 8000
```

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── app/
│   ├── agents/              # AI agents
│   │   ├── base.py          # Base agent class
│   │   ├── orchestrator/    # The brain - coordinates all agents
│   │   └── specialists/     # Domain expert agents
│   ├── api/                 # FastAPI routes
│   │   └── v1/              # API version 1
│   ├── core/                # Core utilities (security, etc.)
│   ├── db/                  # Database configuration
│   ├── knowledge/           # Country-specific knowledge
│   │   └── india/           # India business knowledge
│   ├── llm/                 # LLM provider abstraction
│   │   ├── providers/       # OpenAI, Anthropic, Gemini
│   │   └── router.py        # Multi-provider router
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic services
│   ├── config.py            # Configuration
│   └── main.py              # FastAPI app entry
├── tests/                   # Test suite
├── pyproject.toml           # Project configuration
└── .env.example             # Environment template
```

## 🤖 Agent System

### Available Agents

| Agent | Description |
|-------|-------------|
| **Orchestrator** | The brain - routes tasks, merges responses |
| **Tax Agent** | Indian CA - GST, ITR, tax optimization |
| **Legal Advisor** | Startup lawyer - registration, licenses |
| **Business Planning** | Strategy consultant - business model |
| **Finance Agent** | CFO - budget, funding, projections |

### How It Works

1. **User Query** → User asks a business question
2. **Intent Extraction** → Orchestrator understands the goal
3. **Task Decomposition** → Breaks down into agent tasks
4. **Parallel Execution** → Agents run concurrently
5. **Response Merging** → Unified roadmap created
6. **Output** → Actionable business plan

## 🔌 LLM Providers

The system supports multiple LLM providers:

```python
# OpenAI
OPENAI_API_KEY=sk-...
DEFAULT_LLM_PROVIDER=openai
DEFAULT_LLM_MODEL=gpt-4o

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-...
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_LLM_MODEL=claude-3-5-sonnet-20241022

# Google Gemini
GEMINI_API_KEY=...
DEFAULT_LLM_PROVIDER=gemini
DEFAULT_LLM_MODEL=gemini-1.5-pro
```

## 📊 API Usage

### Consult Endpoint

```bash
curl -X POST http://localhost:8000/api/v1/orchestrate/consult \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I want to start a cloud kitchen in Bangalore with ₹10 lakh budget",
    "business_type": "Cloud Kitchen",
    "industry": "Food & Beverage",
    "city": "Bangalore",
    "state": "Karnataka",
    "budget": 1000000,
    "founders": 2
  }'
```

### Response Structure

```json
{
  "session_id": "abc123",
  "summary": "Step-by-step plan for cloud kitchen in Bangalore...",
  "roadmap": [
    {"order": 1, "category": "Legal Advisor", "title": "Register Pvt Ltd"},
    {"order": 2, "category": "Tax Agent", "title": "GST Registration"},
    {"order": 3, "category": "Finance Agent", "title": "Budget Allocation"}
  ],
  "agent_responses": [...],
  "next_actions": ["Register company", "Open bank account"],
  "disclaimers": ["Consult CA before filing"],
  "overall_confidence": 0.85,
  "total_cost_estimate": 0.05
}
```

## 🔒 Security

- JWT-based authentication with session revocation
- DB-backed session validation
- Token versioning for forced invalidation
- AI usage tracking per session

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app

# Specific tests
pytest tests/test_agents/
```

## 📝 License

Proprietary - All rights reserved
