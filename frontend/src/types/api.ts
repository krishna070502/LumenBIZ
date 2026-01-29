/**
 * LumenBiz API Types
 * 
 * TypeScript types matching the backend Pydantic schemas.
 */

// =====================================================
// Enums
// =====================================================

export type AgentId =
    | 'tax_agent'
    | 'legal_advisor'
    | 'business_planning'
    | 'finance_funding'
    | 'marketing'
    | 'hr_hiring'
    | 'tech_ops'
    | 'compliance_risk';

export type BusinessGoal = 'start' | 'grow' | 'optimize' | 'exit';

export type TaskPriority = 'critical' | 'high' | 'medium' | 'low';

export type TaskStatus = 'pending' | 'in_progress' | 'success' | 'partial' | 'error' | 'skipped';

// =====================================================
// Business Profile
// =====================================================

export interface BusinessProfileContext {
    country: string;
    state?: string;
    city?: string;
    business_idea?: string;
    business_type: string;
    industry: string;
    founders: number;
    employees: number;
    budget?: number;
    funding_stage?: string;
    primary_goal: BusinessGoal;
    timeline?: string;
    existing_registrations: string[];
    challenges: string[];
}

// =====================================================
// Agent Response
// =====================================================

export interface AgentResponse {
    agent_id: AgentId;
    agent_name: string;
    task_id: string;
    status: TaskStatus;
    data: Record<string, unknown>;
    confidence: number;
    warnings?: string[];
    next_steps?: string[];
    disclaimers?: string[];
    citations?: string[];
    tokens_used: number;
    cost_estimate: number;
}

// =====================================================
// Roadmap
// =====================================================

export interface RoadmapStep {
    order: number;
    category: string;
    title: string;
    description?: string;
    responsible_agent: AgentId;
    priority: TaskPriority;
    estimated_time?: string;
    estimated_cost?: string;
    dependencies?: string[];
}

// =====================================================
// Orchestrated Response
// =====================================================

export interface OrchestratedResponse {
    session_id: string;
    summary: string;
    roadmap: RoadmapStep[];
    agent_responses: AgentResponse[];
    next_actions: string[];
    disclaimers: string[];
    follow_up_questions?: string[];
    overall_confidence: number;
    low_confidence_areas?: string[];
    total_tokens_used: number;
    total_cost_estimate: number;
}

// =====================================================
// Consult Request
// =====================================================

export interface ConsultRequest {
    query: string;
    business_idea?: string;
    business_type?: string;
    industry?: string;
    country?: string;
    state?: string;
    city?: string;
    budget?: number;
    founders?: number;
    employees?: number;
    goal?: BusinessGoal;
    existing_registrations?: string[];
    challenges?: string[];
}

// =====================================================
// Auth Types
// =====================================================

export interface User {
    id: string;
    email: string;
    full_name?: string;
    is_active: boolean;
    is_verified: boolean;
    created_at: string;
}

export interface LoginRequest {
    email: string;
    password: string;
}

export interface LoginResponse {
    access_token: string;
    refresh_token: string;
    session_id: string;
    user: User;
}

export interface RegisterRequest {
    email: string;
    password: string;
    full_name?: string;
}

// =====================================================
// Agent Metadata (for UI)
// =====================================================

export interface AgentMeta {
    id: AgentId;
    name: string;
    icon: string;
    description: string;
    color: string;
}

export const AGENT_METADATA: Record<AgentId, AgentMeta> = {
    legal_advisor: {
        id: 'legal_advisor',
        name: 'Legal Advisor',
        icon: '⚖️',
        description: 'Business registration, licenses, and legal compliance',
        color: '#8b5cf6',
    },
    tax_agent: {
        id: 'tax_agent',
        name: 'Tax Agent',
        icon: '📊',
        description: 'GST, income tax, and tax optimization',
        color: '#f59e0b',
    },
    finance_funding: {
        id: 'finance_funding',
        name: 'Finance Agent',
        icon: '💰',
        description: 'Budgeting, funding, and financial projections',
        color: '#10b981',
    },
    business_planning: {
        id: 'business_planning',
        name: 'Business Planning',
        icon: '📈',
        description: 'Business model, strategy, and market analysis',
        color: '#0ea5e9',
    },
    marketing: {
        id: 'marketing',
        name: 'Marketing',
        icon: '📣',
        description: 'Go-to-market strategy and customer acquisition',
        color: '#ec4899',
    },
    hr_hiring: {
        id: 'hr_hiring',
        name: 'HR & Hiring',
        icon: '👥',
        description: 'Team building and HR policies',
        color: '#6366f1',
    },
    tech_ops: {
        id: 'tech_ops',
        name: 'Tech & Ops',
        icon: '⚙️',
        description: 'Technology stack and operations',
        color: '#14b8a6',
    },
    compliance_risk: {
        id: 'compliance_risk',
        name: 'Compliance & Risk',
        icon: '🛡️',
        description: 'Regulatory compliance and risk management',
        color: '#f43f5e',
    },
};
