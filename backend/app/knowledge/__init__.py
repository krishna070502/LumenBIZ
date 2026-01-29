"""
Knowledge Package - Multi-Country Business Knowledge.

Provides jurisdiction-specific business knowledge for:
- Entity types and formation
- Tax structures
- Compliance requirements
- Regulatory context for AI agents
"""

from app.knowledge.base import (
    KnowledgeModule,
    EntityType,
    TaxInfo,
    ComplianceRequirement,
    Country,
    get_module,
    get_all_modules,
    get_available_countries,
    register_module,
)

# Auto-import all modules to register them
from app.knowledge import modules

__all__ = [
    "KnowledgeModule",
    "EntityType",
    "TaxInfo",
    "ComplianceRequirement",
    "Country",
    "get_module",
    "get_all_modules",
    "get_available_countries",
    "register_module",
]
