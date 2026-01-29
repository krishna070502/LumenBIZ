"""India knowledge module."""

from app.knowledge.india.business_structures import (
    BUSINESS_STRUCTURES,
    GST_THRESHOLDS,
    INDUSTRY_LICENSES,
    get_structure_recommendation,
    get_licenses_for_industry,
)

__all__ = [
    "BUSINESS_STRUCTURES",
    "GST_THRESHOLDS",
    "INDUSTRY_LICENSES",
    "get_structure_recommendation",
    "get_licenses_for_industry",
]
