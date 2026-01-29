'use client';

import React, { useState, useRef, useEffect } from 'react';
import { consultAdvisors } from '@/lib/api';
import type { ConsultRequest, OrchestratedResponse, AgentId, AGENT_METADATA } from '@/types/api';
import '@/styles/chat.css';

// =====================================================
// Agent Metadata
// =====================================================

const AGENT_META: Record<AgentId, { name: string; icon: string; color: string }> = {
    legal_advisor: { name: 'Legal Advisor', icon: '⚖️', color: '#8b5cf6' },
    tax_agent: { name: 'Tax Agent', icon: '📊', color: '#f59e0b' },
    finance_funding: { name: 'Finance', icon: '💰', color: '#10b981' },
    business_planning: { name: 'Business Planning', icon: '📈', color: '#0ea5e9' },
    marketing: { name: 'Marketing', icon: '📣', color: '#ec4899' },
    hr_hiring: { name: 'HR & Hiring', icon: '👥', color: '#6366f1' },
    tech_ops: { name: 'Tech & Ops', icon: '⚙️', color: '#14b8a6' },
    compliance_risk: { name: 'Compliance', icon: '🛡️', color: '#f43f5e' },
};

// =====================================================
// Message Types
// =====================================================

interface Message {
    id: string;
    role: 'user' | 'assistant';
    content: string;
    timestamp: Date;
    response?: OrchestratedResponse;
}

// =====================================================
// Quick Prompts
// =====================================================

const QUICK_PROMPTS = [
    {
        title: '🏢 Start a Company',
        description: 'Register a Private Limited company in India',
        query: 'I want to start a Private Limited company in Bangalore with 2 founders',
    },
    {
        title: '🍽️ Cloud Kitchen',
        description: 'Launch a food business with ₹10 lakh budget',
        query: 'I want to start a cloud kitchen in Mumbai with ₹10 lakh budget',
    },
    {
        title: '💻 Tech Startup',
        description: 'Build a SaaS product and raise funding',
        query: 'I want to start a SaaS startup and raise seed funding',
    },
    {
        title: '📱 D2C E-commerce',
        description: 'Sell products online directly to consumers',
        query: 'I want to start a D2C e-commerce brand selling organic products',
    },
];

// =====================================================
// Chat Interface Component
// =====================================================

export default function ChatInterface() {
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [activeAgents, setActiveAgents] = useState<AgentId[]>([]);
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const textareaRef = useRef<HTMLTextAreaElement>(null);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    // Auto-resize textarea
    useEffect(() => {
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
            textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
        }
    }, [input]);

    const handleSubmit = async (query?: string) => {
        const messageText = query || input.trim();
        if (!messageText || isLoading) return;

        // Add user message
        const userMessage: Message = {
            id: Date.now().toString(),
            role: 'user',
            content: messageText,
            timestamp: new Date(),
        };

        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        // Simulate active agents
        const allAgents: AgentId[] = ['legal_advisor', 'tax_agent', 'finance_funding', 'business_planning'];
        setActiveAgents(allAgents);

        try {
            const request: ConsultRequest = {
                query: messageText,
                country: 'India',
                founders: 1,
                goal: 'start',
            };

            const response = await consultAdvisors(request);

            // Add assistant message
            const assistantMessage: Message = {
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: response.summary,
                timestamp: new Date(),
                response,
            };

            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            // Handle error
            const errorMessage: Message = {
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: 'I apologize, but I encountered an error processing your request. Please try again.',
                timestamp: new Date(),
            };
            setMessages(prev => [...prev, errorMessage]);
            console.error('Consultation error:', error);
        } finally {
            setIsLoading(false);
            setActiveAgents([]);
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    };

    return (
        <div className="chat-layout">
            {/* Sidebar */}
            <aside className="chat-sidebar">
                <div className="sidebar-header">
                    <div className="sidebar-logo">🌟</div>
                    <span className="sidebar-title">LumenBiz</span>
                </div>

                <div className="sidebar-content">
                    <div className="sidebar-section">
                        <div className="sidebar-section-title">AI Advisors</div>
                        <div className="agent-list">
                            {Object.entries(AGENT_META).map(([id, meta]) => (
                                <div
                                    key={id}
                                    className={`agent-card ${activeAgents.includes(id as AgentId) ? 'active' : ''}`}
                                >
                                    <div
                                        className="agent-icon"
                                        style={{ background: `linear-gradient(135deg, ${meta.color} 0%, ${meta.color}dd 100%)` }}
                                    >
                                        {meta.icon}
                                    </div>
                                    <div className="agent-info">
                                        <div className="agent-name">{meta.name}</div>
                                        <div className="agent-status">
                                            {activeAgents.includes(id as AgentId) ? (
                                                <span style={{ color: 'var(--color-success)' }}>● Working...</span>
                                            ) : (
                                                <span>Available</span>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </aside>

            {/* Main Chat */}
            <main className="chat-main">
                <header className="chat-header">
                    <div>
                        <h1 className="chat-header-title">Business Advisor</h1>
                        <p className="chat-header-subtitle">Get expert guidance from AI specialists</p>
                    </div>
                </header>

                {/* Messages or Welcome */}
                {messages.length === 0 ? (
                    <div className="welcome-container">
                        <div className="welcome-icon">🚀</div>
                        <h2 className="welcome-title">Welcome to LumenBiz</h2>
                        <p className="welcome-subtitle">
                            I'm your AI business advisor. Ask me anything about starting,
                            growing, or optimizing your business in India.
                        </p>
                        <div className="quick-prompts">
                            {QUICK_PROMPTS.map((prompt, index) => (
                                <button
                                    key={index}
                                    className="quick-prompt"
                                    onClick={() => handleSubmit(prompt.query)}
                                >
                                    <div className="quick-prompt-title">{prompt.title}</div>
                                    <div className="quick-prompt-description">{prompt.description}</div>
                                </button>
                            ))}
                        </div>
                    </div>
                ) : (
                    <div className="chat-messages">
                        {messages.map((message) => (
                            <div key={message.id} className={`message message-${message.role}`}>
                                <div className={`message-avatar message-avatar-${message.role}`}>
                                    {message.role === 'user' ? '👤' : '🌟'}
                                </div>
                                <div className="message-content">
                                    <div className="message-text">{message.content}</div>

                                    {/* Orchestrated Response */}
                                    {message.response && (
                                        <div className="response-panel">
                                            {/* Roadmap */}
                                            {message.response.roadmap.length > 0 && (
                                                <>
                                                    <h3 style={{ marginBottom: 'var(--spacing-md)' }}>📋 Your Action Plan</h3>
                                                    <div className="roadmap">
                                                        {message.response.roadmap.slice(0, 8).map((step) => (
                                                            <div key={step.order} className="roadmap-step">
                                                                <div className="roadmap-number">{step.order}</div>
                                                                <div className="roadmap-content">
                                                                    <div className="roadmap-category">{step.category}</div>
                                                                    <div className="roadmap-title">{step.title}</div>
                                                                </div>
                                                            </div>
                                                        ))}
                                                    </div>
                                                </>
                                            )}

                                            {/* Agent Responses */}
                                            {message.response.agent_responses.length > 0 && (
                                                <>
                                                    <h3 style={{ marginTop: 'var(--spacing-xl)', marginBottom: 'var(--spacing-md)' }}>
                                                        🤖 Expert Insights
                                                    </h3>
                                                    <div className="agent-responses">
                                                        {message.response.agent_responses
                                                            .filter(r => r.status === 'success')
                                                            .map((response) => (
                                                                <div key={response.agent_id} className="agent-response-card">
                                                                    <div className="agent-response-header">
                                                                        <div
                                                                            className="agent-icon"
                                                                            style={{
                                                                                background: `linear-gradient(135deg, ${AGENT_META[response.agent_id]?.color || '#666'} 0%, ${AGENT_META[response.agent_id]?.color || '#666'}dd 100%)`
                                                                            }}
                                                                        >
                                                                            {AGENT_META[response.agent_id]?.icon || '🤖'}
                                                                        </div>
                                                                        <span className="agent-name">{response.agent_name}</span>
                                                                        <span className="agent-response-confidence">
                                                                            {Math.round(response.confidence * 100)}% confidence
                                                                        </span>
                                                                    </div>
                                                                    <div className="agent-response-content">
                                                                        {response.next_steps?.slice(0, 3).map((step, i) => (
                                                                            <div key={i} style={{ marginBottom: '0.5rem' }}>
                                                                                • {step}
                                                                            </div>
                                                                        ))}
                                                                    </div>
                                                                </div>
                                                            ))}
                                                    </div>
                                                </>
                                            )}

                                            {/* Confidence */}
                                            <div className="confidence-meter">
                                                <span className="confidence-label">Overall Confidence:</span>
                                                <span className="confidence-value">
                                                    {Math.round(message.response.overall_confidence * 100)}%
                                                </span>
                                                <div className="progress" style={{ flex: 1, marginLeft: '1rem' }}>
                                                    <div
                                                        className="progress-bar"
                                                        style={{ width: `${message.response.overall_confidence * 100}%` }}
                                                    />
                                                </div>
                                            </div>

                                            {/* Disclaimers */}
                                            {message.response.disclaimers.length > 0 && (
                                                <div style={{ marginTop: 'var(--spacing-lg)', fontSize: 'var(--text-xs)', color: 'var(--text-tertiary)' }}>
                                                    ⚠️ {message.response.disclaimers[0]}
                                                </div>
                                            )}
                                        </div>
                                    )}
                                </div>
                            </div>
                        ))}

                        {/* Loading indicator */}
                        {isLoading && (
                            <div className="message message-assistant">
                                <div className="message-avatar message-avatar-assistant">🌟</div>
                                <div className="message-content">
                                    <div className="agent-activity">
                                        {activeAgents.map(agentId => (
                                            <span key={agentId} className="agent-activity-badge working">
                                                {AGENT_META[agentId]?.icon} {AGENT_META[agentId]?.name}
                                            </span>
                                        ))}
                                    </div>
                                    <div className="typing-indicator">
                                        <span className="typing-dot" />
                                        <span className="typing-dot" />
                                        <span className="typing-dot" />
                                    </div>
                                </div>
                            </div>
                        )}

                        <div ref={messagesEndRef} />
                    </div>
                )}

                {/* Input */}
                <div className="chat-input-container">
                    <div className="chat-input-wrapper">
                        <textarea
                            ref={textareaRef}
                            className="chat-input"
                            placeholder="Describe your business idea or ask a question..."
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={handleKeyDown}
                            rows={1}
                            disabled={isLoading}
                        />
                        <button
                            className="chat-send-btn"
                            onClick={() => handleSubmit()}
                            disabled={!input.trim() || isLoading}
                        >
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
                            </svg>
                        </button>
                    </div>
                </div>
            </main>
        </div>
    );
}
