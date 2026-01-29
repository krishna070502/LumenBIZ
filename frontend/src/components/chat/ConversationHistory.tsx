'use client';

import React, { useState, useEffect } from 'react';
import {
    listConversations,
    createConversation,
    deleteConversation,
    type ConversationSummary,
} from '@/lib/api';

// Styles
const styles = {
    sidebar: {
        width: '280px',
        height: '100%',
        background: 'var(--bg-secondary)',
        borderRight: '1px solid var(--border-primary)',
        display: 'flex',
        flexDirection: 'column' as const,
        overflow: 'hidden',
    },
    header: {
        padding: 'var(--spacing-md)',
        borderBottom: '1px solid var(--border-primary)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
    },
    title: {
        fontSize: '0.875rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
    },
    newBtn: {
        padding: 'var(--spacing-xs) var(--spacing-sm)',
        background: 'var(--color-primary-500)',
        border: 'none',
        borderRadius: 'var(--radius-sm)',
        color: 'white',
        fontSize: '0.75rem',
        cursor: 'pointer',
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-xs)',
    },
    list: {
        flex: 1,
        overflowY: 'auto' as const,
        padding: 'var(--spacing-sm)',
    },
    item: {
        padding: 'var(--spacing-sm) var(--spacing-md)',
        borderRadius: 'var(--radius-md)',
        marginBottom: 'var(--spacing-xs)',
        cursor: 'pointer',
        transition: 'all 0.2s',
        border: '1px solid transparent',
    },
    itemActive: {
        background: 'var(--bg-tertiary)',
        borderColor: 'var(--color-primary-500)',
    },
    itemHover: {
        background: 'var(--bg-tertiary)',
    },
    itemTitle: {
        fontSize: '0.875rem',
        fontWeight: 500,
        color: 'var(--text-primary)',
        overflow: 'hidden',
        textOverflow: 'ellipsis',
        whiteSpace: 'nowrap' as const,
    },
    itemMeta: {
        display: 'flex',
        justifyContent: 'space-between',
        marginTop: 'var(--spacing-xs)',
        fontSize: '0.75rem',
        color: 'var(--text-tertiary)',
    },
    itemGoal: {
        padding: '2px 6px',
        background: 'var(--color-primary-500)',
        color: 'white',
        borderRadius: 'var(--radius-sm)',
        fontSize: '0.625rem',
        textTransform: 'uppercase' as const,
    },
    deleteBtn: {
        opacity: 0,
        background: 'transparent',
        border: 'none',
        color: 'var(--color-error-500)',
        cursor: 'pointer',
        fontSize: '0.875rem',
        transition: 'opacity 0.2s',
    },
    empty: {
        padding: 'var(--spacing-lg)',
        textAlign: 'center' as const,
        color: 'var(--text-tertiary)',
        fontSize: '0.875rem',
    },
    loading: {
        padding: 'var(--spacing-lg)',
        textAlign: 'center' as const,
        color: 'var(--text-tertiary)',
    },
};

interface ConversationHistoryProps {
    userId: string;
    activeConversationId?: string;
    onSelectConversation: (conversation: ConversationSummary) => void;
    onNewConversation: () => void;
}

export default function ConversationHistory({
    userId,
    activeConversationId,
    onSelectConversation,
    onNewConversation,
}: ConversationHistoryProps) {
    const [conversations, setConversations] = useState<ConversationSummary[]>([]);
    const [loading, setLoading] = useState(true);
    const [hoveredId, setHoveredId] = useState<string | null>(null);

    // Fetch conversations
    useEffect(() => {
        if (!userId) return;

        const fetchConversations = async () => {
            try {
                setLoading(true);
                const data = await listConversations(userId);
                setConversations(data);
            } catch (error) {
                console.error('Failed to fetch conversations:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchConversations();
    }, [userId]);

    const handleNewConversation = async () => {
        try {
            const newConv = await createConversation(userId, 'New Consultation');
            setConversations(prev => [newConv, ...prev]);
            onNewConversation();
        } catch (error) {
            console.error('Failed to create conversation:', error);
        }
    };

    const handleDelete = async (e: React.MouseEvent, conversationId: string) => {
        e.stopPropagation();

        if (!confirm('Delete this conversation?')) return;

        try {
            await deleteConversation(conversationId, userId);
            setConversations(prev => prev.filter(c => c.id !== conversationId));
        } catch (error) {
            console.error('Failed to delete conversation:', error);
        }
    };

    const formatDate = (dateStr: string) => {
        const date = new Date(dateStr);
        const now = new Date();
        const diffMs = now.getTime() - date.getTime();
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;
        return date.toLocaleDateString();
    };

    return (
        <div style={styles.sidebar}>
            {/* Header */}
            <div style={styles.header}>
                <span style={styles.title}>💬 History</span>
                <button onClick={handleNewConversation} style={styles.newBtn}>
                    ➕ New
                </button>
            </div>

            {/* Conversation List */}
            <div style={styles.list}>
                {loading ? (
                    <div style={styles.loading}>Loading...</div>
                ) : conversations.length === 0 ? (
                    <div style={styles.empty}>
                        <p>No conversations yet</p>
                        <p style={{ marginTop: 'var(--spacing-sm)' }}>
                            Start a new consultation to begin
                        </p>
                    </div>
                ) : (
                    conversations.map(conv => (
                        <div
                            key={conv.id}
                            onClick={() => onSelectConversation(conv)}
                            onMouseEnter={() => setHoveredId(conv.id)}
                            onMouseLeave={() => setHoveredId(null)}
                            style={{
                                ...styles.item,
                                ...(activeConversationId === conv.id ? styles.itemActive : {}),
                                ...(hoveredId === conv.id && activeConversationId !== conv.id ? styles.itemHover : {}),
                            }}
                        >
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                <div style={styles.itemTitle}>
                                    {conv.title || 'Untitled'}
                                </div>
                                <button
                                    onClick={(e) => handleDelete(e, conv.id)}
                                    style={{
                                        ...styles.deleteBtn,
                                        opacity: hoveredId === conv.id ? 1 : 0,
                                    }}
                                >
                                    🗑️
                                </button>
                            </div>
                            <div style={styles.itemMeta}>
                                <span>{formatDate(conv.updated_at)}</span>
                                <div style={{ display: 'flex', gap: 'var(--spacing-xs)', alignItems: 'center' }}>
                                    {conv.last_intent_goal && (
                                        <span style={styles.itemGoal}>{conv.last_intent_goal}</span>
                                    )}
                                    <span>{conv.message_count} msgs</span>
                                </div>
                            </div>
                            {conv.summary && (
                                <div style={{
                                    marginTop: 'var(--spacing-xs)',
                                    fontSize: '0.75rem',
                                    color: 'var(--text-secondary)',
                                    overflow: 'hidden',
                                    textOverflow: 'ellipsis',
                                    whiteSpace: 'nowrap',
                                }}>
                                    {conv.summary}
                                </div>
                            )}
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
