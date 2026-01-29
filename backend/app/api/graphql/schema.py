"""
GraphQL API for LumenBiz.

Provides GraphQL endpoint alongside REST API using Strawberry.

Features:
- Type-safe schema
- Queries for all resources
- Mutations for write operations
- Subscriptions for real-time updates
"""

import strawberry
from strawberry.fastapi import GraphQLRouter
from typing import List, Optional, AsyncGenerator
from datetime import datetime
import uuid


# =====================================================
# GraphQL Types
# =====================================================

@strawberry.type
class User:
    """User account."""
    id: str
    email: str
    full_name: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: datetime


@strawberry.type
class Agent:
    """Specialist AI agent."""
    name: str
    expertise: str
    icon: str
    description: str


@strawberry.type
class RoadmapStep:
    """Individual step in a roadmap."""
    id: str
    title: str
    description: str
    category: str
    priority: str
    estimated_time: str
    agent_source: Optional[str]
    confidence: float


@strawberry.type
class ConsultationResult:
    """Result of an orchestration consultation."""
    session_id: str
    query: str
    intent: str
    goals: List[str]
    agents_consulted: List[str]
    roadmap: List[RoadmapStep]
    total_confidence: float
    created_at: datetime


@strawberry.type
class Conversation:
    """Chat conversation."""
    id: str
    title: str
    message_count: int
    last_message_preview: Optional[str]
    created_at: datetime
    updated_at: datetime


@strawberry.type
class Message:
    """Individual message in a conversation."""
    id: str
    role: str
    content: str
    agent_source: Optional[str]
    confidence: Optional[float]
    created_at: datetime


@strawberry.type
class ConversationWithMessages:
    """Conversation with all messages."""
    conversation: Conversation
    messages: List[Message]


@strawberry.type
class DocumentTemplate:
    """Document template for generation."""
    id: str
    name: str
    description: str
    category: str
    fields: List[str]


@strawberry.type
class GeneratedDocument:
    """Generated document result."""
    id: str
    template_type: str
    content: str
    format: str
    created_at: datetime


@strawberry.type
class UsageSummary:
    """Usage analytics summary."""
    total_calls: int
    total_tokens: int
    total_cost: float
    period: str
    by_agent: List["AgentUsage"]
    by_provider: List["ProviderUsage"]


@strawberry.type
class AgentUsage:
    """Usage by agent."""
    agent: str
    calls: int
    tokens: int
    cost: float


@strawberry.type
class ProviderUsage:
    """Usage by LLM provider."""
    provider: str
    calls: int
    tokens: int
    cost: float


@strawberry.type
class BudgetStatus:
    """Budget configuration and status."""
    daily_limit: float
    monthly_limit: float
    daily_used: float
    monthly_used: float
    daily_remaining: float
    monthly_remaining: float
    alert_threshold: int


@strawberry.type
class Task:
    """Prioritized task."""
    id: str
    title: str
    description: str
    priority: str
    status: str
    confidence: float
    is_time_sensitive: bool
    dependencies: List[str]


@strawberry.type
class PrioritizedTasks:
    """Prioritization result."""
    tasks: List[Task]
    summary: "PrioritizationSummary"


@strawberry.type
class PrioritizationSummary:
    """Summary of prioritization."""
    total_tasks: int
    critical: int
    high: int
    medium: int
    low: int
    time_sensitive: int


@strawberry.type
class CountryModule:
    """Country knowledge module."""
    code: str
    name: str
    entity_types: List[str]
    tax_types: List[str]


# =====================================================
# Input Types
# =====================================================

@strawberry.input
class ConsultInput:
    """Input for consultation."""
    query: str
    business_type: Optional[str] = None
    industry: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = "IN"
    budget: Optional[float] = None


@strawberry.input
class MessageInput:
    """Input for sending a message."""
    conversation_id: Optional[str] = None
    content: str


@strawberry.input
class GenerateDocumentInput:
    """Input for document generation."""
    template_type: str
    context: strawberry.scalars.JSON
    auto_fill: bool = True
    output_format: str = "markdown"


@strawberry.input
class BudgetInput:
    """Input for budget configuration."""
    daily_limit: float
    monthly_limit: float
    alert_threshold: int = 80


# =====================================================
# Queries
# =====================================================

@strawberry.type
class Query:
    @strawberry.field
    def agents(self) -> List[Agent]:
        """Get all available specialist agents."""
        return [
            Agent(
                name="Legal Advisor",
                expertise="Company registration, contracts, licenses, IP",
                icon="⚖️",
                description="Expert in business law and legal compliance",
            ),
            Agent(
                name="Tax Agent",
                expertise="GST, income tax, TDS, tax planning",
                icon="📊",
                description="Tax compliance and optimization specialist",
            ),
            Agent(
                name="Finance Agent",
                expertise="Budgeting, funding, projections",
                icon="💰",
                description="Financial planning and analysis expert",
            ),
            Agent(
                name="Business Planning",
                expertise="Strategy, market analysis, business models",
                icon="📈",
                description="Strategic business planning advisor",
            ),
            Agent(
                name="Marketing Agent",
                expertise="Go-to-market, customer acquisition",
                icon="📣",
                description="Marketing and growth specialist",
            ),
            Agent(
                name="HR Agent",
                expertise="Hiring, policies, labor law",
                icon="👥",
                description="Human resources and team building expert",
            ),
            Agent(
                name="Tech & Ops",
                expertise="Tools, automation, infrastructure",
                icon="⚙️",
                description="Technology and operations advisor",
            ),
            Agent(
                name="Compliance & Risk",
                expertise="Regulations, data protection, insurance",
                icon="🛡️",
                description="Compliance and risk management specialist",
            ),
        ]
    
    @strawberry.field
    def me(self) -> Optional[User]:
        """Get current authenticated user."""
        # In real implementation, get from auth context
        return None
    
    @strawberry.field
    def conversations(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> List[Conversation]:
        """Get user's conversations."""
        # In real implementation, query database
        return []
    
    @strawberry.field
    def conversation(self, id: str) -> Optional[ConversationWithMessages]:
        """Get a specific conversation with messages."""
        return None
    
    @strawberry.field
    def document_templates(self) -> List[DocumentTemplate]:
        """Get available document templates."""
        return [
            DocumentTemplate(
                id="nda",
                name="Non-Disclosure Agreement",
                description="Standard NDA for confidential discussions",
                category="legal",
                fields=["party_name", "effective_date", "confidential_info"],
            ),
            DocumentTemplate(
                id="service_agreement",
                name="Service Agreement",
                description="Client service contract",
                category="legal",
                fields=["client_name", "services", "payment_terms"],
            ),
            DocumentTemplate(
                id="business_plan",
                name="Business Plan",
                description="Comprehensive business plan",
                category="planning",
                fields=["company_name", "mission", "market_analysis"],
            ),
            DocumentTemplate(
                id="mou",
                name="Memorandum of Understanding",
                description="Partnership MOU",
                category="legal",
                fields=["party_a", "party_b", "purpose"],
            ),
        ]
    
    @strawberry.field
    def usage(self, period: str = "daily") -> UsageSummary:
        """Get usage analytics."""
        return UsageSummary(
            total_calls=0,
            total_tokens=0,
            total_cost=0.0,
            period=period,
            by_agent=[],
            by_provider=[],
        )
    
    @strawberry.field
    def budget(self) -> BudgetStatus:
        """Get budget status."""
        return BudgetStatus(
            daily_limit=10.0,
            monthly_limit=100.0,
            daily_used=0.0,
            monthly_used=0.0,
            daily_remaining=10.0,
            monthly_remaining=100.0,
            alert_threshold=80,
        )
    
    @strawberry.field
    def countries(self) -> List[CountryModule]:
        """Get available country knowledge modules."""
        return [
            CountryModule(
                code="IN",
                name="India",
                entity_types=["Private Limited", "LLP", "OPC", "Partnership"],
                tax_types=["GST", "Income Tax", "TDS"],
            ),
            CountryModule(
                code="AE",
                name="UAE",
                entity_types=["Free Zone LLC", "Mainland LLC", "Branch"],
                tax_types=["VAT", "Corporate Tax"],
            ),
            CountryModule(
                code="US",
                name="USA",
                entity_types=["C-Corporation", "LLC", "S-Corporation"],
                tax_types=["Federal Tax", "State Tax"],
            ),
        ]


# =====================================================
# Mutations
# =====================================================

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def consult(self, input: ConsultInput) -> ConsultationResult:
        """Run a business consultation."""
        # In real implementation, call orchestrator
        return ConsultationResult(
            session_id=str(uuid.uuid4()),
            query=input.query,
            intent="start_business",
            goals=["Register company", "Tax compliance", "Get funding"],
            agents_consulted=["Legal Advisor", "Tax Agent", "Finance Agent"],
            roadmap=[
                RoadmapStep(
                    id="1",
                    title="Register Business Entity",
                    description="Complete company incorporation",
                    category="legal",
                    priority="high",
                    estimated_time="2-3 weeks",
                    agent_source="Legal Advisor",
                    confidence=0.9,
                ),
            ],
            total_confidence=0.85,
            created_at=datetime.utcnow(),
        )
    
    @strawberry.mutation
    async def send_message(self, input: MessageInput) -> Message:
        """Send a message in a conversation."""
        return Message(
            id=str(uuid.uuid4()),
            role="user",
            content=input.content,
            agent_source=None,
            confidence=None,
            created_at=datetime.utcnow(),
        )
    
    @strawberry.mutation
    async def generate_document(
        self,
        input: GenerateDocumentInput,
    ) -> GeneratedDocument:
        """Generate a business document."""
        return GeneratedDocument(
            id=str(uuid.uuid4()),
            template_type=input.template_type,
            content="# Generated Document\n\nContent here...",
            format=input.output_format,
            created_at=datetime.utcnow(),
        )
    
    @strawberry.mutation
    async def set_budget(self, input: BudgetInput) -> BudgetStatus:
        """Configure budget limits."""
        return BudgetStatus(
            daily_limit=input.daily_limit,
            monthly_limit=input.monthly_limit,
            daily_used=0.0,
            monthly_used=0.0,
            daily_remaining=input.daily_limit,
            monthly_remaining=input.monthly_limit,
            alert_threshold=input.alert_threshold,
        )
    
    @strawberry.mutation
    async def delete_conversation(self, id: str) -> bool:
        """Delete a conversation."""
        # In real implementation, delete from database
        return True


# =====================================================
# Subscriptions (Real-time)
# =====================================================

@strawberry.type
class ConsultationProgressEvent:
    """Progress event during consultation."""
    type: str
    message: str
    agent: Optional[str] = None
    progress: Optional[float] = None


@strawberry.type
class Subscription:
    @strawberry.subscription
    async def consultation_progress(
        self,
        session_id: str,
    ) -> AsyncGenerator[ConsultationProgressEvent, None]:
        """Subscribe to consultation progress updates."""
        import asyncio
        
        yield ConsultationProgressEvent(
            type="started",
            message="Consultation started",
            agent=None,
            progress=0.0,
        )
        await asyncio.sleep(1)
        yield ConsultationProgressEvent(
            type="agent_started",
            message="Agent processing",
            agent="Legal Advisor",
            progress=0.25,
        )
        await asyncio.sleep(2)
        yield ConsultationProgressEvent(
            type="agent_complete",
            message="Agent finished",
            agent="Legal Advisor",
            progress=0.75,
        )
        yield ConsultationProgressEvent(
            type="complete",
            message="Consultation complete",
            agent=None,
            progress=1.0,
        )


# =====================================================
# Schema and Router
# =====================================================

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    subscription=Subscription,
)

graphql_router = GraphQLRouter(
    schema,
    path="/graphql",
)
