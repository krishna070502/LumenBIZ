'use client';

import React from 'react';
import { useOrchestrationStream, type RoadmapStepData } from '@/hooks/useSSE';
import type { AgentId } from '@/types/api';
import '@/styles/streaming.css';

// Agent metadata for display
const AGENT_INFO: Record<string, { name: string; icon: string; color: string }> = {
    legal_advisor: { name: 'Legal Advisor', icon: '⚖️', color: '#3b82f6' },
    tax_agent: { name: 'Tax Agent', icon: '📊', color: '#10b981' },
    finance_funding: { name: 'Finance Agent', icon: '💰', color: '#f59e0b' },
    business_planning: { name: 'Business Planning', icon: '📈', color: '#8b5cf6' },
    marketing: { name: 'Marketing', icon: '📣', color: '#ec4899' },
    hr_hiring: { name: 'HR & Hiring', icon: '👥', color: '#06b6d4' },
    tech_ops: { name: 'Tech & Ops', icon: '⚙️', color: '#6366f1' },
    compliance_risk: { name: 'Compliance', icon: '🛡️', color: '#84cc16' },
};

interface StreamingOrchestratorProps {
    onComplete?: () => void;
}

export default function StreamingOrchestrator({ onComplete }: StreamingOrchestratorProps) {
    const {
        isStreaming,
        activeAgent,
        completedAgents,
        intent,
        roadmap,
        summary,
        error,
        progress,
        startStream,
        stopStream,
        reset,
    } = useOrchestrationStream();

    const [query, setQuery] = React.useState('');
    const [showDetails, setShowDetails] = React.useState(true);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!query.trim() || isStreaming) return;

        startStream({
            query: query.trim(),
            country: 'India',
            goal: 'start',
        });
    };

    const handleQuickPrompt = (prompt: string) => {
        setQuery(prompt);
        startStream({
            query: prompt,
            country: 'India',
            goal: 'start',
        });
    };

    // Get all agents for display
    const allAgents = Object.keys(AGENT_INFO);

    return (
        <div className="stream-container" style={{ padding: 'var(--spacing-lg)' }}>
            {/* Input Form */}
            <form onSubmit={handleSubmit} style={{ marginBottom: 'var(--spacing-lg)' }}>
                <div style={{ display: 'flex', gap: 'var(--spacing-md)' }}>
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="Describe your business idea..."
                        disabled={isStreaming}
                        style={{
                            flex: 1,
                            padding: 'var(--spacing-md)',
                            background: 'var(--bg-secondary)',
                            border: '1px solid var(--border-primary)',
                            borderRadius: 'var(--radius-md)',
                            color: 'var(--text-primary)',
                            fontSize: '1rem',
                        }}
                    />
                    {isStreaming ? (
                        <button
                            type="button"
                            onClick={stopStream}
                            className="stream-stop"
                        >
                            ⏹ Stop
                        </button>
                    ) : (
                        <button
                            type="submit"
                            disabled={!query.trim()}
                            className="btn btn--primary"
                        >
                            🚀 Analyze
                        </button>
                    )}
                </div>
            </form>

            {/* Quick Prompts */}
            {!isStreaming && !summary && (
                <div style={{ display: 'flex', gap: 'var(--spacing-sm)', flexWrap: 'wrap', marginBottom: 'var(--spacing-lg)' }}>
                    {[
                        'I want to start a cloud kitchen in Bangalore with ₹10 lakh budget',
                        'How do I register a tech startup in Mumbai?',
                        'What licenses do I need for an e-commerce business?',
                    ].map((prompt) => (
                        <button
                            key={prompt}
                            onClick={() => handleQuickPrompt(prompt)}
                            style={{
                                padding: 'var(--spacing-sm) var(--spacing-md)',
                                background: 'var(--bg-secondary)',
                                border: '1px solid var(--border-primary)',
                                borderRadius: 'var(--radius-md)',
                                color: 'var(--text-secondary)',
                                fontSize: '0.875rem',
                                cursor: 'pointer',
                                transition: 'all 0.2s',
                            }}
                        >
                            {prompt}
                        </button>
                    ))}
                </div>
            )}

            {/* Progress Bar */}
            {(isStreaming || progress > 0) && (
                <div className="stream-progress">
                    <div
                        className="stream-progress__bar"
                        style={{ width: `${progress}%` }}
                    />
                </div>
            )}

            {/* Intent Display */}
            {intent && (
                <div style={{
                    padding: 'var(--spacing-md)',
                    background: 'var(--bg-secondary)',
                    borderRadius: 'var(--radius-md)',
                    marginTop: 'var(--spacing-md)',
                }}>
                    <div style={{ fontWeight: 600, marginBottom: 'var(--spacing-sm)', color: 'var(--color-primary-400)' }}>
                        🎯 Goal: {intent.goal.toUpperCase()}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                        {intent.objectives.join(' • ')}
                    </div>
                    {intent.budget && (
                        <div style={{ fontSize: '0.875rem', color: 'var(--text-tertiary)', marginTop: 'var(--spacing-xs)' }}>
                            Budget: ₹{intent.budget.toLocaleString()}
                        </div>
                    )}
                </div>
            )}

            {/* Toggle Details */}
            {isStreaming && (
                <button
                    onClick={() => setShowDetails(!showDetails)}
                    style={{
                        padding: 'var(--spacing-xs) var(--spacing-sm)',
                        background: 'transparent',
                        border: 'none',
                        color: 'var(--text-tertiary)',
                        cursor: 'pointer',
                        fontSize: '0.75rem',
                    }}
                >
                    {showDetails ? '▼ Hide Details' : '▶ Show Details'}
                </button>
            )}

            {/* Agent Activity */}
            {showDetails && (isStreaming || completedAgents.length > 0) && (
                <div className="agent-stream-list" style={{ marginTop: 'var(--spacing-md)' }}>
                    {allAgents.map((agentId) => {
                        const info = AGENT_INFO[agentId];
                        const isActive = activeAgent === agentId;
                        const isComplete = completedAgents.includes(agentId as AgentId);
                        const isPending = !isActive && !isComplete;

                        let className = 'agent-stream-item';
                        if (isActive) className += ' agent-stream-item--active';
                        else if (isComplete) className += ' agent-stream-item--complete';
                        else if (isPending && isStreaming) className += ' agent-stream-item--pending';
                        else if (isPending) return null; // Don't show pending agents after completion

                        return (
                            <div key={agentId} className={className}>
                                <div className={`agent-stream-icon ${isActive ? 'agent-stream-icon--active' : ''}`}>
                                    {isActive ? '⏳' : info.icon}
                                </div>
                                <div className="agent-stream-content">
                                    <div className="agent-stream-name">{info.name}</div>
                                    <div className="agent-stream-task">
                                        {isActive ? 'Working...' : isComplete ? 'Complete' : 'Waiting...'}
                                    </div>
                                </div>
                                {isComplete && (
                                    <div className="agent-stream-status">
                                        <div className="agent-stream-check agent-stream-check--success">✓</div>
                                    </div>
                                )}
                            </div>
                        );
                    })}
                </div>
            )}

            {/* Typing Indicator */}
            {isStreaming && activeAgent && (
                <div className="typing-indicator" style={{ marginTop: 'var(--spacing-md)' }}>
                    <div className="typing-indicator__dot" />
                    <div className="typing-indicator__dot" />
                    <div className="typing-indicator__dot" />
                    <span style={{ marginLeft: 'var(--spacing-sm)', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                        {AGENT_INFO[activeAgent]?.name || activeAgent} is analyzing...
                    </span>
                </div>
            )}

            {/* Roadmap */}
            {roadmap.length > 0 && (
                <div className="roadmap-stream" style={{ marginTop: 'var(--spacing-lg)' }}>
                    <h3 style={{ color: 'var(--text-primary)', marginBottom: 'var(--spacing-md)' }}>
                        📋 Your Action Plan
                    </h3>
                    {roadmap.map((step: RoadmapStepData) => (
                        <div key={step.order} className="roadmap-stream__step">
                            <div className="roadmap-stream__number">{step.order}</div>
                            <div className="roadmap-stream__content">
                                <div className="roadmap-stream__title">{step.title}</div>
                                <div className="roadmap-stream__desc">{step.description}</div>
                                <div className="roadmap-stream__meta">
                                    <span>📁 {step.category}</span>
                                    {step.estimated_time && <span>⏱ {step.estimated_time}</span>}
                                    <span>📌 {step.priority}</span>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* Summary */}
            {summary && (
                <div className="summary-stream" style={{ marginTop: 'var(--spacing-lg)' }}>
                    <div className="summary-stream__text">{summary}</div>
                </div>
            )}

            {/* Error */}
            {error && (
                <div style={{
                    padding: 'var(--spacing-md)',
                    background: 'rgba(239, 68, 68, 0.1)',
                    border: '1px solid var(--color-error-500)',
                    borderRadius: 'var(--radius-md)',
                    color: 'var(--color-error-400)',
                    marginTop: 'var(--spacing-md)',
                }}>
                    ⚠️ {error}
                </div>
            )}

            {/* Reset */}
            {!isStreaming && (summary || error) && (
                <button
                    onClick={() => {
                        reset();
                        setQuery('');
                        onComplete?.();
                    }}
                    style={{
                        marginTop: 'var(--spacing-lg)',
                        padding: 'var(--spacing-sm) var(--spacing-lg)',
                        background: 'var(--bg-secondary)',
                        border: '1px solid var(--border-primary)',
                        borderRadius: 'var(--radius-md)',
                        color: 'var(--text-primary)',
                        cursor: 'pointer',
                    }}
                >
                    🔄 Start New Consultation
                </button>
            )}
        </div>
    );
}
