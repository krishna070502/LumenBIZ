'use client';

import React, { useState, useEffect } from 'react';

// Mock data for demo (replace with API calls)
const mockUsageData = {
    today: { requests: 47, tokens: 125000, cost_usd: 0.82, avg_latency: 1250 },
    thisMonth: { requests: 1234, tokens: 3450000, cost_usd: 23.45 },
    byAgent: [
        { agent_id: 'legal_advisor', requests: 312, cost_usd: 5.42, icon: '⚖️' },
        { agent_id: 'tax_agent', requests: 287, cost_usd: 4.89, icon: '📊' },
        { agent_id: 'finance_funding', requests: 256, cost_usd: 4.21, icon: '💰' },
        { agent_id: 'business_planning', requests: 198, cost_usd: 3.87, icon: '📈' },
        { agent_id: 'marketing', requests: 89, cost_usd: 2.13, icon: '📣' },
        { agent_id: 'compliance_risk', requests: 67, cost_usd: 1.45, icon: '🛡️' },
        { agent_id: 'hr_hiring', requests: 45, cost_usd: 0.92, icon: '👥' },
        { agent_id: 'tech_ops', requests: 32, cost_usd: 0.56, icon: '⚙️' },
    ],
    byProvider: [
        { provider: 'OpenAI', requests: 756, cost_usd: 12.34 },
        { provider: 'Anthropic', requests: 345, cost_usd: 8.21 },
        { provider: 'Gemini', requests: 133, cost_usd: 2.90 },
    ],
    dailyTrend: [
        { date: '2026-01-23', cost: 2.45 },
        { date: '2026-01-24', cost: 3.12 },
        { date: '2026-01-25', cost: 4.56 },
        { date: '2026-01-26', cost: 3.89 },
        { date: '2026-01-27', cost: 5.21 },
        { date: '2026-01-28', cost: 4.22 },
        { date: '2026-01-29', cost: 0.82 },
    ],
};

const styles = {
    container: {
        padding: 'var(--spacing-lg)',
        maxWidth: '1200px',
        margin: '0 auto',
    },
    header: {
        marginBottom: 'var(--spacing-xl)',
    },
    title: {
        fontSize: '1.75rem',
        fontWeight: 700,
        color: 'var(--text-primary)',
        marginBottom: 'var(--spacing-sm)',
    },
    subtitle: {
        color: 'var(--text-secondary)',
        fontSize: '0.875rem',
    },
    grid: {
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
        gap: 'var(--spacing-md)',
        marginBottom: 'var(--spacing-xl)',
    },
    card: {
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-lg)',
        padding: 'var(--spacing-lg)',
        border: '1px solid var(--border-primary)',
    },
    cardGradient: {
        background: 'linear-gradient(135deg, rgba(14, 165, 233, 0.1), rgba(217, 70, 239, 0.1))',
    },
    cardTitle: {
        fontSize: '0.875rem',
        color: 'var(--text-tertiary)',
        marginBottom: 'var(--spacing-xs)',
        textTransform: 'uppercase' as const,
        letterSpacing: '0.05em',
    },
    cardValue: {
        fontSize: '2rem',
        fontWeight: 700,
        color: 'var(--text-primary)',
    },
    cardSubtext: {
        fontSize: '0.75rem',
        color: 'var(--text-secondary)',
        marginTop: 'var(--spacing-xs)',
    },
    section: {
        marginBottom: 'var(--spacing-xl)',
    },
    sectionTitle: {
        fontSize: '1.25rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
        marginBottom: 'var(--spacing-md)',
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-sm)',
    },
    table: {
        width: '100%',
        borderCollapse: 'collapse' as const,
    },
    th: {
        textAlign: 'left' as const,
        padding: 'var(--spacing-sm) var(--spacing-md)',
        borderBottom: '1px solid var(--border-primary)',
        color: 'var(--text-tertiary)',
        fontSize: '0.75rem',
        fontWeight: 600,
        textTransform: 'uppercase' as const,
    },
    td: {
        padding: 'var(--spacing-sm) var(--spacing-md)',
        borderBottom: '1px solid var(--border-primary)',
        color: 'var(--text-primary)',
        fontSize: '0.875rem',
    },
    progressBar: {
        width: '100%',
        height: '6px',
        background: 'var(--bg-tertiary)',
        borderRadius: 'var(--radius-full)',
        overflow: 'hidden',
    },
    progressFill: {
        height: '100%',
        background: 'linear-gradient(90deg, var(--color-primary-500), var(--color-secondary-500))',
        borderRadius: 'var(--radius-full)',
        transition: 'width 0.3s ease',
    },
    chartBar: {
        display: 'flex',
        alignItems: 'flex-end',
        gap: '4px',
        height: '100px',
        padding: 'var(--spacing-md) 0',
    },
    bar: {
        flex: 1,
        background: 'linear-gradient(180deg, var(--color-primary-500), var(--color-primary-700))',
        borderRadius: 'var(--radius-sm) var(--radius-sm) 0 0',
        minWidth: '20px',
        transition: 'height 0.3s ease',
    },
    budgetCard: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: 'var(--spacing-md)',
        background: 'var(--bg-tertiary)',
        borderRadius: 'var(--radius-md)',
        marginTop: 'var(--spacing-md)',
    },
};

export default function AnalyticsDashboard() {
    const [data] = useState(mockUsageData);
    const [timeRange, setTimeRange] = useState<'7d' | '30d' | '90d'>('7d');

    const maxCost = Math.max(...data.dailyTrend.map(d => d.cost));
    const totalAgentCost = data.byAgent.reduce((sum, a) => sum + a.cost_usd, 0);

    return (
        <div style={styles.container}>
            {/* Header */}
            <div style={styles.header}>
                <h1 style={styles.title}>📊 Analytics Dashboard</h1>
                <p style={styles.subtitle}>Monitor your AI usage, costs, and optimize spending</p>
            </div>

            {/* Summary Cards */}
            <div style={styles.grid}>
                <div style={{ ...styles.card, ...styles.cardGradient }}>
                    <div style={styles.cardTitle}>Today&apos;s Requests</div>
                    <div style={styles.cardValue}>{data.today.requests}</div>
                    <div style={styles.cardSubtext}>{data.today.tokens.toLocaleString()} tokens</div>
                </div>

                <div style={{ ...styles.card, ...styles.cardGradient }}>
                    <div style={styles.cardTitle}>Today&apos;s Cost</div>
                    <div style={styles.cardValue}>${data.today.cost_usd.toFixed(2)}</div>
                    <div style={styles.cardSubtext}>Avg latency: {data.today.avg_latency}ms</div>
                </div>

                <div style={styles.card}>
                    <div style={styles.cardTitle}>This Month</div>
                    <div style={styles.cardValue}>${data.thisMonth.cost_usd.toFixed(2)}</div>
                    <div style={styles.cardSubtext}>{data.thisMonth.requests.toLocaleString()} requests</div>
                </div>

                <div style={styles.card}>
                    <div style={styles.cardTitle}>Budget Status</div>
                    <div style={styles.cardValue}>78%</div>
                    <div style={styles.cardSubtext}>Of $30.00 monthly limit</div>
                    <div style={styles.budgetCard}>
                        <div style={styles.progressBar}>
                            <div style={{ ...styles.progressFill, width: '78%' }} />
                        </div>
                    </div>
                </div>
            </div>

            {/* Cost Trend Chart */}
            <div style={{ ...styles.section, ...styles.card }}>
                <div style={styles.sectionTitle}>
                    📈 Cost Trend
                    <div style={{ marginLeft: 'auto', display: 'flex', gap: 'var(--spacing-sm)' }}>
                        {(['7d', '30d', '90d'] as const).map(range => (
                            <button
                                key={range}
                                onClick={() => setTimeRange(range)}
                                style={{
                                    padding: 'var(--spacing-xs) var(--spacing-sm)',
                                    background: timeRange === range ? 'var(--color-primary-500)' : 'transparent',
                                    border: `1px solid ${timeRange === range ? 'var(--color-primary-500)' : 'var(--border-primary)'}`,
                                    borderRadius: 'var(--radius-sm)',
                                    color: timeRange === range ? 'white' : 'var(--text-secondary)',
                                    fontSize: '0.75rem',
                                    cursor: 'pointer',
                                }}
                            >
                                {range}
                            </button>
                        ))}
                    </div>
                </div>
                <div style={styles.chartBar}>
                    {data.dailyTrend.map((day, i) => (
                        <div
                            key={day.date}
                            style={{
                                ...styles.bar,
                                height: `${(day.cost / maxCost) * 100}%`,
                                opacity: i === data.dailyTrend.length - 1 ? 1 : 0.7,
                            }}
                            title={`${day.date}: $${day.cost.toFixed(2)}`}
                        />
                    ))}
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-tertiary)', fontSize: '0.75rem' }}>
                    {data.dailyTrend.map(day => (
                        <span key={day.date}>{day.date.split('-')[2]}</span>
                    ))}
                </div>
            </div>

            {/* Usage by Agent */}
            <div style={{ ...styles.section, ...styles.card }}>
                <div style={styles.sectionTitle}>🤖 Usage by Agent</div>
                <table style={styles.table}>
                    <thead>
                        <tr>
                            <th style={styles.th}>Agent</th>
                            <th style={styles.th}>Requests</th>
                            <th style={styles.th}>Cost</th>
                            <th style={styles.th}>% of Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {data.byAgent.map(agent => (
                            <tr key={agent.agent_id}>
                                <td style={styles.td}>
                                    <span style={{ marginRight: 'var(--spacing-sm)' }}>{agent.icon}</span>
                                    {agent.agent_id.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                                </td>
                                <td style={styles.td}>{agent.requests}</td>
                                <td style={styles.td}>${agent.cost_usd.toFixed(2)}</td>
                                <td style={styles.td}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-sm)' }}>
                                        <div style={{ ...styles.progressBar, width: '80px' }}>
                                            <div style={{ ...styles.progressFill, width: `${(agent.cost_usd / totalAgentCost) * 100}%` }} />
                                        </div>
                                        <span>{((agent.cost_usd / totalAgentCost) * 100).toFixed(1)}%</span>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Usage by Provider */}
            <div style={{ ...styles.section, ...styles.card }}>
                <div style={styles.sectionTitle}>☁️ Usage by Provider</div>
                <table style={styles.table}>
                    <thead>
                        <tr>
                            <th style={styles.th}>Provider</th>
                            <th style={styles.th}>Requests</th>
                            <th style={styles.th}>Cost</th>
                        </tr>
                    </thead>
                    <tbody>
                        {data.byProvider.map(provider => (
                            <tr key={provider.provider}>
                                <td style={styles.td}>
                                    <span style={{ fontWeight: 600 }}>{provider.provider}</span>
                                </td>
                                <td style={styles.td}>{provider.requests}</td>
                                <td style={styles.td}>${provider.cost_usd.toFixed(2)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
