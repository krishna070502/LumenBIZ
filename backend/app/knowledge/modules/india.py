"""
India Knowledge Module.

Comprehensive business knowledge for India including:
- Entity types (Private Limited, LLP, OPC, etc.)
- GST and Income Tax structures
- MCA and other regulatory compliance
- State-specific considerations
"""

from typing import Dict, Any, List

from app.knowledge.base import (
    KnowledgeModule,
    EntityType,
    TaxInfo,
    ComplianceRequirement,
    register_module,
)


class IndiaKnowledgeModule(KnowledgeModule):
    """Knowledge module for India."""
    
    @property
    def country_code(self) -> str:
        return "IN"
    
    @property
    def country_name(self) -> str:
        return "India"
    
    @property
    def currency(self) -> str:
        return "INR"
    
    @property
    def currency_symbol(self) -> str:
        return "₹"
    
    def get_entity_types(self) -> List[EntityType]:
        return [
            EntityType(
                code="PVT_LTD",
                name="Private Limited Company",
                description="Most popular for startups. Limited liability, separate legal entity, can raise funding.",
                min_capital=100000,
                max_shareholders=200,
                liability="limited",
                regulatory_body="Ministry of Corporate Affairs (MCA)",
            ),
            EntityType(
                code="LLP",
                name="Limited Liability Partnership",
                description="Combines partnership flexibility with limited liability. Good for professional services.",
                min_capital=None,
                max_shareholders=None,
                liability="limited",
                regulatory_body="Ministry of Corporate Affairs (MCA)",
            ),
            EntityType(
                code="OPC",
                name="One Person Company",
                description="Single shareholder company with limited liability. Ideal for solo entrepreneurs.",
                min_capital=100000,
                max_shareholders=1,
                liability="limited",
                regulatory_body="Ministry of Corporate Affairs (MCA)",
            ),
            EntityType(
                code="PARTNERSHIP",
                name="Partnership Firm",
                description="Traditional partnership with unlimited liability. Simple to form.",
                min_capital=None,
                max_shareholders=20,
                liability="unlimited",
                regulatory_body="Registrar of Firms",
            ),
            EntityType(
                code="PROPRIETORSHIP",
                name="Sole Proprietorship",
                description="Simplest form, no separate legal entity. Owner has unlimited liability.",
                min_capital=None,
                max_shareholders=1,
                liability="unlimited",
                regulatory_body=None,
            ),
        ]
    
    def get_tax_structure(self) -> List[TaxInfo]:
        return [
            TaxInfo(
                tax_type="GST",
                rate=18.0,
                description="Goods and Services Tax - standard rate for most services",
                threshold=2000000,  # 20 lakh
                filing_frequency="monthly/quarterly",
            ),
            TaxInfo(
                tax_type="Corporate Tax (Domestic)",
                rate=25.0,
                description="For companies with turnover up to ₹400 crore",
                threshold=None,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="Corporate Tax (New Regime)",
                rate=22.0,
                description="Optional lower rate without exemptions (effective ~25.17% with surcharge)",
                threshold=None,
                filing_frequency="annual",
            ),
            TaxInfo(
                tax_type="TDS (Salary)",
                rate=10.0,
                description="Tax Deducted at Source on salaries (varies by slab)",
                threshold=250000,
                filing_frequency="monthly",
            ),
            TaxInfo(
                tax_type="TDS (Professional Services)",
                rate=10.0,
                description="TDS on payments to professionals and contractors",
                threshold=30000,
                filing_frequency="monthly",
            ),
        ]
    
    def get_compliance_requirements(self, entity_type: str) -> List[ComplianceRequirement]:
        base_requirements = [
            ComplianceRequirement(
                name="GST Registration",
                description="Mandatory if turnover exceeds ₹20 lakh (₹10 lakh for special category states)",
                frequency="one-time",
                category="registration",
                authority="GST Network (GSTN)",
            ),
            ComplianceRequirement(
                name="GST Returns (GSTR-3B)",
                description="Monthly summary return of outward and inward supplies",
                frequency="monthly",
                category="filing",
                authority="GST Network (GSTN)",
                penalty_for_non_compliance="₹50/day up to ₹10,000",
            ),
            ComplianceRequirement(
                name="Income Tax Return",
                description="Annual filing of income and tax computation",
                frequency="annual",
                category="filing",
                authority="Income Tax Department",
                penalty_for_non_compliance="Up to ₹10,000",
            ),
            ComplianceRequirement(
                name="TDS Returns",
                description="Quarterly filing of tax deducted at source",
                frequency="quarterly",
                category="filing",
                authority="Income Tax Department",
            ),
        ]
        
        if entity_type in ["PVT_LTD", "OPC"]:
            base_requirements.extend([
                ComplianceRequirement(
                    name="Annual Return (MGT-7)",
                    description="Annual report filed with MCA",
                    frequency="annual",
                    category="filing",
                    authority="Ministry of Corporate Affairs",
                    penalty_for_non_compliance="₹100/day up to ₹50,000",
                ),
                ComplianceRequirement(
                    name="Financial Statements (AOC-4)",
                    description="Balance sheet and P&L filing",
                    frequency="annual",
                    category="filing",
                    authority="Ministry of Corporate Affairs",
                ),
                ComplianceRequirement(
                    name="Board Meetings",
                    description="Minimum 4 board meetings per year",
                    frequency="quarterly",
                    category="reporting",
                    authority="Ministry of Corporate Affairs",
                ),
                ComplianceRequirement(
                    name="Statutory Audit",
                    description="Mandatory audit by Chartered Accountant",
                    frequency="annual",
                    category="reporting",
                    authority="Ministry of Corporate Affairs",
                ),
            ])
        
        if entity_type == "LLP":
            base_requirements.extend([
                ComplianceRequirement(
                    name="LLP Annual Return (Form 11)",
                    description="Annual statement of accounts and solvency",
                    frequency="annual",
                    category="filing",
                    authority="Ministry of Corporate Affairs",
                ),
                ComplianceRequirement(
                    name="Statement of Accounts (Form 8)",
                    description="Statement of accounts and solvency",
                    frequency="annual",
                    category="filing",
                    authority="Ministry of Corporate Affairs",
                ),
            ])
        
        return base_requirements
    
    def get_registration_steps(self, entity_type: str) -> List[Dict[str, Any]]:
        if entity_type == "PVT_LTD":
            return [
                {"step": 1, "title": "Obtain DSC", "description": "Get Digital Signature Certificate for directors", "time": "1-2 days", "cost": "₹1,000-2,000"},
                {"step": 2, "title": "Apply for DIN", "description": "Director Identification Number for all directors", "time": "1-2 days", "cost": "₹500"},
                {"step": 3, "title": "Name Approval (RUN)", "description": "Reserve unique company name via SPICe+ form", "time": "1-2 days", "cost": "₹1,000"},
                {"step": 4, "title": "SPICe+ Form", "description": "Incorporation application with MoA and AoA", "time": "3-5 days", "cost": "Based on capital"},
                {"step": 5, "title": "PAN & TAN", "description": "Automatically allotted with incorporation", "time": "Included", "cost": "Included"},
                {"step": 6, "title": "GST Registration", "description": "Register for GST if applicable", "time": "3-5 days", "cost": "Free"},
                {"step": 7, "title": "Bank Account", "description": "Open current account with Certificate of Incorporation", "time": "1-3 days", "cost": "Varies"},
            ]
        elif entity_type == "LLP":
            return [
                {"step": 1, "title": "Obtain DSC", "description": "Digital Signature for designated partners", "time": "1-2 days", "cost": "₹1,000-2,000"},
                {"step": 2, "title": "Apply for DPIN", "description": "Designated Partner Identification Number", "time": "1-2 days", "cost": "₹500"},
                {"step": 3, "title": "Name Approval (RUN-LLP)", "description": "Reserve LLP name", "time": "1-2 days", "cost": "₹200"},
                {"step": 4, "title": "FiLLiP Form", "description": "LLP incorporation with LLP Agreement", "time": "5-7 days", "cost": "Based on contribution"},
                {"step": 5, "title": "PAN & TAN", "description": "Apply separately after incorporation", "time": "7-10 days", "cost": "₹100 each"},
            ]
        return []
    
    def get_regulatory_context(self) -> str:
        return """
INDIA BUSINESS REGULATORY CONTEXT

Entity Types:
- Private Limited Company (Pvt Ltd): Most popular for startups, limited liability, can raise VC funding
- LLP: Good for service businesses, lower compliance, pass-through taxation
- OPC: Single person company, converts to Pvt Ltd at ₹2 Cr turnover
- Partnership/Proprietorship: Simple but unlimited liability

Key Regulatory Bodies:
- MCA (Ministry of Corporate Affairs): Company registration, annual filings
- GSTN: GST registration and returns
- Income Tax Department: Direct taxes, TDS
- RBI: Foreign investment, forex
- SEBI: Securities regulation (if raising public capital)

Important Thresholds:
- GST Registration: ₹20 lakh turnover (₹10 lakh for NE states)
- Tax Audit: ₹1 crore turnover (₹10 crore for digital transactions)
- Startup India Benefits: DPIIT recognition required

Common Compliance:
- GST Returns: GSTR-3B (monthly), GSTR-1 (quarterly/monthly)
- MCA Filings: AOC-4, MGT-7 (annual)
- Income Tax: ITR by September 30 (audited) / July 31 (non-audited)

Currency: Indian Rupee (INR, ₹)
Financial Year: April 1 - March 31
"""


# Register the module
india_module = IndiaKnowledgeModule()
register_module(india_module)
