"""
Multi-Country Knowledge Module Interface.

Abstract base class and registry for country-specific business knowledge modules.
Each module provides regulatory information, tax rules, and compliance requirements
for its jurisdiction.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass


class Country(str, Enum):
    """Supported countries."""
    INDIA = "IN"
    UAE = "AE"
    USA = "US"
    UK = "GB"
    SINGAPORE = "SG"


@dataclass
class EntityType:
    """Business entity type information."""
    code: str
    name: str
    description: str
    min_capital: Optional[float] = None
    max_shareholders: Optional[int] = None
    liability: str = "limited"
    regulatory_body: Optional[str] = None


@dataclass
class TaxInfo:
    """Tax structure information."""
    tax_type: str
    rate: float
    description: str
    threshold: Optional[float] = None
    filing_frequency: str = "annual"


@dataclass
class ComplianceRequirement:
    """Compliance requirement for a jurisdiction."""
    name: str
    description: str
    frequency: str  # one-time, annual, quarterly, monthly
    category: str  # registration, filing, reporting, renewal
    authority: str
    penalty_for_non_compliance: Optional[str] = None


class KnowledgeModule(ABC):
    """Abstract base class for country-specific knowledge modules."""
    
    @property
    @abstractmethod
    def country_code(self) -> str:
        """ISO 3166-1 alpha-2 country code."""
        pass
    
    @property
    @abstractmethod
    def country_name(self) -> str:
        """Full country name."""
        pass
    
    @property
    @abstractmethod
    def currency(self) -> str:
        """Primary currency code (ISO 4217)."""
        pass
    
    @property
    @abstractmethod
    def currency_symbol(self) -> str:
        """Currency symbol."""
        pass
    
    @abstractmethod
    def get_entity_types(self) -> List[EntityType]:
        """Get available business entity types."""
        pass
    
    @abstractmethod
    def get_tax_structure(self) -> List[TaxInfo]:
        """Get tax structure for businesses."""
        pass
    
    @abstractmethod
    def get_compliance_requirements(self, entity_type: str) -> List[ComplianceRequirement]:
        """Get compliance requirements for an entity type."""
        pass
    
    @abstractmethod
    def get_registration_steps(self, entity_type: str) -> List[Dict[str, Any]]:
        """Get step-by-step registration process."""
        pass
    
    @abstractmethod
    def get_regulatory_context(self) -> str:
        """Get LLM-friendly regulatory context summary."""
        pass
    
    def get_module_info(self) -> Dict[str, Any]:
        """Get module metadata."""
        return {
            "country_code": self.country_code,
            "country_name": self.country_name,
            "currency": self.currency,
            "currency_symbol": self.currency_symbol,
            "entity_types": [e.__dict__ for e in self.get_entity_types()],
            "tax_structure": [t.__dict__ for t in self.get_tax_structure()],
        }


# Module Registry
_module_registry: Dict[str, KnowledgeModule] = {}


def register_module(module: KnowledgeModule) -> None:
    """Register a knowledge module."""
    _module_registry[module.country_code] = module


def get_module(country_code: str) -> Optional[KnowledgeModule]:
    """Get a knowledge module by country code."""
    return _module_registry.get(country_code.upper())


def get_all_modules() -> Dict[str, KnowledgeModule]:
    """Get all registered modules."""
    return _module_registry.copy()


def get_available_countries() -> List[Dict[str, str]]:
    """Get list of available countries."""
    return [
        {"code": m.country_code, "name": m.country_name}
        for m in _module_registry.values()
    ]
