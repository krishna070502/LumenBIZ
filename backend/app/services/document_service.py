"""
Document Generation Service.

Generates documents by:
1. Selecting appropriate template
2. Using LLM to fill in missing fields based on context
3. Producing final document in multiple formats
"""

import re
from typing import Dict, Any, Optional, List
from datetime import datetime

from app.documents.templates import DocumentType, get_template, TEMPLATES
from app.llm import get_llm_router


class DocumentGenerationService:
    """Service for generating business documents using templates and LLM."""

    def __init__(self):
        self.llm = get_llm_router()

    async def generate_document(
        self,
        doc_type: DocumentType,
        context: Dict[str, Any],
        auto_fill: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate a document from a template.
        
        Args:
            doc_type: Type of document to generate
            context: Business context and known field values
            auto_fill: Whether to use LLM to fill missing fields
            
        Returns:
            Generated document with metadata
        """
        template_config = get_template(doc_type)
        if not template_config:
            raise ValueError(f"Unknown document type: {doc_type}")
        
        template = template_config["template"]
        required_fields = template_config.get("required_fields", [])
        
        # Find missing fields
        all_placeholders = set(re.findall(r"\{\{(\w+)\}\}", template))
        provided_fields = set(context.keys())
        missing_fields = all_placeholders - provided_fields
        
        # Add date if not provided
        if "date" not in context:
            context["date"] = datetime.now().strftime("%B %d, %Y")
        
        # Auto-fill missing fields with LLM
        filled_fields = dict(context)
        if auto_fill and missing_fields:
            generated = await self._generate_missing_fields(
                doc_type=doc_type,
                template_name=template_config["name"],
                missing_fields=list(missing_fields),
                context=context,
            )
            filled_fields.update(generated)
        
        # Fill template
        document = template
        for field, value in filled_fields.items():
            placeholder = "{{" + field + "}}"
            document = document.replace(placeholder, str(value))
        
        # Check for unfilled placeholders
        unfilled = re.findall(r"\{\{(\w+)\}\}", document)
        
        return {
            "type": doc_type.value,
            "name": template_config["name"],
            "content": document.strip(),
            "format": "markdown",
            "generated_at": datetime.utcnow().isoformat(),
            "fields_provided": list(provided_fields),
            "fields_generated": list(missing_fields - set(unfilled)),
            "fields_unfilled": unfilled,
            "is_complete": len(unfilled) == 0,
        }

    async def _generate_missing_fields(
        self,
        doc_type: DocumentType,
        template_name: str,
        missing_fields: List[str],
        context: Dict[str, Any],
    ) -> Dict[str, str]:
        """Use LLM to generate values for missing fields."""
        
        # Build context summary for LLM
        context_summary = "\n".join([
            f"- {k}: {v}" for k, v in context.items()
            if v and isinstance(v, (str, int, float))
        ])
        
        prompt = f"""You are helping generate a {template_name} document.

Based on the following business context:
{context_summary}

Generate appropriate values for these missing fields:
{', '.join(missing_fields)}

Guidelines:
- Be professional and use standard legal/business language
- For India-based businesses, use Indian legal conventions
- For monetary values, use INR (₹) unless specified
- For addresses, use placeholder format: "[Address to be filled]"
- For signatures/names, use: "[Name to be filled]"
- Keep generated content concise but complete

Respond in JSON format with field names as keys and generated values as values.
Example: {{"field_name": "generated value"}}
"""

        # Generate with structured output
        from pydantic import BaseModel, create_model
        
        # Create dynamic model for expected fields
        field_definitions = {field: (str, ...) for field in missing_fields}
        DynamicFields = create_model("DynamicFields", **field_definitions)
        
        try:
            result, _ = await self.llm.generate_structured(
                system_prompt="You are a business document assistant. Generate professional content for document fields.",
                user_prompt=prompt,
                response_schema=DynamicFields,
                temperature=0.3,
            )
            return result.model_dump()
        except Exception as e:
            # Fallback: return placeholders
            return {field: f"[{field.replace('_', ' ').title()}]" for field in missing_fields}

    async def generate_from_roadmap(
        self,
        roadmap: List[Dict[str, Any]],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate a roadmap export document from orchestration output."""
        
        # Format steps
        steps_text = "\n".join([
            f"### Step {step.get('order', i+1)}: {step.get('title', 'Action Item')}\n"
            f"**Category:** {step.get('category', 'General')}\n"
            f"**Priority:** {step.get('priority', 'Medium')}\n"
            f"**Estimated Time:** {step.get('estimated_time', 'TBD')}\n\n"
            f"{step.get('description', '')}\n"
            for i, step in enumerate(roadmap)
        ])
        
        # Extract next actions (high priority items)
        next_actions = [
            f"- {step.get('title')}"
            for step in roadmap[:3]
            if step.get('priority') in ['critical', 'high']
        ]
        
        # Build timeline
        timeline_items = [
            f"| {step.get('order', i+1)} | {step.get('title', 'Action')} | {step.get('estimated_time', 'TBD')} | {step.get('category', '')} |"
            for i, step in enumerate(roadmap)
        ]
        timeline = "| Step | Action | Time | Category |\n|------|--------|------|----------|\n" + "\n".join(timeline_items)
        
        # Generate document
        return await self.generate_document(
            doc_type=DocumentType.ROADMAP_EXPORT,
            context={
                **context,
                "steps": steps_text,
                "next_actions": "\n".join(next_actions) if next_actions else "See roadmap steps above",
                "timeline": timeline,
                "disclaimers": "This roadmap is AI-generated guidance. Always consult with qualified professionals for legal, tax, and financial matters.",
            },
            auto_fill=True,
        )

    def export_to_format(
        self,
        document: Dict[str, Any],
        format: str = "markdown",
    ) -> str:
        """
        Export document to specified format.
        
        Supported formats: markdown, txt, html
        """
        content = document.get("content", "")
        
        if format == "markdown":
            return content
        
        elif format == "txt":
            # Strip markdown formatting
            text = content
            text = re.sub(r"#+ ", "", text)  # Headers
            text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)  # Bold
            text = re.sub(r"\*(.+?)\*", r"\1", text)  # Italic
            text = re.sub(r"---+", "-" * 50, text)  # HR
            return text
        
        elif format == "html":
            # Basic markdown to HTML
            html = content
            html = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)
            html = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
            html = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
            html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
            html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)
            html = re.sub(r"^- (.+)$", r"<li>\1</li>", html, flags=re.MULTILINE)
            html = re.sub(r"---+", "<hr>", html)
            html = html.replace("\n\n", "</p><p>")
            return f"<html><body><p>{html}</p></body></html>"
        
        return content


# Singleton instance
_doc_service: Optional[DocumentGenerationService] = None


def get_document_service() -> DocumentGenerationService:
    """Get singleton document generation service."""
    global _doc_service
    if _doc_service is None:
        _doc_service = DocumentGenerationService()
    return _doc_service
