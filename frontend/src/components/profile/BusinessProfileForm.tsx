'use client';

import React, { useState } from 'react';
import type { BusinessGoal } from '@/types/api';
import '@/styles/profile.css';

interface BusinessProfileFormProps {
    onSubmit: (profile: BusinessProfileData) => void;
    onCancel?: () => void;
}

export interface BusinessProfileData {
    businessIdea: string;
    businessType: string;
    industry: string;
    country: string;
    state: string;
    city: string;
    goal: BusinessGoal;
    founders: number;
    employees: number;
    budget: number;
}

const GOALS = [
    { value: 'start' as BusinessGoal, icon: '🚀', title: 'Start', description: 'Launch a new business' },
    { value: 'grow' as BusinessGoal, icon: '📈', title: 'Grow', description: 'Scale existing business' },
    { value: 'optimize' as BusinessGoal, icon: '⚡', title: 'Optimize', description: 'Improve efficiency' },
    { value: 'exit' as BusinessGoal, icon: '🎯', title: 'Exit', description: 'Sell or transfer business' },
];

const INDUSTRIES = [
    'Technology/SaaS',
    'E-commerce',
    'Food & Beverage',
    'Healthcare',
    'Education',
    'Finance/Fintech',
    'Manufacturing',
    'Real Estate',
    'Consulting',
    'Retail',
    'Entertainment',
    'Agriculture',
    'Other',
];

const BUSINESS_TYPES = [
    'Product-based',
    'Service-based',
    'Marketplace',
    'Subscription',
    'Agency',
    'Freelancing',
    'Franchise',
    'Non-profit',
];

const INDIAN_STATES = [
    'Maharashtra', 'Karnataka', 'Delhi', 'Tamil Nadu', 'Telangana',
    'Gujarat', 'West Bengal', 'Rajasthan', 'Uttar Pradesh', 'Kerala',
    'Punjab', 'Haryana', 'Madhya Pradesh', 'Andhra Pradesh', 'Bihar',
];

export default function BusinessProfileForm({ onSubmit, onCancel }: BusinessProfileFormProps) {
    const [step, setStep] = useState(1);
    const [profile, setProfile] = useState<BusinessProfileData>({
        businessIdea: '',
        businessType: '',
        industry: '',
        country: 'India',
        state: '',
        city: '',
        goal: 'start',
        founders: 1,
        employees: 0,
        budget: 500000,
    });

    const handleChange = (field: keyof BusinessProfileData, value: string | number) => {
        setProfile(prev => ({ ...prev, [field]: value }));
    };

    const formatBudget = (value: number) => {
        if (value >= 10000000) {
            return `₹${(value / 10000000).toFixed(1)} Cr`;
        } else if (value >= 100000) {
            return `₹${(value / 100000).toFixed(1)} Lakh`;
        }
        return `₹${value.toLocaleString()}`;
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(profile);
    };

    return (
        <form className="profile-form" onSubmit={handleSubmit}>
            <div className="form-header">
                <h1 className="form-title">Tell Us About Your Business</h1>
                <p className="form-subtitle">Help our AI advisors give you personalized guidance</p>
            </div>

            <div className="step-indicator">
                {[1, 2, 3].map(s => (
                    <div
                        key={s}
                        className={`step-dot ${s === step ? 'active' : ''} ${s < step ? 'completed' : ''}`}
                    />
                ))}
            </div>

            {step === 1 && (
                <div className="form-grid">
                    {/* Goal Selection */}
                    <div className="form-group form-grid-full">
                        <label className="form-label">What's your primary goal?</label>
                        <div className="goal-cards">
                            {GOALS.map(goal => (
                                <div
                                    key={goal.value}
                                    className={`goal-card ${profile.goal === goal.value ? 'selected' : ''}`}
                                    onClick={() => handleChange('goal', goal.value)}
                                >
                                    <div className="goal-icon">{goal.icon}</div>
                                    <div className="goal-title">{goal.title}</div>
                                    <div className="goal-description">{goal.description}</div>
                                </div>
                            ))}
                        </div>
                    </div>

                    {/* Business Idea */}
                    <div className="form-group form-grid-full">
                        <label className="form-label">
                            Describe your business idea
                            <span className="form-label-optional"> *</span>
                        </label>
                        <textarea
                            className="input textarea"
                            placeholder="E.g., I want to start a cloud kitchen serving healthy North Indian food, targeting office-goers in Bangalore..."
                            value={profile.businessIdea}
                            onChange={(e) => handleChange('businessIdea', e.target.value)}
                            rows={4}
                            required
                        />
                        <span className="form-hint">Be as specific as possible for better recommendations</span>
                    </div>

                    <div className="form-actions">
                        {onCancel && (
                            <button type="button" className="btn btn-ghost" onClick={onCancel}>
                                Cancel
                            </button>
                        )}
                        <button
                            type="button"
                            className="btn btn-primary"
                            onClick={() => setStep(2)}
                            disabled={!profile.businessIdea.trim()}
                        >
                            Continue →
                        </button>
                    </div>
                </div>
            )}

            {step === 2 && (
                <div className="form-grid">
                    {/* Industry */}
                    <div className="form-group">
                        <label className="form-label">Industry</label>
                        <select
                            className="select"
                            value={profile.industry}
                            onChange={(e) => handleChange('industry', e.target.value)}
                            required
                        >
                            <option value="">Select Industry</option>
                            {INDUSTRIES.map(ind => (
                                <option key={ind} value={ind}>{ind}</option>
                            ))}
                        </select>
                    </div>

                    {/* Business Type */}
                    <div className="form-group">
                        <label className="form-label">Business Type</label>
                        <select
                            className="select"
                            value={profile.businessType}
                            onChange={(e) => handleChange('businessType', e.target.value)}
                            required
                        >
                            <option value="">Select Type</option>
                            {BUSINESS_TYPES.map(type => (
                                <option key={type} value={type}>{type}</option>
                            ))}
                        </select>
                    </div>

                    {/* Location */}
                    <div className="form-group form-grid-full">
                        <label className="form-label">Business Location</label>
                        <div className="location-group">
                            <select
                                className="select"
                                value={profile.country}
                                onChange={(e) => handleChange('country', e.target.value)}
                            >
                                <option value="India">🇮🇳 India</option>
                            </select>
                            <select
                                className="select"
                                value={profile.state}
                                onChange={(e) => handleChange('state', e.target.value)}
                                required
                            >
                                <option value="">Select State</option>
                                {INDIAN_STATES.map(state => (
                                    <option key={state} value={state}>{state}</option>
                                ))}
                            </select>
                            <input
                                className="input"
                                placeholder="City"
                                value={profile.city}
                                onChange={(e) => handleChange('city', e.target.value)}
                            />
                        </div>
                    </div>

                    <div className="form-actions">
                        <button type="button" className="btn btn-ghost" onClick={() => setStep(1)}>
                            ← Back
                        </button>
                        <button
                            type="button"
                            className="btn btn-primary"
                            onClick={() => setStep(3)}
                            disabled={!profile.industry || !profile.businessType || !profile.state}
                        >
                            Continue →
                        </button>
                    </div>
                </div>
            )}

            {step === 3 && (
                <div className="form-grid">
                    {/* Team Size */}
                    <div className="form-group">
                        <label className="form-label">Number of Founders</label>
                        <input
                            type="number"
                            className="input"
                            min={1}
                            max={10}
                            value={profile.founders}
                            onChange={(e) => handleChange('founders', parseInt(e.target.value) || 1)}
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Current Employees</label>
                        <input
                            type="number"
                            className="input"
                            min={0}
                            value={profile.employees}
                            onChange={(e) => handleChange('employees', parseInt(e.target.value) || 0)}
                        />
                    </div>

                    {/* Budget */}
                    <div className="form-group form-grid-full">
                        <label className="form-label">Initial Budget</label>
                        <div className="budget-slider">
                            <div className="budget-display">{formatBudget(profile.budget)}</div>
                            <input
                                type="range"
                                className="range-slider"
                                min={100000}
                                max={50000000}
                                step={100000}
                                value={profile.budget}
                                onChange={(e) => handleChange('budget', parseInt(e.target.value))}
                            />
                            <div className="budget-labels">
                                <span>₹1 Lakh</span>
                                <span>₹5 Cr</span>
                            </div>
                        </div>
                    </div>

                    <div className="form-actions">
                        <button type="button" className="btn btn-ghost" onClick={() => setStep(2)}>
                            ← Back
                        </button>
                        <button type="submit" className="btn btn-primary btn-lg">
                            🚀 Get AI Recommendations
                        </button>
                    </div>
                </div>
            )}
        </form>
    );
}
