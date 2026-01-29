"""
UAE Knowledge Module.

Business knowledge for United Arab Emirates including:
- Free Zone vs Mainland companies
- VAT structure
- Visa and immigration considerations
- Emirates-specific regulations
"""

from typing import Dict, Any, List

from app.knowledge.base import (
    KnowledgeModule,
    EntityType,
    TaxInfo,
    ComplianceRequirement,
    register_module,
)


class UAEKnowledgeModule(KnowledgeModule):
    """Knowledge module for United Arab Emirates."""
    
    @property
    def country_code(self) -> str:
        return "AE"
    
    @property
    def country_name(self) -> str:
        return "United Arab Emirates"
    
    @property
    def currency(self) -> str:
        return "AED"
    
    @property
    def currency_symbol(self) -> str:
        return "د.إ"
    
    def get_entity_types(self) -> List[EntityType]:
        return [
            EntityType(
                code="FREE_ZONE_LLC",
                name="Free Zone LLC",
                description="100% foreign ownership, tax benefits, but cannot trade directly in UAE mainland.",
                min_capital=None,
                max_shareholders=50,
                liability="limited",
                regulatory_body="Respective Free Zone Authority",
            ),
            EntityType(
                code="MAINLAND_LLC",
                name="Mainland LLC",
                description="Can trade anywhere in UAE, requires local sponsor (51% or service agent arrangement).",
                min_capital=300000,
                max_shareholders=50,
                liability="limited",
                regulatory_body="Department of Economic Development (DED)",
            ),
            EntityType(
                code="BRANCH_OFFICE",
                name="Branch Office",
                description="Branch of foreign company, same legal identity as parent.",
                min_capital=None,
                max_shareholders=None,
                liability="parent company",
                regulatory_body="Ministry of Economy",
            ),
            EntityType(
                code="PROFESSIONAL_LICENSE",
                name="Professional/Service License",
                description="For professional services like consulting, 100% foreign ownership allowed.",
                min_capital=None,
                max_shareholders=1,
                liability="limited",
                regulatory_body="Department of Economic Development (DED)",
            ),
            EntityType(
                code="OFFSHORE",
                name="Offshore Company",
                description="For holding and international business, cannot operate within UAE.",
                min_capital=None,
                max_shareholders=50,
                liability="limited",
                regulatory_body="JAFZA/RAK ICC",
            ),
        ]
    
    def get_tax_structure(self) -> List[TaxInfo]:
        return [
            TaxInfo(
                tax_type="Corporate Tax",
                rate=9.0,
                description="9% on profits above AED 375,000 (introduced 2023)",
                threshold=375000,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="VAT",
                rate=5.0,
                description="Value Added Tax on goods and services",
                threshold=375000,
                filing_frequency="quarterly",
            ),
            TaxInfo(
                tax_type="Personal Income Tax",
                rate=0.0,
                description="No personal income tax in UAE",
                threshold=None,
                filing_frequency="none",
            ),
            TaxInfo(
                tax_type="Excise Tax",
                rate=50.0,
                description="On specific goods (tobacco 100%, energy drinks 100%, carbonated drinks 50%)",
                threshold=None,
                filing_frequency="monthly",
            ),
        ]
    
    def get_compliance_requirements(self, entity_type: str) -> List[ComplianceRequirement]:
        base_requirements = [
            ComplianceRequirement(
                name="Trade License Renewal",
                description="Annual renewal of business license",
                frequency="annual",
                category="renewal",
                authority="DED or Free Zone Authority",
                penalty_for_non_compliance="Fine + business suspension",
            ),
            ComplianceRequirement(
                name="Corporate Tax Registration",
                description="Register with Federal Tax Authority for corporate tax",
                frequency="one-time",
                category="registration",
                authority="Federal Tax Authority (FTA)",
            ),
            ComplianceRequirement(
                name="Corporate Tax Return",
                description="Annual filing within 9 months of financial year end",
                frequency="annual",
                category="filing",
                authority="Federal Tax Authority (FTA)",
            ),
            ComplianceRequirement(
                name="VAT Registration",
                description="Mandatory if taxable supplies exceed AED 375,000",
                frequency="one-time",
                category="registration",
                authority="Federal Tax Authority (FTA)",
            ),
            ComplianceRequirement(
                name="VAT Returns",
                description="Quarterly filing of VAT returns",
                frequency="quarterly",
                category="filing",
                authority="Federal Tax Authority (FTA)",
                penalty_for_non_compliance="AED 1,000 - 20,000",
            ),
            ComplianceRequirement(
                name="Economic Substance Regulations (ESR)",
                description="Demonstrate economic substance for relevant activities",
                frequency="annual",
                category="reporting",
                authority="Ministry of Finance",
            ),
            ComplianceRequirement(
                name="Ultimate Beneficial Owner (UBO)",
                description="Register beneficial owners with authorities",
                frequency="one-time",
                category="registration",
                authority="DED or Free Zone Authority",
            ),
        ]
        
        if entity_type in ["MAINLAND_LLC", "FREE_ZONE_LLC"]:
            base_requirements.append(
                ComplianceRequirement(
                    name="Establishment Card",
                    description="Register with Ministry of Human Resources",
                    frequency="annual",
                    category="renewal",
                    authority="MOHRE",
                )
            )
        
        return base_requirements
    
    def get_registration_steps(self, entity_type: str) -> List[Dict[str, Any]]:
        if entity_type == "FREE_ZONE_LLC":
            return [
                {"step": 1, "title": "Choose Free Zone", "description": "Select appropriate free zone based on activity (DMCC, JAFZA, DIFC, etc.)", "time": "1-2 days", "cost": "Varies"},
                {"step": 2, "title": "Trade Name Reservation", "description": "Reserve company name with the free zone", "time": "1-2 days", "cost": "AED 500-1,000"},
                {"step": 3, "title": "License Application", "description": "Submit application with required documents", "time": "3-5 days", "cost": "AED 15,000-50,000"},
                {"step": 4, "title": "Office Space", "description": "Lease flexi-desk or office space (mandatory)", "time": "1-2 days", "cost": "AED 10,000-100,000/year"},
                {"step": 5, "title": "Visa Allocation", "description": "Obtain investor/employment visa allocation", "time": "3-5 days", "cost": "AED 3,000-5,000 per visa"},
                {"step": 6, "title": "Bank Account", "description": "Open corporate bank account", "time": "2-4 weeks", "cost": "Varies"},
            ]
        elif entity_type == "MAINLAND_LLC":
            return [
                {"step": 1, "title": "Initial Approval", "description": "Get initial approval from DED", "time": "1-2 days", "cost": "AED 1,000"},
                {"step": 2, "title": "Trade Name Registration", "description": "Reserve and register company name", "time": "1-2 days", "cost": "AED 500"},
                {"step": 3, "title": "MOA Drafting", "description": "Prepare Memorandum of Association", "time": "2-3 days", "cost": "AED 2,000-5,000"},
                {"step": 4, "title": "Local Sponsor Agreement", "description": "Arrange local service agent or partner", "time": "Varies", "cost": "AED 15,000-30,000/year"},
                {"step": 5, "title": "Trade License", "description": "Obtain trade license from DED", "time": "3-5 days", "cost": "AED 10,000-30,000"},
                {"step": 6, "title": "Office Lease & Ejari", "description": "Lease office and register with Ejari", "time": "1-2 weeks", "cost": "Varies"},
                {"step": 7, "title": "Establishment Card", "description": "Labor card for visa quota", "time": "3-5 days", "cost": "AED 2,000"},
            ]
        return []
    
    def get_regulatory_context(self) -> str:
        return """
UAE BUSINESS REGULATORY CONTEXT

Entity Types:
- Free Zone Company: 100% foreign ownership, tax benefits, limited to free zone/export
- Mainland LLC: Trade anywhere in UAE, traditionally needed local sponsor (now 100% ownership for most activities)
- Professional License: 100% ownership for service/consulting businesses
- Offshore: Holding companies, cannot operate in UAE

Key Free Zones:
- DMCC (Dubai): Commodities, trading
- DIFC (Dubai): Financial services
- JAFZA (Dubai): Manufacturing, logistics
- ADGM (Abu Dhabi): Financial services
- RAK ICC: Offshore companies

Tax Structure:
- Corporate Tax: 9% on profits above AED 375,000 (from 2023)
- VAT: 5% standard rate
- No personal income tax
- Free zones may have 0% corporate tax for qualifying activities

Key Compliance:
- Trade License: Annual renewal
- VAT Returns: Quarterly (if registered)
- Corporate Tax: Annual filing
- ESR: Economic Substance Regulations
- AML/UBO: Beneficial ownership registration

Visa Considerations:
- Investor visa: Linked to company sponsorship
- Employment visa: Company must sponsor employees
- Golden Visa: 10-year visa for investors, entrepreneurs

Currency: UAE Dirham (AED, د.إ)
Financial Year: Flexible (often Jan-Dec or Apr-Mar)
"""


# Register the module
uae_module = UAEKnowledgeModule()
register_module(uae_module)
