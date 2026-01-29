"""Document generation package."""

from app.documents.templates import DocumentType, get_template, get_all_template_types, TEMPLATES

__all__ = [
    "DocumentType",
    "get_template",
    "get_all_template_types",
    "TEMPLATES",
]
