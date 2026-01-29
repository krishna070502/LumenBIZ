"""
Document Templates for LumenBiz.

Pre-defined templates for common business documents:
- Contracts (NDA, Service Agreement, Partnership)
- Business Plans
- GST Filing Drafts
- MOU Templates
"""

from typing import Dict, Any
from enum import Enum


class DocumentType(str, Enum):
    """Supported document types."""
    NDA = "nda"
    SERVICE_AGREEMENT = "service_agreement"
    PARTNERSHIP_DEED = "partnership_deed"
    EMPLOYMENT_OFFER = "employment_offer"
    BUSINESS_PLAN = "business_plan"
    EXECUTIVE_SUMMARY = "executive_summary"
    GST_REGISTRATION = "gst_registration"
    MOU = "mou"
    ROADMAP_EXPORT = "roadmap_export"


# Document Templates with placeholders
TEMPLATES: Dict[DocumentType, Dict[str, Any]] = {
    DocumentType.NDA: {
        "name": "Non-Disclosure Agreement",
        "description": "Standard NDA for protecting confidential business information",
        "sections": ["parties", "definitions", "obligations", "term", "remedies", "general"],
        "template": """
# NON-DISCLOSURE AGREEMENT

**Date:** {{date}}

## PARTIES

**Disclosing Party:** {{disclosing_party_name}}
Address: {{disclosing_party_address}}

**Receiving Party:** {{receiving_party_name}}
Address: {{receiving_party_address}}

## 1. DEFINITIONS

"Confidential Information" means any information disclosed by the Disclosing Party to the Receiving Party, 
including but not limited to: {{confidential_info_types}}

## 2. OBLIGATIONS OF RECEIVING PARTY

The Receiving Party agrees to:
- Hold the Confidential Information in strict confidence
- Not disclose the Confidential Information to any third parties without prior written consent
- Use the Confidential Information solely for {{permitted_purpose}}
- Take reasonable measures to protect the confidentiality of the information

## 3. TERM

This Agreement shall remain in effect for a period of {{term_years}} years from the date of execution.

## 4. EXCLUSIONS

Confidential Information does not include information that:
- Is or becomes publicly available without breach of this Agreement
- Was known to the Receiving Party prior to disclosure
- Is independently developed by the Receiving Party

## 5. RETURN OF INFORMATION

Upon termination of this Agreement, the Receiving Party shall return or destroy all Confidential Information.

## 6. GOVERNING LAW

This Agreement shall be governed by the laws of {{jurisdiction}}.

---

**DISCLOSING PARTY**

Signature: _________________________
Name: {{disclosing_party_signatory}}
Date: {{date}}

**RECEIVING PARTY**

Signature: _________________________
Name: {{receiving_party_signatory}}
Date: {{date}}
""",
        "required_fields": [
            "disclosing_party_name", "disclosing_party_address",
            "receiving_party_name", "receiving_party_address",
            "confidential_info_types", "permitted_purpose",
            "term_years", "jurisdiction",
            "disclosing_party_signatory", "receiving_party_signatory"
        ],
    },
    
    DocumentType.SERVICE_AGREEMENT: {
        "name": "Service Agreement",
        "description": "Contract for providing professional services",
        "sections": ["parties", "services", "payment", "term", "termination", "liability"],
        "template": """
# SERVICE AGREEMENT

**Agreement Date:** {{date}}

## PARTIES

**Service Provider:** {{provider_name}}
{{provider_type}} | {{provider_registration}}
Address: {{provider_address}}

**Client:** {{client_name}}
Address: {{client_address}}

## 1. SERVICES

The Service Provider agrees to provide the following services:

{{services_description}}

### Deliverables:
{{deliverables}}

### Timeline:
- Start Date: {{start_date}}
- Expected Completion: {{end_date}}

## 2. COMPENSATION

**Total Fee:** ₹{{total_amount}}

**Payment Schedule:**
{{payment_schedule}}

**Payment Terms:** Payment due within {{payment_terms_days}} days of invoice.

## 3. INTELLECTUAL PROPERTY

{{ip_ownership_clause}}

## 4. CONFIDENTIALITY

Both parties agree to maintain the confidentiality of proprietary information shared during the engagement.

## 5. TERMINATION

Either party may terminate this Agreement with {{notice_period}} days written notice.

## 6. LIMITATION OF LIABILITY

{{liability_clause}}

## 7. GOVERNING LAW

This Agreement shall be governed by the laws of India, with jurisdiction in {{jurisdiction}}.

---

**SERVICE PROVIDER**

Signature: _________________________
Name: {{provider_signatory}}
Designation: {{provider_designation}}
Date: {{date}}

**CLIENT**

Signature: _________________________
Name: {{client_signatory}}
Designation: {{client_designation}}
Date: {{date}}
""",
        "required_fields": [
            "provider_name", "provider_type", "provider_registration", "provider_address",
            "client_name", "client_address",
            "services_description", "deliverables",
            "start_date", "end_date",
            "total_amount", "payment_schedule", "payment_terms_days",
            "ip_ownership_clause", "notice_period", "liability_clause", "jurisdiction",
            "provider_signatory", "provider_designation",
            "client_signatory", "client_designation"
        ],
    },
    
    DocumentType.BUSINESS_PLAN: {
        "name": "Business Plan",
        "description": "Comprehensive business plan for startups and growing businesses",
        "sections": [
            "executive_summary", "company_description", "market_analysis",
            "organization", "products_services", "marketing_strategy",
            "financial_projections", "funding_requirements"
        ],
        "template": """
# BUSINESS PLAN

## {{company_name}}

**Prepared:** {{date}}
**Version:** {{version}}

---

## EXECUTIVE SUMMARY

{{executive_summary}}

### Mission Statement
{{mission_statement}}

### Vision
{{vision_statement}}

### Key Highlights
- **Industry:** {{industry}}
- **Target Market:** {{target_market}}
- **Unique Value Proposition:** {{uvp}}
- **Funding Required:** ₹{{funding_required}}

---

## 1. COMPANY DESCRIPTION

### Business Overview
{{business_overview}}

### Legal Structure
- **Entity Type:** {{entity_type}}
- **Registration Status:** {{registration_status}}
- **Location:** {{location}}

### Founders
{{founders_info}}

---

## 2. MARKET ANALYSIS

### Industry Overview
{{industry_overview}}

### Target Market
- **Primary Segment:** {{primary_segment}}
- **Market Size:** {{market_size}}
- **Growth Rate:** {{growth_rate}}

### Competitive Analysis
{{competitive_analysis}}

### SWOT Analysis
**Strengths:** {{strengths}}
**Weaknesses:** {{weaknesses}}
**Opportunities:** {{opportunities}}
**Threats:** {{threats}}

---

## 3. PRODUCTS/SERVICES

{{products_services_description}}

### Pricing Strategy
{{pricing_strategy}}

### Revenue Model
{{revenue_model}}

---

## 4. MARKETING STRATEGY

### Customer Acquisition
{{customer_acquisition}}

### Marketing Channels
{{marketing_channels}}

### Growth Strategy
{{growth_strategy}}

---

## 5. OPERATIONS PLAN

{{operations_plan}}

### Key Milestones
{{milestones}}

---

## 6. FINANCIAL PROJECTIONS

### Revenue Forecast (3 Years)
{{revenue_forecast}}

### Cost Structure
{{cost_structure}}

### Break-even Analysis
{{breakeven_analysis}}

### Key Financial Metrics
- **Projected Year 1 Revenue:** ₹{{year1_revenue}}
- **Projected Year 3 Revenue:** ₹{{year3_revenue}}
- **Gross Margin:** {{gross_margin}}%

---

## 7. FUNDING REQUIREMENTS

### Capital Needed
₹{{total_funding}} over {{funding_period}}

### Use of Funds
{{use_of_funds}}

### Exit Strategy
{{exit_strategy}}

---

## APPENDIX

{{appendix}}
""",
        "required_fields": [
            "company_name", "version", "executive_summary",
            "mission_statement", "vision_statement",
            "industry", "target_market", "uvp", "funding_required"
        ],
    },
    
    DocumentType.ROADMAP_EXPORT: {
        "name": "Business Roadmap",
        "description": "Export orchestration roadmap as a document",
        "sections": ["summary", "steps", "next_actions", "timeline"],
        "template": """
# BUSINESS ROADMAP

## {{business_name}}

**Generated:** {{date}}
**Goal:** {{goal}}

---

## EXECUTIVE SUMMARY

{{summary}}

---

## ACTION STEPS

{{steps}}

---

## IMMEDIATE NEXT ACTIONS

{{next_actions}}

---

## ESTIMATED TIMELINE

{{timeline}}

---

## IMPORTANT NOTICES

{{disclaimers}}

---

*Generated by LumenBiz AI Business Advisor*
""",
        "required_fields": ["business_name", "goal", "summary", "steps"],
    },
    
    DocumentType.MOU: {
        "name": "Memorandum of Understanding",
        "description": "MOU for business partnerships and collaborations",
        "sections": ["parties", "purpose", "responsibilities", "term", "general"],
        "template": """
# MEMORANDUM OF UNDERSTANDING

**Date:** {{date}}

## BETWEEN

**First Party:** {{party1_name}}
{{party1_description}}

**AND**

**Second Party:** {{party2_name}}
{{party2_description}}

---

## 1. PURPOSE

This Memorandum of Understanding sets forth the terms and understanding between 
{{party1_name}} and {{party2_name}} to:

{{purpose}}

---

## 2. SCOPE OF COLLABORATION

{{scope}}

---

## 3. RESPONSIBILITIES

### {{party1_name}} shall:
{{party1_responsibilities}}

### {{party2_name}} shall:
{{party2_responsibilities}}

---

## 4. FINANCIAL ARRANGEMENTS

{{financial_arrangements}}

---

## 5. TERM AND TERMINATION

- **Effective Date:** {{effective_date}}
- **Duration:** {{duration}}
- **Termination Notice:** {{termination_notice}}

---

## 6. CONFIDENTIALITY

Both parties agree to maintain confidentiality of all shared information.

---

## 7. NON-BINDING NATURE

This MOU represents a statement of intent and does not create legally binding obligations.

---

**FIRST PARTY**

Signature: _________________________
Name: {{party1_signatory}}
Designation: {{party1_designation}}
Date: {{date}}

**SECOND PARTY**

Signature: _________________________
Name: {{party2_signatory}}
Designation: {{party2_designation}}
Date: {{date}}
""",
        "required_fields": [
            "party1_name", "party1_description", "party2_name", "party2_description",
            "purpose", "scope",
            "party1_responsibilities", "party2_responsibilities",
            "financial_arrangements", "effective_date", "duration", "termination_notice",
            "party1_signatory", "party1_designation",
            "party2_signatory", "party2_designation"
        ],
    },
}


def get_template(doc_type: DocumentType) -> Dict[str, Any]:
    """Get template configuration for a document type."""
    return TEMPLATES.get(doc_type, {})


def get_all_template_types() -> list:
    """Get list of all available document types."""
    return [
        {
            "type": dt.value,
            "name": TEMPLATES[dt]["name"],
            "description": TEMPLATES[dt]["description"],
            "required_fields": TEMPLATES[dt]["required_fields"],
        }
        for dt in DocumentType
        if dt in TEMPLATES
    ]
