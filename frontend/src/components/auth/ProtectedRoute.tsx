'use client';

import React from 'react';
import { useAuth } from '@/contexts/AuthContext';
import AuthPage from './AuthPage';

interface ProtectedRouteProps {
    children: React.ReactNode;
    fallback?: React.ReactNode;
}

/**
 * Protects a route from unauthenticated access.
 * Shows AuthPage if not logged in, otherwise renders children.
 */
export default function ProtectedRoute({ children, fallback }: ProtectedRouteProps) {
    const { isAuthenticated, isLoading } = useAuth();

    if (isLoading) {
        return fallback || <LoadingState />;
    }

    if (!isAuthenticated) {
        return <AuthPage />;
    }

    return <>{children}</>;
}

function LoadingState() {
    return (
        <div
            style={{
                minHeight: '100vh',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: 'var(--bg-primary)',
            }}
        >
            <div
                style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 'var(--spacing-md)',
                }}
            >
                <div
                    style={{
                        width: '48px',
                        height: '48px',
                        border: '3px solid var(--border-primary)',
                        borderTopColor: 'var(--color-primary-500)',
                        borderRadius: '50%',
                        animation: 'spin 1s linear infinite',
                    }}
                />
                <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
                <span style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                    Loading...
                </span>
            </div>
        </div>
    );
}
