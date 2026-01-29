'use client';

import React from 'react';
import { useAuth } from '@/contexts/AuthContext';

const styles = {
    container: {
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-md)',
    },
    avatar: {
        width: '36px',
        height: '36px',
        borderRadius: 'var(--radius-full)',
        background: 'linear-gradient(135deg, var(--color-primary-500), var(--color-secondary-500))',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
        fontWeight: 600,
        fontSize: '0.875rem',
    },
    info: {
        display: 'flex',
        flexDirection: 'column' as const,
    },
    name: {
        fontSize: '0.875rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
    },
    email: {
        fontSize: '0.75rem',
        color: 'var(--text-tertiary)',
    },
    button: {
        padding: 'var(--spacing-xs) var(--spacing-sm)',
        background: 'var(--bg-tertiary)',
        border: '1px solid var(--border-primary)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--text-secondary)',
        fontSize: '0.75rem',
        cursor: 'pointer',
        transition: 'all 0.2s',
    },
};

export default function UserMenu() {
    const { user, logout, isAuthenticated } = useAuth();

    if (!isAuthenticated || !user) {
        return null;
    }

    const initials = user.full_name
        ? user.full_name
            .split(' ')
            .map((n) => n[0])
            .join('')
            .toUpperCase()
            .slice(0, 2)
        : user.email[0].toUpperCase();

    return (
        <div style={styles.container}>
            <div style={styles.avatar}>{initials}</div>
            <div style={styles.info}>
                <span style={styles.name}>{user.full_name || 'User'}</span>
                <span style={styles.email}>{user.email}</span>
            </div>
            <button style={styles.button} onClick={logout}>
                Sign Out
            </button>
        </div>
    );
}
