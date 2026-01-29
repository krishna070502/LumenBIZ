"""
India Business Structures Knowledge Module.

Contains structured information about business entity types in India,
their requirements, compliance, and suitability criteria.
"""

from typing import Dict, Any


BUSINESS_STRUCTURES: Dict[str, Dict[str, Any]] = {
    "proprietorship": {
        "name": "Sole Proprietorship",
        "registration": "No formal registration required (optional GST, Shop Act)",
        "governing_act": "None specific",
        "liability": "Unlimited personal liability",
        "taxation": "Income taxed as personal income (slab rates up to 30%)",
        "compliance_level": "Low",
        "best_for": [
            "Freelancers and consultants",
            "Small traders and shopkeepers",
            "Low-risk businesses",
            "Single owner with no funding plans",
            "Testing a business idea before formalizing",
        ],
        "setup_cost": "₹0 - ₹5,000",
        "setup_time": "1-7 days",
        "min_members": 1,
        "max_members": 1,
        "can_raise_equity": False,
        "annual_compliance": [
            "ITR Filing (by July 31)",
            "GST Returns (if registered)",
            "TDS Returns (if applicable)",
        ],
        "pros": [
            "Simplest to start",
            "Full control to owner",
            "Minimal compliance",
            "No minimum capital",
        ],
        "cons": [
            "Unlimited personal liability",
            "Cannot raise equity funding",
            "Limited credibility with large clients",
            "Business dies with owner",
        ],
    },
    
    "partnership": {
        "name": "Partnership Firm",
        "registration": "Optional under Partnership Act 1932 (recommended)",
        "governing_act": "Indian Partnership Act, 1932",
        "liability": "Unlimited liability for all partners",
        "taxation": "Firm taxed at 30% flat rate + surcharge/cess",
        "compliance_level": "Medium",
        "best_for": [
            "Small businesses with 2+ owners",
            "Family businesses",
            "Professional services (pre-LLP)",
            "Businesses not seeking external funding",
        ],
        "setup_cost": "₹5,000 - ₹15,000",
        "setup_time": "7-15 days",
        "min_members": 2,
        "max_members": 50,
        "can_raise_equity": False,
        "annual_compliance": [
            "ITR-5 Filing",
            "GST Returns (if registered)",
            "Partnership Deed maintenance",
        ],
        "pros": [
            "Easy to form",
            "Shared responsibilities",
            "More capital from partners",
            "Flexible profit sharing",
        ],
        "cons": [
            "Unlimited personal liability",
            "Partner disputes can dissolve firm",
            "Cannot raise VC/angel funding",
            "Limited life span",
        ],
    },
    
    "llp": {
        "name": "Limited Liability Partnership",
        "registration": "Mandatory MCA registration",
        "governing_act": "LLP Act, 2008",
        "liability": "Limited to capital contribution",
        "taxation": "30% flat rate (no DDT, no MAT for income < ₹1 Cr)",
        "compliance_level": "Medium-High",
        "best_for": [
            "Professional services (CA, CS, lawyers, architects)",
            "Consulting firms",
            "Businesses wanting limited liability without Pvt Ltd complexity",
            "Service businesses with low asset requirements",
        ],
        "setup_cost": "₹15,000 - ₹30,000",
        "setup_time": "15-20 days",
        "min_members": 2,
        "max_members": "No limit (need 2 designated partners)",
        "can_raise_equity": False,  # Can only raise debt
        "annual_compliance": [
            "Annual Return (Form 11) - by May 30",
            "Statement of Accounts (Form 8) - by October 30",
            "ITR-5 Filing",
            "GST Returns (if applicable)",
            "Audit (if turnover > ₹40 Lakh or contribution > ₹25 Lakh)",
        ],
        "pros": [
            "Limited liability protection",
            "Lower compliance than Pvt Ltd",
            "No minimum capital requirement",
            "Flexible internal structure",
            "No dividend distribution tax",
        ],
        "cons": [
            "Cannot raise equity funding",
            "Less credible than Pvt Ltd for investors",
            "Cannot convert to Pvt Ltd easily",
            "Not suitable for startups seeking VC",
        ],
    },
    
    "pvt_ltd": {
        "name": "Private Limited Company",
        "registration": "Mandatory MCA registration under Companies Act",
        "governing_act": "Companies Act, 2013",
        "liability": "Limited to shareholding",
        "taxation": "25% for turnover < ₹400 Cr (new companies: 22%)",
        "compliance_level": "High",
        "best_for": [
            "Startups seeking external funding",
            "Scalable businesses",
            "Businesses planning to raise VC/Angel investment",
            "Companies with multiple stakeholders",
            "Tech startups",
            "Companies planning eventual listing",
        ],
        "setup_cost": "₹20,000 - ₹50,000",
        "setup_time": "10-15 days (SPICe+ form)",
        "min_members": 2,
        "max_members": 200,
        "can_raise_equity": True,
        "annual_compliance": [
            "Annual Return (MGT-7/MGT-7A) - within 60 days of AGM",
            "Financial Statements (AOC-4) - within 30 days of AGM",
            "Board Meetings (minimum 4 per year)",
            "AGM (within 6 months of FY end)",
            "Statutory Audit (mandatory)",
            "ITR-6 Filing",
            "GST Returns (if applicable)",
            "TDS Returns (quarterly)",
            "Various event-based filings",
        ],
        "pros": [
            "Can raise equity funding (VC, Angel)",
            "Limited liability for shareholders",
            "Perpetual existence",
            "High credibility with clients/investors",
            "Easy ownership transfer",
            "Eligible for Startup India benefits",
        ],
        "cons": [
            "Higher compliance burden",
            "Cannot issue shares to public",
            "Restrictions on share transfer",
            "More expensive to maintain",
            "Director-level accountability",
        ],
    },
    
    "opc": {
        "name": "One Person Company",
        "registration": "Mandatory MCA registration",
        "governing_act": "Companies Act, 2013",
        "liability": "Limited",
        "taxation": "22% for new manufacturing companies, else 25%",
        "compliance_level": "Medium-High",
        "best_for": [
            "Solo entrepreneurs wanting limited liability",
            "Single founder startups",
            "Professionals wanting corporate structure",
            "Small businesses with single owner",
        ],
        "setup_cost": "₹15,000 - ₹25,000",
        "setup_time": "10-15 days",
        "min_members": 1,
        "max_members": 1,
        "can_raise_equity": False,  # Must convert to Pvt Ltd
        "restrictions": [
            "Must convert to Pvt Ltd if turnover > ₹2 Cr",
            "Must convert if paid-up capital > ₹50 Lakh",
            "Cannot carry out NBFC activities",
            "Cannot convert to Section 8 company",
        ],
        "annual_compliance": [
            "Annual Return",
            "Financial Statements",
            "Statutory Audit (if turnover > ₹2 Cr)",
            "ITR-6 Filing",
            "GST Returns (if applicable)",
        ],
        "pros": [
            "Limited liability with single member",
            "Corporate structure credibility",
            "Can be converted to Pvt Ltd if needed",
            "Fewer compliance requirements than Pvt Ltd",
        ],
        "cons": [
            "Cannot raise equity funding directly",
            "Must have a nominee director",
            "Conversion mandatory at thresholds",
            "Only for natural persons (not companies)",
        ],
    },
}


# GST Registration Thresholds
GST_THRESHOLDS = {
    "regular_states": {
        "goods": 4000000,  # ₹40 Lakh
        "services": 2000000,  # ₹20 Lakh
    },
    "special_states": {  # NE states, Himachal, Uttarakhand, J&K, Ladakh
        "goods": 2000000,  # ₹20 Lakh
        "services": 1000000,  # ₹10 Lakh
    },
    "mandatory_registration": [
        "Interstate supply",
        "E-commerce operators/sellers",
        "Casual taxable persons",
        "Agents of suppliers",
        "Input Service Distributors",
        "Reverse charge recipients",
    ],
}


# Common Industry-Specific Licenses
INDUSTRY_LICENSES: Dict[str, list] = {
    "food": [
        {"name": "FSSAI License", "authority": "Food Safety and Standards Authority of India", "mandatory": True},
        {"name": "Health/Trade License", "authority": "Municipal Corporation", "mandatory": True},
        {"name": "Fire NOC", "authority": "Fire Department", "mandatory": True},
        {"name": "Shop and Establishment", "authority": "State Labour Department", "mandatory": True},
    ],
    "manufacturing": [
        {"name": "Factory License", "authority": "State Factory Inspectorate", "mandatory": True},
        {"name": "Pollution Control NOC", "authority": "State Pollution Control Board", "mandatory": True},
        {"name": "Fire Safety Certificate", "authority": "Fire Department", "mandatory": True},
    ],
    "ecommerce": [
        {"name": "Shop and Establishment", "authority": "State Labour Department", "mandatory": True},
        {"name": "GST Registration", "authority": "GST Portal", "mandatory": True},
        {"name": "Payment Gateway", "authority": "RBI regulated", "mandatory": True},
    ],
    "healthcare": [
        {"name": "Clinical Establishment License", "authority": "State Health Department", "mandatory": True},
        {"name": "Biomedical Waste Approval", "authority": "Pollution Control Board", "mandatory": True},
        {"name": "Fire NOC", "authority": "Fire Department", "mandatory": True},
    ],
    "education": [
        {"name": "Recognition/Affiliation", "authority": "State Education Board/University", "mandatory": True},
        {"name": "Fire NOC", "authority": "Fire Department", "mandatory": True},
        {"name": "Building Safety Certificate", "authority": "Municipal Corporation", "mandatory": True},
    ],
    "fintech": [
        {"name": "RBI License", "authority": "Reserve Bank of India", "mandatory": True},
        {"name": "Payment Aggregator License", "authority": "RBI", "mandatory": True},
        {"name": "PCI DSS Compliance", "authority": "PCI Council", "mandatory": True},
    ],
}


def get_structure_recommendation(
    founders: int,
    needs_funding: bool,
    industry: str,
    budget: int = 0,
    risk_tolerance: str = "medium",
) -> str:
    """
    Recommend a business structure based on criteria.
    
    Returns the key of the recommended structure.
    """
    # Single founder, no funding needed
    if founders == 1 and not needs_funding:
        if budget < 500000:
            return "proprietorship"
        else:
            return "opc"
    
    # Multiple founders, no equity needed
    if founders >= 2 and not needs_funding:
        if industry in ["legal", "accounting", "consulting"]:
            return "llp"
        else:
            return "partnership"
    
    # Needs funding
    if needs_funding:
        return "pvt_ltd"
    
    # Default
    return "proprietorship"


def get_licenses_for_industry(industry: str) -> list:
    """Get required licenses for an industry."""
    industry_lower = industry.lower()
    
    for key, licenses in INDUSTRY_LICENSES.items():
        if key in industry_lower:
            return licenses
    
    # Default common licenses
    return [
        {"name": "Shop and Establishment", "authority": "State Labour Department", "mandatory": True},
        {"name": "GST Registration", "authority": "GST Portal", "mandatory": False},
    ]
