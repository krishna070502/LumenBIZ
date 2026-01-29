"""
USA Knowledge Module.

Business knowledge for United States including:
- Entity types (C-Corp, S-Corp, LLC, etc.)
- Federal and state tax considerations
- Delaware incorporation specifics
- SEC and regulatory compliance
"""

from typing import Dict, Any, List

from app.knowledge.base import (
    KnowledgeModule,
    EntityType,
    TaxInfo,
    ComplianceRequirement,
    register_module,
)


class USAKnowledgeModule(KnowledgeModule):
    """Knowledge module for United States of America."""
    
    @property
    def country_code(self) -> str:
        return "US"
    
    @property
    def country_name(self) -> str:
        return "United States of America"
    
    @property
    def currency(self) -> str:
        return "USD"
    
    @property
    def currency_symbol(self) -> str:
        return "$"
    
    def get_entity_types(self) -> List[EntityType]:
        return [
            EntityType(
                code="C_CORP",
                name="C Corporation",
                description="Standard corporation, separate tax entity. Best for VC funding and going public.",
                min_capital=None,
                max_shareholders=None,
                liability="limited",
                regulatory_body="State Secretary of State",
            ),
            EntityType(
                code="S_CORP",
                name="S Corporation",
                description="Pass-through taxation, limited to 100 US shareholders. Good for small businesses.",
                min_capital=None,
                max_shareholders=100,
                liability="limited",
                regulatory_body="State Secretary of State + IRS",
            ),
            EntityType(
                code="LLC",
                name="Limited Liability Company",
                description="Flexible structure, pass-through taxation by default. Most popular for small businesses.",
                min_capital=None,
                max_shareholders=None,
                liability="limited",
                regulatory_body="State Secretary of State",
            ),
            EntityType(
                code="LP",
                name="Limited Partnership",
                description="General partners manage, limited partners invest. Common in real estate and funds.",
                min_capital=None,
                max_shareholders=None,
                liability="mixed",
                regulatory_body="State Secretary of State",
            ),
            EntityType(
                code="SOLE_PROP",
                name="Sole Proprietorship",
                description="Simplest form, no separate entity. Owner has unlimited personal liability.",
                min_capital=None,
                max_shareholders=1,
                liability="unlimited",
                regulatory_body=None,
            ),
            EntityType(
                code="BENEFIT_CORP",
                name="Benefit Corporation",
                description="For-profit with social/environmental mission. Legal protection for mission-driven decisions.",
                min_capital=None,
                max_shareholders=None,
                liability="limited",
                regulatory_body="State Secretary of State",
            ),
        ]
    
    def get_tax_structure(self) -> List[TaxInfo]:
        return [
            TaxInfo(
                tax_type="Federal Corporate Tax",
                rate=21.0,
                description="Flat 21% federal corporate income tax",
                threshold=None,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="State Corporate Tax",
                rate=8.84,
                description="Varies by state (example: California). Some states have no corporate tax.",
                threshold=None,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="Self-Employment Tax",
                rate=15.3,
                description="Social Security (12.4%) + Medicare (2.9%) for self-employed",
                threshold=160200,  # SS wage base 2023
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="Federal Payroll Tax",
                rate=7.65,
                description="Employer portion of FICA (Social Security + Medicare)",
                threshold=None,
                filing_frequency="quarterly",
            ),
            TaxInfo(
                tax_type="Delaware Franchise Tax",
                rate=0.0,
                description="Annual fee based on shares/assets, minimum $175",
                threshold=175,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="Sales Tax",
                rate=7.25,
                description="Varies by state/locality (example: California). Some states have no sales tax.",
                threshold=None,
                filing_frequency="monthly/quarterly",
            ),
        ]
    
    def get_compliance_requirements(self, entity_type: str) -> List[ComplianceRequirement]:
        base_requirements = [
            ComplianceRequirement(
                name="EIN Registration",
                description="Employer Identification Number from IRS",
                frequency="one-time",
                category="registration",
                authority="Internal Revenue Service (IRS)",
            ),
            ComplianceRequirement(
                name="Federal Tax Return",
                description="Annual income tax filing (Form 1120, 1120-S, or 1065)",
                frequency="annual",
                category="filing",
                authority="Internal Revenue Service (IRS)",
                penalty_for_non_compliance="5% per month up to 25%",
            ),
            ComplianceRequirement(
                name="State Tax Registration",
                description="Register for state taxes in operating states",
                frequency="one-time",
                category="registration",
                authority="State Tax Authority",
            ),
            ComplianceRequirement(
                name="Annual Report",
                description="File annual report with state (varies by state)",
                frequency="annual",
                category="filing",
                authority="State Secretary of State",
            ),
            ComplianceRequirement(
                name="Beneficial Ownership (BOI)",
                description="Report beneficial owners to FinCEN (from 2024)",
                frequency="one-time",
                category="registration",
                authority="Financial Crimes Enforcement Network",
            ),
        ]
        
        if entity_type in ["C_CORP", "S_CORP"]:
            base_requirements.extend([
                ComplianceRequirement(
                    name="Board Meetings",
                    description="Hold annual shareholders and directors meetings",
                    frequency="annual",
                    category="reporting",
                    authority="State law requirement",
                ),
                ComplianceRequirement(
                    name="Corporate Minutes",
                    description="Maintain records of board decisions",
                    frequency="ongoing",
                    category="reporting",
                    authority="State law requirement",
                ),
            ])
        
        if entity_type == "C_CORP":
            base_requirements.append(
                ComplianceRequirement(
                    name="Delaware Franchise Tax",
                    description="Annual franchise tax if incorporated in Delaware",
                    frequency="annual",
                    category="filing",
                    authority="Delaware Division of Corporations",
                    penalty_for_non_compliance="$200 late fee + interest",
                )
            )
        
        return base_requirements
    
    def get_registration_steps(self, entity_type: str) -> List[Dict[str, Any]]:
        if entity_type == "C_CORP":
            return [
                {"step": 1, "title": "Choose State", "description": "Select incorporation state (Delaware popular for VC)", "time": "1 day", "cost": "Varies"},
                {"step": 2, "title": "Name Search", "description": "Ensure name is available in chosen state", "time": "1 day", "cost": "Free-$50"},
                {"step": 3, "title": "Registered Agent", "description": "Appoint registered agent in incorporation state", "time": "1 day", "cost": "$100-300/year"},
                {"step": 4, "title": "File Certificate", "description": "File Certificate of Incorporation with state", "time": "1-5 days", "cost": "$100-500"},
                {"step": 5, "title": "Bylaws & Board", "description": "Adopt bylaws, appoint initial directors", "time": "1-2 days", "cost": "Legal fees"},
                {"step": 6, "title": "Issue Stock", "description": "Authorize and issue initial shares", "time": "1-2 days", "cost": "Legal fees"},
                {"step": 7, "title": "EIN", "description": "Obtain Employer Identification Number from IRS", "time": "1 day", "cost": "Free"},
                {"step": 8, "title": "Bank Account", "description": "Open business bank account", "time": "1-5 days", "cost": "Varies"},
                {"step": 9, "title": "Foreign Qualify", "description": "Register in states where you do business", "time": "1-2 weeks", "cost": "$100-500 per state"},
            ]
        elif entity_type == "LLC":
            return [
                {"step": 1, "title": "Choose State", "description": "Select formation state (often where you operate)", "time": "1 day", "cost": "Varies"},
                {"step": 2, "title": "Name Search", "description": "Verify LLC name availability", "time": "1 day", "cost": "Free-$50"},
                {"step": 3, "title": "Registered Agent", "description": "Designate registered agent", "time": "1 day", "cost": "$100-300/year"},
                {"step": 4, "title": "Articles of Organization", "description": "File formation documents with state", "time": "1-5 days", "cost": "$50-500"},
                {"step": 5, "title": "Operating Agreement", "description": "Draft and sign operating agreement", "time": "1-3 days", "cost": "Legal fees or DIY"},
                {"step": 6, "title": "EIN", "description": "Obtain EIN from IRS", "time": "1 day", "cost": "Free"},
                {"step": 7, "title": "Bank Account", "description": "Open business account", "time": "1-5 days", "cost": "Varies"},
            ]
        return []
    
    def get_regulatory_context(self) -> str:
        return """
USA BUSINESS REGULATORY CONTEXT

Entity Types:
- C Corporation: Standard corporation, double taxation (corporate + dividend), best for VC funding
- S Corporation: Pass-through taxation, limited to 100 US shareholders
- LLC: Flexible, default pass-through taxation, can elect corporate taxation
- LP/LLP: Used for investment funds, real estate partnerships

Popular Incorporation States:
- Delaware: Most popular for C-Corps, business-friendly courts, no state tax on out-of-state income
- Wyoming: No state income tax, strong privacy, good for LLCs
- Nevada: No state corporate tax, strong privacy
- Home State: Often best for small businesses to avoid foreign qualification

Federal Tax Structure:
- C-Corp: 21% flat federal rate
- Pass-through entities: Taxed at individual rates (up to 37%)
- QSBS: Qualified Small Business Stock can have 0% capital gains

Key Compliance:
- Federal: Form 1120 (C-Corp), 1120-S (S-Corp), 1065 (Partnership), Schedule C (Sole Prop)
- State: Annual reports, franchise taxes, foreign qualification
- Employment: W-2 for employees, 1099 for contractors

Startup Considerations:
- Delaware C-Corp is standard for VC-backed startups
- 83(b) election for founder stock
- Stock option plans (ISO/NSO)
- SAFE/Convertible Notes for early funding

Currency: US Dollar (USD, $)
Financial Year: Calendar or Fiscal (elected)
"""


# Register the module
usa_module = USAKnowledgeModule()
register_module(usa_module)
