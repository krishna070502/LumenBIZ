/**
 * LumenBiz API Client
 * 
 * Handles all communication with the backend API.
 */

import type {
    ConsultRequest,
    OrchestratedResponse,
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    User,
} from '@/types/api';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Custom error for API responses
 */
export class APIError extends Error {
    constructor(
        message: string,
        public status: number,
        public data?: unknown
    ) {
        super(message);
        this.name = 'APIError';
    }
}

/**
 * Base fetch wrapper with error handling
 */
async function apiFetch<T>(
    endpoint: string,
    options: RequestInit = {}
): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;

    const headers: HeadersInit = {
        'Content-Type': 'application/json',
        ...options.headers,
    };

    // Add auth token if available
    if (typeof window !== 'undefined') {
        const token = localStorage.getItem('access_token');
        if (token) {
            Object.assign(headers, { Authorization: `Bearer ${token}` });
        }
    }

    const response = await fetch(url, {
        ...options,
        headers,
    });

    if (!response.ok) {
        let errorData: unknown;
        try {
            errorData = await response.json();
        } catch {
            errorData = await response.text();
        }
        throw new APIError(
            `API Error: ${response.statusText}`,
            response.status,
            errorData
        );
    }

    return response.json();
}

// =====================================================
// Orchestration API
// =====================================================

/**
 * Main consultation endpoint
 */
export async function consultAdvisors(
    request: ConsultRequest
): Promise<OrchestratedResponse> {
    return apiFetch<OrchestratedResponse>('/api/v1/orchestrate/consult', {
        method: 'POST',
        body: JSON.stringify(request),
    });
}

/**
 * Health check
 */
export async function getOrchestrationHealth(): Promise<{
    status: string;
    available_agents: string[];
    llm_providers: string[];
}> {
    return apiFetch('/api/v1/orchestrate/health');
}

// =====================================================
// Auth API
// =====================================================

/**
 * Register a new user
 */
export async function register(request: RegisterRequest): Promise<User> {
    return apiFetch<User>('/api/v1/auth/register', {
        method: 'POST',
        body: JSON.stringify(request),
    });
}

/**
 * Login user
 */
export async function login(request: LoginRequest): Promise<LoginResponse> {
    const response = await apiFetch<LoginResponse>('/api/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify(request),
    });

    // Store tokens
    if (typeof window !== 'undefined') {
        localStorage.setItem('access_token', response.access_token);
        localStorage.setItem('refresh_token', response.refresh_token);
        localStorage.setItem('session_id', response.session_id);
    }

    return response;
}

/**
 * Logout user
 */
export async function logout(): Promise<void> {
    const sessionId = localStorage.getItem('session_id');

    if (sessionId) {
        try {
            await apiFetch('/api/v1/auth/logout', {
                method: 'POST',
                body: JSON.stringify({ session_id: sessionId }),
            });
        } catch {
            // Continue with local cleanup even if API fails
        }
    }

    // Clear local storage
    if (typeof window !== 'undefined') {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('session_id');
    }
}

/**
 * Refresh access token
 */
export async function refreshToken(): Promise<{ access_token: string; refresh_token: string }> {
    const refreshTokenValue = localStorage.getItem('refresh_token');

    if (!refreshTokenValue) {
        throw new APIError('No refresh token available', 401);
    }

    const response = await apiFetch<{ access_token: string; refresh_token: string }>(
        '/api/v1/auth/refresh',
        {
            method: 'POST',
            body: JSON.stringify({ refresh_token: refreshTokenValue }),
        }
    );

    // Update stored tokens
    if (typeof window !== 'undefined') {
        localStorage.setItem('access_token', response.access_token);
        localStorage.setItem('refresh_token', response.refresh_token);
    }

    return response;
}

/**
 * Get current user
 */
export async function getCurrentUser(): Promise<User> {
    return apiFetch<User>('/api/v1/auth/me');
}

// =====================================================
// Conversations API
// =====================================================

export interface ConversationSummary {
    id: string;
    title: string | null;
    summary: string | null;
    created_at: string;
    updated_at: string;
    message_count: number;
    last_intent_goal: string | null;
}

export interface ConversationDetail {
    id: string;
    title: string | null;
    summary: string | null;
    last_intent: Record<string, unknown> | null;
    last_roadmap: unknown[] | null;
    context_summary: string | null;
    messages: Array<{
        id: string;
        role: string;
        content: string;
        agent_id: string | null;
        created_at: string;
    }>;
    created_at: string;
    updated_at: string;
}

export interface ConversationContext {
    conversation_id: string;
    title: string | null;
    last_intent: Record<string, unknown> | null;
    last_roadmap: unknown[] | null;
    context_summary: string | null;
    recent_messages: Array<{ role: string; content: string }>;
    total_exchanges: number;
}

/**
 * List all conversations for user
 */
export async function listConversations(
    userId: string,
    limit = 20,
    offset = 0
): Promise<ConversationSummary[]> {
    return apiFetch<ConversationSummary[]>(
        `/api/v1/conversations?user_id=${userId}&limit=${limit}&offset=${offset}`
    );
}

/**
 * Create a new conversation
 */
export async function createConversation(
    userId: string,
    title?: string,
    businessProfileId?: string
): Promise<ConversationSummary> {
    return apiFetch<ConversationSummary>(
        `/api/v1/conversations?user_id=${userId}`,
        {
            method: 'POST',
            body: JSON.stringify({
                title,
                business_profile_id: businessProfileId,
            }),
        }
    );
}

/**
 * Get conversation with all messages
 */
export async function getConversation(
    conversationId: string,
    userId: string
): Promise<ConversationDetail> {
    return apiFetch<ConversationDetail>(
        `/api/v1/conversations/${conversationId}?user_id=${userId}`
    );
}

/**
 * Get context for continuing a conversation
 */
export async function getConversationContext(
    conversationId: string,
    userId: string
): Promise<ConversationContext> {
    return apiFetch<ConversationContext>(
        `/api/v1/conversations/${conversationId}/context?user_id=${userId}`
    );
}

/**
 * Delete a conversation
 */
export async function deleteConversation(
    conversationId: string,
    userId: string
): Promise<void> {
    await apiFetch(`/api/v1/conversations/${conversationId}?user_id=${userId}`, {
        method: 'DELETE',
    });
}

/**
 * Update conversation title
 */
export async function updateConversationTitle(
    conversationId: string,
    userId: string,
    title: string
): Promise<{ status: string; title: string }> {
    return apiFetch<{ status: string; title: string }>(
        `/api/v1/conversations/${conversationId}/title?user_id=${userId}&title=${encodeURIComponent(title)}`,
        { method: 'PATCH' }
    );
}

