'use client';

import React, { useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';

const styles = {
    container: {
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%)',
        padding: 'var(--spacing-lg)',
    },
    card: {
        width: '100%',
        maxWidth: '420px',
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-xl)',
        padding: 'var(--spacing-xl)',
        border: '1px solid var(--border-primary)',
        boxShadow: '0 20px 40px rgba(0, 0, 0, 0.3)',
    },
    logo: {
        textAlign: 'center' as const,
        marginBottom: 'var(--spacing-xl)',
    },
    logoText: {
        fontSize: '2rem',
        fontWeight: 800,
        background: 'linear-gradient(135deg, var(--color-primary-400), var(--color-secondary-400))',
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
    },
    tagline: {
        color: 'var(--text-tertiary)',
        fontSize: '0.875rem',
        marginTop: 'var(--spacing-xs)',
    },
    tabs: {
        display: 'flex',
        marginBottom: 'var(--spacing-lg)',
        borderRadius: 'var(--radius-md)',
        background: 'var(--bg-tertiary)',
        padding: '4px',
    },
    tab: {
        flex: 1,
        padding: 'var(--spacing-sm)',
        border: 'none',
        background: 'transparent',
        color: 'var(--text-secondary)',
        fontSize: '0.875rem',
        fontWeight: 600,
        cursor: 'pointer',
        borderRadius: 'var(--radius-sm)',
        transition: 'all 0.2s',
    },
    tabActive: {
        background: 'var(--bg-secondary)',
        color: 'var(--text-primary)',
    },
    form: {
        display: 'flex',
        flexDirection: 'column' as const,
        gap: 'var(--spacing-md)',
    },
    field: {
        display: 'flex',
        flexDirection: 'column' as const,
        gap: 'var(--spacing-xs)',
    },
    label: {
        fontSize: '0.75rem',
        fontWeight: 600,
        color: 'var(--text-secondary)',
        textTransform: 'uppercase' as const,
        letterSpacing: '0.05em',
    },
    input: {
        padding: 'var(--spacing-sm) var(--spacing-md)',
        background: 'var(--bg-tertiary)',
        border: '1px solid var(--border-primary)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--text-primary)',
        fontSize: '1rem',
        outline: 'none',
        transition: 'border-color 0.2s',
    },
    button: {
        padding: 'var(--spacing-md)',
        background: 'linear-gradient(135deg, var(--color-primary-500), var(--color-secondary-500))',
        border: 'none',
        borderRadius: 'var(--radius-md)',
        color: 'white',
        fontSize: '1rem',
        fontWeight: 600,
        cursor: 'pointer',
        transition: 'transform 0.2s, opacity 0.2s',
        marginTop: 'var(--spacing-sm)',
    },
    error: {
        padding: 'var(--spacing-sm) var(--spacing-md)',
        background: 'rgba(239, 68, 68, 0.1)',
        border: '1px solid var(--color-error-500)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--color-error-500)',
        fontSize: '0.875rem',
    },
    divider: {
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-md)',
        margin: 'var(--spacing-lg) 0',
        color: 'var(--text-tertiary)',
        fontSize: '0.75rem',
    },
    dividerLine: {
        flex: 1,
        height: '1px',
        background: 'var(--border-primary)',
    },
    footer: {
        marginTop: 'var(--spacing-lg)',
        textAlign: 'center' as const,
        color: 'var(--text-tertiary)',
        fontSize: '0.75rem',
    },
};

interface AuthPageProps {
    onSuccess?: () => void;
}

export default function AuthPage({ onSuccess }: AuthPageProps) {
    const { login, register } = useAuth();
    const [mode, setMode] = useState<'login' | 'register'>('login');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [fullName, setFullName] = useState('');
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        setIsLoading(true);

        try {
            if (mode === 'login') {
                await login(email, password);
            } else {
                await register(email, password, fullName);
            }
            onSuccess?.();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'An error occurred');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div style={styles.container}>
            <div style={styles.card}>
                {/* Logo */}
                <div style={styles.logo}>
                    <div style={styles.logoText}>🚀 LumenBiz</div>
                    <div style={styles.tagline}>AI-Powered Business Advisory</div>
                </div>

                {/* Tabs */}
                <div style={styles.tabs}>
                    <button
                        style={{ ...styles.tab, ...(mode === 'login' ? styles.tabActive : {}) }}
                        onClick={() => setMode('login')}
                    >
                        Sign In
                    </button>
                    <button
                        style={{ ...styles.tab, ...(mode === 'register' ? styles.tabActive : {}) }}
                        onClick={() => setMode('register')}
                    >
                        Create Account
                    </button>
                </div>

                {/* Form */}
                <form style={styles.form} onSubmit={handleSubmit}>
                    {mode === 'register' && (
                        <div style={styles.field}>
                            <label style={styles.label}>Full Name</label>
                            <input
                                type="text"
                                style={styles.input}
                                value={fullName}
                                onChange={(e) => setFullName(e.target.value)}
                                placeholder="Enter your full name"
                            />
                        </div>
                    )}

                    <div style={styles.field}>
                        <label style={styles.label}>Email</label>
                        <input
                            type="email"
                            style={styles.input}
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="you@example.com"
                            required
                        />
                    </div>

                    <div style={styles.field}>
                        <label style={styles.label}>Password</label>
                        <input
                            type="password"
                            style={styles.input}
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder={mode === 'register' ? 'Min 8 characters' : 'Enter your password'}
                            minLength={mode === 'register' ? 8 : undefined}
                            required
                        />
                    </div>

                    {error && <div style={styles.error}>{error}</div>}

                    <button
                        type="submit"
                        style={{ ...styles.button, opacity: isLoading ? 0.7 : 1 }}
                        disabled={isLoading}
                    >
                        {isLoading
                            ? '⏳ Please wait...'
                            : mode === 'login'
                                ? '🔐 Sign In'
                                : '✨ Create Account'}
                    </button>
                </form>

                {/* Footer */}
                <div style={styles.footer}>
                    By continuing, you agree to our Terms of Service and Privacy Policy
                </div>
            </div>
        </div>
    );
}
