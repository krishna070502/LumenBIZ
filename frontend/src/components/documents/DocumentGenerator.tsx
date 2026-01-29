'use client';

import React, { useState } from 'react';

interface Template {
    type: string;
    name: string;
    description: string;
    required_fields: string[];
}

const TEMPLATES: Template[] = [
    {
        type: 'nda',
        name: 'Non-Disclosure Agreement',
        description: 'Standard NDA for protecting confidential business information',
        required_fields: ['disclosing_party_name', 'receiving_party_name', 'term_years'],
    },
    {
        type: 'service_agreement',
        name: 'Service Agreement',
        description: 'Contract for providing professional services',
        required_fields: ['provider_name', 'client_name', 'services_description', 'total_amount'],
    },
    {
        type: 'business_plan',
        name: 'Business Plan',
        description: 'Comprehensive business plan for startups and growing businesses',
        required_fields: ['company_name', 'executive_summary', 'industry', 'target_market'],
    },
    {
        type: 'mou',
        name: 'Memorandum of Understanding',
        description: 'MOU for business partnerships and collaborations',
        required_fields: ['party1_name', 'party2_name', 'purpose', 'duration'],
    },
    {
        type: 'roadmap_export',
        name: 'Business Roadmap',
        description: 'Export orchestration roadmap as a document',
        required_fields: ['business_name', 'goal'],
    },
];

const styles = {
    container: {
        padding: 'var(--spacing-lg)',
        maxWidth: '1000px',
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
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
        gap: 'var(--spacing-md)',
        marginBottom: 'var(--spacing-xl)',
    },
    templateCard: {
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-lg)',
        padding: 'var(--spacing-lg)',
        border: '1px solid var(--border-primary)',
        cursor: 'pointer',
        transition: 'all 0.2s',
    },
    templateCardActive: {
        borderColor: 'var(--color-primary-500)',
        background: 'linear-gradient(135deg, rgba(14, 165, 233, 0.1), rgba(217, 70, 239, 0.05))',
    },
    templateIcon: {
        fontSize: '2rem',
        marginBottom: 'var(--spacing-sm)',
    },
    templateName: {
        fontSize: '1rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
        marginBottom: 'var(--spacing-xs)',
    },
    templateDesc: {
        fontSize: '0.75rem',
        color: 'var(--text-tertiary)',
        lineHeight: 1.5,
    },
    form: {
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-lg)',
        padding: 'var(--spacing-xl)',
        border: '1px solid var(--border-primary)',
    },
    formTitle: {
        fontSize: '1.25rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
        marginBottom: 'var(--spacing-lg)',
    },
    fieldGrid: {
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))',
        gap: 'var(--spacing-md)',
        marginBottom: 'var(--spacing-lg)',
    },
    field: {
        marginBottom: 'var(--spacing-md)',
    },
    label: {
        display: 'block',
        fontSize: '0.75rem',
        fontWeight: 600,
        color: 'var(--text-secondary)',
        marginBottom: 'var(--spacing-xs)',
        textTransform: 'uppercase' as const,
    },
    input: {
        width: '100%',
        padding: 'var(--spacing-sm) var(--spacing-md)',
        background: 'var(--bg-tertiary)',
        border: '1px solid var(--border-primary)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--text-primary)',
        fontSize: '0.875rem',
    },
    textarea: {
        width: '100%',
        minHeight: '100px',
        padding: 'var(--spacing-sm) var(--spacing-md)',
        background: 'var(--bg-tertiary)',
        border: '1px solid var(--border-primary)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--text-primary)',
        fontSize: '0.875rem',
        resize: 'vertical' as const,
    },
    buttonRow: {
        display: 'flex',
        gap: 'var(--spacing-md)',
        justifyContent: 'flex-end',
    },
    button: {
        padding: 'var(--spacing-sm) var(--spacing-lg)',
        borderRadius: 'var(--radius-md)',
        fontSize: '0.875rem',
        fontWeight: 600,
        cursor: 'pointer',
        transition: 'all 0.2s',
        border: 'none',
    },
    buttonPrimary: {
        background: 'linear-gradient(135deg, var(--color-primary-500), var(--color-secondary-500))',
        color: 'white',
    },
    buttonSecondary: {
        background: 'var(--bg-tertiary)',
        color: 'var(--text-primary)',
        border: '1px solid var(--border-primary)',
    },
    preview: {
        marginTop: 'var(--spacing-xl)',
        background: 'var(--bg-primary)',
        borderRadius: 'var(--radius-lg)',
        padding: 'var(--spacing-xl)',
        border: '1px solid var(--border-primary)',
    },
    previewHeader: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 'var(--spacing-lg)',
    },
    previewTitle: {
        fontSize: '1.125rem',
        fontWeight: 600,
        color: 'var(--text-primary)',
    },
    previewContent: {
        fontFamily: 'monospace',
        fontSize: '0.8rem',
        lineHeight: 1.6,
        color: 'var(--text-secondary)',
        whiteSpace: 'pre-wrap' as const,
        maxHeight: '500px',
        overflow: 'auto',
    },
    badge: {
        display: 'inline-block',
        padding: '2px 8px',
        borderRadius: 'var(--radius-full)',
        fontSize: '0.625rem',
        fontWeight: 600,
        textTransform: 'uppercase' as const,
    },
    badgeSuccess: {
        background: 'rgba(34, 197, 94, 0.2)',
        color: 'var(--color-success-500)',
    },
    badgeWarning: {
        background: 'rgba(245, 158, 11, 0.2)',
        color: 'var(--color-warning-500)',
    },
};

const TEMPLATE_ICONS: Record<string, string> = {
    nda: '🔒',
    service_agreement: '📋',
    business_plan: '📊',
    mou: '🤝',
    roadmap_export: '🗺️',
};

export default function DocumentGenerator() {
    const [selectedTemplate, setSelectedTemplate] = useState<Template | null>(null);
    const [formData, setFormData] = useState<Record<string, string>>({});
    const [generatedDoc, setGeneratedDoc] = useState<string | null>(null);
    const [isGenerating, setIsGenerating] = useState(false);
    const [autoFill, setAutoFill] = useState(true);

    const handleTemplateSelect = (template: Template) => {
        setSelectedTemplate(template);
        setFormData({});
        setGeneratedDoc(null);
    };

    const handleFieldChange = (field: string, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const handleGenerate = async () => {
        if (!selectedTemplate) return;

        setIsGenerating(true);

        // Simulate API call for demo
        await new Promise(resolve => setTimeout(resolve, 1500));

        // Generate mock document
        const mockDoc = `# ${selectedTemplate.name.toUpperCase()}

**Generated:** ${new Date().toLocaleDateString()}

---

${Object.entries(formData).map(([k, v]) => `**${k.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}:** ${v || '[Auto-generated]'}`).join('\n\n')}

---

*This document was generated by LumenBiz AI.*
*For legal documents, always consult with a qualified attorney.*
`;

        setGeneratedDoc(mockDoc);
        setIsGenerating(false);
    };

    const handleDownload = () => {
        if (!generatedDoc || !selectedTemplate) return;

        const blob = new Blob([generatedDoc], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${selectedTemplate.type}_${Date.now()}.md`;
        a.click();
        URL.revokeObjectURL(url);
    };

    const formatFieldName = (field: string) => {
        return field.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    };

    return (
        <div style={styles.container}>
            {/* Header */}
            <div style={styles.header}>
                <h1 style={styles.title}>📄 Document Generator</h1>
                <p style={styles.subtitle}>
                    Generate professional business documents with AI assistance
                </p>
            </div>

            {/* Template Selection */}
            <div style={styles.grid}>
                {TEMPLATES.map(template => (
                    <div
                        key={template.type}
                        onClick={() => handleTemplateSelect(template)}
                        style={{
                            ...styles.templateCard,
                            ...(selectedTemplate?.type === template.type ? styles.templateCardActive : {}),
                        }}
                    >
                        <div style={styles.templateIcon}>
                            {TEMPLATE_ICONS[template.type] || '📄'}
                        </div>
                        <div style={styles.templateName}>{template.name}</div>
                        <div style={styles.templateDesc}>{template.description}</div>
                    </div>
                ))}
            </div>

            {/* Form */}
            {selectedTemplate && (
                <div style={styles.form}>
                    <div style={styles.formTitle}>
                        {TEMPLATE_ICONS[selectedTemplate.type]} {selectedTemplate.name}
                    </div>

                    <div style={styles.fieldGrid}>
                        {selectedTemplate.required_fields.map(field => (
                            <div key={field} style={styles.field}>
                                <label style={styles.label}>{formatFieldName(field)}</label>
                                {field.includes('description') || field.includes('summary') ? (
                                    <textarea
                                        style={styles.textarea}
                                        value={formData[field] || ''}
                                        onChange={e => handleFieldChange(field, e.target.value)}
                                        placeholder={`Enter ${formatFieldName(field).toLowerCase()}...`}
                                    />
                                ) : (
                                    <input
                                        type="text"
                                        style={styles.input}
                                        value={formData[field] || ''}
                                        onChange={e => handleFieldChange(field, e.target.value)}
                                        placeholder={`Enter ${formatFieldName(field).toLowerCase()}...`}
                                    />
                                )}
                            </div>
                        ))}
                    </div>

                    <div style={{ marginBottom: 'var(--spacing-lg)', display: 'flex', alignItems: 'center', gap: 'var(--spacing-sm)' }}>
                        <input
                            type="checkbox"
                            id="autoFill"
                            checked={autoFill}
                            onChange={e => setAutoFill(e.target.checked)}
                        />
                        <label htmlFor="autoFill" style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                            Use AI to auto-fill missing fields
                        </label>
                    </div>

                    <div style={styles.buttonRow}>
                        <button
                            onClick={() => setSelectedTemplate(null)}
                            style={{ ...styles.button, ...styles.buttonSecondary }}
                        >
                            Cancel
                        </button>
                        <button
                            onClick={handleGenerate}
                            disabled={isGenerating}
                            style={{ ...styles.button, ...styles.buttonPrimary, opacity: isGenerating ? 0.7 : 1 }}
                        >
                            {isGenerating ? '⏳ Generating...' : '✨ Generate Document'}
                        </button>
                    </div>
                </div>
            )}

            {/* Preview */}
            {generatedDoc && (
                <div style={styles.preview}>
                    <div style={styles.previewHeader}>
                        <div>
                            <span style={styles.previewTitle}>Generated Document</span>
                            <span style={{ ...styles.badge, ...styles.badgeSuccess, marginLeft: 'var(--spacing-sm)' }}>
                                Complete
                            </span>
                        </div>
                        <div style={{ display: 'flex', gap: 'var(--spacing-sm)' }}>
                            <button
                                onClick={() => navigator.clipboard.writeText(generatedDoc)}
                                style={{ ...styles.button, ...styles.buttonSecondary, padding: 'var(--spacing-xs) var(--spacing-sm)' }}
                            >
                                📋 Copy
                            </button>
                            <button
                                onClick={handleDownload}
                                style={{ ...styles.button, ...styles.buttonPrimary, padding: 'var(--spacing-xs) var(--spacing-sm)' }}
                            >
                                ⬇️ Download
                            </button>
                        </div>
                    </div>
                    <pre style={styles.previewContent}>{generatedDoc}</pre>
                </div>
            )}
        </div>
    );
}
