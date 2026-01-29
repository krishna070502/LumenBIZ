'use client';

import React, { useState, useMemo } from 'react';

interface Task {
    id: string;
    title: string;
    description: string;
    category: string;
    priority: 'critical' | 'high' | 'medium' | 'low' | 'skip';
    status: 'pending' | 'in_progress' | 'completed' | 'failed' | 'skipped';
    confidence: number;
    estimated_time: string;
    is_time_sensitive: boolean;
    dependencies: string[];
}

interface DependencyGraphProps {
    tasks: Task[];
    onTaskClick?: (task: Task) => void;
}

const styles = {
    container: {
        padding: 'var(--spacing-lg)',
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-lg)',
        border: '1px solid var(--border-primary)',
    },
    header: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 'var(--spacing-lg)',
    },
    title: {
        fontSize: '1.125rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
    },
    legend: {
        display: 'flex',
        gap: 'var(--spacing-md)',
        fontSize: '0.75rem',
    },
    legendItem: {
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-xs)',
        color: 'var(--text-secondary)',
    },
    legendDot: {
        width: '10px',
        height: '10px',
        borderRadius: '50%',
    },
    graph: {
        display: 'flex',
        flexDirection: 'column' as const,
        gap: 'var(--spacing-md)',
    },
    taskRow: {
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-md)',
    },
    taskCard: {
        flex: 1,
        padding: 'var(--spacing-md)',
        background: 'var(--bg-tertiary)',
        borderRadius: 'var(--radius-md)',
        border: '1px solid var(--border-primary)',
        cursor: 'pointer',
        transition: 'all 0.2s',
    },
    taskHeader: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'flex-start',
        marginBottom: 'var(--spacing-xs)',
    },
    taskTitle: {
        fontSize: '0.875rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
    },
    taskMeta: {
        display: 'flex',
        gap: 'var(--spacing-sm)',
        fontSize: '0.75rem',
        color: 'var(--text-tertiary)',
    },
    badge: {
        display: 'inline-block',
        padding: '2px 8px',
        borderRadius: 'var(--radius-full)',
        fontSize: '0.625rem',
        fontWeight: 600,
        textTransform: 'uppercase' as const,
    },
    confidenceBar: {
        height: '4px',
        background: 'var(--border-primary)',
        borderRadius: 'var(--radius-full)',
        marginTop: 'var(--spacing-sm)',
        overflow: 'hidden',
    },
    confidenceFill: {
        height: '100%',
        borderRadius: 'var(--radius-full)',
        transition: 'width 0.3s',
    },
    dependency: {
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--spacing-xs)',
        fontSize: '0.625rem',
        color: 'var(--text-tertiary)',
    },
    arrow: {
        width: '24px',
        height: '2px',
        background: 'var(--border-primary)',
        position: 'relative' as const,
    },
};

const PRIORITY_COLORS: Record<string, { bg: string; text: string }> = {
    critical: { bg: 'rgba(239, 68, 68, 0.2)', text: 'var(--color-error-500)' },
    high: { bg: 'rgba(245, 158, 11, 0.2)', text: 'var(--color-warning-500)' },
    medium: { bg: 'rgba(14, 165, 233, 0.2)', text: 'var(--color-primary-500)' },
    low: { bg: 'rgba(107, 114, 128, 0.2)', text: 'var(--text-tertiary)' },
    skip: { bg: 'rgba(107, 114, 128, 0.1)', text: 'var(--text-tertiary)' },
};

const STATUS_ICONS: Record<string, string> = {
    pending: '⏳',
    in_progress: '🔄',
    completed: '✅',
    failed: '❌',
    skipped: '⏭️',
};

export default function DependencyGraph({ tasks, onTaskClick }: DependencyGraphProps) {
    const [selectedTask, setSelectedTask] = useState<string | null>(null);

    // Group tasks by layer (based on dependencies)
    const layers = useMemo(() => {
        const taskMap = new Map(tasks.map(t => [t.id, t]));
        const layers: Task[][] = [];
        const placed = new Set<string>();

        // Find tasks with no dependencies first
        const noDeps = tasks.filter(t => t.dependencies.length === 0);
        if (noDeps.length > 0) {
            layers.push(noDeps);
            noDeps.forEach(t => placed.add(t.id));
        }

        // Then layer by dependencies
        while (placed.size < tasks.length) {
            const layer: Task[] = [];
            for (const task of tasks) {
                if (placed.has(task.id)) continue;
                const depsResolved = task.dependencies.every(d => placed.has(d));
                if (depsResolved) {
                    layer.push(task);
                }
            }
            if (layer.length === 0) break; // circular deps
            layer.forEach(t => placed.add(t.id));
            layers.push(layer);
        }

        return layers;
    }, [tasks]);

    const getConfidenceColor = (confidence: number) => {
        if (confidence >= 0.7) return 'var(--color-success-500)';
        if (confidence >= 0.4) return 'var(--color-warning-500)';
        return 'var(--color-error-500)';
    };

    return (
        <div style={styles.container}>
            <div style={styles.header}>
                <span style={styles.title}>📊 Task Dependency Graph</span>
                <div style={styles.legend}>
                    {Object.entries(PRIORITY_COLORS).map(([priority, colors]) => (
                        <div key={priority} style={styles.legendItem}>
                            <div style={{ ...styles.legendDot, background: colors.text }} />
                            <span style={{ textTransform: 'capitalize' }}>{priority}</span>
                        </div>
                    ))}
                </div>
            </div>

            <div style={styles.graph}>
                {layers.map((layer, layerIndex) => (
                    <div key={layerIndex} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-sm)' }}>
                        {layerIndex > 0 && (
                            <div style={{ textAlign: 'center', color: 'var(--text-tertiary)', fontSize: '0.625rem' }}>
                                ↓ depends on above
                            </div>
                        )}
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--spacing-sm)' }}>
                            {layer.map((task) => {
                                const priorityColors = PRIORITY_COLORS[task.priority] || PRIORITY_COLORS.medium;
                                const isSelected = selectedTask === task.id;

                                return (
                                    <div
                                        key={task.id}
                                        style={{
                                            ...styles.taskCard,
                                            flex: '1 1 280px',
                                            maxWidth: '400px',
                                            borderColor: isSelected ? 'var(--color-primary-500)' : 'var(--border-primary)',
                                            opacity: task.status === 'skipped' ? 0.5 : 1,
                                        }}
                                        onClick={() => {
                                            setSelectedTask(task.id);
                                            onTaskClick?.(task);
                                        }}
                                    >
                                        <div style={styles.taskHeader}>
                                            <span style={styles.taskTitle}>
                                                {STATUS_ICONS[task.status]} {task.title}
                                            </span>
                                            <span
                                                style={{
                                                    ...styles.badge,
                                                    background: priorityColors.bg,
                                                    color: priorityColors.text,
                                                }}
                                            >
                                                {task.priority}
                                            </span>
                                        </div>
                                        <div style={styles.taskMeta}>
                                            <span>⏱️ {task.estimated_time}</span>
                                            {task.is_time_sensitive && <span>🔥 Time-sensitive</span>}
                                            <span>🎯 {Math.round(task.confidence * 100)}% confidence</span>
                                        </div>
                                        <div style={styles.confidenceBar}>
                                            <div
                                                style={{
                                                    ...styles.confidenceFill,
                                                    width: `${task.confidence * 100}%`,
                                                    background: getConfidenceColor(task.confidence),
                                                }}
                                            />
                                        </div>
                                        {task.dependencies.length > 0 && (
                                            <div style={{ ...styles.dependency, marginTop: 'var(--spacing-xs)' }}>
                                                Depends on: {task.dependencies.join(', ')}
                                            </div>
                                        )}
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                ))}
            </div>

            {tasks.length === 0 && (
                <div style={{ textAlign: 'center', padding: 'var(--spacing-xl)', color: 'var(--text-tertiary)' }}>
                    No tasks to display. Run an orchestration to generate tasks.
                </div>
            )}
        </div>
    );
}
