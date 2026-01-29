/**
 * useSSE - Server-Sent Events Hook for Orchestration Streaming
 * 
 * Provides real-time updates during multi-agent orchestration.
 */

'use client';

import { useState, useCallback, useRef } from 'react';
import type { AgentId } from '@/types/api';

// SSE Event Types
export type SSEEventType =
    | 'init'
    | 'status'
    | 'intent'
    | 'agents_selected'
    | 'tasks'
    | 'agent_start'
    | 'agent_complete'
    | 'agent_error'
    | 'roadmap'
    | 'summary'
    | 'complete'
    | 'error';

export interface SSEEvent {
    type: SSEEventType;
    data: Record<string, unknown>;
    timestamp: Date;
}

export interface IntentData {
    goal: string;
    objectives: string[];
    budget?: number;
    timeline?: string;
    industry: string;
    location: string;
}

export interface AgentStartData {
    agent: AgentId;
    agent_name: string;
    task: string;
}

export interface AgentCompleteData {
    agent: AgentId;
    agent_name: string;
    status: string;
    confidence: number;
    next_steps: string[];
    warnings: string[];
    tokens_used: number;
}

export interface RoadmapStepData {
    order: number;
    category: string;
    title: string;
    description: string;
    priority: string;
    estimated_time?: string;
}

export interface StreamRequest {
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
    goal?: string;
    existing_registrations?: string[];
    challenges?: string[];
}

export interface StreamState {
    isStreaming: boolean;
    events: SSEEvent[];
    activeAgent: AgentId | null;
    completedAgents: AgentId[];
    intent: IntentData | null;
    roadmap: RoadmapStepData[];
    summary: string;
    error: string | null;
    progress: number; // 0-100
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export function useOrchestrationStream() {
    const [state, setState] = useState<StreamState>({
        isStreaming: false,
        events: [],
        activeAgent: null,
        completedAgents: [],
        intent: null,
        roadmap: [],
        summary: '',
        error: null,
        progress: 0,
    });

    const abortControllerRef = useRef<AbortController | null>(null);

    const parseSSELine = (line: string): SSEEvent | null => {
        // SSE format: "event: type\ndata: {json}"
        // We receive chunks like "event: intent\ndata: {...}\n\n"
        if (!line.trim()) return null;

        const eventMatch = line.match(/event:\s*(\w+)/);
        const dataMatch = line.match(/data:\s*(.+)/);

        if (eventMatch && dataMatch) {
            try {
                return {
                    type: eventMatch[1] as SSEEventType,
                    data: JSON.parse(dataMatch[1]),
                    timestamp: new Date(),
                };
            } catch {
                return null;
            }
        }
        return null;
    };

    const processEvent = (event: SSEEvent) => {
        setState(prev => {
            const newState = { ...prev };
            newState.events = [...prev.events, event];

            switch (event.type) {
                case 'init':
                    newState.progress = 5;
                    break;

                case 'intent':
                    newState.intent = event.data as unknown as IntentData;
                    newState.progress = 15;
                    break;

                case 'agents_selected':
                    newState.progress = 20;
                    break;

                case 'tasks':
                    newState.progress = 25;
                    break;

                case 'agent_start':
                    newState.activeAgent = (event.data as unknown as AgentStartData).agent;
                    break;

                case 'agent_complete':
                    const completeData = event.data as unknown as AgentCompleteData;
                    newState.activeAgent = null;
                    newState.completedAgents = [...prev.completedAgents, completeData.agent];
                    // Progress: 25% base + (completed agents / 8) * 50%
                    newState.progress = 25 + (newState.completedAgents.length / 8) * 50;
                    break;

                case 'agent_error':
                    newState.activeAgent = null;
                    break;

                case 'roadmap':
                    newState.roadmap = (event.data as { steps: RoadmapStepData[] }).steps;
                    newState.progress = 85;
                    break;

                case 'summary':
                    newState.summary = (event.data as { text: string }).text;
                    newState.progress = 95;
                    break;

                case 'complete':
                    newState.progress = 100;
                    newState.isStreaming = false;
                    break;

                case 'error':
                    newState.error = (event.data as { error: string }).error;
                    newState.isStreaming = false;
                    break;
            }

            return newState;
        });
    };

    const startStream = useCallback(async (request: StreamRequest) => {
        // Reset state
        setState({
            isStreaming: true,
            events: [],
            activeAgent: null,
            completedAgents: [],
            intent: null,
            roadmap: [],
            summary: '',
            error: null,
            progress: 0,
        });

        // Create abort controller
        abortControllerRef.current = new AbortController();

        try {
            const response = await fetch(`${API_BASE}/api/v1/orchestrate/stream`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'text/event-stream',
                },
                body: JSON.stringify(request),
                signal: abortControllerRef.current.signal,
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const reader = response.body?.getReader();
            const decoder = new TextDecoder();
            let buffer = '';

            if (!reader) {
                throw new Error('No response body');
            }

            while (true) {
                const { done, value } = await reader.read();

                if (done) break;

                buffer += decoder.decode(value, { stream: true });

                // Process complete SSE messages (separated by \n\n)
                const messages = buffer.split('\n\n');
                buffer = messages.pop() || ''; // Keep incomplete message in buffer

                for (const message of messages) {
                    if (!message.trim()) continue;

                    // Parse event and data lines
                    const lines = message.split('\n');
                    let eventType = '';
                    let eventData = '';

                    for (const line of lines) {
                        if (line.startsWith('event:')) {
                            eventType = line.slice(6).trim();
                        } else if (line.startsWith('data:')) {
                            eventData = line.slice(5).trim();
                        }
                    }

                    if (eventType && eventData) {
                        try {
                            const event: SSEEvent = {
                                type: eventType as SSEEventType,
                                data: JSON.parse(eventData),
                                timestamp: new Date(),
                            };
                            processEvent(event);
                        } catch (e) {
                            console.error('Failed to parse SSE event:', e);
                        }
                    }
                }
            }

            // Mark complete if not already
            setState(prev => ({ ...prev, isStreaming: false }));

        } catch (error) {
            if ((error as Error).name === 'AbortError') {
                console.log('Stream aborted');
            } else {
                console.error('Stream error:', error);
                setState(prev => ({
                    ...prev,
                    isStreaming: false,
                    error: (error as Error).message,
                }));
            }
        }
    }, []);

    const stopStream = useCallback(() => {
        if (abortControllerRef.current) {
            abortControllerRef.current.abort();
            abortControllerRef.current = null;
        }
        setState(prev => ({ ...prev, isStreaming: false }));
    }, []);

    const reset = useCallback(() => {
        stopStream();
        setState({
            isStreaming: false,
            events: [],
            activeAgent: null,
            completedAgents: [],
            intent: null,
            roadmap: [],
            summary: '',
            error: null,
            progress: 0,
        });
    }, [stopStream]);

    return {
        ...state,
        startStream,
        stopStream,
        reset,
    };
}

export default useOrchestrationStream;
