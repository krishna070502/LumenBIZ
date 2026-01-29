# LumenBiz

**Multi-Agent AI Business Services Platform**

> Your AI-powered business consulting team - Legal, Tax, Finance, and more.

![LumenBiz](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11+-green)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688)

---

## 🌟 Overview

LumenBiz is an AI-powered platform that simulates an entire business consulting firm. Instead of chatting with a single AI, you interact with a **coordinated team of 8 specialist agents**, each with deep domain expertise.

### The Team

| Agent | Expertise | Icon |
|-------|-----------|------|
| **Legal Advisor** | Company registration, licenses, contracts | ⚖️ |
| **Tax Agent** | GST, income tax, compliance, optimization | 📊 |
| **Finance Agent** | Budgeting, funding, projections | 💰 |
| **Business Planning** | Strategy, business model, market analysis | 📈 |
| **Marketing** | Go-to-market, customer acquisition | 📣 |
| **HR & Hiring** | Team building, policies, labor law | 👥 |
| **Tech & Ops** | Tools, automation, infrastructure | ⚙️ |
| **Compliance & Risk** | Regulations, data protection, insurance | 🛡️ |

---

## ✨ Features

### 🤖 Multi-Agent Orchestration
- **Intent extraction** from natural language queries
- **Goal-based routing** (start/grow/optimize/exit)
- **Parallel execution** with dependency handling
- **Weighted confidence scoring** for recommendations

### 📡 Real-Time Streaming (SSE)
- Live progress updates as agents work
- Per-agent status indicators
- Typing animations for natural feel

### 💬 Persistent Conversations
- Resume sessions anytime
- Conversation history sidebar
- Context summarization for long chats

### 📄 Document Generation
- **NDA** - Non-disclosure agreements
- **Service Agreements** - Client contracts
- **Business Plans** - Comprehensive startup plans
- **MOU** - Partnership agreements
- **Roadmap Export** - PDF/Markdown export

### 🌍 Multi-Country Support
| Country | Entity Types | Key Features |
|---------|-------------|--------------|
| 🇮🇳 India | Pvt Ltd, LLP, OPC | GST, MCA compliance |
| 🇦🇪 UAE | Free Zone, Mainland | VAT, visa quota |
| 🇺🇸 USA | C-Corp, LLC, S-Corp | Delaware, state taxes |

### 📊 Analytics Dashboard
- Real-time token usage tracking
- Cost estimation per agent call
- Budget thresholds with alerts
- Daily/weekly/monthly reports

### 🎯 Dynamic Task Prioritization
- Confidence-based reprioritization
- Time-sensitive task detection
- Dependency graph visualization
- Budget-aware task skipping

### 🔐 Enterprise Authentication
- JWT with DB-backed sessions
- Token versioning for forced invalidation
- Session revocation support
- AI usage tracking per user

### 🔮 GraphQL API
- **Type-safe schema** with Strawberry
- **8 Queries** - agents, conversations, templates, analytics
- **5 Mutations** - consult, messages, documents, budget
- **Subscriptions** - Real-time progress updates
- **REST + GraphQL** - Choose your preferred API style

### 🛡️ Production Infrastructure
- **Redis** - Caching & rate limiting
- **Celery** - Background task queue
- **Rate Limiting** - Sliding window algorithm
- **Monitoring** - Prometheus metrics, health checks

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 16
- Redis (optional, falls back to in-memory)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment
cp .env.example .env
# Edit .env with your API keys

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment
cp .env.local.example .env.local

# Start dev server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                       Frontend (Next.js 15)                          │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ Chat │ Streaming │ Analytics │ Documents │ Auth │ History       │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        Backend (FastAPI)                             │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │   Auth  │  Orchestration  │  Documents  │  Analytics  │  SSE  │   │
│  └──────────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                   8 Specialist Agents                         │   │
│  │  Legal │ Tax │ Finance │ Biz │ Marketing │ HR │ Tech │ Risk   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │          LLM Router (OpenAI / Anthropic / Gemini)            │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
┌───────────────┐           ┌───────────────┐           ┌───────────────┐
│  PostgreSQL   │           │    Redis      │           │   SearXNG     │
│  (Sessions,   │           │  (Cache,      │           │  (Web Search) │
│   Analytics)  │           │   Rate Limit) │           │               │
└───────────────┘           └───────────────┘           └───────────────┘
```

---

## 📂 Project Structure

```
LumenBiz/
├── backend/
│   ├── app/
│   │   ├── agents/              # AI Agents
│   │   │   └── specialists/     # 8 Domain Experts
│   │   ├── api/v1/              # REST Endpoints
│   │   │   ├── auth.py          # Authentication
│   │   │   ├── orchestration.py # Main consult
│   │   │   ├── streaming.py     # SSE endpoint
│   │   │   ├── documents.py     # Doc generation
│   │   │   ├── analytics.py     # Usage stats
│   │   │   └── prioritization.py
│   │   ├── core/                # Infrastructure
│   │   │   ├── redis.py         # Caching
│   │   │   ├── tasks.py         # Background jobs
│   │   │   ├── rate_limit.py    # Rate limiting
│   │   │   └── monitoring.py    # Prometheus
│   │   ├── documents/           # Doc templates
│   │   ├── knowledge/           # Multi-country
│   │   │   └── modules/         # IN, AE, US
│   │   ├── llm/                 # Multi-Provider
│   │   ├── models/              # SQLAlchemy
│   │   ├── orchestration/       # Prioritizer
│   │   └── services/            # Business Logic
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── app/                 # App Router
│   │   ├── components/
│   │   │   ├── auth/            # Login/Register
│   │   │   ├── chat/            # Chat + Streaming
│   │   │   ├── analytics/       # Dashboard
│   │   │   ├── documents/       # Doc Generator
│   │   │   └── prioritization/  # Dependency Graph
│   │   ├── contexts/            # AuthContext
│   │   ├── lib/                 # API Client
│   │   └── types/               # Generated Types
│   └── public/
│
└── docs/
    └── DEPLOYMENT.md            # Deployment Guide
```

---

## 🔑 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Get tokens |
| POST | `/api/v1/auth/logout` | End session |
| POST | `/api/v1/auth/refresh` | Refresh tokens |
| GET | `/api/v1/auth/me` | Current user |

### Orchestration
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/orchestrate/consult` | Get business advice |
| POST | `/api/v1/orchestrate/stream` | SSE streaming |

### Documents
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/documents/templates` | List templates |
| POST | `/api/v1/documents/generate` | Generate document |
| POST | `/api/v1/documents/export` | Export format |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/usage` | Usage stats |
| GET | `/api/v1/analytics/budget` | Budget status |
| GET | `/api/v1/analytics/realtime` | Live metrics |

### Monitoring
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |

---

## 📊 Example Usage

```bash
# Get business advice
curl -X POST http://localhost:8000/api/v1/orchestrate/consult \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "query": "I want to start a cloud kitchen in Bangalore with ₹10 lakh budget",
    "business_type": "Cloud Kitchen",
    "industry": "Food & Beverage",
    "city": "Bangalore",
    "state": "Karnataka",
    "budget": 1000000
  }'
```

---

## 🛣️ Roadmap

### ✅ Phase 1: Core Platform (Complete)
- [x] Multi-agent orchestration
- [x] LLM router (OpenAI, Anthropic, Gemini)
- [x] India knowledge base
- [x] Web search integration

### ✅ Phase 2: Production Enhancements (Complete)
- [x] SSE streaming
- [x] Persistent conversations
- [x] Document generation
- [x] Multi-country support (UAE, USA)
- [x] Analytics dashboard
- [x] Dynamic task prioritization
- [x] Authentication system
- [x] Infrastructure (Redis, Celery, Rate Limiting, Monitoring)

### 🔜 Phase 3: Enterprise & Integrations
- [ ] WhatsApp Business integration
- [ ] Calendar sync for compliance deadlines
- [ ] Team collaboration features
- [ ] Custom agent training
- [ ] Webhook notifications
- [ ] Enterprise SSO (SAML/OIDC)

---

## 📝 License

Proprietary - All rights reserved

---

## 👨‍💻 Author

Built with ❤️ by Gopal
